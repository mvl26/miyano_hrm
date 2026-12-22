"""Site đã có app nhận tiếng Nhật của chuỗi `hrms` gốc một lần, dưới dạng bản ghi Translation.

Site mới nhận từ `after_install` (`install-app` đánh dấu mọi patch là đã chạy). Chỉ thêm bản ghi cho chuỗi chưa
có bản ghi tiếng Nhật nào, không sửa, không xoá bản ghi có sẵn.
"""

from miyano_hrm.miyano_hrm.core_translations import seed_core_translations


def execute():
	seed_core_translations()
