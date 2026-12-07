from abc import ABC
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

class LopNapDuLieu(ABC):
    """"""

class BoPhanTich(ABC):
    """"""