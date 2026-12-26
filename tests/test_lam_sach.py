import sys
import pandas as pd
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cuu_ho_911.lam_sach import (
    LamSach911,
    lam_sach,
    HopNhatDuLieu,
    hop_nhat_du_lieu,
    thong_ke_lam_sach
    )
from cuu_ho_911.lop_co_so import ColumnsMissingError, EmptyDataFrameError, EmptyColumnsError

@pytest.fixture
def bo_lam_sach() -> LamSach911:
    """Khoi tao doi tuong lam sach mac dinh"""
    return LamSach911()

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

def test_lam_sach(bo_lam_sach: LamSach911, df_911_tho: pd.DataFrame)->None:
    """Kiem tra lam sach day du qua trinh: loc trung, toa do, moc gio,
    zip, text, tach title va xoa cot e
    """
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

def test_lam_sach_title(bo_lam_sach: LamSach911)->None:
    """Ca bien: Kiem tra truong hop cot title khong co dau ':' """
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

def test_lam_sach_cot_nan(bo_lam_sach: LamSach911)->None:
    """Ca bien:
    Kiem tra chuong trinh bao EmptyColumnsError khi cot bat buoc chua toan gia tri thieu
    """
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

def test_lam_sach_ham_tien_ich(df_911_tho: pd.DataFrame)->None:
    """Kiem tra ham goi nhanh lam_sach"""
    kq_lop = LamSach911().lam_sach_bang(df_911_tho)
    kq_ham = lam_sach(df_911_tho)
    pd.testing.assert_frame_equal(kq_lop,kq_ham)

def test_lam_sach_bang_rong()->None:
    """Ca bien: Kiem tra chuong trinh bao EmptyDataFrameError khi truyen vao DataFrame rong"""
    df=pd.DataFrame(
        columns=["lat", "lng", "desc", "zip", "title", "timeStamp", "twp", "addr"]
    )

    with pytest.raises(EmptyDataFrameError):
        lam_sach(df)

def test_lam_sach_thieu_cot()->None:
    """Ca bien: Kiem tra chuong trinh bao ColumnsMissingError khi thieu cot bat buoc"""
    df=pd.DataFrame(
        {
            "lat": [40.15],
            "lng": [-75.35],
            "title": ["EMS: FALL VICTIM"]
        } 
    )
    with pytest.raises(ColumnsMissingError):
        lam_sach(df)

def test_lam_sach_khong_sua_bang_goc_va_lap_lai(df_911_tho: pd.DataFrame) ->None:
    """Kiem tra lam_sach khong lam thay doi df ban dau va goi 2 lan cho 2 ket qua bang nhau"""
    ban_goc= df_911_tho.copy()
    kq_1=lam_sach(df_911_tho)
    kq_2=lam_sach(df_911_tho)
    pd.testing.assert_frame_equal(df_911_tho,ban_goc)
    pd.testing.assert_frame_equal(kq_1,kq_2)

def test_thong_ke_lam_sach_bat_bien(df_911_tho: pd.DataFrame) -> None:
    """So sanh thong_ke_lam_sach voi so lieu tren df_911_tho"""
    df_sach = lam_sach(df_911_tho)
    tk= thong_ke_lam_sach(df_911_tho, df_sach)

    assert set(tk.keys()) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa"
    }
    assert all(isinstance(v,int) for v in tk.values())
    assert tk=={
        "gia_tri_thieu": 2,
        "ban_ghi_trung": 1,
        "kieu_sai": 2,
        "danh_muc_chuan_hoa": 3
    }

def test_thong_ke_lam_sach_du_lieu_da_sach() -> None:
    """Ca bien: du lieu da sach san thi ca 4 thong ke deu bang 0"""
    df_sach = pd.DataFrame(
        {
            "lat": [40.1234],
            "lng": [-75.3456],
            "desc": ["REINDEER AVE & E MAIN ST; NORRISTOWN"],
            "zip": ["19401"],
            "title": ["EMS: BACK PAINS/INJURY"],
            "timeStamp": ["2016-01-01 00:00:00"],
            "twp": ["NORRISTOWN"],
            "addr": ["REINDEER AVE & E MAIN ST"]
        }
    )
    df_sau = lam_sach(df_sach)
    tk = thong_ke_lam_sach(df_sach, df_sau)

    assert tk == {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 0,
    }

def test_hop_nhat_du_lieu_inner() -> None:
    """Kiem tra inner join  theo moc_thoi_gian"""
    df_911 = pd.DataFrame(
        {
            "moc_thoi_gian": [
                pd.Timestamp("2016-01-01 00:00:00"),
                pd.Timestamp("2016-01-01 05:00:00")
            ],
            "nhom_su_co": ["EMS", "Traffic"]
        }
    )
    df_tt = pd.DataFrame(
        {
            "moc_thoi_gian": ["2016-01-01T00:15:00"],
            "Nhiet_do_c": [6.2],
            "Tuyet_roi_cm": [0.0],
            "Toc_do_gio_km/h": [10.0],
            "Luong_mua_mm": [0.0],
            "Do_am_%": [60]
        }
    )
    kq=hop_nhat_du_lieu(df_911,df_tt)
    assert len(kq)==1
    assert kq["moc_thoi_gian"].iloc[0]==pd.Timestamp("2016-01-01 00:00:00")
    assert kq["nhom_su_co"].iloc[0]=="EMS"
    assert kq["Nhiet_do_c"].iloc[0]==6.2

def test_hop_nhat_du_lieu_bang_rong()->None:
    """Ca bien: Kiem tra chuong trinh thong bao EmptyDataFrameError khi mot trong hai bang rong"""
    lop = HopNhatDuLieu()
    df_rong=pd.DataFrame()
    df_911=pd.DataFrame({"moc_thoi_gian": [pd.Timestamp("2016-01-01 00:00:00")]})
    df_tt=pd.DataFrame(
        {
            "moc_thoi_gian": ["2016-01-01 00:00:00"],
            "Nhiet_do_c":[6.2],
            "Tuyet_roi_cm":[0.0],
            "Toc_do_gio_km/h": [10.0],
            "Luong_mua_mm": [0.0],
            "Do_am_%": [60]
        }
    )

    with pytest.raises(EmptyDataFrameError):
        lop.hop_nhat(df_rong, df_tt)
    with pytest.raises(EmptyDataFrameError):
        lop.hop_nhat(df_911,df_rong)

def test_hop_nhat_du_lieu_thieu_cot()->None:
    """Ca bien: Kiem tra chuong trinh thong bao ColumnsMissingError khi bang thieu cot bat buoc"""
    lop=HopNhatDuLieu()
    df_911_thieu=pd.DataFrame({"nhom_su_co": ["EMS"]})
    df_911_du=pd.DataFrame({"moc_thoi_gian": [pd.Timestamp("2016-01-01 00:00:00")]})
    df_tt_thieu = pd.DataFrame({"moc_thoi_gian": ["2016-01-01 00:00:00"]})
    df_tt_du = pd.DataFrame(
        {
            "moc_thoi_gian": ["2016-01-01 00:00:00"],
            "Nhiet_do_c": [6.2],
            "Tuyet_roi_cm": [0.0],
            "Toc_do_gio_km/h": [10.0],
            "Luong_mua_mm": [0.0],
            "Do_am_%": [60]
        }
    )
    with pytest.raises(ColumnsMissingError):
        lop.hop_nhat(df_911_thieu, df_tt_du)
    with pytest.raises(ColumnsMissingError):
        lop.hop_nhat(df_911_du,df_tt_thieu)

def test_hop_nhat_du_lieu_repr()->None:
    """Kiem tra phuong thuc dac biet __repr__ cua HopNhatDuLieu"""
    assert repr(HopNhatDuLieu()) == "HopNhatDuLieu()"



    

