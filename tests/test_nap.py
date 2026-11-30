import sys
from pathlib import Path
import pandas as pd

THU_MUC_SRC= Path(__file__).resolve().parent.parent/ "src"
sys.path.insert(0,str(THU_MUC_SRC))
from cuu_ho_911.nap import nap_du_lieu

if __name__ == "__main__":
    p1=Path("data/raw/911.csv")
    p2=Path("data/raw/open-meteo-40.18N75.36W70m.csv")
    df911=nap_du_lieu(p1)
    dfmeteo=nap_du_lieu(p2)
    print(df911.head())
    print(dfmeteo.head())