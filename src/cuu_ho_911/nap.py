from pathlib import Path

import pandas as pd

from .lop_co_so import EmptyDataFrameError, LopNapDuLieu, PathNotFoundError


class NapCuocGoi911(LopNapDuLieu):
    """Bo nap du lieu cuoc goi khan cap 911 tu tep CSV."""

    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Nap du lieu cuoc goi 911 tu tep CSV.

        Tham so:
            duong_dan: duong dan den tep CSV du lieu 911.

        Tra ve:
            Bang du lieu cuoc goi 911 doc tu tep CSV.

        Ngoai le:
            PathNotFoundError: khi tep `duong_dan` khong ton tai.
            EmptyDataFrameError: khi tep CSV khong co dong du lieu nao.
        """
        p = Path(duong_dan)
        if not p.exists():
            raise PathNotFoundError(f"Khong tim thay nguon du lieu: {p}")
        df = pd.read_csv(p, sep=",")
        if df.empty:
            raise EmptyDataFrameError(f"Bang du lieu 911 tai {p} rong")
        self.thong_ke_loai = {
            "so_dong_vao": len(df),
            "so_dong_ra": len(df),
            "so_dong_bi_loai": 0,
        }
        return df


class NapThoiTiet(LopNapDuLieu):
    """Bo nap du lieu khi tuong Open-Meteo va quy doi mui gio dia phuong."""

    doi_ten = {
        "temperature_2m (°C)": "Nhiet_do_c",
        "snowfall (cm)": "Tuyet_roi_cm",
        "wind_speed_10m (km/h)": "Toc_do_gio_km/h",
        "rain (mm)": "Luong_mua_mm",
        "relative_humidity_2m (%)": "Do_am_%",
    }

    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Nap du lieu thoi tiet Open-Meteo tu tep CSV va quy doi mui gio.

        Tham so:
            duong_dan: duong dan den tep CSV du lieu thoi tiet.

        Tra ve:
            Bang du lieu thoi tiet da doi ten cot, quy doi mui gio va loai trung.

        Ngoai le:
            PathNotFoundError: khi tep `duong_dan` khong ton tai.
            EmptyDataFrameError: khi tep CSV khong co dong du lieu nao.
        """
        p = Path(duong_dan)
        if not p.exists():
            raise PathNotFoundError(f"Khong tim thay nguon du lieu: {p}")
        df = pd.read_csv(p, skiprows=3)
        if df.empty:
            raise EmptyDataFrameError(f"Bang du lieu thoi tiet tai {p} rong")
        so_dong_vao = len(df)
        df["moc_thoi_gian"] = (
            pd.to_datetime(df["time"])
            .dt.tz_localize("UTC")
            .dt.tz_convert("America/New_York")
            .dt.tz_localize(None)
        )
        df = df.drop_duplicates(subset=["moc_thoi_gian"], keep="first")
        so_dong_ra = len(df)
        so_dong_trung = so_dong_vao - so_dong_ra
        self.thong_ke_loai = {
            "so_dong_vao": so_dong_vao,
            "so_dong_ra": so_dong_ra,
            "so_dong_bi_loai": so_dong_trung,
            "trung_moc_thoi_gian_dst": so_dong_trung,
        }
        return df.rename(columns=self.doi_ten).drop(columns=["time"])


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Ham goi nhanh de nap du lieu 911 hoac thoi tiet tu mot tep CSV.

    Tham so:
        duong_dan: duong dan den tep CSV can nap.

    Tra ve:
        Bang du lieu da duoc nap bang lop tuong ung.

    Ngoai le:
        PathNotFoundError: khi tep `duong_dan` khong ton tai.
        EmptyDataFrameError: khi tep CSV khong co dong du lieu nao.
    """
    p = Path(duong_dan)
    if "911" in p.stem.lower():
        return NapCuocGoi911().nap(p)
    return NapThoiTiet().nap(p)
