from pathlib import Path
import pandas as pd
from .lop_co_so import LopNapDuLieu,PathNotFoundError, EmptyDataFrameError

class NapCuocGoi911(LopNapDuLieu):
    """Bo nap du lieu cuoc goi khan cap 911 tu tep CSV hoac thu muc."""

    def nap(self,duong_dan: str | Path) -> pd.DataFrame:
        """Nap du lieu cuoc goi 911 tu tep CSV"""
        p=Path(duong_dan)
        if not p.exists():
            raise PathNotFoundError(f"Khong tim thay nguon du lieu: {p}")
        df=pd.read_csv(p,sep=",")
        if df.empty:
            raise EmptyDataFrameError(f"Bang du lieu 911 tai {p} rong")
        return df


class NapThoiTiet(LopNapDuLieu):
    """Bo nap du lieu khi tuong Open-Meteo va quy doi mui gio dia phuong."""
    doi_ten={"temperature_2m (°C)": "Nhiet_do_c",
                 "snowfall (cm)": "Tuyet_roi_cm",
                   "wind_speed_10m (km/h)": "Toc_do_gio_km/h",
                   "rain (mm)": "Luong_mua_mm",
                   "relative_humidity_2m (%)": "Do_am_%" 
                   }

    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Nap du lieu thoi tiet tu tep CSV"""
        p=Path(duong_dan)
        if not p.exists():
            raise PathNotFoundError(f"Khong tim thay nguon du lieu: {p}")
        df=pd.read_csv(p,skiprows=3)
        if df.empty:
            raise EmptyDataFrameError(f"bang du lieu thoi tiet tai {p} rong")
        df["moc_thoi_gian"]= (pd.to_datetime(df["time"])
                            .dt.tz_localize("UTC")
                            .dt.tz_convert("America/New_York")
                            .dt.tz_localize(None)
                            )
        df=df.drop_duplicates(subset=["moc_thoi_gian"],keep="first")
        return df.rename(columns=self.doi_ten).drop(columns=["time"])


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Ham nap du lieu tu mot tep trong du an"""
    p=Path(duong_dan)
    if "911" in p.stem.lower():
        return NapCuocGoi911().nap(p)
    return NapThoiTiet().nap(p)
    
