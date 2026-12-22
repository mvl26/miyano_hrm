# CLAUDE.md

Hướng dẫn cho Claude Code (và người) làm việc trong repo `miyano_hrm`.

## App này là gì

`miyano_hrm` là custom app Frappe chứa **toàn bộ phần nhân sự riêng của Miyano Việt Nam**: chấm công theo mã
công, Bảng Công Tháng, Công tác, lương MVL, giờ làm, bếp ăn, hợp đồng lao động. App là phần mềm nội bộ của
Miyano, không phát hành ra ngoài.

- Chạy trên `frappe` + `erpnext` + `hrms` **bản gốc**. `required_apps = ["hrms"]`.
  - `develop` chạy v16 (`hrms` 16.60.3) từ ngày 11/12/2026. Nhánh `fix/loi-v16` cũng vậy. Xem mục "Nhánh v15 và
    v16" và "Quy tắc v16".
  - Nhánh `version-15` chạy v15 (`hrms` `v15.64.12`). Production cloud đang chạy bản này.
- Thứ tự cài: `frappe → erpnext → hrms → miyano_hrm → miyano_erp`. Thứ tự này quyết định thứ tự chạy hook.
- Trước đây phần này nằm thẳng trong fork `mvl26/hrms`. Việc đang làm là **tách fork** sang app này (mục
  dưới).

## Luật git: chỉ làm khi được yêu cầu, không ngoại lệ

Luật này đè mọi mặc định, skill (superpowers, agent-skills), gợi ý của công cụ và quy ước khác.

-  **Không tự commit, tạo/đổi nhánh, push, mở PR, amend/rebase/reset/stash.** Chỉ làm khi người dùng yêu cầu
  đúng việc đó trong yêu cầu hiện tại.
  - Xong task, test xanh, hay một bước skill ghi "commit" **không** phải là cho phép. Mỗi "Điểm commit" trong
    plan là chỗ dừng để hỏi.
  - Để thay đổi trong working tree và báo các file đã đổi.
- **Không tạo hay đổi nhánh** nếu không được bảo rõ: `git checkout -b`, `git switch`, `git worktree add`,
  `EnterWorktree`, Agent `isolation: "worktree"`, `superpowers:using-git-worktrees`, `gh pr create`.
- **"Commit" nghĩa là commit trên nhánh đang checkout.**
  - Chạy `git branch --show-current`.
  - Chỉ `git add` đúng file của thay đổi, không `git add -A`.
  - Không push.
- **Commit bị chặn** (pre-commit, commitlint…) thì dừng và báo. Không dùng `--no-verify`, không đổi nhánh để
  né.
- Mỗi lần cho phép chỉ dùng cho một yêu cầu.
- **Kiểu commit:**
  - Conventional Commits, scope `(hr)`, tiếng Việt không dấu, ví dụ
    `feat(hr): chuyen bang cong thang sang miyano_hrm`;
  - **không** thêm dòng `Co-Authored-By: Claude …`;
  - mỗi commit một chủ đề, code đi cùng test của nó, nhưng không chẻ một thay đổi thành nhiều commit.

**Nhánh:**

- `develop` là nhánh chính, từ ngày 11/12/2026 chạy v16 (mục "Nhánh v15 và v16").
- Production cloud còn v15 thì phát hành `miyano_hrm` từ `version-15`, không từ `develop`. Luồng chuyển cấu hình
  cloud 04/12 trước đây phát hành từ `develop`: phải trỏ sang `version-15` cho tới khi cloud lên v16.
- Các mục dưới về ngày 10/12 là lịch sử của `develop` trước khi tách `version-15`. Nay chúng áp cho `version-15`.
- Việc tách làm trên `feature/split-hrms-v15`. Spec mục 5.5 định không merge vào `develop` trước khi
  `miyano_hrm` cài trên production, nhưng **ngày 10/12/2026 người dùng đã cho fast-forward `develop` lên `b2aa283`**
  (CI còn đỏ).
- Vì vậy `patches.txt` của `develop` đã có patch tách. `install-app` đánh dấu mọi patch có sẵn là đã chạy, nên khi cài
  mới trên production phải chạy tay hai patch tách. Hệ quả và cách làm: `docs/cho-nguoi-dung.md` mục N15. Không phát
  hành `develop` lên production trước runbook Task 20.
- Cùng ngày, `feature/split-hrms-v15` của `miyano_erp` cũng đã merge vào `develop` của repo đó (`75259ce`, chưa push).
  Bench2 chạy `miyano_erp` `develop`. `miyano_hrm` đang checkout `feature/split-hrms-v15`, hiện trùng `develop`
  (`e802183`). Hai repo phải lên production cùng một lần (N15).
- Thay đổi 10/12 (spec mục 5.9) phải vào `develop` của cả hai repo cùng lúc: commit `miyano_hrm`, rồi fast-forward
  `develop` (phải hỏi người dùng). Không push `develop` của `miyano_erp` một mình. Nhánh tách của `miyano_erp` đã cũ,
  không dùng để phát hành (N17).

**Nhánh v15 và v16** (ngày 11/12/2026):

- `fix/loi-v16` tạo từ `develop` `d9b9536` để sửa lỗi của `miyano_hrm` trên v16, theo danh sách
  `docs/loi-v16-miyano-hrm.md` (mã HRM-xx). `miyano_erp` có nhánh cùng tên cho lỗi của repo đó
  (`docs/loi-v16-miyano-erp.md` bên đó).
- Bản vá lõi của phần sửa này khớp mã băm và đoạn neo của `hrms` 16.60.3, nên không áp được trên v15.
  `pyproject.toml` đòi Python 3.14 và frappe, erpnext, `hrms` từ 16.
- Cùng ngày người dùng cho:

  - tách `version-15` ở `d9b9536` (bản v15 cuối, sau khi chuyển phần `hrms` của `miyano_erp`);
  - fast-forward `develop` lên `fix/loi-v16`.

  Cách chia nhánh lâu dài: `miyano_erp/docs/chuan-bi-nang-cap-v16.md` mục 5.3.
- Lỗi đang gây hại cho production v15 (HRM-01, HRM-13) muốn phát hành trên v15 thì phải đưa thêm sang
  `version-15` (bản vá cho v15, không chép thẳng bản v16). Việc đó phải hỏi người dùng.
- `version-15` chưa có CI khi push: `ci.yml` của nhánh đó chỉ chạy khi push `develop`, `feature/split-hrms-v15` và
  khi có pull request.

## Bench, site và những chỗ không được ghi

Mọi lệnh `bench` chạy ở `/home/miyano/frappe-bench`, site **`miyano`**, site duy nhất của bench.

- Bench `frappe-bench2` đã xoá ngày 11/12/2026; site `miyano2` của nó dời sang `frappe-bench`.
- Ngày 18/12/2026 người dùng cho gộp về một site, không giữ dữ liệu của `miyano2`. `miyano2` đã xoá: bản sao lưu ở
  `/home/miyano/sao_luu_miyano2_20261218/`, thư mục site cất ở `frappe-bench/archived/sites/miyano2`.

Bench chạy **v16** từ ngày 10/12/2026:

- `frappe` 16.65.0, `erpnext` 16.63.0, `hrms` 16.60.3. Cả ba ở nhánh `version-16`.
- Python 3.14.3, MariaDB 11.8, Node 24.
- Cách nâng và các lỗi đã gặp: `miyano_erp/docs/nang-v16-may-local.md`.

Hệ quả:

- Trên máy chỉ kiểm được code v16 (`develop`, `fix/loi-v16`). `version-15` chỉ kiểm được ở CI.
- Bench chạy kiểu production: supervisor giữ redis (cổng 13000, 11000), gunicorn (cổng 8000), worker, scheduler.
  Không `bench start`; `migrate`, `run-tests` chạy được ngay. Sửa Python xong thì cần `sudo supervisorctl restart all` (sudo có mật khẩu: nhờ người dùng chạy); chưa restart thì web và job nền vẫn chạy code cũ.
- Luôn ghi `--site miyano` (cũng là site mặc định của bench).
- Đổi nhánh của một app trong `apps/` là đổi code của site `miyano`, site có dữ liệu.
- Desk v16 nằm ở `/desk`. PDF in bằng Chromium. Nginx cổng 80 phục vụ site `miyano`.
- `apps/erpnext/islands/yarn.lock` đang bị sửa từ lúc nâng. Đó không phải việc của repo này: không commit, không
  restore nếu người dùng không bảo.

```bash
cd /home/miyano/frappe-bench
bench --site miyano backup                                      # trước migrate hay chạy cả bộ test
bench --site miyano migrate                                     # kiểm cài và migrate
bench --site miyano run-tests --app miyano_hrm                  # test (chỉ chạy trên site này)
bench --site miyano run-tests --app miyano_hrm --module <module.test>
bench build --app miyano_hrm
```

Lint chạy `pre-commit run --all-files` trong `apps/miyano_hrm`. Cấu hình: ruff, **tab**, **nháy kép**, dòng 110
ký tự, py310; JS dùng prettier và eslint.

| Site / chỗ                                                                       | Được làm gì                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| --------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Site `miyano` (`frappe-bench`, v16)                                           | Site duy nhất trên máy từ 18/12/2026, dùng để viết custom app: `migrate`, `console`, `run-tests` (`allow_tests` đã bật). Site có dữ liệu (khôi phục ngày 10/12/2026 từ bản sao lưu của bench cũ), nginx cổng 80 phục vụ nó: sao lưu trước khi migrate hay chạy cả bộ test; **không** xoá hay sửa dữ liệu nghiệp vụ, không `install-app`/`uninstall-app` khi người dùng chưa bảo. Không tạo site test riêng. Cài sạch trên site trắng do CI làm |
| `miyano-before` (bench riêng `$BB`), `miyano-after` (bench riêng `$BR`) | Bản sao DB production, chỉ dùng ở Task 4, 19, 20 sau khi người dùng đưa bản sao lưu (Q2). Luôn tắt scheduler và đặt `mute_emails`                                                                                                                                                                                                                                                                                                                                                                   |
| Production (cloud, `/home/mvl/frappe-bench`, user `mvl`)                      | **Không đụng tới**. Đang chạy v15 (`hrms` `v15.64.12`), phát hành từ nhánh `version-15`                                                                                                                                                                                                                                                                                                                                                                                                         |
| Fork `mvl26/hrms`                                                               | Chỉ đọc, qua bản clone `/home/miyano/frappe-ref/hrms` (đã có commit `0c2e5de`) hoặc worktree `/home/miyano/frappe-ref/hrms-fork` (đầu fork trước khi nâng `frappe-bench`). Remote `fork` của bản clone trỏ vào `frappe-bench/apps/hrms`, nay đã là `hrms` gốc: không fetch từ đó nữa                                                                                                                                                                                          |
| `/home/miyano/frappe-bench/apps/hrms`                                           | Nay là `hrms` gốc v16, **không còn là fork**, không phải nguồn. Phải giữ **nhánh `version-16` ở 16.60.3 (`5853ecb`), không sửa file nào**. `git -C /home/miyano/frappe-bench/apps/hrms status --porcelain` phải rỗng. Nâng `hrms` làm lệch mã băm của bản vá lõi: phải hỏi người dùng                                                                                                                                                                            |
| `/home/miyano/frappe-bench/apps/miyano_erp`                                     | Chỉ sửa ở Task 16, 17, trên nhánh `feature/split-hrms-v15` của repo đó. Ngày 10/12/2026 người dùng cho gỡ nốt phần `hrms` khỏi `develop` của repo đó (spec mục 5.9): `miyano_erp` không còn module `Miyano HR`, workspace HR, report "khoản tạm ứng"                                                                                                                                                                                                                               |

**Giới hạn của `miyano`:**

- Thứ tự cài là `frappe, assetcore, erpnext, hrms, erp_ai, telephony, helpdesk, raven, miyano_hrm, miyano_erp`.
  `hrms` đứng trước `miyano_hrm` như spec mục 5.2, nhưng site có thêm 5 app ngoài spec. Hook của chúng cũng chạy khi
  migrate và chạy test (ví dụ phần dọn quyền của `miyano_erp` xoá user test). Site chỉ có các app của spec thì chỉ CI
  kiểm.
- `run-tests` để lại dữ liệu test (`_Test Company`…) trên site.
- `tools/hr_snapshot.py` cố ý từ chối site `miyano` (site dữ liệu thật). Một test của `test_single_owner` chỉ chạy
  trên `miyano2` nên nay luôn bỏ qua.

**Dữ liệu kiểm kê cloud** nằm ở `/home/miyano/bench_cu_truoc_nang/kiem_ke_cloud_hrms/` (chép ra từ
`frappe-bench/apps/hrms/docs/kiem_ke_cloud/` trước khi nâng bench đó).

- Chỉ đọc, không chép vào repo này.
- Có email và tên người. Chỉ dùng số đếm và tên cấu hình; **không** đưa email, tên người hay nội dung script
  vào code, test hay tài liệu.

## Việc đang làm: tách fork `hrms` sang app này

- **Spec:** `docs/superpowers/specs/2026-12-09-tach-hrms-v15-design.md`. Đọc trước khi làm bất cứ task nào.
- **Plan:** `docs/superpowers/plans/2026-12-09-tach-hrms-v15.md`. Làm theo thứ tự task; mỗi task nghiệp vụ theo
  chu trình C1–C7.
- **Nguồn duy nhất:** fork `mvl26/hrms` commit `0c2e5de`, đọc bằng `git -C /home/miyano/frappe-ref/hrms show 0c2e5de:<path>`.
- **Đích:** `hrms` gốc không sửa dòng nào, cộng app này. Trên `develop` và `fix/loi-v16` là 16.60.3, trên
  `version-15` là `v15.64.12`.
- **Không thêm tính năng.** Người dùng phải thấy hành vi như cũ.
  - Không đổi tên DocType, fieldname, Report, Print Format, Workflow, Role.
  - Không biến đổi dữ liệu nghiệp vụ.
  - Cách thay nào làm đổi hành vi người dùng thấy thì dừng lại hỏi.

**Cổng phải chờ người dùng:**

- Q1 (giao diện PWA): **đã chốt (a)** ngày 09/12/2026, dùng giao diện PWA gốc của `hrms`. Task 18 làm theo (a).
- Q2 (bản sao lưu production và hai bench riêng): chặn Task 4 Step 5, Task 19 Step 5, Task 20.
- Phần `miyano_erp` của Task 16, 17 đã làm theo spec mục 5.9 ngày 10/12/2026, không còn chờ bản xuất 04/12. Luồng
  04/12 phải loại các bản ghi đã chuyển sang đây (N17).
- Đổi logic cầu nối chấm công ↔ lương, chạy patch đổi dữ liệu, sửa Leave Type có sẵn: phải được người dùng
  duyệt.

**Bất biến lương.** Lương chỉ đọc `status`, `leave_type`, `half_day_status` của Attendance. Mã công,
`custom_work_credit` và các trường hiển thị không được làm đổi `payment_days`, `absent_days`, LWP hay số tiền
trên phiếu lương.

## Quy tắc thiết kế

**Thay sửa core theo thứ tự**, chỉ xuống bậc dưới khi bậc trên không làm được:

1. Cấu hình: Custom Field, Property Setter, bản dịch, Settings.
2. Hook: `doc_events`, `override_doctype_class` (lớp con ở `miyano_hrm/overrides/`, tên `Miyano<LớpGốc>`),
   `override_whitelisted_methods`, `doctype_js`, `jinja`, `scheduler_events`.
3. Vá hàm bằng `CorePatch` trong `miyano_hrm/core_patches.py`, có kiểm mã băm mã nguồn hàm gốc trên bản `hrms`
   của nhánh (`develop`, `fix/loi-v16`: 16.60.3; `version-15`: `v15.64.12`). Mỗi bản vá có test.
4. Sửa trong `apps/hrms`: chỉ khi người dùng duyệt, ghi vào `CORE_DEVIATIONS.md`. Đích là rỗng.

**Mỗi bản ghi cấu hình chỉ có một chủ** (spec mục 5.1):

- `miyano_hrm` **không tạo** Custom DocPerm, Workflow hay Custom Role. RBAC trong `miyano_erp/access` là chủ.
- Workspace HR do `miyano_hrm` gieo bằng `hr_workspaces` (không qua fixtures, spec mục 5.9, `docs/cho-nguoi-dung.md` N17).
- Custom Field và Property Setter của fork nằm trong fixtures của fork. Cái tạo tay trên cloud nằm trong
  `custom/*.json` của luồng 04/12. Một bản ghi không được có ở cả hai chỗ.

**File do công cụ của luồng 04/12 sinh thì không sửa tay:** `fixtures_khai_bao.py`, `du_lieu_khoi_tao/`,
`custom/*.json`, và các file trong `fixtures/` do công cụ đó xuất.

- Fixtures của fork sống cạnh chúng trong `fixtures/` (`custom_field.json`, `property_setter.json`). Danh
  sách `fixtures` trong `hooks.py` ghép danh sách sinh ra với danh sách của fork.
- Công cụ không được xoá file mà nó không sinh. Thấy xung đột thì dừng lại báo.

**Lịch tuần tách khỏi Holiday List:** Holiday List trên production không có thứ Bảy, Chủ nhật. Lịch tuần nằm
ở Shift Type `custom_working_days` và Work Calendar Settings. Hàm `hrms` nào đọc Holiday List phải xét theo
mục "Holiday List" của inventory (spec mục 5.8).

## Quy ước code

- **Tên DocType và `fieldname` bằng tiếng Anh**; `label` được tiếng Việt. Giá trị dữ liệu là thuật ngữ nghiệp
  vụ thì giữ tiếng Việt.
- Comment và docstring bằng tiếng Việt.
- **Bẫy Frappe:** method của `Document` có tên bắt đầu bằng `_` bị `__getattr__` chặn và trả `None`. Đặt tên
  helper không có `_` ở đầu.
- **Chỗ đặt file:**
  - module `miyano_hrm/{miyano_hrm,miyano_timekeeping,miyano_business_trip,miyano_payroll}/`;
  - code dùng chung ở `overrides/`, `core_patches.py`, `fixtures/`, `tools/`.
  - Test của một DocType, Report hoặc Page đặt cạnh nó. Test của một module đặt ở `<module>/tests/`. Test
    liên module đặt ở `miyano_hrm/tests/`. Tên test có tiền tố `test_`.
- Đổi schema thì sửa JSON rồi `bench --site miyano migrate`. Patch mới phải có dòng trong `patches.txt`,
  đúng mục `[pre_model_sync]` hoặc `[post_model_sync]`.
- Lệnh chạy tay (`bench execute`, `console`) gọi `miyano_hrm.core_patches.apply()` trước, vì bản vá chỉ tự áp
  trong request và job.
- **Bản dịch** (spec `docs/superpowers/specs/2026-12-21-ba-ngon-ngu-miyano-hrm-design.md`):
  - chuỗi gốc tiếng Anh;
  - tiếng Việt ở `translations/vi.csv`, tiếng Anh của chuỗi gốc tiếng Việt ở `translations/en.csv`;
  - tiếng Nhật ở `locale/ja.po`.
  - `main.pot` chỉ sinh bằng `bench generate-pot-file --app miyano_hrm` (bộ trích ở `babel_extractors.csv`), không
    thêm tay.
  - Tiếng Nhật của chuỗi `hrms` gốc gieo một lần thành bản ghi Translation từ `seed_data/core_translations_ja.csv`.

## Quy tắc v16

Áp cho code trên `develop` và `fix/loi-v16`. Bảng đầy đủ: `miyano_erp/docs/chuan-bi-nang-cap-v16.md` mục 5.2.

- **Không viết hàm SQL dạng chuỗi** trong `fields`, `get_value`, `pluck`: `"min(time)"`, `"sum(x) as y"`,
  `"count(name) as c"` bị v16 chặn (`SQL functions are not allowed as strings in SELECT`). Dùng `frappe.qb`
  (`frappe.query_builder.functions`) hoặc `fields=[{"SUM": "x", "as": "y"}]`.
- **Ghi đè phương thức nhận thêm tham số.** v16 gọi nhiều phương thức gốc với tham số mới. Lớp `Miyano*` gọi
  `super()` thì nhận `*args, **kwargs` và chuyển xuống. Lớp chép hàm gốc thì phải so lại với hàm gốc v16.
- **Thứ tự mặc định của `get_all` / `get_list` là `creation`**, không còn `modified`. Chỗ cần "bản ghi mới
  nhất" phải ghi rõ `order_by`.
- **Không `frappe.db.commit()` trong doc hook.**
- `frappe.flags.in_test` đổi thành `frappe.in_test`.
- v16 đã bỏ, không được trỏ tới:
  - `hrms`: Upload Attendance, Daily Work Summary (cả Group và report Replies), Interview Round, report
    Provident Fund / Professional Tax Deductions, page `team-updates`;
  - `frappe`: Energy Point (Log, Rule, Settings).

## Cách làm việc

- Quy trình theo **superpowers**: TDD, plan, verify, review. Gói `agent-skills` trùng chức năng thì dùng
  superpowers, không chạy cả hai.
- Người dùng điều khiển bằng câu ngắn ("chạy tiếp", "hoàn thiện") và muốn Claude tự đi hết vòng đời, không
  hỏi từng bước.

  - Vẫn dừng ở các cổng ở trên, ở mỗi "Điểm commit", và khi có quyết định nghiệp vụ thật.
  - Trả lời ngắn, bằng tiếng Việt.
- Xong mỗi task thì báo:

  - đã làm gì;
  - test nào chạy, kết quả thật;
  - file nào đổi;
  - còn gì treo.

  Không nói "xong" khi chưa chạy kiểm chứng.
- Khi plan và thực tế lệch nhau (code upstream khác, số liệu khác), sửa plan hoặc spec cho đúng và báo, đừng
  âm thầm làm khác.
