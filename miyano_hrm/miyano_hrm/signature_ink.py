# Copyright (c) 2026, Miyano Việt Nam.
"""Lấy riêng nét ký trong ảnh chụp hoặc scan: bỏ nền giấy, bóng, viền, rồi cắt sát, giống chữ ký vẽ trên điện thoại.

Spec `docs/superpowers/specs/2026-12-30-de-nghi-thanh-toan-design.md` mục 5.1."""

from PIL import Image, ImageChops, ImageFilter

MARGIN = 12
# đủ nét cho ô ký; ảnh điện thoại 12 MP thu về cỡ này để xử lý nhanh
WORK_SIZE = (1600, 1600)
# cỡ ảnh dùng để tìm các mảng nét
LABEL_SIZE = 500
# mực phải tối hơn giấy ít nhất chừng này (thang 255); nhỏ hơn là vân giấy
MIN_CONTRAST = 30
MIN_WIDTH, MIN_HEIGHT = 40, 12


def extract_ink(picture: Image.Image) -> Image.Image | None:
	"""Ảnh nền trong chỉ còn nét ký, đã cắt sát. Không thấy nét ký thì trả `None`."""
	picture = picture.convert("RGBA")
	alpha = picture.getchannel("A")
	transparent = alpha.histogram()[0] / (picture.width * picture.height)
	if transparent < 0.3:
		# ảnh có nền: tách mực khỏi giấy
		paper = Image.new("RGBA", picture.size, "white")
		picture = Image.alpha_composite(paper, picture).convert("RGB")
		picture.thumbnail(WORK_SIZE)
		picture = separate(picture)
		if picture is None:
			return None
	return crop(picture)


def crop(picture: Image.Image) -> Image.Image | None:
	box = picture.getchannel("A").getbbox()
	if not box or box[2] - box[0] < MIN_WIDTH or box[3] - box[1] < MIN_HEIGHT:
		return None
	left, top, right, bottom = box
	return picture.crop(
		(
			max(left - MARGIN, 0),
			max(top - MARGIN, 0),
			min(right + MARGIN, picture.width),
			min(bottom + MARGIN, picture.height),
		)
	)


def separate(picture: Image.Image) -> Image.Image | None:
	# kênh tối nhất của từng điểm: mực xanh nhạt vẫn nổi trên giấy
	red, green, blue = picture.split()
	dark = ImageChops.darker(ImageChops.darker(red, green), blue)
	# giấy ở quanh mỗi điểm, không lấy một mức chung cho cả ảnh: ảnh chụp chỗ sáng chỗ tối
	small = dark.resize((max(dark.width // 8, 1), max(dark.height // 8, 1)))
	paper = small.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(6)).resize(dark.size)
	contrast = ImageChops.subtract(paper, dark).filter(ImageFilter.GaussianBlur(0.8))
	peak = strongest(contrast)
	if peak < MIN_CONTRAST:
		return None
	low, high = max(peak * 0.3, 15), peak * 0.75
	alpha = contrast.point([max(0, min(255, int((v - low) * 255 / (high - low)))) for v in range(256)])
	mask = signature_mask(alpha)
	if mask is None:
		return None
	alpha = ImageChops.multiply(alpha, mask)
	result = Image.new("RGBA", picture.size, ink_colour(picture, alpha))
	result.putalpha(alpha)
	return result


def strongest(contrast: Image.Image) -> int:
	"""Độ tương phản của nét đậm: mức mà chỉ 0,2% số điểm vượt qua, để vài hạt bụi không quyết định."""
	histogram, left = contrast.histogram(), contrast.width * contrast.height * 0.002
	for value in range(255, 0, -1):
		left -= histogram[value]
		if left <= 0:
			return value
	return 0


def ink_colour(picture: Image.Image, alpha: Image.Image) -> tuple[int, int, int]:
	"""Một màu mực cho cả chữ ký: màu nét đậm so với màu giấy (bỏ ánh vàng của đèn), làm sẫm lại cho rõ khi in."""
	strong = alpha.point(lambda v: 255 if v >= 200 else 0)
	paper = alpha.point(lambda v: 255 if v == 0 else 0)
	ink = [255 * mean(band, strong) / max(mean(band, paper), 1) for band in picture.split()]
	darkest = min(ink)
	return tuple(int(min(darkest * 0.2 + (value - darkest) * 2, 255)) for value in ink)


def mean(band: Image.Image, mask: Image.Image) -> float:
	histogram = band.histogram(mask)
	return sum(value * count for value, count in enumerate(histogram)) / (sum(histogram) or 1)


def signature_mask(alpha: Image.Image) -> Image.Image | None:
	"""Vùng của chữ ký: mảng nét lớn nhất và các nét ở gần nó.

	Bỏ hạt bụi, và các mảng chạm mép ảnh ở xa chữ ký (bóng tay, mép giấy, đường kẻ)."""
	scale = min(LABEL_SIZE / max(alpha.size), 1)
	size = (max(round(alpha.width * scale), 1), max(round(alpha.height * scale), 1))
	# lấy điểm đậm nhất trước khi thu nhỏ để nét mảnh không mất
	reach = max(round(1 / scale) // 2 * 2 + 1, 3)
	small = alpha.filter(ImageFilter.MaxFilter(reach)).resize(size, Image.Resampling.NEAREST)
	regions = connected_regions(small.point(lambda v: 255 if v >= 90 else 0))
	main = main_region(regions, size)
	if main is None:
		return None
	kept, box = [main], main["box"]
	rest = [region for region in regions if region is not main and len(region["points"]) >= 6]
	added = True
	while added:
		added = False
		for region in list(rest):
			extent = max(box[2] - box[0], box[3] - box[1])
			near = 0.05 if touches_edge(region["box"], size) else 0.3
			if gap(box, region["box"]) <= extent * near:
				kept.append(region)
				rest.remove(region)
				other = region["box"]
				box = (*map(min, box[:2], other[:2]), *map(max, box[2:], other[2:]))
				added = True
	mask = Image.new("L", size, 0)
	pixels = mask.load()
	for region in kept:
		for x, y in region["points"]:
			pixels[x, y] = 255
	# nới ra để giữ mép mờ của nét
	return mask.filter(ImageFilter.MaxFilter(5)).resize(alpha.size, Image.Resampling.NEAREST)


def main_region(regions, size) -> dict | None:
	"""Mảng nét chính: mảng lớn nhất không chạm mép. Chỉ có hạt bụi thì xét ảnh cắt quá sát: nét chạm mép nhưng trải gần
	khắp ảnh. Bóng ở góc và đường kẻ không trải cả hai chiều nên không bị nhận nhầm."""

	def share(region):
		left, top, right, bottom = region["box"]
		return (right - left) / size[0], (bottom - top) / size[1]

	inside, spanning = [], []
	for region in regions:
		if not touches_edge(region["box"], size):
			if max(share(region)) >= 0.05:
				inside.append(region)
		elif min(share(region)) >= 0.4:
			spanning.append(region)
	return max(inside or spanning, key=lambda region: len(region["points"]), default=None)


def touches_edge(box, size) -> bool:
	return box[0] <= 1 or box[1] <= 1 or box[2] >= size[0] - 2 or box[3] >= size[1] - 2


def gap(a, b) -> int:
	return max(a[0] - b[2], b[0] - a[2], a[1] - b[3], b[1] - a[3], 0)


def connected_regions(mask: Image.Image) -> list[dict]:
	"""Các mảng điểm liền nhau (8 hướng): `{"points", "box"}`."""
	width, height = mask.size
	todo = {(i % width, i // width) for i, value in enumerate(mask.tobytes()) if value}
	regions = []
	while todo:
		stack, points = [todo.pop()], []
		while stack:
			x, y = stack.pop()
			points.append((x, y))
			for near in [(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]:
				if near in todo:
					todo.remove(near)
					stack.append(near)
		xs, ys = [p[0] for p in points], [p[1] for p in points]
		regions.append({"points": points, "box": (min(xs), min(ys), max(xs), max(ys))})
	return regions
