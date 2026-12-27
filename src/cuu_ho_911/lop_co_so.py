import os
from abc import ABC, abstractmethod
from pathlib import Path
from typing import TYPE_CHECKING

import matplotlib
import numpy as np
import pandas as pd
from matplotlib.axes import Axes

matplotlib.use("Agg")
import matplotlib.pyplot as plt

if TYPE_CHECKING:  # chi dung cho chu thich kieu, tranh import vong
    from .phan_tich import PhanTichCuuHo


class AllKindError(Exception):
    """Bo loi cua do an."""


class PathNotFoundError(AllKindError):
    """Thong bao khi khong tim thay duong dan."""


class EmptyDataFrameError(AllKindError):
    """Thong bao khi DataFrame rong."""


class ColumnsMissingError(AllKindError):
    """Thong bao khi thieu cot."""


class EmptyColumnsError(AllKindError):
    """Thong bao khi cot hoac danh sach cot rong."""


class YAMLError(AllKindError):
    """Thong bao loi file cau hinh."""


class LopNapDuLieu(ABC):
    """Lop dinh nghia giao dien nap du lieu tu tep."""

    def __init__(self) -> None:
        """Khoi tao bo dem nhat ky dong du lieu cho bo nap."""
        self.thong_ke_loai: dict[str, int] = {}

    @abstractmethod
    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Nap du lieu tu nguon va tra ve DataFrame.

        Tham so:
            duong_dan: duong dan den tep du lieu nguon.

        Tra ve:
            Bang du lieu doc duoc tu tep nguon.

        Ngoai le:
            PathNotFoundError: khi tep `duong_dan` khong ton tai.
            EmptyDataFrameError: khi tep du lieu rong.
        """

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien cho doi tuong bo nap.

        Tra ve:
            Chuoi ten lop cua doi tuong bo nap.
        """
        return f"{self.__class__.__name__}()"


class BoPhanLoai:
    """Gan nhan dieu kien thoi tiet theo gio."""

    def __init__(
        self, nguong_ret: float, nguong_tuyet: float, nguong_nong: float
    ) -> None:
        """Khoi tao bo phan loai voi cac nguong thoi tiet.

        Tham so:
            nguong_ret: nguong nhiet do ret (do C).
            nguong_tuyet: nguong luong tuyet roi toi thieu (cm).
            nguong_nong: nguong nhiet do nong cuc doan (do C).
        """
        self._nguong_ret = float(nguong_ret)
        self._nguong_tuyet = float(nguong_tuyet)
        self._nguong_nong = float(nguong_nong)

    @property
    def nguong(self) -> dict[str, float]:
        """Tra ve tu dien cac nguong thoi tiet dang cau hinh.

        Tra ve:
            Tu dien chua `nguong_ret`, `nguong_tuyet` va `nguong_nong`.
        """
        return {
            "nguong_ret": self._nguong_ret,
            "nguong_tuyet": self._nguong_tuyet,
            "nguong_nong": self._nguong_nong,
        }

    def phan_loai_theo_gio(
        self, nhiet_do: pd.Series, tuyet_roi: pd.Series
    ) -> np.ndarray:
        """Phan loai dieu kien thoi tiet theo tung gio.

        Tham so:
            nhiet_do: chuoi gia tri nhiet do theo gio (do C).
            tuyet_roi: chuoi gia tri luong tuyet roi theo gio (cm).

        Tra ve:
            Mang nhan thoi tiet (`ret_tuyet`, `nong_cuc_doan`, `on_hoa` hoac `khong_ro`).
        """
        ret_tuyet = (nhiet_do < self._nguong_ret) & (tuyet_roi > self._nguong_tuyet)
        nong = nhiet_do > self._nguong_nong
        thieu_nhiet_do = nhiet_do.isna() | tuyet_roi.isna()  # Loc cac gia tri bi rong
        return np.select(
            [thieu_nhiet_do, ret_tuyet, nong],
            ["khong_ro", "ret_tuyet", "nong_cuc_doan"],
            default="on_hoa",
        )


class BieuDo(ABC):
    """Lop cha cua cac bieu do. Tao khung hinh va luu tep."""

    ten_tep: str  # ten tep PNG, moi lop con tu dat

    def __init__(self, phan_tich: "PhanTichCuuHo") -> None:
        """Luu bo phan tich va doc ten cot tu cau hinh.

        Tham so:
            phan_tich: bo phan tich chua du lieu va cau hinh.
        """
        self._phan_tich = phan_tich
        cau_hinh = phan_tich.cau_hinh
        self._cot_thoi_gian = cau_hinh["thoi_diem"]
        self._cot_ly_do = cau_hinh["ly_do"]
        self._cac_su_co = ["tai_nan_y_te", "tai_nan_giao_thong"]
        self._nhan_su_co = [
            cau_hinh[khoa].get("ten_hien_thi", khoa) for khoa in self._cac_su_co
        ]

    @abstractmethod
    def _ve(self, ax: Axes) -> None:
        """Ve noi dung bieu do.

        Tham so:
            ax: vung ve cua matplotlib.
        """

    def luu(self, thu_muc: Path) -> Path:
        """Tao khung hinh, ve va luu thanh tep PNG.

        Tham so:
            thu_muc: thu muc chua tep.

        Tra ve:
            Duong dan cua tep vua luu.
        """
        # Buoc 1: dung khung (fig) va o ve (ax)
        fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")

        # Buoc 2-3: lop con ve net ve, dat ten o ve va nhan truc
        self._ve(ax)

        # Buoc 4: luoi ngang, day luoi xuong duoi cac net ve
        ax.grid(axis="y", linestyle="--", alpha=0.6)
        ax.set_axisbelow(True)

        # Buoc 7: luu bang fig (khong dung plt.savefig) roi dong hinh de tra bo nho
        duong_dan = Path(os.path.join(thu_muc, self.ten_tep))
        fig.savefig(duong_dan, dpi=150, bbox_inches="tight")
        plt.close(fig)
        return duong_dan
