import sys
import pandas as pd
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cuu_ho_911.lam_sach import Lam_sach_911, lam_sach
from cuu_ho_911.lop_co_so import ColumnsMissingError, EmptyDataFrameError, EmptyColumnsError

@pytest.fixture
def bo_lam_sach() -> Lam_sach_911:
    """Khoi tao doi tuong lam sach mac dinh"""
    return Lam_sach_911()

@pytest.fixture
def df_911_tho() -> pd.DataFrame:
    """Tao bang du lieu 911 tho"""
    return pd.DataFrame(
        {
            "lat": [
                40.1234,
                40.1234,
                10.0000,
                40.2345,
                40.3456
            ],
            "lng": [
                -75.3456,
                -75.3456,
                -75.3456,
                -75.4567,
                -75.5678
            ],
            "desc": [
                "  REINDEER AVE & E MAIN ST; NORRISTOWN  ",
                "  REINDEER AVE & E MAIN ST; NORRISTOWN  ",
                "NGOAI VUNG",
                "LOI THOI GIAN",
                None
            ],
            "zip": [19401.0, 19401.0, 19401.0, 19403.0, None],
            "title": [
                "EMS: BACK PAINS/INJURY -",
                "EMS: BACK PAINS/INJURY -",
                "Fire: FIRE ALARM",
                "Traffic: VEHICLE ACCIDENT -",
                "Traffic: DISABLED VEHICLE - "
            ],
            "timeStamp": [
                "2016-01-01 00:15:42",
                "2016-01-01 00:15:42",
                "2016-01-01 01:00:00",
                "khong_phai_ngay_gio",
                "2016-01-01 02:45:10"
            ],
            "twp": ["norristown", "norristown", "ABINGTON", "UPPER MERION", None],
            "addr": [
                "REINDEER AVE & E MAIN ST",
                "REINDEER AVE & E MAIN ST",
                "OLD YORK RD",
                "W DEKALB PIKE",
                None
            ],
            "e": [1, 1, 1, 1, 1]
        }
    )

def test_lam_sach(bo_lam_sach: Lam_sach_911, df_911_tho: pd.DataFrame)->None:
    """Kiem tra lam sach day du qua trinh: loc trung, toa do, moc gio, zip, text, tach title va xoa cot e"""
    kq=bo_lam_sach.lam_sach_bang(df_911_tho)
    assert len(kq)==2
    assert list(kq.index)==[0,1]
    assert "e" not in kq.columns
    
    assert kq["moc_thoi_gian"].iloc[0]==pd.Timestamp("2016-01-01 00:00:00")
    assert kq["moc_thoi_gian"].iloc[1]==pd.Timestamp("2016-01-01 02:00:00")
    
    assert kq["zip"].iloc[0]=="19401"
    assert kq["zip"].iloc[1]=="KHONG_RO"

    assert kq["twp"].iloc[0]=="NORRISTOWN"
    assert kq["twp"].iloc[1]=="KHONG_RO"
    assert kq["desc"].iloc[0]=="REINDEER AVE & E MAIN ST; NORRISTOWN"
    assert kq["desc"].iloc[1]=="KHONG_RO"
    assert kq["addr"].iloc[1]=="KHONG_RO"

    assert kq["nhom_su_co"].tolist()==["EMS","Traffic"]
    assert kq["chi_tiet_su_co"].tolist()==[
        "BACK PAINS/INJURY",
        "DISABLED VEHICLE"
    ]

def test_lam_sach_title(bo_lam_sach: Lam_sach_911)->None:
    """Kiem tra truong hop cot title khong co dau ':' """
    df=pd.DataFrame(
        {
            "lat": [40.15],
            "lng": [-75.35],
            "desc": ["MO TA"],
            "zip": ["19401"],
            "title": ["SU CO KHAC"],
            "timeStamp": ["2016-01-01 08:30:00"],
            "twp": ["NORRISTOWN"],
            "addr": ["MAIN ST"]
        }
    )
    kq= bo_lam_sach.lam_sach_bang(df)
    assert kq["nhom_su_co"].iloc[0]=="SU CO KHAC"
    assert kq["chi_tiet_su_co"].iloc[0]==""

def test_lam_sach_bang_rong(bo_lam_sach: Lam_sach_911)->None:
    """Kiem tra chuong trinh bao EmptyDataFrameError khi truyen vao DataFrame rong"""
    df=pd.DataFrame(
        columns=["lat", "lng", "desc", "zip", "title", "timeStamp", "twp", "addr"]
    )

    with pytest.raises(EmptyDataFrameError):
        bo_lam_sach.lam_sach_bang(df)

def test_lam_sach_thieu_cot(bo_lam_sach: Lam_sach_911)->None:
    """Kiem tra chuong trinh bao ColumnsMissingError khi thieu cot bat buoc"""
    df=pd.DataFrame(
        {
            "lat": [40.15],
            "lng": [-75.35],
            "title": ["EMS: FALL VICTIM"]
        } 
    )
    with pytest.raises(ColumnsMissingError):
        bo_lam_sach.lam_sach_bang(df)

def test_lam_sach_cot_NaN(bo_lam_sach: Lam_sach_911)->None:
    """Kiem tra chuong trinh bao EmptyColumnsError khi cot bat buoc chua toan gia tri thieu"""
    df=pd.DataFrame(
        {
            "lat": [40.15],
            "lng": [-75.35],
            "desc": [None],
            "zip": ["19401"],
            "title": ["EMS: FALL VICTIM"],
            "timeStamp": ["2016-01-01 08:30:00"],
            "twp": ["NORRISTOWN"],
            "addr": ["MAIN ST"]
        }
    )
    with pytest.raises(EmptyColumnsError):
        bo_lam_sach.lam_sach_bang(df)

def test_ham_tien_ich(df_911_tho: pd.DataFrame)->None:
    """Kiem tra ham goi nhanh lam_sach"""
    kq_lop = Lam_sach_911().lam_sach_bang(df_911_tho)
    kq_ham = lam_sach(df_911_tho)
    pd.testing.assert_frame_equal(kq_lop,kq_ham)




