# Hướng dẫn đưa chữ ký lên ERP

Chữ ký dùng để in "Giấy đề nghị thanh toán" từ Expense Claim. Mỗi người tự tải chữ ký của mình bằng tài khoản ERP của
mình. **Không gửi ảnh chữ ký qua email hay chat.**

## Cách 1: vẽ trên điện thoại (nên dùng)

1. Mở app ERP trên điện thoại, vào **Frappe HR → Nhân viên**, mở hồ sơ của mình. Ở cuối tab **Hồ sơ** có khối **Chữ ký**.
2. Bấm **+ Thêm chữ ký** (đã có chữ ký thì bấm **Ký lại**). Dùng ngón tay ký vào khung. Xoay ngang điện thoại thì có chỗ ký rộng hơn.
3. Vẽ hỏng thì bấm **Xóa, vẽ lại**. Vừa ý thì bấm **Lưu chữ ký**.
4. Khối Chữ ký báo **Đang chờ IT kiểm**. IT kiểm xong thì chữ ký mới được in.

Không mở được hồ sơ của mình thì mở địa chỉ ERP rồi thêm `/my-signature`, ký ở trang đó cũng như nhau.

Chỉ cần vẽ một lần. Vẽ lại thì chữ ký cũ ngừng được in cho tới khi IT kiểm chữ ký mới.

## Cách 2: ký giấy rồi tải ảnh lên

1. Ký bằng bút đen hoặc xanh đậm trên giấy trắng, nét rõ.
2. Scan, hoặc chụp thẳng từ trên xuống, đủ sáng, không bị bóng.
3. Dùng ảnh PNG hoặc JPG, tối đa 10 MB: ảnh chụp thẳng từ điện thoại tải lên được luôn. Không cần tách nền hay
   cắt sát: ERP tự lấy riêng nét ký, bỏ nền giấy và viền. Trong ảnh chỉ nên có chữ ký, không có chữ khác ở gần.
4. Đăng nhập ERP, tìm **Chữ ký tài khoản** (hoặc mở đường dẫn `/desk/user-signature/new`).
5. Ô **Người dùng** đã điền sẵn tài khoản của mình. Tải ảnh vào **Ảnh chữ ký**, bấm **Lưu**.
6. Trạng thái là **Đang chờ xử lý**. IT kiểm xong chuyển sang **Đang hoạt động** thì chữ ký mới được in.

Đổi chữ ký thì mở lại bản ghi của mình và thay ảnh: trạng thái về Đang chờ xử lý, chờ IT kiểm lại. Phiếu cũ vẫn giữ chữ ký cũ.

Nghi ngờ người khác dùng tài khoản của mình thì đổi mật khẩu và báo IT ngay.

## IT (System Manager)

1. Mở danh sách **Chữ ký tài khoản** (User Signature), lọc trạng thái Đang chờ xử lý (Pending).
2. Kiểm đúng người, đúng chữ ký, nét đủ và rõ. Ảnh chụp gốc nằm ở phần file đính kèm để đối chiếu. Nên xác nhận trực tiếp với người đó.
3. Đổi trạng thái sang **Đang hoạt động** (Active) rồi lưu. Không tự kiểm được chữ ký của chính mình.
4. **Ký ô Giám đốc**: chỉ đánh dấu cho người được ký ở ô "GIÁM ĐỐC" trên giấy.
5. Người nghỉ việc hoặc mất tài khoản: đổi trạng thái sang **Đã tắt** (Disabled).

Tài khoản không có hồ sơ nhân viên thì không có role Employee nên không tự tải ảnh lên được: dùng cách 1, hoặc IT tạo bản
ghi thay.

## Chữ ký lên giấy khi nào

| Ô | Điều kiện |
| --- | --- |
| Người đề nghị | Chính nhân viên trên phiếu đã lưu phiếu bằng tài khoản của mình |
| Giám đốc | Người bấm duyệt (Submit với trạng thái Approved) có đánh dấu "Ký ô Giám đốc" |

Cả hai chỉ hiện khi phiếu đã duyệt và chữ ký của người đó đang hoạt động lúc ký. Ô để trống thì ký tay. Các trường hợp
hay gặp:

- Người khác lập phiếu hộ: ô Người đề nghị trống, cho tới khi chính nhân viên mở phiếu nháp, sửa và lưu.
- Người duyệt sửa số tiền rồi duyệt luôn: ô Người đề nghị trống, vì họ chưa ký số mới.
- Người duyệt không phải Giám đốc: ô Giám đốc trống.
- Phiếu duyệt trước khi có tính năng này: ô Người đề nghị và Giám đốc đều trống.
- Ô Kế toán luôn trống: kế toán ký tay trên bản in.
