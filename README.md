# Tên đề tài

Phân tích tác động của các điều kiện thời tiết cực đoan đến tần suất cuộc gọi cấp cứu y tế và tai nạn giao thông tại Montgomery County (Pennsylvania) giai đoạn 2016–2018

## Nguồn dữ liệu

- Nguồn của file `911.csv`: [911 call dataset](https://www.kaggle.com/datasets/mchirico/montcoalert)
- Nguồn của file `open-meteo-40.18N75.36W70m.csv`: [open-meteo dataset](https://open-meteo.com/en/docs/historical-weather-api?latitude=40.16&longitude=-75.31&start_date=2016-01-01&end_date=2018-12-31&hourly=temperature_2m,apparent_temperature,precipitation,snowfall,wind_speed_10m#location_and_time)

## Câu hỏi phân tích

Trong giai đoạn 2016–2018 tại Montgomery County (Pennsylvania), vào những ngày xảy ra thời tiết cực đoan (nhiệt độ dưới 0 độ C kèm tuyết rơi hoặc nhiệt độ trên 32 độ C), số lượng cuộc gọi cấp cứu do Đau tim/Đột quỵ và Tai nạn giao thông tăng bao nhiêu phần trăm so với những ngày thời tiết ôn hòa, và khung giờ cao điểm nào trong ngày ghi nhận số ca cấp cứu tập trung nhiều nhất?

## Cách chạy

*** Hiện chưa hoàn thiện dự án, sau khi hoàn thành sẽ cập nhật ***

## Cấu trúc thư mục

```text
Python-KHDL/
├── data/
│   └── raw/
│       ├── 911.csv
│       └── open-meteo-40.18N75.36W70m.csv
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
│   └── tu_dien_du_lieu.md
├── tests/
│   ├── du_lieu_mau/
│   │   └── .gitkeep
│   ├── test_bieu_do.py
│   ├── test_lam_sach.py
│   ├── test_nap.py
│   └── test_phan_tich.py
├── .gitignore
├── LICENSE
├── PHAN_CONG.md
├── README.md
├── cau_hinh.yaml
├── chay.py
└── requirements.txt
```

Tải hai tệp CSV từ mục [Nguồn dữ liệu](#nguồn-dữ-liệu) và đặt vào `data/raw/`.
Cấu hình trong `cau_hinh.yaml` chỉ định thư mục đầu ra là `ket_qua/`.

## Danh sách lớp

*** Hiện chưa hoàn thiện dự án, sau khi hoàn thành sẽ cập nhật ***

## Quyết định làm sạch dữ liệu

*** Hiện chưa hoàn thiện dự án, sau khi hoàn thành sẽ cập nhật ***

## Kết quả chính 

*** Hiện chưa hoàn thiện dự án, sau khi hoàn thành sẽ cập nhật ***

## Môi trường

- **Python** 3.13 (phiên bản hiện dùng là 3.13.18).
- **Thư viện** `numpy==2.5.5`, `pandas==3.1.1`, `python-dateutil==4.0.0` và `tzdata==2026.6`. Các phiên bản được cố định trong `requirements.txt`.

Tại thư mục gốc của dự án, dùng `uv` để tạo môi trường ảo và cài đặt các thư viện.

```sh
uv venv --python 3.13
uv pip install -r requirements.txt
```
