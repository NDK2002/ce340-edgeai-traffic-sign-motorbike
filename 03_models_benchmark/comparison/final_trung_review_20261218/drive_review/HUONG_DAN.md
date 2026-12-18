# Áp dụng trên Drive của Trung

Chưa có thay đổi trên Drive từ phiên làm việc này. Đã kiểm kê công khai và cố định 6 ID trong `ke_hoach_luu_tru.csv`; không xóa file, không đổi model đang dùng.

Cách thủ công: tạo `_luu_tru` và `_luu_tru_tuan4_mock` trong Drive gốc; chuyển từng file theo CSV, đổi tên gói mock theo cột `new_name`, rồi tải `README_DRIVE.md` lên gốc. Giữ Week6 để truy vết Bảng 4.1.

Cách tự động (thực hiện bằng tài khoản sở hữu các file): mở https://script.google.com/ → dự án mới → dán `sap_xep_drive.gs`. Chạy `kiemTra` để xem danh sách, rồi chạy `sapXepVaTaoREADME` để áp dụng. Google sẽ yêu cầu quyền Drive cho script của chính bạn. Script kiểm tra tên/thư mục nguồn trước khi di chuyển, giữ nguyên ID/link, không xóa file. Nếu không đủ quyền một file, dừng và dùng cách thủ công cho file đó; có thể chạy lại sau khi xử lý quyền.

Chỉ sau khi đã áp dụng và kiểm tra thư mục mới thì mới xác nhận mục 3c.6–7 hoàn tất. Không gọi việc tạo script là đã dọn Drive.
