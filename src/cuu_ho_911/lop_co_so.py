from abc import ABC, abstractmethod
from pathlib import Path
import numpy as np
import pandas as pd


class AllKindError(Exception):
    """Bo loi cua do an"""

class PathNotFoundError(AllKindError):
    """Thong bao khi khong tim thay duong dan"""

class EmptyDataFrameError(AllKindError):
    """Thong bao khi DataFrame rong"""

class ColumnsMissingError(AllKindError):
    """Thong bao khi thieu cot"""

class EmptyColumnError(AllKindError):
    """Thong bao khi cot rong"""

class YAMLError(AllKindError):
    """Thong bao loi file cau hinh"""

class EmptyColumnsError(AllKindError):
    """Thong bao loi danh sach cot trong "theo" bi rong"""

class LopNapDuLieu(ABC):
    """Lop dinh nghia giao dien nap du lieu tu tep"""
    @abstractmethod
    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Nap du lieu tu nguon va tra ve dataframe"""

    def __repr__(self) -> str:
        """"""
        return f"{self.__class__.__name__}"

    

class BoPhanLoai:
    """Gan nhan dieu kien thoi tiet theo gio"""
    def __init__(self, nguong_ret: float, nguong_tuyet: float, nguong_nong: float) -> None:
        """Khoi tao bo phan loai cac nguong thoit tiet:
            nguong_ret: nguong nhiet do ret (do C)
            nguong_tuyet: nguong luong tuyet roi toi thieu (cm)
            nguong_nong: nguong nhiet do nong cuc doan"""
        self._nguong_ret=float(nguong_ret)
        self._nguong_tuyet=float(nguong_tuyet)
        self._nguong_nong=float(nguong_nong)

    @property
    def nguong(self) -> dict[str, float]:
        """Tra ve dict cac nguong thoi tiet"""
        return {"nguong_ret": self._nguong_ret,
                "nguong_tuyet": self._nguong_tuyet,
                "nguong_nong": self._nguong_nong}

    def phan_loai_theo_gio(self, nhiet_do: pd.Series, tuyet_roi: pd.Series) -> np.ndarray:
        """Phan loai thoi tiet theo tung gio"""
        ret_tuyet= (nhiet_do < self._nguong_ret) & (tuyet_roi > self._nguong_tuyet)
        nong= nhiet_do > self._nguong_nong
        return np.select([ret_tuyet, nong], ["ret_tuyet", "nong_cuc_doan"], default="on_hoa")

    
        
