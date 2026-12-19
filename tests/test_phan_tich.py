import sys
from pathlib import Path

import pandas as pd
import pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(THU_MUC_GOC / "src"))
from cuu_ho_911.lop_co_so import (ColumnsMissingError, EmptyColumnsError,
                                  EmptyDataFrameError)
from cuu_ho_911.phan_tich import tong_hop, tra_loi_cau_hoi

TIM = "CARDIAC EMERGENCY"
XE = "VEHICLE ACCIDENT"


@pytest.fixture(autouse=True)
def chay_tu_thu_muc_goc(monkeypatch):
    """phan_tich doc cau_hinh.yaml theo duong dan tuong doi."""
    monkeypatch.chdir(THU_MUC_GOC)


def bang_mau() -> pd.DataFrame:
    """9 cuoc goi, dap so tinh tay.

    01/01 on hoa (20 do): tim 2, xe 1.
    02/01 ret co tuyet (-5 do, 1 cm): tim 3, xe 2.
    01/07 nong (35 do): tim 1.
    """
    cac_dong = [
        ("2016-01-01", 17, 20.0, 0.0, TIM), ("2016-01-01", 17, 20.0, 0.0, TIM),
        ("2016-01-01", 8, 20.0, 0.0, XE),
        ("2016-01-02", 17, -5.0, 1.0, TIM), ("2016-01-02", 17, -5.0, 1.0, TIM),
        ("2016-01-02", 17, -5.0, 1.0, TIM), ("2016-01-02", 8, -5.0, 1.0, XE),
        ("2016-01-02", 8, -5.0, 1.0, XE),
        ("2016-07-01", 9, 35.0, 0.0, TIM),
    ]
    return pd.DataFrame(
        [{"moc_thoi_gian": pd.Timestamp(ngay) + pd.Timedelta(hours=gio),
          "Nhiet_do_c": nhiet, "Tuyet_roi_cm": tuyet, "chi_tiet_su_co": su_co}
         for ngay, gio, nhiet, tuyet, su_co in cac_dong])


def test_tong_hop_theo_su_co():
    kq = tong_hop(bang_mau(), ["chi_tiet_su_co"]).set_index("chi_tiet_su_co")
    assert kq.loc[TIM, "so_cuoc_goi"] == 6
    assert kq.loc[XE, "so_cuoc_goi"] == 3


def test_tong_hop_danh_sach_cot_rong():
    with pytest.raises(EmptyColumnsError):
        tong_hop(bang_mau(), [])


def test_tra_loi_cau_hoi_binh_thuong():
    kq = tra_loi_cau_hoi(bang_mau())
    assert kq["%_tim_tang_ret_tuyet_so_voi_on_hoa"] == 50.0
    assert kq["%_tim_tang_nong_cuc_doan_so_voi_on_hoa"] == -50.0
    assert kq["%_tai_nan_tang_ret_tuyet_so_voi_on_hoa"] == 100.0
    assert kq["gio_cao_diem"] == 17


def test_tra_loi_cau_hoi_bang_rong():
    with pytest.raises(EmptyDataFrameError):
        tra_loi_cau_hoi(pd.DataFrame())


def test_tra_loi_cau_hoi_thieu_cot_bat_buoc():
    with pytest.raises(ColumnsMissingError):
        tra_loi_cau_hoi(bang_mau().drop(columns="Nhiet_do_c"))


def test_tra_loi_cau_hoi_cot_toan_gia_tri_thieu():
    df = bang_mau()
    df["Tuyet_roi_cm"] = float("nan")
    with pytest.raises(EmptyColumnsError):
        tra_loi_cau_hoi(df)