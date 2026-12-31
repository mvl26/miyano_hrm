# Giấy đề nghị thanh toán in từ Expense Claim, có chữ ký theo tài khoản

Ngày 30/12/2026, viết trên nhánh `feat/travel_request` (v16). **Trạng thái: bản thảo, chờ TCKT và người dùng chốt mục 8.**

Đã có trong code: mẫu in (mục 4, ngày 30/12/2026), kho chữ ký và nhật ký ký (mục 5, ngày 31/12/2026, người dùng cho làm
khi T1 còn mở). Chưa làm: luồng duyệt (mục 6).

## 1. Vấn đề và mục tiêu

Hiện mỗi lần chi tiền, người chi làm hai lần: Expense Claim trên ERP, rồi file Word "Giấy đề nghị thanh toán" in ra
đi xin chữ ký để nộp TCKT.

Mục tiêu: chỉ làm lệnh trên ERP. Đề nghị và duyệt xong thì in được giấy đúng mẫu, có chữ ký của người đề nghị và Giám
đốc theo tài khoản của từng người.

Ngoài phạm vi:

- chữ ký số có chứng thư;
- Payment Entry và việc chi tiền sau khi duyệt;
- mẫu in của Employee Advance;
- đổi mẫu "Giấy thanh toán tiền tạm ứng" (mẫu 04-TT) đang có.

## 2. Hiện trạng

- Mẫu in mặc định của Expense Claim là "Giấy thanh toán tiền tạm ứng" (`seed_data/hr_customizations.json`). Mẫu này
  không có ô chữ ký.
- `miyano_erp` có thiết kế luồng `WF-EC` (`access/permissions/matrix/workflows.json`): Nháp → Chờ TBP → Chờ KTT →
  Đã duyệt, qua thêm Chờ BGĐ khi `grand_total` vượt hạn mức H3.
- Mọi luồng duyệt RBAC đang tắt: `rules.json` có `workflows_enabled: false`. Khi tắt, lần migrate còn xoá các workflow
  đã dựng (`cleanup.retired_rbac_workflows`).
- Dòng chi (Expense Claim Detail) không có số hóa đơn và ghi chú. DocType `Expense Invoice` có số hóa đơn nhưng gắn
  với cả phiếu, không gắn với từng dòng.
- Chưa có chỗ lưu chữ ký theo tài khoản.
- Chưa kiểm production: phiếu đang được duyệt thế nào, `mvl_rbac_enabled` bật hay tắt.

## 3. Quyết định đề xuất

**D1. Expense Claim là chứng từ duy nhất.** Không tạo DocType "Đề nghị thanh toán". Giấy in chỉ là một cách xem của
Expense Claim.

**D2. Chữ ký trên giấy đến từ lần ký đã ghi lại, không đến từ ảnh hiện tại của tài khoản.** Nếu mẫu in tự lấy ảnh theo
`employee` và `expense_approver` thì giấy có chữ ký của người chưa từng bấm duyệt.

**D3. Ghi nhận ký theo thao tác của chính tài khoản trên phiếu:** chủ hồ sơ lưu phiếu nháp là ký đề nghị, người bấm Submit
phiếu Approved là ký duyệt. Bản đầu của spec gắn với bước của workflow; đổi vì WF-EC đang tắt. Hai thao tác này vẫn có khi
workflow bật, nên không phải làm lại.

**D4. Phiếu chưa duyệt vẫn in được,** nhưng có khung "CHƯA ĐƯỢC DUYỆT – KHÔNG CÓ GIÁ TRỊ THANH TOÁN" và ô ký để trống.
Phiếu hủy có khung "CHỨNG TỪ ĐÃ HỦY", phiếu bị từ chối có khung "CHỨNG TỪ BỊ TỪ CHỐI"; cả hai không in chữ ký. "Đã duyệt"
là đã submit và `approval_status` là Approved.

**D5. Mẫu in mới là mặc định của Expense Claim** (TCKT chốt ngày 31/12/2026, T8). Mẫu cũ vẫn còn, chọn tay ở màn in.

## 4. Mẫu in

| File | Nội dung |
| --- | --- |
| `miyano_hrm/miyano_hrm/print_format/giay_de_nghi_thanh_toan/` | Print Format chuẩn "Giấy đề nghị thanh toán"; `migrate` đồng bộ lại nên sửa ở đây, không sửa trên site |
| `miyano_hrm/miyano_hrm/payment_request_print.py` | Hàm Jinja: `payment_request_qr`, `vnd_in_words` |
| `miyano_hrm/miyano_hrm/approval_signing.py` | Ghi nhận ký, hàm Jinja `payment_request_signatures` |
| `miyano_hrm/miyano_hrm/vnd_words.py` | Đọc số tiền VND thành chữ |
| `docs/mau-in/de-nghi-thanh-toan/ket_xuat.py` | Kết xuất chính mẫu trên với dữ liệu giả, không cần bench |
| `docs/mau-in/de-nghi-thanh-toan/ban_in_thu.pdf` | 4 trường hợp: một dòng chi; thuế và tạm ứng; chưa duyệt; 24 dòng sang trang |

### 4.1 Nguồn dữ liệu

| Trên giấy | Nguồn |
| --- | --- |
| Ngày tháng năm | `posting_date` |
| Người đề nghị | `employee_name` |
| Bộ phận | `department_name` của `department` (không có đuôi " - MVL") |
| Nội dung | `remark` |
| Nội dung chi | `description` bỏ thẻ HTML; trống thì lấy `expense_type` |
| Số tiền của dòng | `sanctioned_amount` |
| Ngày chi | `expense_date` |
| Số hóa đơn, ghi chú | **trường mới** `custom_invoice_number`, `custom_note` |
| Thuế GTGT (nhập riêng) | `total_taxes_and_charges`, chỉ hiện khi khác 0 |
| Tổng số tiền | `total_sanctioned_amount + total_taxes_and_charges` |
| Đã tạm ứng | `total_advance_amount` |
| Số cần thanh toán | `grand_total` (`hrms` đã trừ tạm ứng) |
| Số tiền bằng chữ | hàm mới `vnd_in_words(grand_total)` |

Hai trường mới là Custom Field trên Expense Claim Detail, kiểu Data, tên tiếng Anh, label "Invoice Number" và "Note".
Chúng vào `fixtures/custom_field.json` và danh sách `FIXTURE_CUSTOM_FIELDS` của `setup_vn_defaults`.

### 4.2 Khác mẫu Word

- Thêm chân trang: số chứng từ ERP, mã QR mở chứng từ, giờ ký của từng người. Người quét phải đăng nhập và có quyền xem.
- Thêm dòng thuế khi thuế nhập ở bảng thuế riêng, để các dòng cộng đúng bằng tổng.
- Tên Giám đốc lấy theo người đã duyệt, không ghi cứng. Chưa có chữ ký Giám đốc thì để trống, người ký tự ghi.
- Ba ô ký: Người đề nghị, Kế toán, Giám đốc (TCKT chốt 31/12/2026). Ô Kế toán ký tay, vì trên ERP chưa có bước nào của kế
  toán để ghi nhận ký.
- Chỉ in dòng có thật, không thêm dòng trống cho đủ 6; nhiều hơn 6 dòng thì in hết.
- Là mẫu mặc định của Expense Claim (`use_payment_request_print_format`, chạy lúc cài và một lần bằng patch). Mẫu cũ "Giấy thanh
  toán tiền tạm ứng" vẫn chọn tay được. Site đã tự chọn mẫu khác thì giữ.
- Lề giấy khai bằng CSS `.print-format`: Frappe bỏ qua ô lề của Print Format khi mẫu là HTML tự viết.
- Bảng cỡ chữ 12 (mẫu Word 13) để phiếu ngắn vừa một trang.
- Tổng tiền và chữ ký luôn cùng một trang.

### 4.3 Hàm Jinja

- `payment_request_qr(doc)`: mã QR dạng data URI, để bộ xuất PDF không phải tải ảnh.
- `vnd_in_words(amount)`: bản tiếng Việt không dùng `frappe.utils.money_in_words` vì hàm đó viết hoa từng từ và thêm mã
  tiền tệ; ngôn ngữ in khác thì dùng hàm của Frappe. `miyano_erp` có `so_thanh_chu`, nhưng app này cài trước
  `miyano_erp` nên không được import từ đó.
- `payment_request_signatures(doc)`: chữ ký còn hiệu lực dạng data URI. Trả ô trống khi phiếu chưa duyệt, người in không
  có quyền đọc phiếu, hoặc nội dung đang in khác nội dung lúc ký.

### 4.4 Tiền tệ

Mẫu chỉ dành cho phiếu VND. Phiếu ngoại tệ thì mẫu báo lỗi, không in, cho tới khi TCKT có yêu cầu.

## 5. Chữ ký

### 5.1 Kho chữ ký: DocType `User Signature`

Mỗi tài khoản một bản ghi: `user` (duy nhất), `signature_image` (file riêng tư), `status` (Pending / Active / Disabled),
`is_director`, `verified_by`, `verified_on`.

- Nhân viên tự tải ảnh bằng tài khoản của mình. Không gửi ảnh qua email hay chat. Cách làm: `docs/huong-dan-chu-ky.md`.
- System Manager kiểm ảnh rồi chuyển Active. Đổi ảnh thì về Pending; không ai tự kiểm ảnh của chính mình.
- `is_director`: chỉ người được đánh dấu mới có chữ ký ở ô "GIÁM ĐỐC". Người duyệt Expense Claim có thể là trưởng bộ phận.
- Chỉ chủ tài khoản và System Manager xem được bản ghi và file. Người khác chỉ thấy chữ ký trên giấy đã duyệt mà họ có
  quyền xem.
- Chỉ nhận PNG hoặc JPG, tối đa 10 MB, do chính người lưu tải lên (không trỏ sang file của người khác).
- Ảnh chụp hay scan được tách lấy riêng nét ký (`signature_ink.py`): bỏ nền giấy, bóng, viền, cắt sát, lưu thành PNG nền trong.
  Không thấy nét ký thì từ chối. Ảnh gốc vẫn đính kèm bản ghi, riêng tư, để IT đối chiếu. Ảnh vẽ trên điện thoại đã sạch nên giữ
  nguyên. Chữ ký tải lên trước khi có phần này không tự đổi: tải lại ảnh.

### 5.2 Nhật ký ký: DocType `Approval Signature`

Mỗi lần ký một bản ghi: chứng từ, vai trò (Requester / Approver), `user`, họ tên, thời điểm, bản chụp ảnh (thu nhỏ còn
600 x 240, data URI), mã băm nội dung phiếu, trạng thái (Valid / Revoked) và lý do thu hồi.

- Chỉ code ghi được. Không ai sửa hay xoá qua Desk, kể cả Administrator. System Manager xem được.
- Bản chụp nằm trong nhật ký, nên đổi ảnh trong kho không đổi phiếu cũ.
- Mã băm tính trên: nhân viên, công ty, ngày, nội dung, từng dòng chi, thuế, tạm ứng, tổng.

### 5.3 Khi nào ghi

| Sự kiện của Expense Claim | Ghi |
| --- | --- |
| Chủ hồ sơ lưu phiếu nháp | Người đề nghị. Lưu lại với nội dung khác thì thu hồi lần trước, ghi lần mới |
| Submit, `approval_status` là Approved | Người duyệt |
| Hủy, xoá | Thu hồi mọi chữ ký còn hiệu lực |

- Người ký luôn là `frappe.session.user`. Administrator và phiên giả danh không tạo chữ ký.
- Người khác lập hộ thì chưa có chữ ký của người đề nghị, cho tới khi chủ hồ sơ tự lưu.
- **Thiếu ảnh thì không chặn**, ô ký để trống để ký tay. Muốn chặn thì làm sau khi đã thu đủ chữ ký.
- Người duyệt sửa số tiền rồi duyệt: chữ ký người đề nghị không được in, vì họ chưa ký số mới.
- Ảnh của người đề nghị được kiểm sau lúc gửi, trước lúc duyệt thì vẫn được dùng.

### 5.4 Ký trên màn hình điện thoại

Người dùng chốt ngày 31/12/2026: vẽ một lần, lưu vào kho, các phiếu sau tự điền.

- Lối vào chính: khối "Chữ ký" cuối tab Hồ sơ của Employee, nút "+ Thêm chữ ký" / "Ký lại" (`public/js/employee.js`). Người
  dùng chốt chỗ này ngày 31/12/2026, không làm biểu tượng riêng ở màn hình chính. Chỉ chủ hồ sơ ký được; System Manager thấy
  ảnh, trạng thái và nút mở bản ghi; người khác không thấy khối này.
- Phần hồ sơ phía trên là thành phần Vue đóng gói của `hrms` (`hrms.page.employee-profile`), không có chỗ cho app khác chèn. Khối
  đứng ngay dưới nó, nên không sửa `hrms`. Trang `/employee-profile` không có khối này.
- Danh sách và bản ghi `User Signature` cũng có nút "Vẽ chữ ký".
- Trang `/my-signature` là lối phụ, cho tài khoản không mở được hồ sơ của mình.
- Khung ký dùng chung: `public/js/signature_pad.js`. Hộp thoại trong Desk: `public/js/signature_dialog.js`.
- Nét vẽ được cắt sát, lưu thành PNG nền trong, riêng tư, vào `User Signature` của chính người đăng nhập. Không nhận tên tài
  khoản từ trình duyệt.
- Cùng luật với ảnh tải lên: về Pending, System Manager khác kiểm. Khung trống hoặc nét quá nhỏ thì không lưu.
- Dùng được cho tài khoản Desk, hoặc tài khoản gắn hồ sơ nhân viên đang làm. Khách và tài khoản cổng ngoài thì không.
- Code: `miyano_hrm/miyano_hrm/signature_pad.py`.

### 5.5 Phiếu cũ

Phiếu duyệt trước khi có tính năng thì không có nhật ký ký: in được, ô ký để trống để ký tay. Không tạo chữ ký lùi ngày.

## 6. Luồng duyệt (sửa ở `miyano_erp`, chưa làm)

RBAC là chủ của Workflow, nên phần này nằm ở repo đó và phải được người dùng cho phép riêng.

- **Bật riêng Expense Claim.** `workflows_enabled` đang là một công tắc chung. Thêm danh sách tên workflow được bật; cả
  phần dựng (`sync`), phần dọn (`cleanup`) và phần chốt chặn (`workflow_guard`) đều phải đọc danh sách đó.
- **Mọi phiếu qua Giám đốc.** Bỏ nhánh "Chờ KTT → Đã duyệt" của Expense Claim. Không đặt H3 = 0 để lách, vì H3 còn dùng
  cho Payment Entry và Employee Advance.
- `mvl_rbac_enabled` phải bật. Khi tắt, các chốt chống sửa nội dung và chống duyệt trùng không chạy.
- Phiếu đang mở lúc bật luồng phải được gán `workflow_state`. Cách gán cần số đếm thật từ production.
- Ma trận quyền của `User Signature`, `Approval Signature` khai trong `miyano_erp/access`. Hiện dùng quyền trong JSON của DocType
  (Employee, System Manager).
- Kiểm lại PWA của `hrms`: gửi duyệt và duyệt trên điện thoại phải đi qua workflow.

## 7. Rủi ro

- **Pháp lý.** Ảnh chữ ký không phải chữ ký số. Điều 19 Luật Kế toán 2015 có quy định cấm đóng dấu chữ ký khắc sẵn trên
  chứng từ kế toán (ghi theo trí nhớ, chưa đối chiếu văn bản). Nếu kiểm toán không chấp nhận thì mục 5 đổi hướng: ERP in
  sẵn nội dung và nhật ký duyệt, người ký vẫn ký tay hoặc dùng chữ ký số. Mẫu in ở mục 4 dùng được trong cả hai trường hợp.
- **Lạm dụng ảnh chữ ký.** Ảnh in ra giấy thì ai cầm giấy cũng chụp lại được. TCKT đối chiếu bằng mã QR và số chứng từ,
  không chỉ nhìn chữ ký.
- **Chiếm tài khoản.** Ai vào được tài khoản Giám đốc thì ký được. Nên bắt buộc xác thực hai bước cho người duyệt.
- **Hai phiên bản.** Production chạy v15 (PDF bằng wkhtmltopdf), `develop` chạy v16 (Chromium). Mẫu chỉ dùng bảng nên dự
  kiến chạy ở cả hai, nhưng mới xem thử bằng Chrome.

## 8. Câu hỏi phải chốt

| Mã | Câu hỏi | Ai chốt | Đề xuất |
| --- | --- | --- | --- |
| T1 | Bản in có ảnh chữ ký có được chấp nhận làm chứng từ không? | TCKT hỏi kiểm toán | **Chốt trước khi dùng chữ ký trên production** |
| T2 | Ai ký trên giấy? | TCKT | **Đã chốt:** Người đề nghị, Kế toán, Giám đốc |
| T3 | Mọi phiếu qua Giám đốc, hay chỉ phiếu vượt hạn mức? | Ban Giám đốc | Mọi phiếu |
| T4 | Phiếu của chính Giám đốc ai duyệt? Khi Giám đốc vắng ai ký thay, ghi chức danh gì? | Ban Giám đốc | Chưa có |
| T5 | Số tiền từng dòng đã gồm thuế GTGT chưa? | TCKT | **Đã chốt:** đã gồm. Dòng thuế chỉ hiện khi có người nhập bảng thuế riêng |
| T6 | Giữ dòng trống cho đủ 6 dòng không? | TCKT | **Đã chốt:** không |
| T7 | Số hóa đơn có bắt buộc không? | TCKT | **Đã chốt:** không bắt buộc |
| T8 | Mẫu nào là mặc định của Expense Claim? | TCKT | **Đã chốt:** mẫu mới |
| T9 | Phát hành cho v15 hay chờ cloud lên v16? | Người dùng | Chưa có |

## 9. Các bước

1. **(Xong, trừ T1)** TCKT đã trả lời T2, T5–T8, mẫu đã sửa theo. Còn T1.
2. **(Đã có trong code)** Đưa mẫu vào app: hai Custom Field, `vnd_in_words`, QR, Print Format. Ô ký để trống, ký tay. Bước này không phụ thuộc
   T1, và đã bỏ được file Word. Mẫu này là mặc định của Expense Claim.
3. Bật luồng duyệt Expense Claim ở `miyano_erp` (cần T3, T4).
4. **(Đã có trong code)** Kho chữ ký và nhật ký ký. T1 vẫn phải chốt trước khi dùng thật.
5. Thu chữ ký, chạy thử một phòng, rồi mở cho toàn công ty.

Hướng dẫn gửi nhân viên và IT ở bước 5: `docs/huong-dan-chu-ky.md`.

## 10. Kiểm thử

- `vnd_in_words`: 0, 5, 15, 21, 105, 1.000.005, 12.067.000, số tỷ, số âm.
- Mẫu in: đủ các trường hợp của bản thử, cộng phiếu hủy, phiếu không có phòng ban, nội dung có ký tự HTML, phiếu ngoại tệ.
- PDF thật trên v16, và trên v15 nếu phát hành ở đó.
- Chuỗi `_()` của mẫu có đủ tiếng Anh và tiếng Nhật; `main.pot` sinh lại bằng `bench generate-pot-file`.
- Kho chữ ký và nhật ký ký: `miyano_hrm/miyano_hrm/tests/test_approval_signing.py`.
- Quyền: nhân viên không xem được `User Signature` và file ảnh của người khác, kể cả bằng đường dẫn trực tiếp.
- Luồng duyệt: chỉ Expense Claim được bật, các workflow khác vẫn tắt sau hai lần migrate.
