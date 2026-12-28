# Tên đề tài

Phân tích tác động của các điều kiện thời tiết cực đoan đến tần suất cuộc gọi cấp cứu y tế và tai nạn giao thông tại Montgomery County (Pennsylvania) giai đoạn 2016–2018

## Nguồn dữ liệu

- Nguồn của file `911.csv.gz` (nén gzip từ `911.csv`): [911 call dataset](https://www.kaggle.com/datasets/mchirico/montcoalert)
- Nguồn của file `open-meteo-40.18N75.36W70m.csv`: [open-meteo dataset](https://open-meteo.com/en/docs/historical-weather-api?latitude=40.16&longitude=-75.31&start_date=2016-01-01&end_date=2018-12-31&hourly=temperature_2m,apparent_temperature,precipitation,snowfall,wind_speed_10m#location_and_time)

## Câu hỏi phân tích

Trong giai đoạn 2016–2018 tại Montgomery County (Pennsylvania), vào những ngày xảy ra thời tiết cực đoan (nhiệt độ dưới 0 độ C kèm tuyết rơi hoặc nhiệt độ trên 32 độ C), số lượng cuộc gọi cấp cứu do Đau tim/Đột quỵ và Tai nạn giao thông tăng bao nhiêu phần trăm so với những ngày thời tiết ôn hòa, và khung giờ cao điểm nào trong ngày ghi nhận số ca cấp cứu tập trung nhiều nhất?

## Cách chạy

Dữ liệu thô đã được đính kèm sẵn trong `data/raw/` (`911.csv.gz` và `open-meteo-40.18N75.36W70m.csv`; cũng có thể tải lại từ mục [Nguồn dữ liệu](#nguồn-dữ-liệu)). Tại thư mục gốc của dự án:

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
│   │   ├── 911.csv.gz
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
| Giá trị thiếu | Cột bắt buộc thiếu toàn bộ giá trị: kiem_tra_hop_le báo lỗi EmptyColumnsError.<br>Thiếu ở zip, twp, addr, desc: điền KHONG_RO.<br>*Lưu ý: thong_ke_lam_sach chỉ đếm giá trị thiếu ở zip và twp, sau khi đã lọc trùng, tọa độ và thời gian lỗi.* | Cột rỗng hoàn toàn cho thấy dữ liệu đầu vào có vấn đề nên cần dừng sớm. Thiếu lẻ tẻ ở các cột mô tả thì vẫn giữ được cuộc gọi để thống kê. |
| Bản ghi trùng | Cuộc gọi 911: loại dòng trùng trên tất cả các cột, giữ dòng đầu.<br>Thời tiết: NapThoiTiet.nap đổi time từ UTC sang giờ America/New_York, rồi loại mốc giờ trùng, giữ dòng đầu. | Tránh đếm một cuộc gọi nhiều lần. Dữ liệu 911 dùng giờ địa phương nên thời tiết phải cùng múi giờ, và mỗi mốc giờ chỉ có một dòng để ghép không bị nhân bản cuộc gọi. |
| Kiểu dữ liệu sai | lat, lng: chỉ giữ lat trong [39.5, 41] và lng trong [-76.5, -74.5].<br>`timeStamp`: chuyển sang datetime, loại dòng không chuyển được, tạo moc_thoi_gian làm tròn xuống theo giờ.<br>`zip`: chuyển thành chuỗi 5 chữ số, giá trị không phải số thành KHONG_RO. | Tọa độ ngoài khung không thuộc khu vực nghiên cứu. moc_thoi_gian dùng để ghép với thời tiết theo giờ. Mã bưu chính là nhãn, không phải số để tính toán. |
| Danh mục chưa chuẩn hóa | twp: bỏ khoảng trắng thừa, viết hoa. addr, desc: bỏ khoảng trắng hai đầu.<br>`title`: tách theo dấu : đầu tiên thành nhom_su_co và chi_tiet_su_co (bỏ  - thừa ở cuối; để rỗng nếu không có :).<br>Xóa cột thừa e.<br>*Lưu ý: thong_ke_lam_sach chỉ đếm dòng twp chưa chuẩn và title còn kết thúc bằng -.* | Cùng một khu vực không bị tách thành nhiều nhóm. Tách title để lọc đúng loại sự cố. Cột e không dùng trong phân tích. |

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
- **Python:** 3.13 (phiên bản hiện dùng là 3.13.18).
- **Thư viện:** các phiên bản được cố định trong `requirements.txt`.

### Xử lý dữ liệu và cấu hình

- `numpy==2.5.5`
- `pandas==3.1.1`
- `python-dateutil==4.0.0`
- `tzdata==2026.6`
- `PyYAML==6.0.4`

### Vẽ biểu đồ

- `matplotlib==3.11.2`
- `contourpy==1.4.0`
- `cycler==0.12.1`
- `fonttools==4.69.1`
- `kiwisolver==1.5.1`
- `pillow==13.0.0`
- `pyparsing==3.3.4`

### Kiểm thử

- `pytest==9.2.0`
- `iniconfig==2.3.1`
- `pluggy==1.7.0`

### Jupyter Notebook

- `ipykernel==7.4.0`
- `ipython==9.19.1`
- `ipython_pygments_lexers==1.2.0`
- `jupyter_client==8.10.0`
- `jupyter_core==5.9.1`
- `asttokens==3.0.2`
- `comm==0.2.3`
- `debugpy==1.8.23`
- `executing==2.3.0`
- `jedi==0.20.2`
- `matplotlib-inline==0.2.2`
- `nest-asyncio2==1.7.4`
- `parso==0.8.8`
- `prompt_toolkit==3.0.53`
- `psutil==7.2.2`
- `pure_eval==0.2.4`
- `pyzmq==27.3.0`
- `stack-data==0.6.3`
- `tornado==6.6.2`
- `traitlets==5.16.1`
- `wcwidth==0.9.6`

### Thư viện phụ trợ khác

- `colorama==0.4.6`
- `packaging==26.4`
- `platformdirs==4.16.0`
- `Pygments==2.21.1`
- `typing_extensions==4.16.0`


