import sys
from pathlib import Path

import pandas as pd
import pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(THU_MUC_GOC / "src"))
from cuu_ho_911.bieu_do import ve_bieu_do
from cuu_ho_911.lam_sach import hop_nhat_du_lieu, lam_sach
from cuu_ho_911.lop_co_so import EmptyDataFrameError
from cuu_ho_911.nap import nap_du_lieu

TU_NGAY, DEN_NGAY = "2016-01-01", "2016-02-01"  # doan du lieu cat ra de kiem thu


@pytest.fixture(scope="module")
def du_lieu() -> pd.DataFrame:
    """Cat thang 1/2016 tu data/raw, lam sach roi ghep voi thoi tiet."""
    tep_911 = THU_MUC_GOC / "data" / "raw" / "911.csv"
    tep_thoi_tiet = THU_MUC_GOC / "data" / "raw" / "open-meteo-40.18N75.36W70m.csv"
    if not (tep_911.exists() and tep_thoi_tiet.exists()):
        pytest.skip("Khong co du lieu trong data/raw")
    tho = nap_du_lieu(tep_911)
    gio = pd.to_datetime(tho["timeStamp"], errors="coerce")
    cuoc_goi = lam_sach(tho[(gio >= TU_NGAY) & (gio < DEN_NGAY)])
    return hop_nhat_du_lieu(cuoc_goi, nap_du_lieu(tep_thoi_tiet))


def test_ve_bieu_do_binh_thuong(du_lieu, tmp_path):
    cac_tep = ve_bieu_do(du_lieu, tmp_path)
    assert [tep.name for tep in cac_tep] == [
        "h1_trung_binh_ngay.png", "h2_phan_tram_thay_doi.png", "h3_theo_gio.png"]
    assert all(tep.stat().st_size > 0 for tep in cac_tep)


def test_ve_bieu_do_bang_rong(du_lieu, tmp_path):
    with pytest.raises(EmptyDataFrameError):
        ve_bieu_do(du_lieu.head(0), tmp_path)
