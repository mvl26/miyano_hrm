# Chờ người dùng

Các chỗ cần người dùng quyết, gặp trong lúc chạy plan `docs/superpowers/plans/2026-12-09-tach-hrms-v15.md` lần
chạy liên tục ngày 09/12/2026. Mỗi mục ghi task, câu hỏi, đề xuất, và phần đó đang **tạm bỏ qua** hay **đang làm
theo đề xuất**.

## Cần quyết

### Q-T3-1. Task 3 → Task 16: chủ của 21 Property Setter trong `tuy_bien.json` của `miyano_erp`

- `miyano_erp/miyano_hr/du_lieu/tuy_bien.json` có 28 Property Setter trên DocType nhân sự. Theo kiểm kê cloud, 21 cái
  là loại "do hệ thống/code tạo", nên công cụ xuất 04/12 bỏ qua chúng. Khi Task 16 gỡ `tuy_bien.json` khỏi
  `miyano_erp`, site mới không còn ai tạo 21 Property Setter này. Production vẫn giữ chúng trong DB.
- **Câu hỏi:** ai là chủ của 21 Property Setter này trên site mới?
- **Đề xuất:** luồng 04/12 đưa chúng vào `custom/*.json` của `miyano_hrm`. Danh sách tên nằm ở mục "Từ
  `miyano_erp`" của `docs/inventory-tach-hrms.md`.
- **Trạng thái:** tạm bỏ qua. Việc gỡ cấu hình khỏi `miyano_erp` vốn đang chờ bản xuất 04/12. Task 16 chỉ làm phần
  code.
- **Cập nhật 10/12/2026:** giải. `miyano_hrm` gieo 25 Property Setter của `tuy_bien.json` ở `hr_customizations` (spec
  mục 5.9), trong đó 21 vốn mang module `Miyano HR` trên `miyano2`: tạo nếu thiếu, giữ bản đã có (N17). Site mới có đủ;
  production giữ nguyên.

### Q-T5-1. Task 5: quyền trên Leave Allocation, fork khác ma trận RBAC

- Fork sửa quyền trong JSON của Leave Allocation: HR Manager và HR User **không** được huỷ (cancel) hay sửa đổi
  (amend) phân bổ phép; HR User được gửi (submit), xoá, in, email, xuất, chia sẻ.
- Trên cloud, Leave Allocation có 6 dòng Custom DocPerm do RBAC ghi ngày 26/10/2026, khớp đúng ma trận
  `doctypes_hrms.json`. Vì có Custom DocPerm nên quyền trong JSON của fork **không có hiệu lực**. Hiện tại:
  - HR Manager: tạo, đọc, sửa, gửi, **huỷ, sửa đổi**, báo cáo;
  - HR User: tạo, đọc, sửa, báo cáo (không gửi, không xoá).
- Bảng so sánh từng vai trò: `docs/inventory-tach-hrms.md` mục 7.4.
- **Câu hỏi:** có muốn đưa ý của fork (không ai huỷ được phân bổ phép; HR User gửi được) vào ma trận RBAC không?
- **Đề xuất:** giữ ma trận như hiện tại, vì đó là quyền đang chạy trên production. Người phụ trách RBAC xác nhận.
- **Trạng thái:** đang làm theo đề xuất. `miyano_hrm` không tạo Custom DocPerm (spec mục 5.3); quyền trên production
  không đổi khi tách.

### Q-T5-2. Task 5: quyền trên Payroll Settings, fork khác ma trận RBAC

- Fork thêm dòng quyền cho HR Manager trên Payroll Settings (tạo, đọc, sửa, in, email, chia sẻ), để HR sửa được tham số
  lương MVL. System Manager giữ quyền sửa như bản gốc.
- Cloud có 4 dòng Custom DocPerm do RBAC ghi, khớp ma trận: HR Manager đọc, sửa, báo cáo; System Manager, Accounts
  Manager chỉ đọc, báo cáo; MVL Viewer đọc, in, báo cáo.
- Ý chính của fork (HR Manager sửa được) đã khớp. Chỗ lệch: System Manager **không** sửa được Payroll Settings theo
  ma trận, trong khi fork và bản gốc cho sửa.
- **Câu hỏi:** System Manager có cần quyền sửa Payroll Settings không?
- **Đề xuất:** giữ ma trận như hiện tại (đang chạy trên production). Người phụ trách RBAC xác nhận.
- **Trạng thái:** đang làm theo đề xuất, không tạo Custom DocPerm.

### Q-T9-1. Task 9: cột giờ làm của report chuẩn Monthly Attendance Sheet ở chế độ "Date Range" của 15.64

- Fork thêm vào report chuẩn *Monthly Attendance Sheet* bộ lọc "Working Hours By" (Tháng / Tuần) và các cột tổng giờ
  làm net (từng tuần nếu chọn Tuần), giờ định mức, chênh lệch. `miyano_hrm` giữ nguyên các cột và số liệu này ở chế
  độ xem theo tháng (như production hôm nay).
- `hrms` 15.64 thêm vào report này ô "Filter Based On" với chế độ mới "Date Range" (chọn khoảng ngày, tối đa 90 ngày).
  Production chưa có chế độ này; fork chưa từng tính giờ làm cho nó.
- **Câu hỏi:** ở chế độ "Date Range", các cột giờ làm tính thế nào?
- **Đề xuất (đang làm):** tính trên đúng khoảng ngày đã chọn: tổng giờ net, giờ định mức theo ca + lịch làm việc của
  khoảng đó, chênh lệch. Chọn Tuần thì chia theo tuần dương lịch T2–CN trong khoảng, cùng luật chia tuần của tháng;
  cột tổng mang nhãn "Total Working Hours" (nhãn "Total (Month)" của fork chỉ đúng khi xem theo tháng).
- **Trạng thái:** đang làm theo đề xuất (`miyano_timekeeping/monthly_attendance_sheet_hours.py`, test
  `TestDateRangeMode`). Chế độ xem theo tháng không đổi so với fork.

### Q-T11-1. Task 11: Yêu cầu chấm công xét ca khi tìm ngày công và khi chặn đơn trùng (15.64)

- `hrms` 15.64 tự điền ô Ca của Yêu cầu chấm công, rồi dùng ca đó ở hai chỗ mà production (fork, 15.51) không xét ca:
  - **tìm ngày công của ngày đó**: chỉ nhận ngày công không có ca hoặc cùng ca với đơn. Ngày công thuộc ca khác thì đơn
    không thấy: form không cảnh báo ghi đè, và lúc duyệt đơn tạo ngày công thứ hai cho cùng ngày hoặc báo lỗi trùng ca
    (không duyệt được). Ví dụ: người miễn chấm công có ngày tự sinh theo ca mặc định, trong khi phân ca của ngày đó là
    ca khác;
  - **chặn đơn trùng ngày**: chỉ chặn đơn cùng ca. Đơn cũ không ghi ca (15.51 không tự điền ca, nên phần lớn đơn trên
    production như vậy) hoặc khác ca không còn chặn đơn mới, nên hai đơn đã duyệt có thể cùng phủ một ngày.
- Code của Miyano (miễn chấm công, Bảng Công Tháng, dựng lại ngày theo đơn) coi mỗi người mỗi ngày một ngày công.
- **Câu hỏi:** giữ hành vi production (một ngày công một ngày, không xét ca; đơn trùng ngày bị chặn dù khác ca) hay theo
  15.64 (xét ca, cho người làm nhiều ca trong ngày gửi đơn riêng cho từng ca)?
- **Đề xuất:** giữ hành vi production. Khi có ngày công cùng ca (hoặc không ca) thì vẫn ưu tiên nó như 15.64; không có
  thì nhận ngày công bất kỳ của ngày đó. Đơn trùng ngày bị chặn không xét ca.
- **Trạng thái:** đang làm theo đề xuất (`MiyanoAttendanceRequest.get_attendance_doc`, `validate_request_overlap`; test
  `TestOneAttendancePerDayRegardlessOfShift`).

### Q-T12-1. Task 12: workflow RBAC `WF-BT` không dùng role `COO`

- `WF-BT` (`miyano_erp` nhánh `develop`, `access/permissions/matrix/workflows.json`) khớp đúng 6 tên trạng thái và 5
  hành động của `business_trip.py`. Nhưng người "Duyệt" / "Từ chối" là role `AP` (= "MVL Approver"), ràng buộc thêm
  `doc.approver_coo == frappe.session.user`; trạng thái "Chờ COO duyệt" cho sửa bởi `LK` ("MVL Khóa sửa"). Role `COO`
  mà fork dựng (và `ensure_defaults` vẫn tạo, theo yêu cầu Task 12) không còn nằm trong workflow nào.
- Test `test_trip_generates_ct_and_claims_on_state_change` tự dựng workflow dùng role `COO` như fork, nên không đo
  đường `AP` của RBAC.
- **Câu hỏi:** giữ role `COO` làm role mồ côi (đề xuất, vì Task 12 yêu cầu và production có thể đang gán), hay để RBAC
  quyết bỏ khi bật `WF-BT`?
- **Đề xuất:** giữ nguyên, chỉ tạo khi thiếu; người phụ trách RBAC xác nhận khi bật `WF-BT`.
- **Trạng thái:** đang làm theo đề xuất.

### Q-T12-2. Task 12: số đếm Business Trip trên production (Task 4 Step 5) chưa có

- Cổng Q2 (bản sao lưu production) chưa mở nên chưa có số đếm Business Trip / Expense Invoice / "Cong Tac Approval"
  để đối chiếu hành vi "như production". Task 12 chuyển DocType, print format, hook không đổi logic.
- Mô tả Task 12 nói chuyến tới "Đã ra QĐ" "sinh Attendance CT và Expense Claim cho từng người đi". Mã của fork không tự
  tạo Expense Claim: CT sinh ở bước "COO đã duyệt" (`create_travel_attendance`), từ "Đã ra QĐ" mỗi người bấm "Tạo đề
  nghị thanh toán" (`make_expense_claim` trả bản nháp chưa lưu; hook `after_insert` ghi ngược số chứng từ lên dòng
  người đi). Giữ nguyên như fork; test viết theo đúng hành vi này. Plan (Task 12, Task 20) đã sửa theo mã fork.
- **Trạng thái:** không cần quyết; đối chiếu số đếm ở Task 19, 20 khi có bản sao lưu.

### Q-T13-1. Task 13: phần tính tiền của phiếu lương mà `hrms` 15.64 đổi, ngoài engine MVL

- Số ngày trên phiếu (`total_working_days`, `payment_days`, `absent_days`, `leave_without_pay`) KHÔNG đổi: mọi phương thức
  đếm ngày của `SalarySlip` ở 15.64 giống hệt 15.51 (gốc của fork); `miyano_hrm` chép đúng phần fork sửa và ghim mã băm
  (`miyano_payroll/tests/test_salary_slip_override.py`). Test chép từ fork khẳng định đúng các con số của fork (nửa ngày,
  nghỉ không lương, vắng trên ngày lễ / ngày nghỉ tuần, phiếu tách thử việc / chính thức, ăn trưa, thuế, BHXH, KPCĐ).
- Số tiền của phiếu dùng cấu trúc MVL (5 cấu trúc của `setup_mvl`) cũng không đổi: `apply_mvl` chạy sau phần tính của
  `hrms` và ghi lại số tiền mọi khoản MVL, tổng thu nhập, tổng trừ, thực lĩnh.
- 15.64 đổi phần tính tiền của `hrms` ở các chỗ sau. Chúng chỉ đổi số trên phiếu **không** dùng cấu trúc MVL, hoặc trên
  dòng thuế tính theo Income Tax Slab (thành phần `variable_based_on_taxable_salary`), mà `apply_mvl` không ghi lại:
  - thuế theo biểu thuế chia theo số ngày công (`payment_days_share`), số kỳ còn lại làm tròn `round` thay vì `ceil`,
    bỏ thành phần thuế đã tắt;
  - công thức `default_amount` tính trên kỳ đủ công (`payment_days = total_working_days`);
  - khoản Additional Salary bằng 0 của thành phần `remove_if_zero_valued` không còn thêm dòng; dòng chưa có tiền chỉ lấy
    `additional_amount`;
  - Timesheet "Partially Billed" được tính cho phiếu theo Timesheet.
  Fork chú thích rằng trên production cả 5 cấu trúc đều là MVL; kiểm kê cloud không cho biết có Income Tax Slab hay không.
- **Câu hỏi:** chấp nhận cách tính của 15.64 cho phiếu không dùng cấu trúc MVL và cho dòng thuế theo biểu thuế, hay giữ
  cách tính của 15.51?
- **Đề xuất:** chấp nhận 15.64 (bản sửa lỗi của upstream; giữ 15.51 thì phải chép lại nhiều hàm tính thuế lớn, tức tự
  viết lại logic). Khi có bản sao lưu (Q2), Task 19/20 chụp và so số tiền phiếu lương trước/sau (`tools/hr_snapshot.py`):
  nếu có phiếu không MVL hoặc có Income Tax Slab thì xem lại mục này.
- **Trạng thái:** đang làm theo đề xuất (không vá các hàm đó).

### Q-T13-2. Task 13 → Task 16: chủ của hai trường Employee `so_nguoi_phu_thuoc`, `ma_chinh_sach_bhxh` trước khi push

- Hai Custom Field cùng tên trên Salary Slip (fixtures của app, Task 5) lấy giá trị từ Employee (`fetch_from`). Khi lưu
  phiếu, Frappe đọc thẳng cột của Employee, nên trên site không có hai trường Employee đó mọi lần lưu Salary Slip có nhân
  viên sẽ lỗi cột không có. CI (`.github/workflows/ci.yml`) chỉ cài `erpnext`, `hrms`, `miyano_hrm`, nên phần lớn test
  lương của Task 13 sẽ đỏ ở CI. Điều này đọc từ mã Frappe, chưa chạy trên site như vậy (`miyano2` có hai trường qua
  `miyano_erp`).
- Trên production hai trường này là trường chuẩn trong JSON Employee của fork `mvl26/erpnext` (inventory mục 7.6).
  Trên bench2, `miyano_erp` tạo chúng thành Custom Field (`miyano_erp/miyano_core/du_lieu/tuy_bien.json`, module
  `Miyano Core`, phần chuyển lõi `erpnext` đã sửa sang app): `so_nguoi_phu_thuoc` kiểu Int, nhãn "Số người phụ thuộc";
  `ma_chinh_sach_bhxh` kiểu Select, nhãn "Mã chính sách BHXH", hai lựa chọn `vn-standard-gross` và `vn-net-to-gross`.
  Vì trên production chúng không phải Custom Field, bản xuất 04/12 có sẵn
  (`miyano_erp/docs/kiem_ke_cloud/miyano_20261204_1708/custom/employee.json`, 21 Custom Field Employee) không có hai
  trường này, chỉ có Property Setter `Employee-ma_chinh_sach_bhxh-in_list_view`.
- **Câu hỏi:** trước khi push nhánh (CI chạy), ai tạo hai trường Employee này trên site chỉ cài `miyano_hrm`?
- **Phương án:**
  - (a) Chờ Task 16 và bản xuất 04/12 quyết chủ. Theo Q3, tuỳ biến Employee về `miyano_hrm`: nếu chủ là `miyano_hrm`
    thì hai Custom Field rời `tuy_bien.json` của `miyano_erp` sang `miyano_hrm`, một chủ (bản xuất hiện có không chứa
    chúng nên phải thêm tay vào lần xuất đó). Nếu chúng ở lại `Miyano Core` của `miyano_erp` thì CI của `miyano_hrm`
    vẫn thiếu, phải làm (b) lâu dài. Tới lúc quyết, CI đỏ phần lớn test lương.
  - (b) Thêm một bước chỉ cho CI trong `.github/workflows/ci.yml`, sau `install-app miyano_hrm`: tạo hai Custom Field
    Employee trên `test_site` theo đúng kiểu, nhãn, lựa chọn ở trên (lấy từ `tuy_bien.json`, bản chuyển từ JSON fork
    `erpnext` mà production đang chạy), ví dụ `bench --site test_site execute
    frappe.custom.doctype.custom_field.custom_field.create_custom_fields --kwargs "{...}"`. Bước này không vào app,
    không đổi chủ bản ghi.
- **Đề xuất:** làm (b) trước khi push để CI đo được test lương; Task 16 vẫn quyết chủ theo (a), và nếu chủ về
  `miyano_hrm` thì gỡ bước CI.
- **Trạng thái:** **đã chốt (b)** ngày 10/12/2026. Lượt CI đầu tiên trên `b2aa283` đỏ, 40 trong 82 lỗi là `Unknown
  column 'so_nguoi_phu_thuoc'`. `ci.yml` có bước tạo hai trường ngay sau `install-app miyano_hrm`; trên site CI,
  `ma_chinh_sach_bhxh` đứng sau `so_nguoi_phu_thuoc` vì không có `luong_dong_bhxh`. Chủ lâu dài vẫn quyết ở Task 16
  theo (a): chủ về `miyano_hrm` thì gỡ bước này.
- **Cập nhật 10/12/2026:** giải theo (a). Hai trường chuyển sang `miyano_hrm` (`hr_customizations`, N17) nên bước CI
  tạo hai trường đã gỡ khỏi `.github/workflows/ci.yml`; site chỉ cài `miyano_hrm` có đủ hai trường sau `install-app`, và
  `test_hr_customizations.test_employee_fields_for_payroll` kiểm trường và hook cài/migrate (chạy trên `miyano2`; lượt CI
  mới chưa chạy).

### Q-T15-1. Task 15: endpoint `get_add_on_details` của `hrms` 15.64 mở cho khách (`allow_guest`)

- Fork xoá cả `hrms/subscription_utils.py` (logic thuê bao SaaS của Frappe Cloud). Bản 15.64 giữ nó. Hai phần:
  - `update_erpnext_access` (hook `setup_wizard_complete`): chỉ chạy trên site `*.frappehr.com`, vô hại với Miyano;
  - `get_add_on_details` (`@frappe.whitelist(allow_guest=True)`): người **chưa đăng nhập** gọi được
    `/api/method/hrms.subscription_utils.get_add_on_details`, và nó trả số nhân viên đang làm việc (phần vượt gói).
- Không phải hành vi người dùng thấy, nên Task 15 xếp "hỏi" thay vì tự quyết. Không sửa `apps/hrms`.
- **Câu hỏi:** có chặn endpoint này không?
- **Đề xuất:** có (đã làm). `override_whitelisted_methods` trỏ `hrms.subscription_utils.get_add_on_details` sang
  `miyano_hrm.miyano_hrm.blocked_endpoints.get_add_on_details`, hàm này không `allow_guest` và từ chối mọi người
  bằng `frappe.PermissionError`. Có test qua `frappe.handler.execute_cmd` (khách, người thường, Administrator).
- **Trạng thái:** đang làm theo đề xuất, endpoint bị chặn như production (production không có endpoint). Vẫn giữ
  câu hỏi để anh/chị xác nhận. Các hàm khác trong `subscription_utils` không `allow_guest`
  (`subscription_updated` chỉ POST, cần đăng nhập).

### Q-T16-1. Task 16: người duyệt cố định của Yêu cầu chấm công nằm ở hằng trong code

- Production có Server Script "Yêu cầu chấm công - Người duyệt mặc định ‹tên người›" (Before Save, đang bật): yêu cầu
  mới, hoặc tạo từ 25/10/2026 05:51:06, mà nhân viên không phải chính người duyệt thì người duyệt bị ghi đè bằng MỘT
  User cố định (email viết cứng trong script). `miyano_erp` đã chép script thành `miyano_hr/cham_cong.py`, hằng
  `APPROVER`.
- Task 16 gộp luật này với luật quản lý trực tiếp của fork thành MỘT hàm
  `miyano_timekeeping/attendance_request_miyano.set_default_approver` (spec mục 5.1). Giá trị người duyệt **chuyển**
  (không chép) từ `cham_cong.APPROVER` sang hằng `FIXED_APPROVER` cùng file; mốc là `FIXED_APPROVER_SINCE`. File của
  `miyano_erp` đã gỡ, nên email chỉ còn ở một chỗ. Test và tài liệu không ghi email: test tự tạo User và thay hằng
  (`vn_test_utils.use_fixed_approver`); `test_rule_constants` chỉ kiểm hằng không trống.
- **Câu hỏi:** giữ người duyệt ở hằng trong code (đổi người là sửa code, phát hành), hay đưa ra một ô Settings?
- **Đề xuất:** giữ hằng, như script và `miyano_erp` (spec cho phép "hằng hoặc Settings"; không thêm tính năng). Đưa ra
  Settings là thêm một Custom Field, một patch đặt giá trị trên production và đổi cách HR đổi người duyệt.
- **Trạng thái:** đang làm theo đề xuất. Vẫn kiểm lại trên bản sao (Q2): `custom_approver` của mọi Attendance Request
  phải bằng kết quả hàm (Task 20).

### Q-T16-2. Task 16: controller Employment Contract chưa chuyển sang `miyano_hrm`

- Phạm vi Task 16 có "controller Employment Contract". Controller là lớp trần `pass` (không logic), nằm cạnh JSON
  DocType ở `miyano_erp` (module `Miyano HR`). Frappe nạp controller theo module của JSON; nếu thêm
  `override_doctype_class` thì `remove_orphan_doctypes` bỏ qua DocType này (`frappe/model/sync.py:157-165`), còn xoá
  file `.py` khi JSON vẫn ở `miyano_erp` thì `migrate` xoá DocType như DocType mồ côi. Cả hai đều xấu hơn để nguyên.
- **Câu hỏi:** chuyển controller khi nào?
- **Đề xuất:** chuyển cùng JSON, khi bản xuất 04/12 đưa Employment Contract vào module `Miyano HRM` của `miyano_hrm`.
  Tới lúc đó controller ở lại `miyano_erp`.
- **Trạng thái:** đang làm theo đề xuất. Nghiệp vụ HĐLĐ đã chạy từ hook của `miyano_hrm` (`doc_events`, cron), không
  phụ thuộc controller.
- **Cập nhật 10/12/2026:** giải. JSON và controller đã sang `miyano_hrm`, module `Miyano HRM` (N17), không chờ bản xuất
  04/12.

### Q-T18-1. Task 18: buổi Sáng/Chiều của đơn nửa ngày tự rơi về "Sáng" nếu nhân viên bỏ qua ô

- PWA gốc không đọc `depends_on` / `mandatory_depends_on` và chỉ bắt buộc theo `reqd` tĩnh: ô "Buổi nửa ngày"
  (`custom_half_day_session`) hiện ở mọi Yêu cầu chấm công và không bắt buộc. Server không chặn đơn thiếu buổi; nó lưu mặc
  định "Sáng" (giống fork, vốn cũng mặc định "Sáng" nhưng bắt chọn khi tick nửa ngày). Nhân viên xin nửa ngày buổi Chiều mà bỏ
  qua ô thì đơn ghi buổi Sáng: sai mã công hiển thị (buổi nào là mã yêu cầu, buổi nào là nửa còn lại) và sai phép xét "nửa còn
  lại của đơn nghỉ nửa ngày". Không đổi `status`, `leave_type`, `half_day_status` nên lương không đổi.
- **Câu hỏi:** chấp nhận (nhân viên tự chọn đúng buổi; quản lý kiểm lúc duyệt), hay bắt buộc ở server khi tick nửa ngày?
- **Đề xuất:** chấp nhận cho tới khi thấy đơn ghi sai buổi trên thực tế. Bắt buộc ở server sẽ làm đơn của PWA gốc báo lỗi
  nếu không chọn buổi, và đổi hành vi so với fork (không phải thêm tính năng nhưng là luật mới); chỉ làm khi được duyệt.
- **Trạng thái:** chưa làm gì.

### Q-FINAL-1. Review cuối: job mới của `hrms` 15.64 đặt Inactive cho phân ca hết hạn, mà lịch tuần Miyano chỉ đọc phân ca Active

- `hrms` 15.64 thêm job hằng ngày `mark_expired_shift_assignments_as_inactive`: mọi Shift Assignment đã gửi có ngày kết thúc
  trước hôm qua bị đặt `Inactive`. Production (fork 15.51) chưa từng có job này.
- Lịch tuần của Miyano (`miyano_timekeeping/work_schedule.py`: `shift_runs`, và `employee_shift` qua `get_shifts_for_date`
  của `hrms`) chỉ đọc phân ca `Active`. Miyano phân ca theo tháng, nên từ ngày 2 của tháng sau, ca của tháng trước biến mất:
  mọi phép tính theo lịch của tháng đó rơi về ca mặc định của nhân viên hoặc lịch mặc định của công ty. Bị ảnh hưởng: mẫu số
  phiếu lương (`total_working_days`, `payment_days`, nên cả số tiền), số ngày của đơn nghỉ, bỏ cuối tuần của Yêu cầu chấm
  công, lấp công người miễn chấm công (lùi 31 ngày, có thể sinh `X` vào thứ Bảy, Chủ nhật), báo cáo chấm công tháng và cột
  giờ làm. Payroll tháng M chạy sau khi job đã lật phân ca tháng M. Tập dượt Task 20 không thấy được nếu tắt scheduler và
  chụp ngay sau migrate (plan Task 20 đã thêm bước chạy một vòng job).
- **Câu hỏi:** giữ hành vi production thế nào?
- **Phương án:**
  - (a) Dừng job đó (Scheduled Job Type `stopped = 1`), từ code của app, ở mỗi lần cài và migrate. Lịch tuần không đổi
    logic. Phân ca hết hạn vẫn `Active` như production hôm nay.
  - (b) Cho `shift_runs` / `employee_shift` coi phân ca `Inactive` vẫn có hiệu lực ở những ngày không sau `end_date` của
    nó, như `hrms` 15.64 đã làm trong `AttendanceRequest.get_shifts_by_date` (nhận phân ca `Active`, hoặc có `end_date`
    đã qua). Job chạy như upstream. Đây là đổi logic Miyano (và các chỗ đọc `get_shifts_for_date` của `hrms` vẫn lọc
    `Active`), nên cần người dùng duyệt.
- **Đề xuất:** (a). Không đổi logic, giữ đúng số liệu production; người dùng chọn (b) sau thì bỏ method khỏi
  `STOPPED_UPSTREAM_JOBS`.
- **Trạng thái:** đang làm theo đề xuất (a): `miyano_hrm/miyano_hrm/upstream_jobs.py`, gắn `after_install` và
  `after_migrate`; test `miyano_hrm/miyano_hrm/tests/test_upstream_jobs.py` (job đã có, job chưa có lúc cài, `sync_jobs`
  sau đó giữ cờ). Trên bản sao (Q2) đếm thêm: số nhân viên có phân ca đã kết thúc mà `custom_working_days` của ca đó khác
  lịch tuần mặc định của họ (ca mặc định hoặc lịch công ty). Đó là số người sẽ lệch lương nếu chọn để job chạy mà không
  làm (b).

### Q-FINAL-2. Review cuối: phép năm cộng dồn hằng tháng (earned leave) bắt đầu chạy thật ở `hrms` 15.64

- Job `allocate_earned_leaves` (hằng ngày, nhóm `daily_long`) có ở cả hai bản, nhưng ở 15.51 hàm `check_effective_date` so
  một `date` với một `datetime`, nên với loại nghỉ cộng dồn vào "First Day" / "Last Day" (tháng, quý, nửa năm, năm) nó
  **không bao giờ khớp** khi chạy theo lịch. Test của fork đặt `frappe.flags.current_date` là `date` nên không thấy lỗi này.
  Chỉ kiểu "Date of Joining" là chạy được. `hrms` 15.64 sửa lỗi này (commit `cb414f403`).
- Seed của app khai "Nghỉ phép năm" là earned leave, cộng hằng tháng vào "Last Day", và `setup_vn_leave.assign_annual_leave`
  được viết để dựa vào job này ("12 ngày/năm cộng dồn hằng tháng"). Nếu production dùng đúng cấu hình đó thì: hôm nay phân bổ
  phép năm qua Leave Policy không tự tăng; sau go-live, mỗi cuối tháng tăng thêm phần của tháng. Số dư phép và việc đơn
  nghỉ phép năm có được duyệt hay không sẽ đổi. Lương không đổi (lương đọc `status`, `leave_type`, `half_day_status`).
- 15.64 còn đổi hai chỗ khi chạm `max_leaves_allowed`: chỉ cộng phần còn lại tới mức trần (15.51 đặt tổng bằng trần nhưng
  ghi sổ cái cả phần cộng, nên sổ cái lệch tổng); và hết hạn mức thì bỏ qua.
- **Câu hỏi:** chấp nhận hành vi 15.64 (cộng dồn chạy thật) không?
- **Đề xuất:** chấp nhận. Đó là hành vi Miyano đã thiết kế (`setup_vn_leave`), và dừng job thì chặn luôn kiểu "Date of
  Joining" đang chạy được. Trước go-live, HR kiểm trên bản sao (Q2): loại nghỉ earned leave nào đang bật, cộng vào ngày nào;
  phân bổ của chúng có được HR cộng tay bù cho phần job không chạy không. Nếu có, job sẽ cộng thêm lần nữa, phải điều chỉnh
  phân bổ trước khi bật scheduler.
- **Trạng thái:** đang làm theo đề xuất (không vá, không dừng job). Task 20 chạy một vòng job `daily_long` trên bản sao và
  ghi thay đổi của phân bổ.

## Cần làm, ngoài repo này

### N1. Task 1: nâng `erpnext` bench2 lên 15.128.0 làm gãy một bản vá của `miyano_erp`

- `miyano_erp` có bản vá hàm `dia_chi_set_address_details`, đích là `erpnext.accounts.party.set_address_details`.
  Bản vá kiểm mã băm theo `erpnext` 15.127.0. Ở 15.128.0, mã nguồn hàm này đổi, nên bản vá không được áp.
- Năm bản vá khác đã lệch mã băm từ trước, khi còn 15.127.0:
  - `h2_kiem_gia_update_items`;
  - `je_he_thong_doi_tru_cong_no`;
  - `je_he_thong_chenh_lech_ty_gia`;
  - `tt99_get_chart`;
  - `vn_tax_templates`.
- **Đề xuất:** người phụ trách luồng `miyano_erp` đọc lại các hàm này trên 15.128.0, cập nhật mã băm và đoạn neo.
- **Trạng thái:** không sửa, theo chỉ dẫn. Test của `miyano_erp` đỏ vì các bản vá này là lỗi có sẵn.

### N2. Task 2: `run-tests --module` trên `miyano2` lỗi ở `before_tests` của `miyano_erp`

- `bench --site miyano2 run-tests --module <m>` không kèm `--app` chạy `before_tests` của mọi app.
- `before_tests` của `miyano_erp` báo "Abbreviation already used" trên `miyano2`. Nguyên nhân là dữ liệu có sẵn
  trên site, không phải code của `miyano_hrm`.
- **Cách đang dùng:** luôn chạy `bench --site miyano2 run-tests --app miyano_hrm --module <m>`. README đã ghi.
- **Trạng thái:** không sửa dữ liệu site.

### N3. Task 5: Property Setter `Employee Checkin-verification_image-in_list_view` chặn Customize Form

- Trên cloud có Property Setter `Employee Checkin-verification_image-in_list_view` = 1 (loại "code / hệ thống", do
  List View Settings tạo). `tuy_bien.json` của `miyano_erp` gieo lại đúng bản ghi này. `verification_image` là trường
  ảnh (Attach Image).
- Ngoài lúc `migrate`, Frappe kiểm luật "'In List View' not allowed for type Attach Image" mỗi khi lưu Customize Form hay
  một Custom Field của Employee Checkin, nên các thao tác đó báo lỗi. Đo trên `miyano2` ở Task 5. Lúc `migrate` luật này
  không chạy, nên việc tách và go-live không vướng.
- Production đang có cùng tình trạng với trường chuẩn của fork. Lỗi này có sẵn, không do việc tách.
- **Đề xuất:** người phụ trách `tuy_bien.json` / luồng 04/12 bỏ Property Setter này, hoặc đặt về 0, khi cần sửa
  Employee Checkin bằng Customize Form.
- **Trạng thái:** không sửa dữ liệu site.

### N4. Ghi nhận: Task 6 để lại bản ghi `_Test ...` của runner trên `miyano2`

- Lần chạy `run-tests --app miyano_hrm` đầu tiên có test đặt trong thư mục DocType
  (`work_calendar_settings/test_work_calendar_settings.py`) đã commit bộ bản ghi test chuẩn của runner lên `miyano2`:
  `make_test_records` chạy cho DocType đó và mọi DocType nó link tới (trường Link `company` kéo theo bộ của `erpnext`).
- Số đếm (theo `creation` sau 18:30 ngày 09/12): 9 Company (`_Test Company` … `_Test Company 7`,
  `_Test Company with perpetual inventory`), 751 Account, 108 Department, 45 Warehouse, 18 Cost Center,
  `_Test Holiday List`, 3 Tax Category, 4 Role, 2 Email Account, 2 Email Domain, 1 Report, 1 Connected App,
  1 Country, 1 Terms and Conditions. Các User `test*@example.com` và 2 Contact do runner tạo đã bị `after_migrate`
  của `miyano_erp` xoá ở lần migrate sau. Danh sách DocType runner đã ghi nhận nằm ở `sites/miyano2/.test_log`.
- Không bản ghi nào của `Miyano2` bị sửa.
- Đây là giới hạn đã chấp nhận của `miyano2` (CLAUDE.md, "Hai giới hạn của miyano2"). Không cần làm gì, không khôi
  phục bản sao lưu, app không có hook tắt việc này.

### N5. Task 6: `miyano2` chưa khai lịch tuần, nên vài màn hình nhân sự báo lỗi cấu hình

- Từ Task 6, đơn nghỉ, calendar Attendance/Đơn nghỉ, lịch PWA, hộp thoại *Mark Attendance*, template upload và report
  `Employees working on a holiday` hỏi lịch tuần qua `work_schedule`, như fork. Từ Task 9 thêm: báo cáo *Monthly
  Attendance Report* (bảng chấm công tháng), trang *Soát công tháng*, cột giờ định mức của report chuẩn *Monthly
  Attendance Sheet*. Từ Task 10 thêm: Bảng Công Tháng (nút "Lấy dữ liệu chấm công", "Chốt công tháng", chốt bảng).
  Nhân viên không có ca khai `custom_working_days`, và Work Calendar Settings chưa có `default_working_days`, thì báo
  "Chưa khai ngày làm việc trong tuần..." (`WorkScheduleNotConfigured`). Fork cố ý dừng ở đây thay vì coi mọi ngày là ngày làm việc.
- Production đã khai: kiểm kê cloud ghi Work Calendar Settings là Single có dữ liệu; spec fork
  `work-calendar-single-source.md` đo `Ca Hành Chính` và lịch mặc định công ty đều T2–T6. `miyano2` thì chưa: Work
  Calendar Settings trống, hai Shift Type chưa khai `custom_working_days`, Holiday List vẫn còn dòng nghỉ tuần.
- **Đề xuất:** nếu cần thao tác các màn hình trên ở `miyano2`, HR khai Work Calendar Settings (công ty, ngày làm việc
  mặc định T2–T6) trên `miyano2`. Không ảnh hưởng production.
- **Trạng thái:** không sửa dữ liệu site; test tự dựng lịch trong savepoint.
- Từ Task 9, bản vá report Monthly Attendance Sheet cũng làm test gốc của `hrms` (`test_monthly_attendance_sheet`)
  báo `WorkScheduleNotConfigured` trên site chưa khai lịch tuần. Chỉ chạy `run-tests --app miyano_hrm` thì không gặp.

### N6. Ghi nhận: Task 7 trên `miyano2` (gieo mã công, bản ghi `_Test ...` của runner, Payroll Settings)

- `migrate` đầu tiên sau Task 7 chạy `ensure_defaults` → `seed_master_data`, như fork làm trên site chưa có mã công: chèn
  17 Attendance Code và 7 Loại nghỉ còn thiếu (`Nghỉ ốm`, `Nghỉ chăm con ốm`, `Nghỉ thai sản`, `Nghỉ tai nạn lao động`,
  `Nghỉ kết hôn`, `Nghỉ con kết hôn`, `Nghỉ tang`). Loại nghỉ có sẵn (`Nghỉ phép năm`, `Nghỉ không lương`, `Nghỉ bù`, …)
  không bị sửa; mã `P`, `K`, `NB`… gắn vào chúng. 81 ngày công có sẵn không bị ghi (cột mã công mới, để trống). Trên
  production mã công đã có nên lần `migrate` đó không chèn gì.
- Lần chạy `run-tests --module` đầu tiên của test trong thư mục DocType `attendance_code` (trước khi khai `test_ignore`)
  để runner commit bộ bản ghi chuẩn của Leave Type và các DocType nó link tới: 4 Loại nghỉ `_Test Leave Type…`,
  4 Salary Component, 96 Account, 3 Cost Center, 1 Employment Type, 1 Shift Type `Day Shift`. Cùng loại với N4 (giới hạn
  đã chấp nhận của `miyano2`). Bốn loại nghỉ `_Test…` chưa gắn mã nên có trong cảnh báo `leave_types_without_code` lúc
  `migrate`. Sau đó hai file test trong thư mục DocType khai `test_ignore`, lần chạy toàn app không commit thêm gì.
- Lưu Payroll Settings bằng form (hay `change_settings` trong test) trên `miyano2` báo thiếu các trường MVL bắt buộc
  (`personal_deduction`, `lunch_rate_per_day`, …): trường do fixtures Task 5 tạo, giá trị do `setup_mvl` ghi ở Task 13
  (inventory mục 7.5). Production đã có giá trị. Test của Task 7 ghi thẳng `payroll_based_on` trong savepoint. Từ
  Task 13, `migrate` đã gieo các giá trị này trên `miyano2` nên lưu Payroll Settings không còn báo thiếu.
- **Trạng thái:** không cần làm gì; không sửa dữ liệu site.

### N7. Ghi nhận: Task 8 (thứ tự job miễn chấm công, Scheduled Job Type trên production, `miyano2`)

- **Thứ tự hai job `hourly_long`.** Fork khai `process_exempt_employees` sau `process_auto_attendance_for_all_shifts`
  và ghi "chạy SAU auto-attendance để không đua với nhánh chấm vắng". Frappe v15 không chạy job theo thứ tự khai:
  `frappe/utils/scheduler.py::enqueue_events` xáo ngẫu nhiên mọi Scheduled Job Type rồi đẩy mỗi job thành một RQ job
  riêng ở hàng đợi `long`. Ở `miyano_hrm` hai job còn thuộc hai app. Thiết kế của fork vốn không cần thứ tự (job chấm
  công tự sinh đủ công cho người miễn chấm công trước khi chấm vắng; lượt quét sửa ngày `V`/`1/2X` về `X`): test
  `TestJobOrder` chạy cả hai thứ tự, ra cùng kết quả.
  - Rủi ro có sẵn từ fork, không do việc tách: nếu site chạy từ 2 worker hàng đợi `long` trở lên, hai job có thể chạy
    CÙNG LÚC. Với người miễn chấm công chưa có ngày công, cả hai cùng thấy "chưa có bản ghi" và cùng tạo, vì Attendance
    chỉ chặn trùng ở mức ứng dụng; kết quả có thể là hai Attendance cho một ngày. Không sửa (không thêm tính năng).
  - **Đề xuất:** người vận hành xem số worker `long` trên cloud; nếu từ 2 trở lên và muốn chặn hẳn, mở một việc riêng
    (ví dụ gộp lượt quét vào cuối job chấm công, hoặc khoá theo nhân viên).
- **Scheduled Job Type trên production.** Kiểm kê cloud 30/11 có job `attendance_exempt.process_exempt_employees`
  (method `hrms.hr.attendance_exempt.process_exempt_employees`, đang chạy). Job mới của `miyano_hrm` có cùng tên. Lần
  `migrate` sau khi tách, `sync_jobs` thấy method mới chưa có, chèn job mới, vấp trùng tên nên xoá bản cũ rồi chèn lại
  (`insert_single_event`). Bản ghi cũ bị xoá thì `ScheduledJobType.on_trash` xoá luôn lịch sử Scheduled Job Log của
  job đó, ngay ở lần migrate đầu. Không ảnh hưởng nghiệp vụ, không cần làm gì; Task 20 kiểm lại trên bản sao.
- **`miyano2`:** hook người duyệt cố định của Yêu cầu chấm công (`miyano_erp`, Task 16 gộp) ghi người duyệt là một User
  có trên production nhưng không có trên `miyano2`, nên tạo Yêu cầu chấm công trên `miyano2` vấp kiểm liên kết. Test của
  Task 8 đặt `flags.ignore_links` cho đúng bản ghi đó. **Từ Task 11** đơn mới còn giao ToDo cho người duyệt
  (`assign_to_approver` của fork), nên trên `miyano2` tạo Yêu cầu chấm công (Desk, PWA, test) hỏng hẳn, không chỉ phần
  kiểm liên kết: test của app chỉ giữ `doc_events` của chính app trên Yêu cầu chấm công
  (`vn_test_utils.only_own_doc_events`). Production có User đó nên không ảnh hưởng. Muốn thử tay trên `miyano2` thì
  tạo User người duyệt đó trên `miyano2` (dữ liệu dev) hoặc chờ Task 16 gộp luật.
  **Từ Task 16** luật này là của chính `miyano_hrm` (`set_default_approver`), hook của `miyano_erp` đã gỡ; trên
  `miyano2` (và CI) tạo Yêu cầu chấm công vẫn hỏng như trên vì User đó không có. Test của app thay
  `only_own_doc_events` (đã xoá) bằng `use_fixed_approver(self, None)` (tắt luật) hoặc User do test tạo.
- Nhánh: khoá kỳ (Task 10) và dựng lại ngày theo Yêu cầu chấm công đã duyệt (Task 11) chưa có trên nhánh tới task đó
  (DocType và module của task sau). Nhánh chưa phát hành nên không ảnh hưởng production.
- **Trạng thái:** không cần làm gì; không sửa dữ liệu site.

### N8. Ghi nhận: Task 9, 10 (nhánh chưa đủ tới Task 11, 13, 17; `lunch.py`, `working_hours.py` chuyển sớm)

- Báo cáo chấm công tháng đọc `lunch_days_map` (`lunch.py`, inventory xếp Task 13) và giờ có mặt (`working_hours.py`,
  Task 14). Không có hai module này thì báo cáo không chạy, mà Bảng Công Tháng (Task 10) lại dựng từ báo cáo, nên Task 9
  chuyển sớm cả hai file cùng test của chúng; nơi gọi khác của chúng vẫn chuyển ở task của mình.
- Từ Task 10 đã chạy trên nhánh: DocType Bảng Công Tháng và mẫu in; nút "Chốt công tháng" (báo cáo, trang Soát công);
  khoá kỳ (Attendance, Yêu cầu chấm công, đơn nghỉ, sửa mã ở trang Soát công, job chấm công tự động, người miễn chấm
  công); `recompute_lunch_flags`; nút "Đồng bộ mã công → Áp dụng" của báo cáo (`apply_sync`) cho ngày không có Yêu cầu
  chấm công (ngày có phiếu: chạy từ Task 11).
- Hai chỗ chỉ chạy được từ Task 13 nay đã chạy: nút "Tính lương" của Bảng Công Tháng đã chốt (`create_salary_slips`,
  cần `miyano_payroll/probation_split.py`) và cờ ăn trưa tự đặt khi lưu ngày công (`MiyanoAttendance.set_lunch_flag`, kể
  cả sửa ô "Ăn trưa" trên ngày đã submit). Task 17 đã đưa bản dịch
  ("Bảng Công Tháng" và các nhãn khác) vào `miyano_hrm/translations/vi.csv`: tên DocType hiện tiếng Việt trở lại (N12).
- **Trạng thái:** không cần làm gì.

### N9. Ghi nhận: Task 11 (Yêu cầu chấm công và nghỉ phép trên `hrms` 15.64; phép năm theo thâm niên)

- **Yêu cầu chấm công: phần 15.64 thêm mà người dùng sẽ thấy** (đi cùng việc nâng `hrms`, không do Miyano; `miyano_hrm`
  giữ nguyên):
  - ô Ca (`shift`) tự điền theo phân ca / ca mặc định của nhân viên trong khoảng ngày của đơn; nhân viên có hai ca
    cùng hiệu lực thì đơn báo "There are multiple shifts assigned..." và phải chọn ca; chọn ca không được phân thì báo
    "Invalid Shift" (hoặc chỉ cảnh báo nếu nhân viên không có ca nào);
  - ngày công chưa có ca nhận ca của đơn khi đơn đổi trạng thái hoặc nửa còn lại của nó;
  - thông báo "không có ngày công nào để tạo" hiện thành bảng (ngày, lý do, hành động).
  Ngày không phải đi làm (lịch tuần + ngày lễ) được bỏ qua ở cả ba chỗ, kể cả chỗ dò ca mới của 15.64, như fork.
- **Giữ luật fork thay vì luật 15.64 (production đang chạy như vậy):**
  - ngày có đơn nghỉ nửa ngày chỉ nhận Yêu cầu chấm công nửa ngày cho buổi CÒN LẠI; 15.64 tự cho qua mọi đơn nửa ngày
    trên ngày có một đơn nghỉ nửa ngày, không xét buổi;
  - nửa còn lại của ngày nửa buổi suy từ lượt chấm (fork) thay vì luôn `Present` (15.64);
  - đơn tìm ngày công của ngày đó và đơn trùng ngày bị chặn **không xét ca** (15.64 chỉ xét cùng ca): xem Q-T11-1.
- **`assign_annual_leave` (phép năm theo thâm niên, chạy tay mỗi năm):** cấp bằng Leave Policy "VN Phép năm N ngày".
  Nếu Loại nghỉ "Nghỉ phép năm" trên site có `max_leaves_allowed` (trên `miyano2` là 12), Leave Policy bậc 13 ngày trở lên
  bị `hrms` từ chối và người đủ 5 năm thâm niên nhận trạng thái `error` (có Error Log). Đây là hành vi của fork, không đổi
  khi tách; seed của app để 0 (không giới hạn). Kiểm kê cloud không có giá trị này của production.
  - **Đề xuất:** HR kiểm `max_leaves_allowed` của "Nghỉ phép năm" trên production trước lần chạy hằng năm (`dry_run`
    không phát hiện được, vì nó không tạo Leave Policy).
- **Trạng thái:** không cần quyết; không sửa dữ liệu site.

### N10. Ghi nhận: Task 13 (lương MVL trên `miyano2`, CI, lỗi có sẵn của fork, phần 15.64 mang tới)

- **`migrate` trên `miyano2`** chạy `setup_mvl.ensure_mvl_defaults` lần đầu, như fork làm trên site chưa có cấu hình lương
  MVL: tạo 5 Salary Structure (`Chính thức`, `Thử việc`, `Bán thời gian`, `Khoán`, `Chuyên gia`, công ty `Miyano2`), các
  Salary Component MVL còn thiếu, 13 Custom Field trên Salary Slip / Salary Structure Assignment, tham số MVL + 5 bậc thuế
  + 5 bậc quy đổi trên Payroll Settings, mẫu in mặc định `Phiếu lương MVL` của Salary Slip. `miyano2` có sẵn hai
  component trùng tên với MVL (`Phụ cấp ăn trưa`, `Thưởng KPI`, tạo tay 09/12): `ensure_components` không sửa cấu hình
  của chúng nhưng đặt `remove_if_zero_valued = 0` và cờ hạch toán (`do_not_include_in_accounts = 0`), như fork làm mỗi
  lần `migrate`. `Phụ cấp ăn trưa` của `miyano2` chịu thuế và tính theo ngày công, khác component fork tạo (miễn thuế,
  không theo ngày công); engine MVL ghi lại số tiền nên phiếu MVL không đổi, phiếu của cấu trúc khác dùng component đó
  thì vẫn theo cấu hình tay. Không có tài khoản số `6421`/`3335`/`3383`/`3382` ở công ty `Miyano2` nên chưa gắn tài khoản
  hạch toán. 13 phiếu lương đã có trên `miyano2` (11/2026, cấu trúc `Lương văn phòng Miyano 2026`) không bị đụng; tính
  lại bằng lớp phiếu của Miyano ra đúng số đã lưu (`test_flex_shift_payroll_gate.TestLiveSalarySlipsAreUnmoved`).
  Production đã có đủ các thứ trên nên `migrate` không tạo thêm.
- **Lỗi có sẵn của fork, không sửa (không thêm tính năng):** `ensure_custom_fields` chỉ tạo Custom Field khi site CHƯA
  có hai trường mốc (`Salary Slip-custom_lunch_days`, `Salary Structure Assignment-custom_is_resident`). Trường
  `Salary Slip-custom_lunch_kept_days` (số buổi giữ lại tiền ăn, fork thêm sau) vì thế không bao giờ được tạo trên
  production (kiểm kê cloud chỉ có 5 trường Salary Slip), nên phiếu lương và bảng lương không ghi số buổi giữ lại. Site
  mới (CI, `miyano2`) có đủ 6 trường. **Đề xuất:** nếu HR cần số buổi giữ lại trên phiếu, mở việc riêng sau go-live
  (thêm trường đó vào điều kiện của guard).
- **Site không có trường Employee `so_nguoi_phu_thuoc`, `ma_chinh_sach_bhxh`** (CI): chuyển lên mục Cần quyết,
  **Q-T13-2**. Task 13 không tự tạo trường.
- **Cài mới (CI):** `install-app` chạy `after_install` trước khi đồng bộ fixtures, mà tham số MVL nằm trên Custom Field
  của fixtures (fork để trong JSON chuẩn). `after_install` của app vì thế đồng bộ fixtures của chính nó trước
  (`setup_vn_defaults.sync_own_fixtures`), rồi `ensure_defaults`, `ensure_mvl_defaults`. Site cài mới chưa có Company
  thì cấu trúc lương MVL dựng ở lần `migrate` (hoặc lần gọi `ensure_mvl_defaults`) đầu tiên có Company, như fork.
- **Email phiếu lương: phần 15.64 mang tới** (`miyano_hrm` giữ): phiếu có ngày hạch toán ở tương lai thì email giữ tới
  ngày đó (`send_after`); huỷ hoặc xoá phiếu thì email chưa gửi bị xoá; nút gửi hàng loạt chỉ nhận POST. Phần còn lại như
  fork: chọn người nhận ngay lúc bấm, phiếu trong thân email (không PDF trừ khi bật mã hoá), gửi ở job nền sau commit.
- **Go-live (Task 19):** Report `MVL Salary Register` (module `Payroll` trên production), mẫu in `Phiếu lương MVL`
  (module `HR`) giữ `modified` của fork, nên `migrate` không tự đổi module; patch module của Task 19 phải đổi cả hai
  (bảng ánh xạ lấy từ JSON của app nên có sẵn). Hai DocType `Mvl Tax Bracket`, `Mvl Grossup Bracket` đồng bộ theo mã băm.
- **Trạng thái:** không cần làm gì ngoài Q-T13-1, Q-T13-2; không sửa dữ liệu site.

### N11. Ghi nhận: Task 16 (phần code của module `Miyano HR` sang `miyano_hrm`; phần cấu hình chờ bản xuất 04/12)

- **`miyano_erp`, nhánh `feature/split-hrms-v15`** (chưa commit, controller commit): gỡ `miyano_hr/cham_cong.py`,
  `lich_thang.py`, `hop_dong_lao_dong.py`, `public/js/miyano_hr/` (2 file), test `test_hop_dong_lao_dong.py`,
  `test_lich_thang.py`, phần người duyệt / hook / JS của `test_cham_cong_va_noi_day.py`, `chay_goc` và `nguoi_dung` của
  `tests/chung.py`; gỡ khỏi `hooks.py` `doctype_js` Travel Request, `doctype_list_js` Expense Claim, `doc_events`
  Employment Contract và Attendance Request, cron `5 7 * * *`, `override_whitelisted_methods` `mg_lich_thang`; sửa
  `docs/miyano_hr/LUU_Y_QUAN_TRONG.md`. Giữ: `setup.py` và hook cài/migrate, `du_lieu/`, DocType Employment Contract,
  ba patch, `test_mau_in`, `test_tuy_bien_con_lai`, dòng `Miyano HR` của `modules.txt`. Test `miyano_erp` (cả app,
  `--skip-before-tests`) trước 2625 test / 25 failures / 1087 errors, sau 2619 / 24 / 1086: không có lỗi mới, hai lỗi
  bớt đi là hai test đã chuyển (`test_su_kien_va_api` đỏ vì hook của cả hai app, `test_lich_thang` vỡ ở `setUpClass`).
- **`miyano2`:** `migrate` đổi Scheduled Job Type `hop_dong_lao_dong.trang_thai_va_nhac_het_han` sang method của
  `miyano_hrm` (cùng tên, như N7). Production cũng gặp việc đổi tên này ở giai đoạn 2, vì giai đoạn 1 đã cài `miyano_erp` (bản
  `develop`, còn `miyano_hr/cham_cong.py` và hook HR).
- **Hai repo phải lên cùng một lần migrate:** `miyano_erp` bản `develop` tại commit chứa thay đổi 10/12 (N17; nhánh
  `feature/split-hrms-v15` của `miyano_erp` đã cũ, không dùng để phát hành) cùng `miyano_hrm`
  nhánh tách. **Ràng buộc nhánh** (review cuối, như của `miyano_hrm`; đã bị thay thế ngày 10/12, xem N15): nhánh `feature/split-hrms-v15` của `miyano_erp`
  **không được merge vào `develop` của `miyano_erp`** (nhánh luồng 04/12 phát hành lên cloud) cho tới giai đoạn 2; nó chỉ
  lên production trong cùng lần migrate với nhánh tách của `miyano_hrm` (spec mục 5.5, 5.7). Nếu chỉ `miyano_hrm` lên, code chạy ở cả hai app: doc event chạy hai lần, `mg_lich_thang` rơi vào
  `miyano_erp`, `test_single_owner` đỏ, và hai app cùng trỏ một Scheduled Job Type
  `hop_dong_lao_dong.trang_thai_va_nhac_het_han` nên mỗi migrate xoá rồi tạo lại (mất log). Nếu chỉ `miyano_erp` lên
  thì mất luật, vì `tat_script_cu` đã tắt Server Script.
- **Controller Employment Contract** ở lại cạnh JSON trong `miyano_erp`: lớp trần không có logic, đi cùng JSON khi bản
  xuất 04/12 về (plan Task 16). Một controller có hiệu lực, không `override_doctype_class`.
- **HĐLĐ vẫn cần DocType "Contract Reminder Log"** (module Contract Management của `miyano_erp`, trên production là
  DocType tạo tay): job 07:05 ghi nhật ký nhắc vào đó, như script gốc. Site có `miyano_hrm` mà không có DocType này
  thì job lỗi. Không đổi (giữ hành vi).
- **CI (chỉ cài `miyano_hrm`):** test HĐLĐ và lịch tháng bỏ qua có ghi lý do (site thiếu DocType Employment Contract /
  Contract Reminder Log, trường `Department.custom_truong_bo_phan`); phần kiểm hai app của `test_single_owner`,
  `test_disable_converted_scripts` bỏ qua khi bench không có `miyano_erp`. Hết bỏ qua khi bản xuất 04/12 đưa cấu hình
  vào `miyano_hrm`.
- **Bản chụp kết quả script gốc** (`miyano_hrm/miyano_hrm/tests/*_expected.json`): chụp trên `miyano2` 10/12/2026. Ngày
  trong thư nhắc HĐLĐ theo định dạng ngày của System Settings lúc chụp (`dd-mm-yyyy`); site đổi định dạng thì test HĐLĐ
  đỏ, phải chụp lại từ script gốc: nội dung script còn ở `miyano_erp/miyano_hr/tests/goc/server_scripts.json` tới khi gỡ
  phần cấu hình, chạy bằng `frappe.utils.safe_exec.safe_exec` (như `chay_goc` cũ của `miyano_erp`, Task 16 đã gỡ).
- **Chờ bản xuất 04/12:** xem plan Task 16 "Chờ bản xuất 04/12".
- **Trạng thái:** không cần quyết ngoài Q-T16-1, Q-T16-2.

### N12. Ghi nhận: Task 17 (bản dịch, branding; workspace chờ bản xuất 04/12)

- **Bản dịch tiếng Việt:** `miyano_hrm/translations/vi.csv` giữ 776 dòng của fork mà bản dịch khác `hrms/locale/vi.po`
  của `hrms` 15.64 (636 dòng khác bản upstream, 140 dòng upstream chưa có chuỗi); 117 dòng trùng upstream bỏ; BOM và dòng tiêu
  đề bảng tính `Column1,Column2` của file fork bỏ (10/12/2026). `vi_backup.csv`
  bỏ. Người dùng tiếng Việt vẫn thấy "Bảng Công Tháng", "Công Tác", "Bảng lương MVL"... như trước.
- **Thứ tự cài quyết định ai thắng khi cùng chuỗi mà hai app dịch khác nhau** (Frappe: app cài sau thắng): với 636
  chuỗi như vậy. Production/CI/spec cài `hrms` trước `miyano_hrm`: người dùng thấy bản của Miyano (634 chuỗi; 2 chuỗi
  `miyano_erp` thắng, như trước khi tách). Site dev `miyano2` cài `miyano_hrm` trước `hrms`: thấy bản upstream của `hrms`.
  Chuỗi chỉ `miyano_hrm` dịch (nhãn DocType, Report của Miyano) ra tiếng Việt ở cả hai thứ tự. Không cần làm gì trên
  production; ai so giao diện `miyano2` với production sẽ thấy vài nhãn chung khác chữ.
- **Bản dịch của năm ngôn ngữ khác** (`bs, de, fa, sv, tr`): fork chỉ bỏ chữ "Frappe HR" ở màn Cài đặt/Đăng nhập; dùng lại bản
  upstream (xem mục branding).
- **Branding (theo Q1(a)):** gộp vào mục N13 "Thay đổi giao diện người dùng cuối thấy (Q1 a)" cùng danh sách PWA.
- **Workspace chờ bản xuất 04/12:** 13 workspace HR/Payroll vẫn ở `miyano_workspace` của `miyano_erp` tới khi bản xuất về;
  chưa đối chiếu với phần fork sửa (inventory mục 5.8.1) và `test_workspace_links` chưa chạy. Không đổi gì người dùng
  thấy ở nhánh này.
- **Trạng thái:** không cần làm gì.

### N13. Thay đổi giao diện người dùng cuối thấy (Q1 a)

Q1(a): dùng PWA `/hrms` và roster gốc của `hrms` 15.64; các sửa giao diện của fork không chuyển. Luật nghiệp vụ vẫn do server giữ
(test `miyano_hrm/tests/test_pwa_server_rules.py` và test Task 11). Điều người dùng thấy và phải làm tay:

- **Tên, logo (gộp từ N12):** PWA và roster hiện "Frappe HR" và logo Frappe thay "Miyano HR" (tiêu đề trang, tên cài đặt PWA,
  màn đăng nhập, thanh roster, favicon); màn Apps và màn Cài đặt/Đăng nhập của `hrms` cũng vậy. Câu "Cài đặt Miyano HR",
  "Đăng nhập Miyano HR" trở về bản dịch upstream.
- **Yêu cầu chấm công, ô ăn trưa:** PWA gốc không biết ô "Có ăn trưa?" chỉ dành cho lý do Quên chấm công / Đi muộn-về sớm: ô hiện
  ở mọi lý do và không có dấu `*`. Với hai lý do đó phải tự chọn Có/Không, bỏ trống thì server báo "Thiếu thông tin ăn trưa".
  Chọn lý do khác thì bỏ trống (server xoá câu trả lời còn sót).
- **Yêu cầu chấm công, nửa ngày:** ô "Nửa ngày" hiện cả khi Từ ngày khác Đến ngày; tick nửa ngày cho đơn nhiều ngày thì server báo
  "Không thể chọn nửa ngày". Ô "Ngày nửa buổi" của PWA gốc hiện ra khi tick nửa ngày; giá trị nhập bị server thay bằng Từ ngày.
  Buổi Sáng/Chiều phải tự chọn ở ô "Buổi nửa ngày" (mặc định Sáng, không bắt buộc, xem Q-T18-1); không còn tự bật/tắt theo
  Từ ngày / Đến ngày như bản fork.
- **Đơn xin nghỉ, nửa ngày:** ô "Buổi nghỉ" (Sáng/Chiều) hiện ở mọi đơn nhưng không có dấu `*`; tick nửa ngày mà bỏ trống thì
  server báo "Nghỉ nửa ngày phải chọn buổi nghỉ: Sáng hay Chiều.". Ô mã công và ô lý do nghỉ cũ vẫn ẩn (Custom Field ẩn).
- **Danh sách Yêu cầu chấm công:** cột lý do hiện giá trị tiếng Anh ("Missed Punch", "Late Or Early Leave"...) thay vì bản dịch
  tiếng Việt, vì PWA gốc không dịch lý do. Route `/attendance-requests` của fork thực ra có sẵn trong PWA gốc (fork chỉ thêm
  comment), nên không mất màn nào.
- **Việc không đổi:** quyền duyệt, người duyệt mặc định, mã công, ăn trưa sau duyệt, lương (server).
- **Trạng thái:** thông báo cho người dùng trước khi cut-over; chưa có việc cho dev.

### N14. Ghi nhận: job lịch và hook ghi dữ liệu mà `hrms` đổi từ 15.51 lên 15.64 (review cuối)

Spec mục 2: phần upstream mang tới phải được liệt kê. Đo bằng `git -C $REF diff v15.51.0 v15.64.12 -- hrms/hooks.py` rồi
đọc thân từng hàm mà job hoặc hook gọi. `scheduler_events` của fork giống 15.51 (chỉ thêm job miễn chấm công của Miyano);
hook `after_install`, `after_migrate`, `setup_wizard_complete`, `after_app_install` không đổi đường dẫn. Cột "số Miyano" là
công, lương, phép, lịch tuần.

| Job / hook | 15.64 đổi gì | Đổi số Miyano? | Người dùng thấy? | Xử lý |
|---|---|---|---|---|
| `shift_assignment.mark_expired_shift_assignments_as_inactive` (`daily`, **mới**) | Đặt `Inactive` cho phân ca đã hết hạn | Có: lịch tuần, mẫu số lương, ngày nghỉ | Có | Dừng job (Q-FINAL-1, phương án a) |
| `hr.utils.allocate_earned_leaves` (`daily_long`) | Sửa lỗi `date`/`datetime`: cộng dồn "First Day"/"Last Day" chạy thật; chạm `max_leaves_allowed` thì cộng phần còn lại, sổ cái khớp tổng | Có: phân bổ và số dư phép | Có | Cần quyết Q-FINAL-2 (đề xuất chấp nhận) |
| `leave_ledger_entry.process_expired_allocation` (`daily_long`) | Phân bổ hết hạn còn bị đặt `new_leaves_allocated = total_leaves_allocated = 0`; có kiểm quyền (job chạy bằng Administrator nên qua) | Không: số dư đọc sổ cái; code Miyano không đọc hai ô này | Có: phân bổ đã hết hạn hiện 0 ngày | Ghi nhận |
| `hr.utils.generate_leave_encashment` (`daily_long`) | Số tiền quy đổi phép lấy `leave_encashment_amount_per_day` của Salary Structure Assignment trước, rồi mới tới Salary Structure | Chỉ khi HR Settings bật quy đổi phép tự động (`auto_leave_encashment`); lương MVL không dùng | Có (số tiền quy đổi) | Kiểm trên bản sao (Task 20): có Leave Encashment nào không |
| `shift_type.process_auto_attendance_for_all_shifts`, `update_last_sync_of_checkin` (`hourly_long`) | Kiểm quyền `write`, chạy nền khi bấm tay; ca chồng nhau khi chấm vắng; nửa ngày chỉ đổi sau khi ca kết thúc; `get_actual_shift_end` | Không: thời điểm chấm vắng có thể lệch; kết quả theo luật fork | Không | Đã xét ở Task 8 (`MiyanoShiftType`, inventory dòng `shift_type.py`) |
| `shift_schedule_assignment.process_auto_shift_creation` (`hourly_long`) | Sửa lỗi tạo trùng phân ca ở ngày cuối | Có thể: nếu lỗi 184 lần/14 ngày trên production (spec mục 3.3) chính là lỗi này, job sẽ bắt đầu tạo Shift Assignment thật cho lịch ca đang bật | Có thể | Kiểm trên bản sao (Task 20): có Shift Schedule Assignment nào đang bật, lỗi cũ là gì, job tạo ra phân ca nào |
| `employee_reminders.send_work_anniversary_reminders` (`daily`) | Câu chúc dùng "year"/"years" thay "year(s)" | Không | Có (câu chữ email) | Ghi nhận |
| `job_opening.close_expired_job_openings` (`daily`) | Job Requisition ghi ngày hoàn tất bằng ngày đóng tin tuyển dụng | Không (tuyển dụng) | Có | Ghi nhận |
| `interview.*`, `daily_work_summary_group.*`, nhắc tuần/tháng, sinh nhật | Không đổi (ngoài endpoint chỉ nhận POST) | Không | Không | — |
| `doc_events` Employee `on_update` | Bỏ hook `update_user_permissions` (Employee của `erpnext` 15.128 tự gọi trong `on_update`) | Không | Không | Ghi nhận |
| `doc_events` Unreconcile Payment `on_submit` (**mới**) | Bỏ đối trừ thanh toán thì tính lại số đã trả và trạng thái Expense Claim | Không (kế toán) | Có: trạng thái thanh toán đúng hơn | Ghi nhận |
| `ShiftAssignment.on_cancel` | Huỷ phân ca thì đặt `Inactive` | Không: Miyano chỉ đọc phân ca đã gửi | Có (trạng thái) | Ghi nhận |
| `audit_trail_doctypes`, `repost_allowed_doctypes`, `company_data_to_be_ignored` (**mới**) | Bật Audit Trail cho Expense Claim, Payroll Entry, Salary Slip, Leave Encashment, Gratuity; cho Repost Accounting Ledger Expense Claim; xoá giao dịch công ty bỏ qua Expense Claim Account | Không | Có (tuỳ chọn mới) | Ghi nhận |
| `get_employee_field_property` (form Thăng chức / Điều chuyển gọi) | Đọc Employee có kiểm quyền | Không | Có: người không có quyền đọc Employee đó nhận lỗi quyền | Ghi nhận |
| Nhiều endpoint ghi chỉ nhận POST (`expire_allocation`, `add_log_based_on_employee_field`, `process_auto_attendance`, ...) | GET bị từ chối | Không | Chỉ script/thiết bị gọi bằng GET | Ghi nhận; kiểm thiết bị chấm công nếu gọi `add_log_based_on_employee_field` bằng GET |
| 3 patch upstream + `hrms/setup.py` | Quyền đọc Leave Type cho ESS, bỏ giới hạn doctype của User Type ESS (`site_config.json`), `ignore_user_permissions` trên 3 trường người duyệt | Không | Có | Đã ghi ở spec mục 3.3 |

- **Trạng thái:** không cần làm gì ngoài Q-FINAL-1, Q-FINAL-2 và ba việc kiểm trên bản sao đã thêm vào Task 20.

### N16. Ghi nhận: dữ liệu nhập tay trên `miyano2` ngày 10/12/2026 làm 140 test đỏ (không do code)

- Lần chạy đủ cuối cùng còn xanh (1405 test) kết thúc 05:17. Từ 11:18 tới 11:39 cùng ngày, có người thao tác tay trên
  `miyano2` bằng Administrator:
  - chốt 2 Bảng Công Tháng của công ty `Miyano2` (BCT-2026-00001 tháng 10, BCT-2026-00002 tháng 11);
  - sửa Payroll Settings: `payroll_based_on` Leave → Attendance, `lunch_rate_per_day` 35.000 → 50.000;
  - tạo 4 Payroll Entry, 32 Salary Slip, 656 Attendance, 17 Salary Structure Assignment, 9 Additional Salary,
    11 đơn nghỉ, 7 Yêu cầu chấm công.
- Lần chạy đủ lúc 12:30 (sau khi merge nhánh tách vào `develop` của `miyano_erp`): 1405 test, 10 failure, 130 error.
  - 130 error: test sửa Work Calendar Settings của công ty mặc định đụng kỳ đã chốt ("Ngày … thuộc kỳ đã chốt công").
  - 10 failure: số lương lệch do giá ăn trưa 50.000 (test lấy mặc định 35.000) và các test quét dữ liệu thật trên site
    (`test_flex_shift_payroll_gate`, `test_attendance_exempt` tháng đã qua).
  - Không traceback nào đi qua `miyano_erp`. Merge không gây ra các lỗi này.
- **Câu hỏi:** giữ dữ liệu này trên `miyano2` hay đưa site về trạng thái trước?
- **Đề xuất:** (a) nếu dữ liệu chỉ để thử: huỷ 2 Bảng Công Tháng, trả Payroll Settings về giá trị cũ; hoặc (b) giữ dữ liệu
  và sửa các test liên quan để tự dựng công ty/thiết lập riêng trong savepoint, không đọc thiết lập thật của site.
- **Trạng thái:** tạm bỏ qua. Không sửa dữ liệu site để né lỗi, theo chỉ dẫn.

### N15. Ghi nhận: nhánh tách đã vào `develop` ngày 10/12/2026, trước giai đoạn 1 (trái spec mục 5.5)

- Người dùng chọn merge ngay dù CI đỏ. `develop` được fast-forward `62c77e0..b2aa283`, không có commit merge.
  `patches.txt` của `develop` giờ có hai patch tách: `move_miyano_modules`, `disable_converted_scripts`.
- **Hệ quả lúc go-live**, nếu `miyano_hrm` được cài mới trên production từ `develop`:
  - `install-app` đánh dấu mọi patch có sẵn là đã chạy (`frappe.installer.set_all_patches_as_completed`), nên hai patch
    tách không tự chạy. Phải chạy tay ngay sau `install-app`:
    `bench --site <site> execute miyano_hrm.patches.v1_0.move_miyano_modules.execute` và
    `bench --site <site> execute miyano_hrm.patches.v1_0.disable_converted_scripts.execute`.
    Từ 10/12/2026 bước thứ hai không còn bắt buộc: `after_install` (`hr_customizations.after_install`) đã gọi
    `disable_converted_scripts.execute()`. Chạy lại vô hại. Bước thứ nhất (`move_miyano_modules`) vẫn phải chạy tay.
    Nếu `miyano_hrm` đã có sẵn trên production trước khi bản này lên, `migrate` chạy hai patch như bình thường.
  - `develop` giờ chứa code chuyển từ module `Miyano HR` của `miyano_erp`. Nhánh tách của `miyano_erp`, nơi gỡ phần code
    đó, chưa push và chưa merge. Nếu production nhận `develop` của `miyano_hrm` mà `miyano_erp` vẫn là bản cũ, các hook
    chấm công, lịch tháng, hợp đồng lao động sẽ chạy hai lần. Hai repo phải lên cùng một lần `migrate`.
  - Code trên `develop` nhắm `hrms` gốc `v15.64.12`. Production còn chạy fork `mvl26/hrms`, nên phần Miyano sẽ chạy hai
    lần cùng fork, cho tới khi đổi sang `hrms` gốc (giai đoạn 2, spec mục 5.7).
- **Đo trên `miyano2` ngày 10/12/2026:** `miyano_erp` của bench2 đang ở `develop` (`16564d7`), chưa sang nhánh tách, nên
  `miyano2` đang ở đúng trạng thái lệch này. `frappe.get_hooks` cho thấy hook của cả hai app. Hậu quả thật của từng chỗ:

  | Chỗ | Chạy mấy lần | Hậu quả |
  |---|---|---|
  | Employment Contract `validate` (`kiem_tra_va_trang_thai`) | 2 | Cùng một hàm, chỉ kiểm và đặt `status`. Kết quả như chạy 1 lần |
  | Employment Contract `on_update` (`cap_nhat_ho_so_nhan_vien`) | 2 | Ghi `contract_end_date` của Employee hai lần, cùng giá trị, `update_modified=False`. Thừa một câu `UPDATE` |
  | Attendance Request `validate` (người duyệt) | 2 | `miyano_erp` áp luật người duyệt cố định, `miyano_hrm` áp luật quản lý trực tiếp rồi lại luật cố định. Giá trị cuối như nhau theo cả hai thứ tự cài |
  | Cron `5 7 * * *` nhắc hết hạn HĐLĐ | 1 | Hai hàm cùng tên ngắn `hop_dong_lao_dong.trang_thai_va_nhac_het_han`, nên chỉ có **một** Scheduled Job Type. Không gửi trùng email. Nhưng mỗi lần `migrate`, `sync_jobs` xoá rồi tạo lại bản ghi đó (trỏ sang app được đồng bộ sau), nên mất lịch sử Scheduled Job Log |
  | API `mg_lich_thang` | 1 | `override_whitelisted_methods` lấy bản của app nạp sau. Hai bản cùng code |
  | `doctype_js` Travel Request, `doctype_list_js` Expense Claim | 2 | Hai file JS giống hệt nhau được nạp cả hai. Nút trên form không nhân đôi (Frappe bỏ nút trùng nhãn), nhưng `refresh` gọi thêm 2 truy vấn. JS danh sách chỉ chèn CSS một lần |
  Không chỗ nào làm sai số liệu hay gửi trùng email; tốn thêm truy vấn và mất lịch sử job khi migrate. Test
  `test_single_owner.test_doc_events_not_duplicated` bắt được tình trạng này (đỏ trên `miyano2` lúc này).
  **Cập nhật bảng ngày 10/12/2026 (N17):** sau khi `develop` của `miyano_erp` gỡ hook (bảng đo lúc còn chạy đôi), mọi dòng
  trên còn một lần. Có thêm hai dòng về chủ bản ghi, cũng đã về một chủ:

  | Chỗ | Chủ trước | Chủ nay |
  |---|---|---|
  | DocType Employment Contract, module `Miyano HR` | `miyano_erp` | `miyano_hrm`, module `Miyano HRM` |
  | Custom Field, Property Setter, mẫu in, List View Settings, workspace, report "khoản tạm ứng" nhân sự | `miyano_erp` (`tuy_bien.json`, `du_lieu/`) | `miyano_hrm` (`hr_customizations`, `hr_workspaces`, `hr_reports`) |
- **Xử lý:** `miyano_erp` phải chạy bản `develop` tại commit chứa thay đổi 10/12 (N17) cùng `miyano_hrm` ở mọi nơi có
  code tách: bench2, bench tập dượt, production. Nhánh `feature/split-hrms-v15` của `miyano_erp` đã cũ (còn module
  `miyano_hr`), không dùng. Runbook (spec mục 5.7 bước 7, plan Task 20 Step 4) thêm bước kiểm: sau `migrate` không còn
  hook nào trỏ `miyano_erp.miyano_hr.`.
- **Đã làm ngày 10/12/2026, theo chọn của người dùng:** merge `feature/split-hrms-v15` vào `develop` của `miyano_erp`
  (commit `75259ce`, chưa push). Bench2 chạy `develop` đó. Sau `migrate`, `frappe.get_hooks` trên `miyano2` không còn hook
  nào trỏ `miyano_erp.miyano_hr.`; Employment Contract, Attendance Request, cron và `mg_lich_thang` mỗi cái chỉ còn bản
  của `miyano_hrm`. DocType Employment Contract lúc đó vẫn ở `miyano_erp` (module `Miyano HR`); đã chuyển sang `miyano_hrm` ngày 10/12/2026 (N17).
- **Rủi ro mới, do `develop` của cả hai repo giờ đều mang phần tách:** `develop` của `miyano_erp` không còn luật HĐLĐ,
  người duyệt, lịch tháng; luật đó chỉ còn ở `miyano_hrm`, còn Server Script tương ứng trên cloud sẽ bị patch
  `disable_converted_scripts` tắt. Vì vậy không phát hành `develop` của `miyano_erp` lên production riêng lẻ, hay khi `hrms`
  còn là fork: hai repo lên cùng một lần, theo runbook Task 20.
- **Trạng thái:** không phát hành `develop` của `miyano_hrm` lên production cho tới khi chạy đúng runbook Task 20.

### N17. Ghi nhận: chuyển nốt phần `hrms` còn lại của `miyano_erp` sang `miyano_hrm` (10/12/2026, spec mục 5.9)

- **Bối cảnh:** người dùng yêu cầu phần nào của `miyano_erp` phụ thuộc `hrms` thì chuyển hết sang `miyano_hrm`, gỡ khỏi
  `miyano_erp`, làm ngay, không chờ bản xuất 04/12. Plan: `docs/superpowers/plans/2026-12-10-chuyen-phan-hrms-con-lai.md`.
- **Đã chuyển sang `miyano_hrm`:**
  - DocType Employment Contract (JSON, controller) và role "HĐLĐ - Xem lương";
  - cấu hình nhân sự của `miyano_hr/du_lieu/tuy_bien.json` (trừ `Attendance Request-custom_approver`, đã là của fixtures
    `miyano_hrm`): Custom Field, Property Setter, List View Settings, mẫu in, mẫu in mặc định, khối HTML "Lịch tháng dạng
    lưới";
  - 4 Custom Field và 2 Property Setter của Employee, trước ở `miyano_core` (giải Q-T13-2 theo (a));
  - 11 workspace HR/Payroll/Tổng quan và 6 khối HTML của chúng;
  - Report "khoản tạm ứng".
  - Ở `miyano_erp` gỡ cả thư mục `miyano_hr/`, dòng `Miyano HR` của `modules.txt`, ba patch (`chuyen_doctype_tuy_bien`,
    `tat_script_cu`, `gieo_lan_dau`), các hook nhân sự trong `hooks.py`, 6 bản ghi Employee của `miyano_core`, 11
    workspace, 6 khối HTML và report trong `du_lieu/`.
- **Ở lại `miyano_erp`, Claude quyết định** (đều chỉ đọc `hrms` khi có, hoặc chỉ link tới Employee/Department của
  `erpnext`): RBAC `access/`; báo cáo `quyet_toan_tncn`; Report "Lịch hết hạn và thanh toán hợp đồng"; 3 tài khoản HR
  trên Company của `vietnam_accounting`; workspace "Home" và "Calendar"; precision `Employee.ctc`; các link Employee,
  Department của Daily Uniform 5S Check, Supply Notification, Phan He ERP. Lý do: chuyển chúng làm `miyano_erp` không
  chạy được khi thiếu `hrms`, mà `hrms` không phải là chủ của chúng. Quét ngày 10/12/2026 không thấy chỗ nào khác.
- **Claude quyết định: workspace gieo bằng code, không qua fixtures.** Đổi cơ chế so với Q5: Q5 chỉ định chủ là
  `miyano_hrm` và "qua fixtures" vì lúc đó giả định có bản xuất 04/12. Gieo như `miyano_erp` đang gieo: tạo cái còn
  thiếu, giữ chỉnh sửa của người dùng; workspace còn đúng bản gốc của app thì thay bằng bản site chính. Fixtures nhập
  lại theo `modified` của file, nên bản `hrms` mới hơn sẽ thắng.
- **Claude quyết định: đổi module `Miyano HR` thành `Miyano HRM` bằng `before_install`/`before_migrate`, không bằng patch.**
  `install-app` đánh dấu mọi patch là đã chạy (N15), nên patch không chạy trên site cài mới. Chạy lại an toàn.
  - Site đã có `miyano_erp` (`miyano2`; production nếu giai đoạn 1 đã cài): mọi bản ghi mang module `Miyano HR` đổi sang
    `Miyano HRM`, rồi xoá Module Def `Miyano HR`. DocType Employment Contract được giữ, không thành "mồ côi".
  - Production chưa có `miyano_erp`: Employment Contract là DocType tạo tay (`custom = 1`, module `HR`). Bước này bỏ
    `custom`, đặt module `Miyano HRM`, nên nó thành DocType chuẩn của `miyano_hrm`.
  - 6 bản ghi Employee đổi từ `Miyano Core` sang `Miyano HRM`, vì `uninstall-app` xoá Custom Field theo module.
- **Home và Calendar khi thiếu `miyano_hrm`:** hai workspace này ở lại `miyano_erp` nhưng dùng 5 khối HTML do `miyano_hrm`
  gieo (Home 4 khối chấm công, Calendar "Lịch tháng dạng lưới"). Site có `miyano_erp` mà không có `miyano_hrm` (CI của
  `miyano_erp`) thì:
  - `Workspace.get_custom_blocks` có `@handle_not_exist` (`frappe/desk/desktop.py`): một khối thiếu làm hàm trả `[]`;
  - trang vẫn mở, biểu đồ, lối tắt, thẻ vẫn hiện, nhưng người không phải Administrator mất **mọi** khối HTML trên
    workspace đó, không chỉ 5 khối thiếu. Administrator bỏ qua kiểm quyền;
  - Claude quyết định không sửa code `miyano_erp` để lọc khối thiếu: production luôn có `miyano_hrm`, còn lọc trong `_ghi`
    làm Home mất khối vĩnh viễn khi cài theo thứ tự của `miyano2`;
  - `test_workspace.py` của `miyano_erp` có hằng `KHOI_CUA_MIYANO_HRM`, bỏ 5 khối này khỏi kiểm tồn tại khi
    `miyano_hrm` chưa cài.
- **Số đã chuyển:** Custom Field 11 + 4 của Employee; Property Setter 25 + 2 của Employee; 11 workspace; 6 khối HTML;
  1 report.
- **Bản dịch:** `miyano_erp/translations/vi.csv` (nhãn của `hrms`) ở lại `miyano_erp`. Đó là chuỗi hiển thị, và
  `miyano_erp` cài sau nên bản dịch của nó đang thắng. Chuyển đi có thể đổi chữ người dùng thấy, nên Claude giữ nguyên.
- **Gieo một lần:** `seed_initial_data` (khối "Lịch tháng dạng lưới", mẫu in "HĐLĐ Miyano") chỉ chạy trong `after_install`.
  Site đã cài `miyano_hrm` từ trước không được `migrate` gieo hai bản ghi này. `miyano_erp` từng phủ đường nâng cấp bằng
  patch `gieo_lan_dau`. Production đã có sẵn cả hai bản ghi. Chỉ ghi lại, không sửa code.
- **Không gỡ app để quay lui:** Employment Contract nay là DocType chuẩn của `miyano_hrm`, nên
  `uninstall-app miyano_hrm` xoá bảng `tabEmployment Contract`. Quay lui là khôi phục bản sao lưu DB.
- **Phải lên cùng nhau:**
  - thay đổi `miyano_erp` nằm trên `develop`; thay đổi `miyano_hrm` chưa commit, sẽ nằm trên `feature/split-hrms-v15`;
  - đề xuất: commit `miyano_hrm` trên `feature/split-hrms-v15` rồi fast-forward `develop`, cùng lúc với commit
    `miyano_erp` `develop`. Cả hai cần người dùng cho phép;
  - nếu `develop` của `miyano_erp` đi cùng `develop` của `miyano_hrm` cũ, không app nào mang `employment_contract.json`:
    trên `miyano2`, `remove_orphan_doctypes` xoá bản ghi DocType Employment Contract (bảng còn); trên production đã cài
    `miyano_erp` cũ, module vẫn là `Miyano HR` nhưng DocType không nạp được; cấu hình HR không còn app nào gieo;
  - nhánh `feature/split-hrms-v15` của `miyano_erp` (`879554c`) đã cũ: còn `employment_contract.json`,
    `du_lieu/tuy_bien.json`, bốn hook `miyano_hr.setup.*` và `Miyano HR` trong `modules.txt`. Phát hành nó cùng
    `miyano_hrm` mới thì JSON DocType nằm ở hai app, module lật qua lại mỗi lần migrate, và Module Def cũ không xoá được.
    Bản `miyano_erp` để phát hành là `develop` tại commit chứa thay đổi này.
- **Rủi ro: đường `install-app` chưa chạy ở đâu.** Gồm `before_install` mới và chuỗi `after_install` mở rộng. Lý do:
  không được tạo site mới, CI chưa chạy vì chưa push. CI sẽ là lần chạy đầu.
- **Việc báo luồng 04/12:** nếu còn xuất cấu hình từ cloud thì danh sách loại phải bỏ mọi bản ghi đã chuyển ở trên (cả các
  Property Setter "code / hệ thống" mà `tuy_bien.json` có), nếu không một bản ghi có hai chủ (spec mục 5.1,
  `test_single_owner`). Kiểm kê cloud ghi Employment Contract là DocType tạo tay: bản xuất không được cố ghi đè DocType
  chuẩn bằng `custom = 1`.
- **Q-T13-2 giải theo (a):** hai trường `so_nguoi_phu_thuoc`, `ma_chinh_sach_bhxh` có ở `miyano_hrm`, bước tạo chúng trong
  `.github/workflows/ci.yml` đã gỡ.
- **Trên `miyano2`:** sau `migrate`, Module Def `Miyano HR` không còn; 15 Custom Field mang `Miyano HRM`; Employment
  Contract giữ 13 dòng.
- **Việc phải làm khi go-live:** `miyano_hrm` và `miyano_erp` lên production cùng một lần `migrate` (N15). Bước kiểm sau
  migrate (Employment Contract còn nguyên số dòng, không còn Module Def `Miyano HR`, không còn hook cũ) đã ghi ở plan
  09/12, Task 20 Step 4.
- **Trạng thái:** làm xong trên `miyano2`, chưa commit ở cả hai repo, chờ người dùng cho phép commit (mỗi repo một
  commit).
