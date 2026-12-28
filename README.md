# Bài tập cá nhân 04 · Giao diện người dùng và điều khiển thiết bị

**Phan Phương Bắc · MSSV 23161229**  
Cơ sở và ứng dụng IoT

Trường Đại học Sư phạm Kỹ thuật TP.HCM · Khoa Điện – Điện tử · ITFA336064

## Chức năng

Ứng dụng Python và PyQt5 mô phỏng bật, tắt đèn chiếu sáng, quạt điện, máy điều hòa và tivi. Từng thiết bị có một cặp nút ON và OFF, hình minh họa và dòng trạng thái. Hai nút điều khiển chung cho phép bật hoặc tắt đồng loạt. Giao diện hiển thị số thiết bị đang hoạt động và thời gian trên máy tính.

Trạng thái ban đầu là tắt cả bốn thiết bị. Có thể đổi giao diện sáng và tối mà vẫn giữ nguyên trạng thái. Nhật ký theo dõi 50 thay đổi gần nhất trong phiên chạy. Xóa nhật ký không làm đổi trạng thái. Hệ thống chưa kết nối phần cứng.

Người dùng có thể bấm trực tiếp vào hình hoặc tên thiết bị để đổi trạng thái. Vòng tròn cho biết tỷ lệ thiết bị đang bật. Ví dụ, khi bật cả bốn rồi tắt riêng quạt, giao diện hiển thị 3/4 và 75%.

## Chạy trong VS Code trên Windows

[Tải mã nguồn của nhánh iot-bai04](https://github.com/phanphuongbac1808-ux/PPB/archive/refs/heads/iot-bai04.zip), giải nén và mở thư mục chứa `main.py`. Với Python 3.12 64-bit, mở **Terminal → New Terminal** và chạy các lệnh sau trong PowerShell. Hai lệnh đầu chỉ cần thực hiện khi cài môi trường lần đầu.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Nếu đã có PyQt5 trong môi trường đang dùng, có thể chạy trực tiếp `python main.py`. Cả hai tệp Python sinh từ Qt đã có sẵn.

## Theo dõi chương trình trong Terminal

Đóng cửa sổ trước rồi chạy `.\.venv\Scripts\python.exe theo_doi.py`. Cửa sổ sử dụng cùng lớp `SmartHome` với chương trình chính. Mỗi lần nhấn nút, Terminal hiển thị tên đối tượng, phương thức xử lý, số dòng trong `main.py`, thay đổi trạng thái và tổng số thiết bị đang bật. Chế độ này hỗ trợ kiểm tra mà không lưu dữ liệu ra đĩa.

## Cấu trúc và chỉnh sửa

| Tệp | Nội dung |
| --- | --- |
| `smarthome.ui` | Bố cục có thể mở bằng Qt Designer |
| `images/` và `resources.qrc` | 28 ảnh SVG và một logo HCMUTE dạng PNG trong danh mục tài nguyên |
| `ui_smarthome.py`, `resources_rc.py` | Mã do công cụ Qt tạo |
| `main.py` | Tín hiệu, điều khiển, đồng hồ và nhật ký |
| `theme.py`, `graphics.py` | Màu sắc, hình thiết bị, chuyển động quạt và vòng phần trăm |
| `theo_doi.py` | Chế độ giải thích tùy chọn, quan sát sự kiện của cửa sổ chính |
| `kiem_tra.py` | Kiểm tra tự động bằng Qt Test |

Nếu thay đổi tài nguyên hoặc bố cục, thực hiện trong PowerShell ở thư mục chứa `main.py`.

```powershell
.\.venv\Scripts\pyrcc5.exe resources.qrc -o resources_rc.py
.\.venv\Scripts\pyuic5.exe smarthome.ui -o ui_smarthome.py
.\.venv\Scripts\python.exe main.py
```

Phần đầu cửa sổ nằm trong `smarthome.ui`. Nhãn `schoolLogo` dùng `:/home/images/hcmute.png` lấy từ biểu trưng trong mẫu poster của môn học. Các nhãn `school`, `faculty`, `subject`, `student` và `studentId` hiển thị thông tin trường, khoa, môn, họ tên và MSSV. Đồng hồ và nút đổi giao diện nằm phía dưới.

## Kiểm tra

Bật đèn và quạt để quan sát 2/4 và 50%. Thử bấm hình hoặc tên thiết bị, rồi chuyển chế độ tối và kiểm tra quạt vẫn quay. Bật tất cả, tắt riêng quạt, kiểm tra còn 3/4. Xóa nhật ký rồi tắt tất cả để trở về 0/4. Có thể chạy `.\.venv\Scripts\python.exe kiem_tra.py` để thử cả 16 tổ hợp trạng thái trên hai giao diện.

Quy trình tạo giao diện và nối sự kiện ON/OFF được tham khảo từ [video thực hành một đèn](https://www.youtube.com/watch?v=_dKyMwkd-6Y).
