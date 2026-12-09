# Copyright (c) 2026, Miyano Việt Nam.

"""Vá hàm lõi `hrms` bản gốc, bậc 3 của thang thay sửa lõi (xem CLAUDE.md).

Chỉ dùng khi cấu hình (bậc 1) và hook (bậc 2) không làm được. Mỗi bản vá CHÈN đúng các dòng cần
thiết vào mã nguồn hàm gốc:

1. lấy mã nguồn hàm gốc (``inspect.getsource``) và so sha256 với mã băm đã xem lại trên `hrms`
   v15.64.12. Khác mã băm (nâng `hrms`, ai đó sửa lõi) thì KHÔNG vá và ghi lỗi: người nâng cấp
   phải đọc lại hàm gốc, sửa đoạn neo rồi cập nhật mã băm;
2. thay từng đoạn neo, mỗi đoạn phải có đúng một lần trong hàm, bằng đoạn mới;
3. biên dịch lại trong không gian tên của module gốc (cùng import, cùng hằng) rồi gắn đè lên
   module hoặc lớp, và lên các module đã import thẳng tên hàm (``also_bound_in``).

Mỗi bản vá phải có test trong ``miyano_hrm/tests/``. Hiện chưa có bản vá nào (``PATCHES`` rỗng).

``apply()`` chạy lại nhiều lần không sao. Hook ``before_request``, ``before_job`` và
``before_tests`` của app gọi nó. Lệnh chạy tay (``bench execute``, ``bench console``) không qua
các hook đó: gọi ``miyano_hrm.core_patches.apply()`` trước.
"""

import ast
import hashlib
import importlib
import inspect
import sys
import textwrap
from dataclasses import dataclass, field


@dataclass(frozen=True)
class CorePatch:
	key: str
	module: str
	attr: str  # "ham" hoặc "Lop.phuong_thuc"
	sha256: str  # mã nguồn hàm gốc, hrms v15.64.12
	edits: tuple[tuple[str, str], ...]  # (đoạn neo, đoạn thay), đoạn neo có đúng một lần
	reason: str
	also_bound_in: tuple[str, ...] = field(default_factory=tuple)


PATCHES: tuple[CorePatch, ...] = ()

APPLIED: dict[str, bool] = {}
FAILED: dict[str, str] = {}


def source_hash(func) -> str:
	return hashlib.sha256(inspect.getsource(func).encode()).hexdigest()


def patched_source(source: str, edits) -> str:
	"""Mã nguồn sau khi chèn các đoạn thay. Đoạn neo thiếu hoặc lặp thì báo lỗi, không đoán."""
	for old, new in edits:
		count = source.count(old)
		if count != 1:
			raise ValueError(f"đoạn neo có {count} lần (cần đúng 1): {old!r}")
		source = source.replace(old, new)
	return source


def apply():
	for patch in PATCHES:
		if patch.key in APPLIED or patch.key in FAILED:
			continue
		try:
			_apply(patch)
		except Exception as e:
			_fail(patch, f"lỗi khi vá: {e!r}")


def _resolve(patch: CorePatch):
	module = importlib.import_module(patch.module)
	*cls, name = patch.attr.split(".")
	owner = getattr(module, cls[0]) if cls else module
	return module, owner, name


def _apply(patch: CorePatch):
	module, owner, name = _resolve(patch)
	original = getattr(owner, name)
	if getattr(original, "_miyano_core_patch", None) == patch.key:
		APPLIED[patch.key] = True
		return

	actual = source_hash(original)
	if actual != patch.sha256:
		_fail(
			patch, f"hàm gốc {patch.module}.{patch.attr} đã đổi (sha256 {actual}), bản vá chưa được xem lại"
		)
		return

	replacement = _compile(original, module, patched_source(inspect.getsource(original), patch.edits))
	replacement._miyano_core_patch = patch.key
	replacement._miyano_original = original
	setattr(owner, name, replacement)
	for other in patch.also_bound_in:
		other_module = importlib.import_module(other)
		if getattr(other_module, name, None) is original:
			setattr(other_module, name, replacement)
	APPLIED[patch.key] = True


def _compile(original, module, source: str):
	"""Biên dịch ``source`` (một ``def``, có thể kèm decorator) với globals của module gốc."""
	tree = ast.parse(textwrap.dedent(source))
	# Số dòng trong traceback trỏ về tệp gốc (lệch vài dòng sau các dòng chèn).
	ast.increment_lineno(tree, original.__code__.co_firstlineno - 1)
	namespace: dict = {}
	exec(compile(tree, inspect.getsourcefile(original), "exec"), vars(module), namespace)
	func = namespace[original.__name__]
	func.__qualname__ = original.__qualname__
	return func


def _fail(patch: CorePatch, message: str):
	FAILED[patch.key] = message
	print(f"miyano_hrm.core_patches: KHÔNG vá {patch.key}: {message}", file=sys.stderr)
