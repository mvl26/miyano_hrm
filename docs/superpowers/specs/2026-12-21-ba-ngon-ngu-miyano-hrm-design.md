# Ba ngôn ngữ cho `miyano_hrm`: tiếng Anh, tiếng Việt, tiếng Nhật

Ngày 21/12/2026, nhánh `feat/i18n-tieng-anh-tieng-nhat` (v16). Người dùng chốt hướng làm trong hội thoại cùng ngày.

## 1. Hiện trạng trước thay đổi

- Ba commit đầu của nhánh (`4d91670`, `a4c0fd3`, `8dbcf9d`) đổi chuỗi gốc của app sang tiếng Anh. Giao diện
  tiếng Việt giữ qua `translations/vi.csv`, tiếng Nhật nằm ở `locale/ja.po`.
- `locale/main.pot` có 1102 mục, trong đó 421 mục thêm tay. `bench generate-pot-file` chỉ sinh lại được 681 mục, nên
  lần sinh sau sẽ làm mất chuỗi.
- Chưa có test cho `ja.po`, `en.csv`, cũng chưa có test cho việc trích chuỗi.
- `hrms` 16.60.3, `erpnext` và `frappe` v16 không có `ja.po`. Người xem tiếng Nhật thấy nhãn `hrms` bằng tiếng Anh
  (độ phủ khoảng 3%).
- Repo `erp_ai` làm cùng việc theo cách khác: chuỗi gốc tiếng Việt, ba file `.po`, `main.pot` sinh lại được, có
  test. Riêng tiếng Nhật của nhãn lõi được gieo thành bản ghi Translation (CHG-024 của repo đó).

## 2. Quyết định

**D1. Chuỗi gốc là tiếng Anh**, như `frappe` và `hrms`.
- Tiếng Việt lấy từ `translations/vi.csv`.
- Một số chuỗi gốc tiếng Việt còn nằm trong dữ liệu gieo (khối HTML, tiêu đề workspace). Tiếng Anh của chúng lấy từ
  `translations/en.csv`.

**D2. Tiếng Việt và tiếng Anh vẫn để ở CSV, không chuyển sang `.po`.**
- `vi.csv` có vài trăm dòng dịch đè chuỗi của `hrms`, `erpnext`, `frappe`. Các chuỗi này không nằm trong `main.pot`
  của app, nên `update-po-files` sẽ đánh dấu obsolete rồi bỏ.
- Frappe nạp CSV của từng app trước `.mo` của app đó, nên CSV vẫn có hiệu lực.
- Ngữ cảnh ghi ở cột thứ ba. Frappe tra khoá `chuỗi:ngữ cảnh` trước, rồi mới tra khoá không ngữ cảnh.

**D3. `main.pot` phải sinh lại được, không thêm mục bằng tay.**
- `babel_extractors.csv` ở gốc repo chỉ định bộ trích trong `miyano_hrm/gettext_extractors.py` cho:
  - `seed_data`: workspace, khối HTML, tuỳ biến, bản ghi gieo;
  - `fixtures/property_setter.json`;
  - Page, Print Format, Number Card và `modules.txt`;
  - các dòng có ngữ cảnh của `vi.csv`.
- Tiêu đề workspace được trích theo chữ mà Desk đem dịch. `blocks/header.js` dịch `innerText` sau khi escape như
  `frappe.utils.escape_html`, nên chữ trích ra là chữ đã escape, không phải nguyên đoạn HTML.
- Chuỗi trong mã được vá (`core_patches.PATCHED_CODE_MESSAGES`) và cấu hình lương MVL (`setup_mvl.py`) được đánh dấu
  bằng `N_()`.

**D4. `locale/ja.po` dịch mọi chuỗi mà app đánh dấu.**
- Bao gồm cả chuỗi `hrms` mà app gieo lại, ví dụ nhãn của workspace HR.
- Mỗi mục có ghi chú `# trang-thai:`. `may-dich` là bản máy dịch chưa người duyệt, `tm-v15` lấy từ bản dịch cũ.

**D5. Tiếng Nhật của chuỗi `hrms` gốc được gieo một lần thành bản ghi Translation (phương án (a)).**
- Nguồn: `miyano_hrm/seed_data/core_translations_ja.csv`, hai cột `source,translation`, mỗi chuỗi gốc một dòng.
- Phạm vi: chuỗi trong `hrms/locale/main.pot` không ngữ cảnh, không số nhiều, không HTML, trừ những chuỗi app đã
  đánh dấu. Mỗi chuỗi chỉ có một chủ: chuỗi đã ở `ja.po` thì không có trong file gieo.
- Gieo bằng `miyano_hrm.miyano_hrm.core_translations.seed_core_translations`:
  - site đã có app nhận qua patch `miyano_hrm.patches.v16.seed_core_ja_translations`;
  - site mới nhận qua `after_install`, vì `install-app` đánh dấu mọi patch là đã chạy.
- Bản ghi thuộc về site. Người dùng sửa được trên Desk (Translation).
  - Lần gieo sau chỉ thêm chuỗi chưa có bản ghi tiếng Nhật. Không ghi đè, không xoá.
  - Chuỗi đã có bản ghi tiếng Nhật (do `erp_ai` gieo hay do người tạo) giữ nguyên bản đó.
- Không gieo gì khi site chưa có Language `ja`.
- Hệ quả:
  - Với người xem tiếng Nhật, bản ghi Translation thắng mọi file dịch đối với khoá không ngữ cảnh.
  - Sửa file gieo không làm đổi site đã gieo. Muốn thêm chuỗi mới thì viết patch mới gọi lại hàm gieo (hàm chỉ thêm
    chuỗi còn thiếu). Sửa bản đã gieo thì sửa trên site.

**D6. Người xem tiếng Việt thấy gì khác.**
- 30 nhãn trước đây hiện tiếng Anh cả với người dùng `vi` nay có tiếng Việt trong `vi.csv`:
  - tên DocType: Attendance Correction Log, Employment Contract, Expense Invoice, Work Calendar Day, Work Calendar
    Settings;
  - trường của Expense Invoice, Attendance Code;
  - nhãn workspace `hrms` mà app gieo;
  - tháng Jun, Jul của Bảng Công Tháng.
- Nút "Generate Holiday List" ở Work Calendar Settings trở lại nhãn cũ "Sinh Holiday List" (dòng có ngữ cảnh).
- Khối "Attendance" (D9): ô chọn tháng thành hai ô "Tháng 1"… và năm; sheet Excel tên "Bảng chấm công", tệp
  "Bảng_chấm_công_<tháng>-<năm>.xlsx" (trước là "Bang Cham Cong", "Bang_Cham_Cong_…").
- Ngoài các mục trên, giao diện tiếng Việt giữ như trước khi đổi chuỗi gốc.

**D8. Mẫu in dịch theo ngôn ngữ chọn ở màn in, mặc định vẫn tiếng Việt** (ngày 22/12/2026).
- 12 mẫu app sở hữu: 4 mẫu chuẩn (`*/print_format/*/*.json`) và 8 mẫu gieo trong `seed_data/hr_customizations.json`.
  Từ ngày 30/12/2026 là 13 mẫu: thêm mẫu chuẩn "Giấy đề nghị thanh toán".
- Chuỗi gốc của mẫu in **giữ tiếng Việt**, khác D1. Mẫu in là giấy tờ tiếng Việt, và bản in tiếng Việt phải giống
  hệt trước. Mọi chữ người đọc thấy đi qua `_()` của Jinja. Câu có giá trị chèn viết `_("... {0}").format(x)`.
  Chuỗi dùng làm khoá (tên thành phần lương, giá trị so sánh) giữ nguyên.
- Giá trị Select có bản dịch được bọc `_()` khi in: Mã công (`code_name`), Loại lương, Loại hợp đồng.
- Cả 12 mẫu đặt `default_print_language = vi`. Màn in, tải PDF và email thông báo lấy ngôn ngữ này. Hai mẫu trước để
  `en` ("Mẫu in lương", "Giấy đi đường ( quản lý tạo cho nhân viên)") chuyển sang `vi`.
- `frappe.get_print` gọi thẳng thì in theo ngôn ngữ của người đang chạy. Vì vậy email phiếu lương
  (`MiyanoSalarySlip.deliver_email`) in theo `default_print_language` của mẫu in mặc định. Nếu không, HR đặt `en`
  sẽ gửi phiếu lương tiếng Anh cho nhân viên.
- Site đã cài app: 4 mẫu chuẩn được `migrate` đồng bộ lại (đã nâng `modified`). 8 mẫu gieo được patch
  `translate_print_formats` thay, chỉ khi bản trên site còn đúng bản gốc (so mã băm). Mẫu đã sửa trên site thì giữ
  nguyên và in cảnh báo.
- Bản dịch tiếng Anh nằm ở `en.csv`, tiếng Nhật ở `ja.po` (`may-dich`). Ký hiệu mã công (`Ô`, `Cô`, `KH`…) in nguyên ở
  mọi ngôn ngữ.

**D9. Chữ code sinh lúc chạy theo ngôn ngữ người xem** (ngày 22/12/2026, theo kiểm toán bản dịch cùng ngày).
- Giá trị Select chèn vào câu hay cột report thì dịch lúc hiện: `frappe.bold(_(status))`, `_(r.status)`, `__(x.status)`.
  Phần tính toán vẫn so với giá trị gốc tiếng Anh, chỉ bản trả cho người xem là bản dịch (report Employee Working
  Hours dịch cột Status ở bước trả về).
- **Tên bản ghi giữ nguyên trong câu hướng dẫn** (Leave Type, Attendance Code, Salary Structure…): người dùng phải tìm
  đúng tên đó ở ô Link, mà ô Link chưa hiện tên đã dịch. Ở chỗ chỉ để xem (khối HTML của workspace) thì dịch.
- Hằng đưa vào `_()` bằng biến phải đánh dấu `N_()` để vào `main.pot`: cảnh báo của Attendance Request, tên ngày lễ
  `setup_vn_holiday.SOLAR_LABELS` và `MAKE_UP_LABELS` (chuỗi gốc tiếng Việt, tiếng Anh ở `en.csv`).
- Không viết chuỗi thẳng bên trong `_()` nếu nó không phải chữ hiển thị: `_(row["status"])` làm bộ trích lấy `status`
  làm msgid. Gán ra biến trước.
- Câu có số viết một chuỗi có chỗ trống (`_("Week {0}")`), không ghép `_("Week") + số`.
- `miyano_erp` cài sau nên dòng không ngữ cảnh của nó thắng. Chỗ nó dịch sai cho nhãn của app này thì thêm dòng có
  ngữ cảnh ở `vi.csv` / `en.csv` (thắng ở nhãn trường và giá trị Select trên form): `Seller Address` (Expense
  Invoice), `Hết hạn` (Employment Contract), `Left` (Employee). Badge ở list không truyền ngữ cảnh: chuỗi chỉ HR dùng
  thì sửa bằng bản ghi `Translation` (D10), chuỗi app khác cũng dùng thì phải sửa ở `miyano_erp`.
- Khối HTML của workspace bọc giá trị dữ liệu bằng `__()` (trạng thái tạm ứng, loại nghỉ, ca, tên DocType, tên ngày
  lễ, Check-in/Check-out). Site đã cài nhận script mới qua patch `translate_html_blocks` (so mã băm bản gốc như cũ).
- Khối "Attendance" chọn tháng bằng hai ô tháng, năm (người dùng báo 22/12/2026). Ô cũ `type="month"` do trình duyệt
  vẽ theo ngôn ngữ của trình duyệt, `__()` không với tới. Tên tháng dùng `__("January", null, "HR Workspace Block")`…
  như khối "Biểu đồ chấm công của tôi"; ô ẩn `monthPicker` vẫn giữ "YYYY-MM". Tên sheet, tên tệp Excel dịch qua
  `__("Attendance Sheet")`. Site đã có khối nhận HTML và script mới qua patch `attendance_block_month_select` (so mã
  băm từng phần); script mới vẫn chạy với HTML cũ.
- Người xem tiếng Việt thấy khác: trạng thái chấm công trong thông báo, cảnh báo của Attendance Request và cột Status
  của hai report chuyển từ chữ Anh sang chữ Việt; lịch chấm công và lịch nghỉ gọi ngày lễ là "Nghỉ lễ" thay vì "Ngày
  nghỉ" (trước đây trùng chữ với ngày nghỉ tuần).

**D10. Bảng thuật ngữ HR và chuỗi chỉ HR dùng** (ngày 22/12/2026, người dùng chốt áp bảng phân loại thuật ngữ cho
`miyano_hrm` và `hrms`, không sửa `erpnext`, `miyano_erp`).
- Bảng thuật ngữ ở `docs/thuat-ngu-hr.csv`, cột `term, category, vi, ja, note`:
  - `giu-nguyen`: thuật ngữ kỹ thuật, tên riêng, viết tắt (DocType, API, Webhook, Server Script, ERPNext, KRA, PWA,
    MVL…) để nguyên trong cả ba ngôn ngữ;
  - `dich`: thuật ngữ Frappe người dùng hay gặp (Workspace, Custom Field, Web Form, Naming Series…), cùng chữ với bảng
    phiên dịch `miyano_erp` / `erp_ai` dùng;
  - `bat-buoc`: thuật ngữ nghiệp vụ HR. Tiếng Nhật lấy chữ của `ja.csv` của `miyano_erp` làm chuẩn, trừ chỗ ghi ở
    cột `note` (ví dụ HR là 人事).
  - Giữa câu tiếng Việt viết thường; tên tiếng Việt chỉ hoa chữ đầu, trừ tên riêng có trong bảng ("Bảng Công Tháng").
    Tiếng Nhật không có khoảng trắng giữa chữ Latin và chữ Nhật ("PWA通知").
- **Chuỗi chỉ HR dùng**: có trong `main.pot` của `hrms` hay `miyano_hrm`, không có trong `main.pot` của app nào khác
  đã cài. Ở những chuỗi này bản dịch của `miyano_hrm` phải là bản người đọc thấy, kể cả khi `miyano_erp` (cài sau)
  dịch khác. `hr_translations.own_hr_translations` (patch `own_hr_translations`, và `after_install`) ghi bản ghi
  `Translation` cho chuỗi đang hiện khác bản của `miyano_hrm`:
  - chưa có bản ghi: thêm;
  - bản ghi gieo hàng loạt (cùng mốc tạo với bản ghi khác) mà chưa ai sửa (`modified` bằng `creation`): thay chữ, giữ
    `modified`;
  - bản ghi người thêm hay đã sửa: giữ.
- Chuỗi app khác cũng dùng thì không đụng. Chuỗi `hrms` nằm trong file gieo tiếng Nhật mà app khác cũng hiện và đã
  dịch sang tiếng Nhật thì `miyano_hrm` nhường: không gieo, và gỡ bản ghi đã gieo nếu nó đang che bản của app đó mà
  chưa ai sửa ("Row {0}: {1}", "submitted", "Reports To"…). Site không có app nào dịch chuỗi đó (CI) vẫn gieo.
- Đợt đầu đổi khoảng 90 bản dịch: tên DocType theo bảng (Offer Term 内定条件, Leave Policy "Chính sách nghỉ phép",
  Interview "Phỏng vấn"…), 50 chuỗi `miyano_erp` đè (chọn chữ `miyano_erp` khi đúng, giữ chữ `miyano_hrm` khi
  `miyano_erp` sai), tên tháng "Tháng 1"–"Tháng 12", tên tiếng Việt viết thường.
- Bản dịch dòng `vi.csv` trùng `hrms` nhưng phải giữ vì `miyano_erp` dịch khác: liệt kê ở
  `test_vn_translations.NEEDED_OVER_LATER_APPS`.
- **Tiếng Nhật của chuỗi chỉ HR dùng lấy đúng chữ của `miyano_erp`** (người dùng chốt 22/12/2026): đổi 1.090 dòng của
  file gieo theo `ja` của `miyano_erp`, trừ chỗ chữ đó trái bảng thuật ngữ (HR, KRA, Payroll Correction, ba câu
  còn chữ "Web Form" / "Naming Series" thì theo câu của `miyano_erp` nhưng thay thuật ngữ). Ngoại lệ liệt kê ở
  `test_hr_glossary.JAPANESE_NOT_FROM_MIYANO_ERP`. Site đã chạy `own_hr_translations` nhận qua patch
  `japanese_follows_miyano_erp`.
- **"Train" là phương tiện đi lại** (người dùng chốt 22/12/2026, `miyano_erp` giữ 列車). Frappe dịch không theo ngữ
  cảnh, mà "Train" vừa là lựa chọn `mode_of_travel` của Travel Itinerary vừa là nhãn thẻ đào tạo trên workspace
  "Employee Lifecycle", "Performance". Bản dịch "Train" → 研修 / Đào tạo làm Travel Request hiện "đào tạo". Thẻ đổi
  nhãn thành "Training" như `hrms` gốc (vi Đào tạo, ja 研修); "Train" về Tàu (`hrms`) / 列車 (file gieo). Site đã
  gieo workspace nhận qua patch `training_card_label`, patch này cũng thay bản ghi ja "Train" → 研修 đã gieo.

**D7. Ngoài phạm vi:**
- Tiếng Nhật của nhãn `frappe` và `erpnext`: `erp_ai` đã gieo 966 nhãn lõi.
- Thuật ngữ Frappe trong chuỗi app khác cũng dùng (Workspace, Custom Field, Material Request…): sửa ở `miyano_erp` và
  `erp_ai` (D10).
- Chuyển `vi.csv` sang `.po` (lý do ở D2).
- Nhánh `version-15`.

## 3. Bảo trì

- **Thêm hoặc đổi chuỗi trong code hay dữ liệu gieo:**
  1. Bọc chuỗi bằng `_()`, `__()` hoặc `N_()`.
  2. Chạy `bench generate-pot-file --app miyano_hrm`.
  3. Chạy `bench update-po-files --app miyano_hrm --locale ja`, rồi dịch các mục trống của `ja.po` và ghi
     `# trang-thai`.
  4. Chuỗi gốc tiếng Anh chưa có tiếng Việt ở `frappe`, `erpnext`, `hrms`: thêm dòng vào `vi.csv`.
  5. Chuỗi gốc tiếng Việt: thêm dòng vào `en.csv`.
- **Nâng `hrms`:**
  1. Chạy `test_every_hrms_string_has_japanese`, thêm vào file gieo các chuỗi còn thiếu.
  2. Viết patch mới gọi `seed_core_translations`.
- **Thêm bộ trích:** thêm dòng vào `babel_extractors.csv` kèm test trong `TestSeedExtractors`.
- **Đổi bảng thuật ngữ hay bản dịch của chuỗi chỉ HR dùng:**
  1. Sửa `docs/thuat-ngu-hr.csv`, rồi sửa bản dịch trong `vi.csv`, `en.csv`, `ja.po` hay file gieo cho tới khi
     `test_hr_glossary` xanh.
  2. Viết patch mới gọi `own_hr_translations`. Bản ghi của lượt trước chưa ai sửa sẽ được thay.

## 4. Test

`miyano_hrm/tests/test_translations.py`:

| Nhóm test | Kiểm gì |
|---|---|
| `TestLocaleFiles` | `main.pot` trùng đúng với cái `generate_pot` sinh ra; mọi chuỗi có tiếng Nhật; `ja.po` không có mục fuzzy hay obsolete; chuỗi gốc tiếng Việt có tiếng Anh; chuỗi gốc tiếng Anh có tiếng Việt; placeholder giữ nguyên ở mọi file |
| `TestPatchedCodeMessages` | Chuỗi trong bản vá lõi nằm trong `PATCHED_CODE_MESSAGES` |
| `TestSeedExtractors` | Từng bộ trích trên dữ liệu mẫu |
| `TestCoreJapaneseFile` | File gieo: mỗi chuỗi một dòng, đều là chuỗi `hrms`, không trùng chủ với `ja.po`, phủ hết chuỗi `hrms` |
| `TestCoreJapaneseSeed` | Gieo thêm chuỗi còn thiếu, người xem tiếng Nhật thấy bản dịch, bản người đã sửa được giữ, gieo lần hai không thêm gì |
| `TestReaderLanguage` | Người xem `vi`, `ja`, `en` thấy đúng chữ, kể cả chuỗi có ngữ cảnh |
| `TestPrintFormatTranslations` | 12 mẫu in không còn chữ tĩnh ngoài `_()`, không che `_` bằng `{% set _ %}`, đều để `default_print_language = vi` |
| `TestPrintFormatReaderLanguage` | Bảng Công Tháng in `vi` giữ chữ gốc; in `ja`, `en` không còn chữ Việt (trừ ký hiệu mã công) |
| `TestTranslatePrintFormatsPatch` | Patch thay mẫu gieo còn nguyên gốc, giữ mẫu đã sửa; mã băm bản gốc đúng |
| `TestScriptsTranslateWhatTheyShow` | JS của app và script khối HTML không đưa chữ hay giá trị ra màn hình mà không qua `__()`; chuỗi gốc trong `_()` / `__()` của code là tiếng Anh (trừ tên bản ghi đánh dấu `N_()`) |

Test in khác (`test_packaging`, `test_salary_slip_gross`, `test_business_trip`, `test_monthly_attendance_sheet`) in qua
`vn_test_utils.print_like_print_view`, tức theo ngôn ngữ in của mẫu như màn in. `test_salary_slip_email` kiểm phiếu
lương trong email vẫn tiếng Việt khi người gửi đặt `en`.

`miyano_hrm/tests/test_hr_glossary.py` (D10): bảng thuật ngữ đủ cột; tên DocType, Report, Page chỉ HR dùng chứa đúng
chữ của bảng (khớp cụm dài trước), tên tiếng Việt viết thường, tên tiếng Nhật không có khoảng trắng giữa hai hệ chữ;
mọi chuỗi chỉ HR dùng giữ thuật ngữ `giu-nguyen` và dịch thuật ngữ `dich`; mọi chuỗi chỉ HR dùng hiện bản của
`miyano_hrm`; bản ghi người thêm hay sửa được giữ, bản ghi gieo chưa ai sửa được thay, chuỗi app khác dùng không bị đụng;
trên site có `miyano_erp`, tiếng Nhật chỉ HR dùng trùng chữ `miyano_erp` trừ ngoại lệ đã liệt kê.

`miyano_hrm/tests/test_runtime_text_language.py` (D9): cảnh báo và thông báo của Attendance Request, lỗi mã công, thông
báo gửi phiếu lương, nhãn tuần, dòng MST của tiêu đề Excel, trạng thái nhân viên trong bộ chọn, tên ngày lễ. Report
"Employees working on a holiday", lịch nghỉ (`test_holiday_list_readers`) và Employee Working Hours kiểm cột Status
và tên ngày lễ theo ngôn ngữ người xem. `vn_test_utils.use_reader_language` đặt ngôn ngữ đọc cho test.

## 5. Triển khai lên một site

1. Kéo code, rồi chạy `bench build --app miyano_hrm` để dựng `.mo` trong `sites/assets/locale/<lang>/LC_MESSAGES/`.
   Chỉ dựng `.mo` thì dùng `bench compile-po-to-mo --app miyano_hrm`.
2. Chạy `bench --site <site> migrate`. Lệnh này chạy các patch `english_field_labels`, `translate_html_blocks`,
   `translate_print_formats`, `translate_html_block_values`, `seed_core_ja_translations`, `own_hr_translations`,
   `japanese_follows_miyano_erp`, `training_card_label` và `attendance_block_month_select`, và
   đồng bộ lại 4 mẫu in chuẩn. Patch
   `translate_print_formats` in tên mẫu gieo nào đã bị sửa trên site mà nó không thay.
3. Chạy `bench --site <site> clear-cache`.
4. Chạy `sudo supervisorctl restart all`.
5. **Kiểm ngôn ngữ của người dùng trước khi phát hành.**
   - Từ bản này, người dùng đặt ngôn ngữ `en` sẽ thấy tiếng Anh. Trước đây họ thấy tiếng Việt vì chuỗi gốc là tiếng
     Việt.
   - Ngày 21/12/2026, trên site `miyano` có 15/18 người dùng hệ thống đặt `en`.
   - Đặt lại `User.language` hoặc ngôn ngữ mặc định trong System Settings là việc của người dùng quyết định, không
     có patch nào làm thay.
6. Kiểm bằng mắt: một người dùng `vi`, một `en`, một `ja` mở Bảng Công Tháng, workspace HR và một Salary Slip.

## 6. File liên quan

- `babel_extractors.csv`, `miyano_hrm/gettext_extractors.py`
- `miyano_hrm/locale/main.pot`, `miyano_hrm/locale/ja.po`
- `miyano_hrm/translations/vi.csv`, `miyano_hrm/translations/en.csv`
- `miyano_hrm/miyano_hrm/core_translations.py`, `miyano_hrm/miyano_hrm/seed_data/core_translations_ja.csv`
- `miyano_hrm/patches/v16/seed_core_ja_translations.py`, `miyano_hrm/patches/v16/translate_print_formats.py`
- `miyano_hrm/overrides/salary_slip.py` (`slip_print_language`), `miyano_hrm/tests/vn_test_utils.py`
  (`print_like_print_view`)
- `docs/thuat-ngu-hr.csv`, `miyano_hrm/miyano_hrm/hr_translations.py`, `miyano_hrm/patches/v16/own_hr_translations.py`,
  `miyano_hrm/patches/v16/japanese_follows_miyano_erp.py`, `miyano_hrm/patches/v16/training_card_label.py`,
  `miyano_hrm/patches/v16/attendance_block_month_select.py`
- `miyano_hrm/tests/test_translations.py`, `miyano_hrm/tests/test_runtime_text_language.py`,
  `miyano_hrm/tests/test_hr_glossary.py`, `miyano_hrm/tests/test_vn_translations.py`
