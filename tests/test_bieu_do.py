import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from cuu_ho_911.bieu_do import ve_bieu_do
from cuu_ho_911.lop_co_so import (ColumnsMissingError, EmptyColumnsError,
                                  EmptyDataFrameError)


def bang_mau() -> pd.DataFrame:
    """9 cuoc goi: 1 ngay on hoa (20 do), 1 ngay ret co tuyet (-5 do), 1 ngay nong (35 do)."""
    tim, xe = ("EMS", "CARDIAC EMERGENCY"), ("Traffic", "VEHICLE ACCIDENT")
    # (ngay, gio, nhiet do, tuyet roi, nhom, chi tiet)
    cac_dong = [
        ("2016-01-01", 17, 20.0, 0.0, *tim), ("2016-01-01", 17, 20.0, 0.0, *tim),
        ("2016-01-01", 8, 20.0, 0.0, *xe),
        ("2016-01-02", 17, -5.0, 1.0, *tim), ("2016-01-02", 17, -5.0, 1.0, *tim),
        ("2016-01-02", 8, -5.0, 1.0, *xe), ("2016-01-02", 8, -5.0, 1.0, *xe),
        ("2016-07-01", 9, 35.0, 0.0, *tim), ("2016-07-01", 17, 35.0, 0.0, *xe),
    ]
    return pd.DataFrame(
        [{"moc_thoi_gian": pd.Timestamp(ngay) + pd.Timedelta(hours=gio),
          "Nhiet_do_c": nhiet, "Tuyet_roi_cm": tuyet,
          "nhom_su_co": nhom, "chi_tiet_su_co": chi_tiet}
         for ngay, gio, nhiet, tuyet, nhom, chi_tiet in cac_dong])


def test_ve_bieu_do_binh_thuong(tmp_path):
    cac_tep = ve_bieu_do(bang_mau(), tmp_path)
    assert [tep.name for tep in cac_tep] == [
        "h1_trung_binh_ngay.png", "h2_phan_tram_thay_doi.png", "h3_theo_gio.png"]
    assert all(tep.stat().st_size > 0 for tep in cac_tep)


def test_ve_bieu_do_bang_rong(tmp_path):
    with pytest.raises(EmptyDataFrameError):
        ve_bieu_do(pd.DataFrame(), tmp_path)


def test_ve_bieu_do_thieu_cot_bat_buoc(tmp_path):
    with pytest.raises(ColumnsMissingError):
        ve_bieu_do(bang_mau().drop(columns="Nhiet_do_c"), tmp_path)


def test_ve_bieu_do_cot_toan_gia_tri_thieu(tmp_path):
    df = bang_mau()
    df["Tuyet_roi_cm"] = float("nan")
    with pytest.raises(EmptyColumnsError):
        ve_bieu_do(df, tmp_path)