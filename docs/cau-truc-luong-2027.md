# Cấu trúc lương 2027: thay đổi so với hiện tại

Ngày lập: 17/12/2026. **Đã chốt: áp dụng GROSS từ kỳ 01/2027, tính theo file Excel.** Code đã viết và chạy thử lại tháng 11/2026 (mục 6, 7), commit vào `develop` ngày 18/12/2026. Ngày 18/12/2026 đã migrate lên site `miyano`; production chưa có.

**Nguồn**

- **Excel** `Bang luong 11 - FN.xlsx`: ba sheet hiện `Salary 12.2026`, `Salary 1.2026`, `Salary 1.2026 (2)`, 15 người, có công thức. Đây là nguồn chính.
- **Ảnh** "Bảng lương dự kiến năm 2027" của một nhân viên toàn thời gian (STT 3), đủ 12 tháng.
- Cấu trúc NET: code `miyano_payroll` trên `develop` (`236e544`) và bảng lương tháng 11/2026 của kế toán.

Chưa có mẫu GROSS cho thử việc, khoán, chuyên gia. Báo cáo gọi nhân viên theo STT, không ghi tên.

## Kết luận

1. **Lương chuyển từ NET sang GROSS từ kỳ 01/2027.** BHXH 10,5% và thuế TNCN trừ vào lương, công ty không nộp thay nữa.
2. **Chạy lại tháng 11/2026 theo mẫu: không ai nhận ít hơn.** Tổng thực lĩnh tăng 227.250, từng người tăng 0 đến 74.750. Chi phí công ty tăng 183.816. Chi tiết ở mục 7.
3. **Phần mềm khớp thực lĩnh cả 45 dòng của file mẫu.** STT 12 ở sheet `Salary 12.2026` chỉ khác cách trình bày (mục 2).
4. **Đã thêm 13 Salary Component và 2 cấu trúc mới.** Không sửa hay đổi tên component và cấu trúc NET, nên phiếu các kỳ trước không đổi số.
5. **Còn việc phải làm trước kỳ 01/2027** (mục 9) và sáu câu cần HR, kế toán trả lời (mục 8).

## 1. Thay đổi từng khoản

| Khoản | Hiện tại (NET) | Cấu trúc mới (GROSS) | Mức đổi |
|---|---|---|---|
| Lương tháng | Theo công / công chuẩn | Như cũ, ngày lễ hưởng nguyên lương | Không đổi |
| Phụ cấp ăn trưa | 50.000 × số buổi ăn | 50.000 × số công, hoặc **khoán 1.000.000/tháng** | Đổi một phần |
| Hỗ trợ điện thoại | HR nhập, **chịu thuế** | HR nhập, **miễn thuế** | Đổi mức tiền và thuế |
| Hỗ trợ xăng xe | HR nhập, chịu thuế | Như cũ, chịu thuế | Đổi mức tiền |
| **Thưởng chuyên cần** | Không có | 30.000 × số ngày chuyên cần, chịu thuế | **Mới** |
| **Trang phục** | Không có | 400.000/tháng cho 5 người lương từ 20 triệu, miễn thuế | **Mới** |
| **Trực lãnh đạo / hotline** | Không có | 200.000 × số ngày trực, chịu thuế (hiện một người, 8 ngày) | **Mới** |
| **Phụ cấp BH cho người đã nghỉ hưu** | Không có | 21,5% lương BH, trả vào lương (STT 12) | **Mới** |
| Thưởng KPI | HR nhập, chịu thuế | Như cũ; người lao động tự chịu thuế trên khoản này | Không đổi component |
| Thưởng Lễ/Tết | Có cột | Excel không có cột | Cần hỏi |
| BHXH người lao động 10,5% | Công ty nộp thay | **Trừ vào lương** | **Đổi bản chất** |
| Thuế TNCN | Công ty nộp thay, có quy đổi NET → gross | **Trừ vào lương**, không quy đổi | **Đổi bản chất** |
| Bán thời gian | Nhập lương net, hệ thống quy đổi /0,9 hoặc /0,8 | Nhập lương **gross**, trừ thật 10% hoặc 20%; loại "CK" không trừ thuế | **Đổi bản chất** |
| Giảm trừ gia cảnh | 15,5 triệu bản thân, 6,2 triệu/người phụ thuộc | Như cũ | Không đổi |
| Biểu thuế | 5 bậc | 5 bậc | Không đổi |
| Ăn trưa miễn thuế | Miễn toàn bộ, không có trần | Ảnh ghi trần **1,2 triệu/tháng**; công thức Excel chưa có trần | Thêm trần |

## 2. Công thức GROSS

```
A  Tổng thu nhập   = Lương thực tế + Ăn trưa + Trang phục + Điện thoại + Xăng xe
                     + KPI + Chuyên cần + Trực + Phụ cấp BH (người nghỉ hưu)
   TN miễn thuế    = Ăn trưa + Trang phục + Điện thoại
   TN chịu thuế    = A − TN miễn thuế
B  BH người LĐ     = Lương đóng BHXH × (8% BHXH + 1,5% BHYT + 1% BHTN)
   TN tính thuế    = TN chịu thuế − B − Giảm trừ gia cảnh   (âm thì = 0; loại "CK" = 0)
C  Thuế TNCN       = biểu 5 bậc; bán thời gian 10%, không cư trú 20%
D  Thực lĩnh       = A − B − C
   BH công ty      = Lương đóng BHXH × (17,5% BHXH + 3% BHYT + 1% BHTN);  KPCĐ = 2%
```

Phần mềm tính lại 45 dòng (15 người × 3 sheet) ra đúng thực lĩnh của Excel. Riêng STT 12 ở sheet `Salary 12.2026`: Excel cộng 1.247.000 (phần BH công ty) thẳng vào thực lĩnh, không đưa vào tổng thu nhập và thu nhập chịu thuế. Phần mềm ghi khoản này thành một dòng thu nhập chịu thuế, nên tổng thu nhập là 9.237.000 thay vì 7.990.000. Thực lĩnh bằng nhau vì người này chưa tới mức phải nộp thuế.

## 3. Số liệu nhân viên mẫu

Lương 12.000.000, lương BHXH 12.000.000, không có người phụ thuộc. Đơn vị: nghìn đồng.

| Tháng | Ngày đi làm | Lễ | Ăn trưa | Chuyên cần | Gross (A) | BHXH (B) | Thực nhận (D) | Net 2026 | Chênh lệch |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 20 | 1 | 1.000 | 600 | 14.250 | 1.260 | 12.990 | 13.000 | **−10** |
| 2 | 15 | 5 | 750 | 450 | 13.850 | 1.260 | 12.590 | 12.750 | **−160** |
| 3 | 23 | 0 | 1.150 | 690 | 14.490 | 1.260 | 13.230 | 13.150 | 80 |
| 4 | 20 | 2 | 1.000 | 600 | 14.250 | 1.260 | 12.990 | 13.000 | **−10** |
| 5 | 20 | 1 | 1.000 | 600 | 14.250 | 1.260 | 12.990 | 13.000 | **−10** |
| 6 | 22 | 0 | 1.100 | 660 | 14.410 | 1.260 | 13.150 | 13.100 | 50 |
| 7 | 21 | 1 | 1.050 | 630 | 14.330 | 1.260 | 13.070 | 13.050 | 20 |
| 8 | 22 | 0 | 1.100 | 660 | 14.410 | 1.260 | 13.150 | 13.100 | 50 |
| 9 | 20 | 2 | 1.000 | 600 | 14.250 | 1.260 | 12.990 | 13.000 | **−10** |
| 10 | 21 | 0 | 1.050 | 630 | 14.330 | 1.260 | 13.070 | 13.050 | 20 |
| 11 | 21 | 1 | 1.050 | 630 | 14.330 | 1.260 | 13.070 | 13.050 | 20 |
| 12 | 23 | 0 | 1.150 | 690 | 14.490 | 1.260 | 13.230 | 13.150 | 80 |
| **Năm** | **248** | **13** | **12.400** | **7.440** | **171.640** | **15.120** | **156.520** | **156.400** | **120** |

Tháng nào cũng có thêm lương 12.000 và điện thoại, xăng xe 650.

**Chi phí công ty gần như không đổi.** Nếu BHXH phần công ty vẫn 21,5% và KPCĐ vẫn 2% (ảnh không có hai dòng này), chi phí cả năm là 205.480.000, so với 205.360.000 theo cách cũ.

## 4. Điểm cần chú ý

- **Điểm hoà là 20,33 ngày đi làm mỗi tháng.** BHXH trừ 1.260.000, phụ cấp cố định bù 650.000, còn 610.000 phải bù bằng chuyên cần 30.000/ngày. Tháng đi làm từ 21 ngày thì hơn, từ 20 ngày trở xuống thì thiếu.
- **Cách đếm chuyên cần quyết định kết quả cả năm.** Bảng dưới tính lại từ số liệu sheet `Salary 12.2026` với lịch 2027, không nghỉ ngày nào, không có KPI.
- **Mỗi ngày nghỉ mất 30.000 chuyên cần** so với mức NET 2026 (trước thuế), ngoài 50.000 tiền ăn vốn đã mất theo cách cũ.
- **Số ngày thực tế có thể thấp hơn nhiều.** Tháng 11/2026 nhân viên mẫu có 21 công nhưng chỉ 16 buổi ăn trưa. Nếu chuyên cần đếm giống ăn trưa, tháng như vậy thiếu 130.000.
- **Tháng có thưởng lớn thì phần lớn nhân viên nhận ít hơn cách cũ.** Sheet `Salary 1.2026 (2)` đặt thưởng bằng một tháng lương: 11 trong 12 người toàn thời gian thấp hơn, nhiều nhất là 2.091.500, vì thuế trên khoản thưởng nay do người lao động chịu.
- **Trần ăn trưa chưa chạm tới.** Tháng nhiều nhất là 23 ngày × 50.000 = 1.150.000. Trần chỉ có tác dụng khi khoán cao hơn hoặc tăng đơn giá.

| STT | Cả năm, tính cả ngày lễ (Excel) | Cả năm, không tính ngày lễ (ảnh) |
|---|---:|---:|
| 1 | 330.000 | **−60.000** |
| 2 | 1.153.500 | 783.000 |
| 3 | 510.000 | 120.000 |
| 4, 5, 6 | 630.000 | 240.000 |
| 7 | 420.000 | 30.000 |
| 8, 9 | 930.000 | 540.000 |
| 10 | 810.000 | 420.000 |
| 11 | 750.000 | 360.000 |

Cột cả năm (AO) trong Excel thấp hơn số này ở STT 2, 4, 5, 6, 8, 9, 10, 11 vì các cột AK đến AN gõ tay, chưa cập nhật theo mức phụ cấp mới.

## 5. Salary Component đã điều chỉnh

**Thêm mới (13)**

| Component | Loại | Cộng/trừ vào lương | Thuế | Tài khoản | Cột Excel |
|---|---|---|---|---|---|
| Thưởng chuyên cần | Earning | Cộng | Chịu thuế | Nợ 6421 | N |
| Trang phục | Earning | Cộng | Miễn | Nợ 6421 | J |
| Trực lãnh đạo/hotline | Earning | Cộng | Chịu thuế | Nợ 6421 | O |
| Phụ cấp BH (NLĐ nghỉ hưu) | Earning | Cộng | Chịu thuế | Nợ 6421 | T+V+X của STT 12 |
| Thu nhập miễn thuế | Earning | Chỉ hiển thị | | | R |
| Chi phí BH & KPCĐ công ty | Earning | Chỉ hạch toán | | Nợ 6421 | AA + Y |
| BHXH NLĐ đóng | Deduction | **Trừ** | | Có 3383 | S |
| BHYT NLĐ đóng | Deduction | **Trừ** | | Có 3384 | U |
| BHTN NLĐ đóng | Deduction | **Trừ** | | Có 3386 | W |
| Thuế TNCN NLĐ chịu | Deduction | **Trừ** | | Có 3335 | AF |
| BHXH công ty đóng | Deduction | Chỉ hạch toán | | Có 3383 | T |
| BHYT công ty đóng | Deduction | Chỉ hạch toán | | Có 3384 | V |
| BHTN công ty đóng | Deduction | Chỉ hạch toán | | Có 3386 | X |

Tách bảo hiểm thành ba loại vì Excel có cột riêng, và sheet ẩn `BHXH` ghi ba tài khoản 3383, 3384, 3386. Cấu trúc NET gộp tất cả vào 3383.

**Đổi cách tính (1):** Hỗ trợ điện thoại chuyển từ chịu thuế sang miễn thuế, chỉ trong cấu trúc mới.

**Giữ nguyên (13):** Lương ngày công, Lương đóng BHXH, Lương theo công, Phụ cấp ăn trưa, Hỗ trợ xăng xe, Thưởng KPI, Tiền thưởng, Tổng thu nhập, Thu nhập tính thuế, Thu nhập chịu thuế kê khai, Giảm trừ bản thân, Tổng giảm trừ gia cảnh, KPCĐ - Công ty. Riêng hai dòng thu nhập tính thuế và chịu thuế có công thức mới theo mục 2.

**Không đưa vào cấu trúc mới, nhưng không xoá (5):** Thu nhập quy đổi, Thuế TNCN (nộp thay), BHXH - NLĐ (nộp thay), BHXH - Công ty, Chi phí thuế & BHXH DN nộp thay. Phiếu cũ vẫn cần chúng.

**Không cần component:** tổng BH người lao động và tổng BH công ty (cột Z, AA) chỉ là cột cộng trên báo cáo.

## 6. Đã làm trong phần mềm

| Phần | Thay đổi |
|---|---|
| Cấu trúc lương | Thêm `Chính thức GROSS` và `Bán thời gian GROSS`. Năm cấu trúc cũ giữ nguyên |
| Cách tính ([mvl.py](../miyano_hrm/miyano_payroll/mvl.py)) | Thêm nhánh GROSS theo mục 2, có trần ăn trưa miễn thuế 1,2 triệu/tháng |
| Phân bổ lương (Salary Structure Assignment) | Thêm ô "Đã nghỉ hưu (không đóng BH)" và "Có cam kết thuế" (loại "CK") |
| Phiếu lương | Thêm ô "Số ngày trừ chuyên cần" để HR nhập. Số ngày tính chuyên cần = số công − ô này; số công gồm ngày lễ và nghỉ phép có lương |
| Payroll Settings, tab "Lương Miyano (VN)" | Thêm đơn giá chuyên cần 30.000, trần ăn trưa 1.200.000, tỷ lệ BHYT và BHTN của mỗi bên. BHXH là phần còn lại của tổng 21,5% và 10,5% |
| Hạch toán | Nợ 6421 = thu nhập + BH công ty + KPCĐ. Có 3383, 3384, 3386, 3382, 3335; phần còn lại Có 334 đúng bằng thực lĩnh |
| Bảng lương MVL và file Excel | Kỳ có phiếu GROSS hiện bộ cột theo mẫu, có thêm cột Thưởng (Lễ/Tết). Kỳ chỉ có phiếu NET giữ mẫu cũ |
| Mẫu in "Phiếu lương MVL" | Thêm bố cục GROSS: BHXH, BHYT, BHTN, thuế là khoản trừ, không còn chữ "công ty nộp thay" |
| Tháng chuyển thử việc → chính thức | Vẫn tự tách hai phiếu khi phần chính thức dùng cấu trúc GROSS |

**Cách nhập từng khoản**

- **Trang phục, điện thoại, xăng xe:** Additional Salary định kỳ cho từng người, từ 01/01/2027.
- **Trực lãnh đạo, KPI, thưởng Lễ/Tết:** Additional Salary từng kỳ.
- **Ăn trưa khoán 1.000.000 (STT 1):** đặt "Số ngày ăn" trên phân bổ lương là 20.
- **Chuyên cần, phụ cấp BH cho người nghỉ hưu, BH, thuế:** phần mềm tự tính.

## 7. Chạy thử lại tháng 11/2026

Lấy công, buổi ăn, KPI thật của tháng 11 (bảng kế toán `Bang luong 11.xlsx`, công chuẩn 21). Lấy mức phụ cấp, chuyên cần, lương bán thời gian theo mẫu. STT theo file mẫu; STT 5 không có công trong tháng 11.

| STT | Thực lĩnh NET | Phụ cấp, thưởng thêm | BH trừ | Thuế trừ | Thực lĩnh GROSS | Chênh |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 28.500.000 | 2.630.000 | 2.625.000 | 0 | 28.505.000 | 5.000 |
| 2 | 25.800.000 | 2.830.000 | 2.625.000 | 130.250 | 25.874.750 | 74.750 |
| 3 | 14.200.000 | 1.280.000 | 1.260.000 | 0 | 14.220.000 | 20.000 |
| 4 | 13.400.000 | 1.080.000 | 1.050.000 | 0 | 13.430.000 | 30.000 |
| 6 | 21.000.000 | 2.130.000 | 2.100.000 | 0 | 21.030.000 | 30.000 |
| 7 | 14.400.000 | 1.430.000 | 1.417.500 | 0 | 14.412.500 | 12.500 |
| 8 | 15.692.857 | 1.600.000 | 1.575.000 | 0 | 15.717.857 | 25.000 |
| 9 (thử việc) | 19.125.000 | 0 | 0 | 2.125.000 | 19.125.000 | 0 |
| 10 (thử việc) | 3.833.333 | 0 | 0 | 0 | 3.833.333 | 0 |
| 11 (thử việc) | 4.888.095 | 0 | 0 | 0 | 4.888.095 | 0 |
| 12 | 7.858.047 | 30.000 | 0 | 0 | 7.888.047 | 30.000 |
| 13 | 5.238.095 | 0 | 0 | 582.011 | 5.238.095 | 0 |
| 14 | 3.142.857 | 0 | 0 | 785.714 | 3.142.857 | 0 |
| 15 | 5.238.095 | 0 | 0 | 0 | 5.238.095 | 0 |
| **Tổng** | **182.316.379** | **13.010.000** | **12.652.500** | **3.622.975** | **182.543.629** | **227.250** |

Chi phí công ty (thực lĩnh + thuế + BH hai bên + KPCĐ): 226.952.788 theo NET, 227.136.604 theo GROSS.

**Cách hiểu kết quả**

- **Phụ cấp và chuyên cần bù gần vừa đủ phần BH trừ.** Cột "Chênh" tính cho người đi làm đủ 21 ngày. Tháng ít ngày làm hơn thì có người thiếu (mục 4).
- **STT 1 chỉ hơn 5.000, và đó là nhờ 1.600.000 tiền trực lãnh đạo.** Chạy thử lấy mức 8 buổi của mẫu, không phải số buổi trực thật của tháng 11. Tháng nào trực ít hơn 8 buổi thì người này nhận ít hơn cách cũ.
- **STT 8 và 12 chuyển thử việc → chính thức trong tháng.** Phần thử việc giữ cách tính cũ. STT 12 chính thức một ngày nên chưa tính phụ cấp tháng và phụ cấp BH.
- **Thử việc (STT 9, 10, 11) không đổi** vì mẫu không có trường hợp này.
- **Hai bảng tháng 11 khác nhau ở STT 10 và 11:** bảng kế toán ghi 10 công, bảng xuất từ ERP ghi 21 công. Chạy thử theo bảng kế toán.

Chạy thử dùng đúng code tính lương, báo cáo và xuất Excel của app nhưng không tạo phiếu trên site nào. Site `miyano` chỉ có ba phiếu nháp tháng 11 và thiếu chấm công.

### Dữ liệu thử tháng 12/2026 trên site `miyano` (18/12/2026)

Để xem bảng lương mới trong hệ thống, đã dựng 15 nhân viên giả "Thử GROSS 01" đến "Thử GROSS 15" theo STT của sheet
`Salary 12.2026`. Mỗi người có phân bổ lương GROSS từ 01/12/2026, phụ cấp tháng 12 nhập bằng Additional Salary, và một
phiếu lương nháp tháng 12.

- 15/15 phiếu khớp file mẫu ở thực lĩnh, BH người lao động và thuế.
- Báo cáo "MVL Salary Register" tháng 12/2026 (tick "Gồm cả phiếu nháp") ra đủ 37 cột GROSS. Mẫu in "Phiếu lương MVL"
  và nút xuất Excel chạy được.
- Phiếu được tạo khi bỏ qua cổng đối soát bảng công, vì tháng 12 chưa có Bảng Công Tháng chốt. Sửa rồi lưu phiếu trên
  giao diện thì cổng sẽ chặn.
- **Phải xoá trước khi lập Bảng Công Tháng hoặc bảng lương thật tháng 12**, vì nhân viên giả thuộc công ty `Miyano`.
  Lệnh xoá: `cd /home/miyano/frappe-bench/sites && ../env/bin/python /home/miyano/du_lieu_thu_gross/demo_gross.py xoa`.

## 8. Đã chốt và còn phải hỏi

**Đã chốt** ngày 17/12/2026: áp dụng từ 01/2027. Theo file mẫu: chuyên cần tính cả ngày lễ; tách BHXH, BHYT, BHTN; trang phục trả hằng tháng; phụ cấp BH của người nghỉ hưu là dòng riêng.

| # | Câu hỏi | Đang làm theo |
|---|---|---|
| 1 | Ngày nghỉ phép có lương có được 30.000 chuyên cần không? Đi muộn, về sớm trừ thế nào? | Nghỉ phép vẫn được; HR nhập số ngày trừ trên phiếu |
| 2 | Người thử việc có được chuyên cần, trang phục và các phụ cấp mới không? | Không |
| 3 | Khoán, chuyên gia có chuyển GROSS không? | Giữ cách cũ |
| 4 | Nghỉ giữa tháng hoặc vào làm giữa tháng thì trang phục, điện thoại, xăng xe trả đủ hay theo công? | HR nhập bao nhiêu trả bấy nhiêu |
| 5 | STT 12 dùng lương 5.800.000 + phụ cấp BH (sheet 12) hay lương 8.019.000 (sheet 1)? | Phần mềm làm được cả hai, tuỳ cách nhập |
| 6 | Điện thoại, trang phục có đủ điều kiện miễn thuế? Chuyên cần có phải đóng BHXH? Phụ cấp BH cho người nghỉ hưu có chịu thuế? | Miễn; không đóng; có chịu thuế. Kế toán xác nhận |

## 9. Việc phải làm trước kỳ 01/2027

1. Đưa code lên production, chạy `migrate`. Trước đó kiểm tên 13 component ở mục 5 không trùng tên đã có trên cloud. Site `miyano` đã migrate ngày 18/12/2026.
2. Tạo phân bổ lương mới từ **01/01/2027** cho từng người: `Chính thức GROSS` hoặc `Bán thời gian GROSS`. Không sửa phân bổ cũ.
3. Bán thời gian nhập lại lương gross: 5.000.000 → 5.555.556 (10%), 3.000.000 → 3.750.000 (20%). Loại "CK" giữ nguyên và tick "Có cam kết thuế".
4. Nhập phụ cấp định kỳ từ 01/01/2027 và kết thúc các khoản điện thoại, xăng xe cũ để không trả hai lần.
5. Tạo lịch nghỉ 2027 đủ 13 ngày. [Hàm tạo lịch](../miyano_hrm/miyano_timekeeping/setup_vn_holiday.py) không tự thêm 27/7 và 24/11, phải truyền tay cùng Tết và Giỗ Tổ.
6. Kiểm tài khoản 3382, 3383, 3384, 3386, 3335, 6421 đã gắn vào component sau khi migrate. Trên site `miyano` (18/12/2026) cả 23 component đã có tài khoản.

## Chỗ cần sửa trong Excel

- `Salary 12.2026`, dòng Tổng cộng: thiếu tổng Trang phục (J25), phải là 2.000.000.
- `Salary 12.2026`, AG25: lớn hơn A − B − C 1.247.000, do STT 12 nêu ở mục 2.
- `Salary 12.2026`, AA25: 40.054.500 gồm 1.247.000 trả thẳng cho STT 12; số nộp cơ quan BHXH là 38.807.500.
- `Salary 12.2026`, AK10:AN20: số gõ tay, 8 người chưa cập nhật.
- `Salary 1.2026` và `(2)`: tiêu đề kỳ vẫn là tháng 12/2026, công chuẩn vẫn là 23; tháng 1/2027 là 21.

## Kiểm chứng

- Ngày làm việc thứ Hai đến thứ Sáu của 12 tháng 2027 khớp lịch (261 ngày).
- Gross, thực nhận, mức đảm bảo, chênh lệch và tổng năm tính lại đều khớp ảnh.
- 45/45 dòng Excel khớp thực lĩnh, BH và thuế, gồm cả các dòng có thuế lũy tiến, 10% và 20%. 44 dòng khớp cả tổng thu nhập; dòng còn lại là STT 12 nêu ở mục 2.
- 32 test mới cho GROSS đều xanh. Cả bộ: 1.488 test, 134 đỏ, đúng 134 test đã đỏ trước khi sửa (phần lớn do dữ liệu nhập tay trên `miyano2`, mục N16 của `cho-nguoi-dung.md`); không có test đỏ mới.
- 32 phiếu NET có sẵn trên `miyano2` tính lại bằng code mới ra đúng số cũ.
- Bút toán GROSS mới kiểm bằng test cân số, chưa chạy qua Payroll Entry thật: `miyano2` thiếu tài khoản 3383, 3384, 3386, 3335.
- Cách tính NET, chạy với ăn trưa 50.000, ra đúng dòng "Mức đảm bảo (net 2026)" cả 12 tháng. Dòng này chính là cách tính NET đang dùng, không kể KPI và phụ cấp.

**Căn cứ pháp lý** (tra từ tin và bài tổng hợp, chưa đọc văn bản gốc; kế toán cần xác nhận)

- Trần ăn trưa miễn thuế 1,2 triệu/tháng từ 01/7/2026, Nghị định 253/2026/NĐ-CP: [LuatVietnam](https://luatvietnam.vn/tin-van-ban-moi/tu-01-7-2026-tien-an-giua-ca-khong-qua-12-trieu-dong-thang-khong-tinh-thue-tncn-186-111212-article.html).
- 13 ngày nghỉ lễ năm 2027, có thêm 27/7 và 24/11: [Người Quan Sát](https://nguoiquansat.vn/chi-tiet-13-ngay-le-tet-nam-2027-329585.html), [CafeF](https://cafef.vn/du-kien-cac-ngay-nghi-le-tet-nam-2027-188260902065411698.chn).
- Khoản tính đóng BHXH, Nghị định 158/2025/NĐ-CP: [Thư viện Pháp luật](https://thuvienphapluat.vn/lao-dong-tien-luong/phu-cap-nao-bat-buoc-phai-dong-bao-hiem-xa-hoi-61963.html).
