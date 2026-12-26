import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cuu_ho_911.lop_co_so import EmptyDataFrameError, PathNotFoundError
from cuu_ho_911.nap import NapCuocGoi911, NapThoiTiet, nap_du_lieu


@pytest.fixture
def du_lieu_911_mau() -> str:
    """Tao noi dung CSV mau chuan cho du lieu cuoc goi 911."""
    return (
        "lat,lng,desc,zip,title,timeStamp,twp,addr,e\n"
        "40.2978,-75.5812,REINDEER CT; NEW HANOVER;,19525.0,EMS: BACK PAINS,"
        "2016-01-01 00:10:52,NEW HANOVER,REINDEER CT,1\n"
        "40.2580,-75.2646,BRIAR PATH; HATFIELD;,19446.0,Traffic: VEHICLE ACCIDENT -,"
        "2016-01-01 01:29:21,HATFIELD,BRIAR PATH,1\n"
    )


@pytest.fixture
def du_lieu_thoi_tiet_mau() -> str:
    """Tao noi dung CSV mau cua Open-meteo"""
    return (
        "latitude,longitude,elevation,utc_offset_seconds,timezone,timezone_abbreviation\n"
        "40.175747,-75.357635,70.0,0,GMT,GMT\n"
        "\n"
        "time,temperature_2m (°C),snowfall (cm),wind_speed_10m (km/h),"
        "rain (mm),relative_humidity_2m (%)\n"
        "2016-01-01T05:00,6.2,0.00,11.9,0.00,60\n"
        "2016-01-01T06:00,5.6,0.00,11.8,0.00,62\n"
    )


# Kiem thu cac truong hop thuong cho nap_du_lieu va cac lop bo nap


def test_nap_du_lieu_tep_911_hop_le(tmp_path: Path, du_lieu_911_mau: str) -> None:
    """Kiem tra nap mot tep CSV 911 don le tra ve dung so dong va cot."""
    tep_csv = tmp_path / "911_1.csv"
    tep_csv.write_text(du_lieu_911_mau, encoding="utf-8")
    df = nap_du_lieu(tep_csv)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert {"lat", "lng", "title", "timeStamp", "zip", "twp", "desc", "addr"}.issubset(
        df.columns
    )


def test_nap_du_lieu_thoi_tiet_hop_le(
    tmp_path: Path, du_lieu_thoi_tiet_mau: str
) -> None:
    """Kiem tra nap thoi tiet bo di 3 dong dau va dung mui gio"""
    tep_tt = tmp_path / "open-meteo.csv"
    tep_tt.write_text(du_lieu_thoi_tiet_mau, encoding="utf-8")
    df = nap_du_lieu(tep_tt)
    assert len(df) == 2
    assert {
        "moc_thoi_gian",
        "Nhiet_do_c",
        "Tuyet_roi_cm",
        "Toc_do_gio_km/h",
        "Luong_mua_mm",
        "Do_am_%",
    }.issubset(df.columns)
    assert df["moc_thoi_gian"].iloc[0] == pd.Timestamp("2016-01-01 00:00:00")
    assert "time" not in df.columns


def test_lop_nap_truc_tiep_hop_le(
    tmp_path: Path, du_lieu_911_mau: str, du_lieu_thoi_tiet_mau: str
) -> None:
    """Kiem tra goi truc tiep phuong thuc, nap tren tung lop con"""
    tep_911 = tmp_path / "911_1.csv"
    tep_911.write_text(du_lieu_911_mau, encoding="utf-8")
    tep_tt = tmp_path / "thoi_tiet.csv"
    tep_tt.write_text(du_lieu_thoi_tiet_mau, encoding="utf-8")
    df_911 = NapCuocGoi911().nap(tep_911)
    df_tt = NapThoiTiet().nap(tep_tt)
    assert len(df_911) == 2
    assert len(df_tt) == 2


# Kiem thu cac ca bien va ngoai le


def test_nap_du_lieu_tep_911_khong_ton_tai(tmp_path: Path) -> None:
    """Ca bien: tep 911 khong ton tai"""
    tep_911 = tmp_path / "911_khong_ton_tai.csv"
    with pytest.raises(PathNotFoundError):
        nap_du_lieu(tep_911)


def test_nap_du_lieu_thoi_tiet_khong_ton_tai(tmp_path: Path) -> None:
    """Ca bien: tep thoi tiet khong ton tai"""
    tep_tt = tmp_path / "thoi_tiet_khong_ton_tai.csv"
    with pytest.raises(PathNotFoundError):
        nap_du_lieu(tep_tt)


def test_nap_du_lieu_tep_911_rong(tmp_path: Path) -> None:
    """Ca bien: tep CSV 911 co tieu de nhung khong co du lieu"""
    tep_rong = tmp_path / "911_rong.csv"
    tep_rong.write_text(
        "lat,lng,desc,zip,title,timeStamp,twp,addr,e\n", encoding="utf-8"
    )
    with pytest.raises(EmptyDataFrameError):
        nap_du_lieu(tep_rong)


def test_nap_du_lieu_thoi_tiet_rong(tmp_path: Path) -> None:
    """Ca bien: tep thoi tiet chi co metadata"""
    tep_rong = tmp_path / "open-meteo-rong.csv"
    tep_rong.write_text(
        "latitude,longitude\n40.1,-75.3\n\n"
        "time,temperature_2m (°C),snowfall (cm),"
        "wind_speed_10m (km/h),rain (mm),relative_humidity_2m (%)\n",
        encoding="utf-8",
    )
    with pytest.raises(EmptyDataFrameError):
        nap_du_lieu(tep_rong)


# Kiem thu phuong thuc dac biet __repr__ cua lop ke thua LopNapDuLieu


def test_bo_nap_repr() -> None:
    """Kiem tra __repr__ cua cac lop ke thua LopNapDuLieu."""
    assert repr(NapCuocGoi911()) == "NapCuocGoi911()"
    assert repr(NapThoiTiet()) == "NapThoiTiet()"
