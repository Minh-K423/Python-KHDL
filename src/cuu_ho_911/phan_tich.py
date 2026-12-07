from pathlib import Path
import numpy as np
import pandas as pd
import yaml
from .lop_co_so import ColumnsMissingError, EmptyColumnError, EmptyDataFrameError

CAU_HINH=Path("cau_hinh.yaml")

class PhanLoai:
    """Gan nhan thoi tiet on hoa, cuc doan theo gio, ngay"""
    def __init__(self, nguong_ret: float, nguong_tuyet: float, nguong_nong: float):
        """Khoi tao cac nguong thoi tiet:
            nguong_ret: nguong nhiet do ret (do C)
            nguong_tuyet: nguong luong tuyet roi toi thieu (cm)
            nguong_nong: nguong nhiet do nong cuc doan (do C)"""
        self._nguong_ret=float(nguong_ret)
        self._nguong_tuyet=float(nguong_tuyet)
        self._nguong_nong=float(nguong_nong)

    