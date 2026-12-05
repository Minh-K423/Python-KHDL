import pandas as pd

def lam_sach_911(df: pd.DataFrame) -> pd.DataFrame:
    df=df.drop_duplicates(supset = None, keep= "first")
    
