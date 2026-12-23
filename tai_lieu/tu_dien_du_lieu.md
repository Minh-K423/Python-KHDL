# Từ điển dữ liệu

Tài liệu này mô tả ý nghĩa, kiểu dữ liệu, đơn vị và miền giá trị của toàn bộ các cột trong hai nguồn dữ liệu thô, bảng dữ liệu sạch sau hợp nhất (`data/processed/du_lieu_hop_nhat.csv`) và cột phát sinh ở khâu phân tích.

---

## 1. Dữ liệu thô cuộc gọi khẩn cấp (`data/raw/911.csv`)

| STT | Tên cột | Kiểu dữ liệu | Ý nghĩa | Đơn vị | Miền giá trị |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `lat` | `float64` | Vĩ độ nơi xảy ra sự cố | Độ  | `[-90.0, 90.0]` (Montgomery County: `[39.5, 41.0]`) |
| 2 | `lng` | `float64` | Kinh độ nơi xảy ra sự cố | Độ  | `[-180.0, 180.0]` (Montgomery County: `[-76.5, -74.5]`) |
| 3 | `desc` | `str` | Mô tả chi tiết địa điểm cuộc gọi | Không có | Chuỗi ký tự (có thể chứa giá trị `NaN`) |
| 4 | `zip` | `float64` | Mã bưu chính khu vực xảy ra sự cố (ở bản thô bị ép kiểu số thực) | Không có | Mã 5 chữ số dạng số thực (VD: `19401.0`, có thể chứa giá trị `NaN`) |
| 5 | `title` | `str` |  Nhóm dịch vụ và lý do sự cố | Không có | Dạng `"<Nhóm>: <Chi tiết>"` (có thể dư `"-"` ở cuối) |
| 6 | `timeStamp` | `str` | Thời điểm tổng đài nhận cuộc gọi (giờ  `America/New_York`) | Thời gian | `"2015-12-10 17:40:00"` đến `"2020-07-29 15:54:08"` |
| 7 | `twp` | `str` | Tên thị trấn / xã nông thôn (Township) | Không có | Chuỗi ký tự chưa chuẩn hóa viết hoa/khoảng trắng (có thể chứa giá trị `NaN`) |
| 8 | `addr` | `str` | Địa chỉ nơi xảy ra sự cố | Không có | Chuỗi ký tự (có thể chứa giá trị `NaN`) |
| 9 | `e` | `int64` | Cột giả dùng để đếm trong tập gốc (bị loại bỏ khi làm sạch) | Không có | Giá trị bằng `1` |

---

## 2. Dữ liệu thô thời tiết theo giờ (`data/raw/open-meteo-40.18N75.36W70m.csv`)


| STT | Tên cột thô | Tên sau khi nạp (`nap.py`) | Kiểu dữ liệu | Ý nghĩa | Đơn vị | Miền giá trị |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `time` | `moc_thoi_gian` | `str` $\rightarrow$ `datetime64` | Mốc thời gian theo giờ (quy đổi từ `UTC` sang `America/New_York`) | Thời gian | `2016-01-01 00:00:00` đến `2018-12-31 23:00:00` |
| 2 | `temperature_2m (°C)` | `Nhiet_do_c` | `float64` | Nhiệt độ không khí ở độ cao 2 m | Độ C (`°C`) | Giai đoạn 2016–2018: khoảng `-20.0` đến `38.0` |
| 3 | `snowfall (cm)` | `Tuyet_roi_cm` | `float64` | Lượng tuyết rơi trong mỗi giờ | Centimeter (`cm`) | Số thực `>= 0.0` |
| 4 | `wind_speed_10m (km/h)` | `Toc_do_gio_km/h` | `float64` | Tốc độ gió ở độ cao 10 m | Kilometer/hour (`km/h`) | Số thực `>= 0.0` |
| 5 | `rain (mm)` | `Luong_mua_mm` | `float64` | Lượng mưa trong giờ | Millimeter (`mm`) | Số thực `>= 0.0` |
| 6 | `relative_humidity_2m (%)` | `Do_am_%` | `float64` | Độ ẩm tương đối ở độ cao 2 m | Phần trăm (`%`) | `[0.0, 100.0]` |

---

## 3. Bảng dữ liệu sạch đã hợp nhất (`data/processed/du_lieu_hop_nhat.csv`) & Cột phân tích

Bảng sau khi làm sạch và hợp nhất có **434.081 dòng** và **16 cột**, kèm **1 cột nhãn thời tiết** sinh ra khi phân tích:

| STT | Tên cột | Nguồn gốc | Kiểu dữ liệu | Ý nghĩa | Đơn vị | Miền giá trị |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `lat` | `lam_sach.py` | `float64` | Vĩ độ hợp lệ trong vùng Montgomery County | Độ | `[39.5, 41.0]` |
| 2 | `lng` | `lam_sach.py` | `float64` | Kinh độ hợp lệ trong vùng Montgomery County | Độ | `[-76.5, -74.5]` |
| 3 | `desc` | `lam_sach.py` | `str` | Mô tả địa điểm đã xóa khoảng trắng thừa | Không có | Chuỗi văn bản hoặc `"KHONG_RO"` |
| 4 | `zip` | `lam_sach.py` | `str` | Mã bưu chính đã chuẩn hóa đủ 5 chữ số | Không có | Từ `"00000"` đến `"99999"` hoặc `"KHONG_RO"` |
| 5 | `title` | `lam_sach.py` | `str` | Tiêu đề gốc của cuộc gọi | Không có | Dạng `"<Nhóm>: <Chi tiết>"` |
| 6 | `timeStamp` | `lam_sach.py` | `datetime64` | Thời điểm nhận cuộc gọi đã ép kiểu chuẩn | Thời gian | `2015-12-10` đến `2020-07-29` |
| 7 | `twp` | `lam_sach.py` | `str` | Tên thị trấn đã chuẩn hóa viết hoa, bỏ khoảng trắng thừa | Không có | Tên thị trấn viết hoa hoặc `"KHONG_RO"` |
| 8 | `addr` | `lam_sach.py` | `str` | Địa chỉ đã xóa khoảng trắng thừa | Không có | Chuỗi văn bản hoặc `"KHONG_RO"` |
| 9 | `moc_thoi_gian` | `lam_sach.py` | `datetime64` | Mốc thời gian làm tròn đầu giờ (`dt.floor("h")`), dùng làm khóa để ghép  | Thời gian | `YYYY-MM-DD HH:00:00` |
| 10 | `nhom_su_co` | `lam_sach.py` | `str` | Nhóm dịch vụ tách từ phần trước dấu `:` của `title` | Không có | `"EMS"`, `"Traffic"`, `"Fire"` |
| 11 | `chi_tiet_su_co` | `lam_sach.py` | `str` | Lý do sự cố chi tiết tách từ phần sau dấu `:` của `title`, đã bỏ dấu `"-"` thừa | Không có | VD: `"CARDIAC EMERGENCY"`, `"VEHICLE ACCIDENT"`, `"CVA/STROKE"` |
| 12 | `Nhiet_do_c` | `nap.py` | `float64` | Nhiệt độ không khí tại giờ xảy ra cuộc gọi | Độ C (`°C`) | Số thực (khoảng `[-20.0, 38.0]`) |
| 13 | `Tuyet_roi_cm` | `nap.py` | `float64` | Lượng tuyết rơi tại giờ xảy ra cuộc gọi | Centimeter (`cm`) | `>= 0.0` |
| 14 | `Toc_do_gio_km/h` | `nap.py` | `float64` | Tốc độ gió tại giờ xảy ra cuộc gọi | Kilometer/hour (`km/h`) | `>= 0.0` |
| 15 | `Luong_mua_mm` | `nap.py` | `float64` | Lượng mưa tại giờ xảy ra cuộc gọi | Millimeter (`mm`) | `>= 0.0` |
| 16 | `Do_am_%` | `nap.py` | `float64` | Độ ẩm không khí tại giờ xảy ra cuộc gọi | Phần trăm (`%`) | `[0.0, 100.0]` |
| 17 | `nhom_thoi_tiet` | `phan_tich.py` | `str` | Nhãn thời tiết tổng hợp theo ngày (tạo ở `gan_nhan_ngay`) | Không có | `"ret_tuyet"`, `"nong_cuc_doan"`, `"on_hoa"`, `"khong_ro"` |