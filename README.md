# Tên đề tài

Phân tích tác động của các điều kiện thời tiết cực đoan đến tần suất cuộc gọi cấp cứu y tế và tai nạn giao thông tại Montgomery County (Pennsylvania) giai đoạn 2016–2018

## Nguồn dữ liệu

- Nguồn của file `911.csv`: [911 call dataset](https://www.kaggle.com/datasets/mchirico/montcoalert)
- Nguồn của file `open-meteo-40.18N75.36W70m.csv`: [open-meteo dataset](https://open-meteo.com/en/docs/historical-weather-api?latitude=40.16&longitude=-75.31&start_date=2016-01-01&end_date=2018-12-31&hourly=temperature_2m,apparent_temperature,precipitation,snowfall,wind_speed_10m#location_and_time)

## Câu hỏi phân tích

Trong giai đoạn 2016–2018 tại Montgomery County (Pennsylvania), vào những ngày xảy ra thời tiết cực đoan (nhiệt độ dưới 0 độ C kèm tuyết rơi hoặc nhiệt độ trên 32 độ C), số lượng cuộc gọi cấp cứu do Đau tim/Đột quỵ và Tai nạn giao thông tăng bao nhiêu phần trăm so với những ngày thời tiết ôn hòa, và khung giờ cao điểm nào trong ngày ghi nhận số ca cấp cứu tập trung nhiều nhất?

## Cách chạy

Tải hai tệp CSV ở mục [Nguon du lieu](#nguon-du-lieu) và đặt vào `data/raw/`. Sau đó, tại thư mục gốc của dự án:

```sh
uv venv --python 3.13
uv pip install -r requirements.txt
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
python chay.py --giai-doan tat-ca
```

Chạy từng giai đoạn (`nap`, `lam-sach`, `phan-tich`, `bieu-do`):

```sh
python chay.py --giai-doan lam-sach # Hoặc nap, phan-tich, bieu-do
```

Chạy kiểm thử:

```sh
python -m pytest -q
```

Kết quả được ghi vào thư mục `ket_qua/` (hình trong `ket_qua/hinh/`, bảng trong `ket_qua/bang/`, tóm tắt trong `ket_qua/tom_tat.json`, nhật ký trong `ket_qua/nhat_ky.log`). Đường dẫn và ngưỡng thời tiết được cấu hình trong `cau_hinh.yaml`.

## Cấu trúc thư mục

```text
Python-KHDL/
├── README.md
├── PHAN_CONG.md
├── LICENSE
├── requirements.txt
├── cau_hinh.yaml
├── chay.py
├── .gitignore
├── data/                      
│   ├── raw/                  
│   │   ├── 911.csv
│   │   └── open-meteo-40.18N75.36W70m.csv
│   ├── interim/   
│   │   ├── 911_sach.csv
│   │   └── thoi_tiet_sach.csv            
│   └── processed/  
│       └── du_lieu_hop_nhat.csv    
├── notebooks/
│   └── 1.0-khao-sat-ban-dau.ipynb       
├── src/
│   └── cuu_ho_911/
│       ├── __init__.py
│       ├── bieu_do.py
│       ├── cau_hinh.py
│       ├── lam_sach.py
│       ├── lop_co_so.py
│       ├── nap.py
│       └── phan_tich.py
├── tai_lieu/
│    ├── BAO_CAO.pdf
│    ├── SLIDE.pdf
│    └── tu_dien_du_lieu.md
├── tests/
│   ├── du_lieu_mau/
│   │   └── .gitkeep
│   ├── test_bieu_do.py
│   ├── test_lam_sach.py
│   ├── test_nap.py
│   └── test_phan_tich.py
├── ket_qua/                   
│   ├── hinh/
│   ├── bang/
│   ├── tom_tat.json
│   └── nhat_ky.log

```

## Danh sách lớp

| Tên lớp | Tệp | Trách nhiệm |
|---|---|---|
| `AllKindError` | `lop_co_so.py` | Bộ lỗi của đồ án |
| `PathNotFoundError` | `lop_co_so.py` | Thông báo khi không tìm thấy đường dẫn |
| `EmptyDataFrameError` | `lop_co_so.py` | Thông báo khi DataFrame rỗng |
| `ColumnsMissingError` | `lop_co_so.py` | Thông báo khi thiếu cột |
| `EmptyColumnsError` | `lop_co_so.py` | Thông báo khi cột hoặc danh sách cột rỗng |
| `YAMLError` | `lop_co_so.py` | Thông báo lỗi file cấu hình |
| `PipelineExecutionError` | `chay.py` | Ngoại lệ nghiệp vụ kèm thông tin tệp và cột bị lỗi. |
| `LopNapDuLieu` | `lop_co_so.py` | Lớp định nghĩa giao diện nạp dữ liệu từ tệp |
| `BoPhanLoai` | `lop_co_so.py` | Gán nhãn điều kiện thời tiết theo giờ |
| `BieuDo` | `lop_co_so.py` | Lớp cha của các biểu đồ. Tạo khung hình và lưu tệp. |
| `NapCuocGoi911` | `nap.py` | Bộ nạp dữ liệu cuộc gọi khẩn cấp 911 từ tệp CSV hoặc thư mục. |
| `NapThoiTiet` | `nap.py` | Bộ nạp dữ liệu khí tượng Open-Meteo và quy đổi múi giờ địa phương. |
| `LamSach911` | `lam_sach.py` | Lọc dữ liệu lỗi và chuẩn hóa các cuộc gọi 911. |
| `HopNhatDuLieu` | `lam_sach.py` | Lớp hợp nhất bảng cuộc gọi 911 đã làm sạch với bảng thời tiết theo giờ |
| `PhanTichCuuHo` | `phan_tich.py` | Tổng hợp, thống kê, mô tả, trả lời câu hỏi phân tích |
| `BieuDoTrungBinhNgay` | `bieu_do.py` | Biểu đồ cột: số cuộc gọi trung bình mỗi ngày theo sự cố và thời tiết. |
| `BieuDoPhanTramTang` | `bieu_do.py` | Biểu đồ cột: ngày cực đoan tăng hay giảm bao nhiêu % so với ngày ôn hòa. |
| `BieuDoTheoGio` | `bieu_do.py` | Biểu đồ đường: số cuộc gọi tim mạch và tai nạn theo từng giờ. |

## Quyết định làm sạch dữ liệu

| Khuyết tật | Cách xử lý | Lý do |
|---|---|---|
| Bản ghi trùng (cuộc gọi bị nhập hai lần) | Loại các dòng trùng hoàn toàn, giữ dòng đầu | Tránh đếm một cuộc gọi nhiều lần làm sai số cuộc gọi trung bình mỗi ngày |
| Tọa độ ngoài Montgomery County (gồm giá trị 0) | Loại các dòng ngoài khung `lat` 39.5–41, `lng` −76.5 đến −74.5 | Tọa độ sai làm cuộc gọi không còn thuộc khu vực nghiên cứu |
| `timeStamp` là chuỗi, có giá trị không đọc được | Chuyển sang kiểu thời gian, loại dòng không đọc được; thêm cột `moc_thoi_gian` làm tròn xuống giờ | Cần mốc giờ để ghép với thời tiết theo giờ; dòng không có thời gian không dùng được |
| `zip` là số thực và có giá trị thiếu | Chuyển thành chuỗi 5 chữ số; thiếu thì điền `KHONG_RO` | Mã bưu chính là nhãn chứ không phải số; giữ lại dòng thay vì loại vì cột này không dùng để tính |
| `twp`, `addr`, `desc` thiếu hoặc viết không đồng nhất | Bỏ khoảng trắng thừa; `twp` viết hoa; thiếu thì điền `KHONG_RO` | Cùng một khu vực không bị tách thành nhiều nhóm |
| `title` gộp nhóm và chi tiết sự cố, có dấu `-` ở cuối | Tách thành `nhom_su_co` và `chi_tiet_su_co`, bỏ dấu `-` thừa | Cần lọc đúng loại sự cố theo `cau_hinh.yaml` |
| Cột `e` | Bỏ cột | Không dùng trong phân tích |
| Thời tiết tính theo giờ UTC, có giờ trùng khi đổi giờ mùa hè | Đổi sang giờ New York, loại giờ trùng, đổi tên cột có kèm đơn vị | 911 ghi theo giờ địa phương nên hai nguồn phải cùng múi giờ mới ghép đúng |
| Cuộc gọi không có thời tiết tương ứng khi ghép | Ghép theo `moc_thoi_gian` kiểu `inner`, loại cuộc gọi không khớp | Cuộc gọi không có nhiệt độ không thể xếp vào nhóm thời tiết nào |

## Kết quả chính 

**Số ngày theo nhóm thời tiết:** 999 ngày ôn hòa, 48 ngày rét có tuyết, 50 ngày nóng cực đoan.

| Loại sự cố | Ôn hòa (cuộc gọi/ngày) | Rét có tuyết (cuộc gọi/ngày) | Nóng cực đoan (cuộc gọi/ngày) | Rét có tuyết so với ôn hòa | Nóng cực đoan so với ôn hòa |
|---|---|---|---|---|---|
| Đau tim / Đột quỵ | 27.91 | 28.27 | 27.88 | +1.3% | −0.1% |
| Tai nạn giao thông | 112.62 | 142.12 | 115.0 | +26.19% | +2.11% |

**Giờ cao điểm:** 17 giờ, với 12569 ca (8.07% số cuộc gọi thuộc hai nhóm sự cố).

**Trả lời câu hỏi:**

- Vào ngày rét có tuyết, số cuộc gọi tai nạn giao thông tăng 26.19% so với ngày ôn hòa. Vào ngày nóng cực đoan chỉ tăng 2.11%.
- Số cuộc gọi đau tim / đột quỵ gần như không đổi: tăng 1.3% vào ngày rét có tuyết và giảm 0.1% vào ngày nóng cực đoan.
- Số ca cấp cứu tập trung nhiều nhất vào khung 17 giờ.

Dữ liệu sau làm sạch và ghép có 434081 dòng (từ 663522 dòng thô).

## Môi trường

- **Hệ điều hành đã chạy thử:** Windows và Linux.
- **Python** 3.13 (phiên bản hiện dùng là 3.13.18).
- **Thư viện** `numpy==2.5.5`, `pandas==3.1.1`, `python-dateutil==4.0.0`, `tzdata==2026.6`, `PyYAML==6.0.4`, `matplotlib==3.11.2` và `pytest==9.2.0`. Các phiên bản được cố định trong `requirements.txt`.


