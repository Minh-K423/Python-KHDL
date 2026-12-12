import sys
from pathlib import Path

THU_MUC_SRC = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(THU_MUC_SRC))
from cuu_ho_911.nap import nap_du_lieu
from cuu_ho_911.lam_sach import lam_sach, thong_ke_lam_sach

if __name__ == "__main__":
    df911 = nap_du_lieu(Path("data/raw/911.csv"))
    sach = lam_sach(df911)
    print(sach.head())
    print(thong_ke_lam_sach(df911, sach))
