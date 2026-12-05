import pandas as pd
from .lop_co_so import EmptyDataFrameError, ColumnsMissingError

class Lam_sach_911:
    """loc du lieu loi va chuan hoa cac cuoc goi 911."""
    COT={"lat","lng","desc","zip","title","timeStamp","twp","addr"}
    
    def __init__(self, 
                 coor_limits: tuple[float, float, float, float]=(39.5, 41, -76.5, -74.5)) -> None:
        self.lat_min, self.lat_max, self.lng_min, self.lng_max = coor_limits
    
    def chuan_hoa_cot_zip(cot_zip: pd.Series) -> pd.Series:
        """Chuan hoa cot ma buu chinh thanh chuoi 5 chu so, dien 'KHONG_RO' neu thieu."""
        return(
            cot_zip.astype("Int64")
            .astype("string")
            .str.zfill(5)
            .fillna("KHONG_RO")
        )
    
    def kiem_tra_hop_le(self, df: pd.DataFrame) -> None:
        if df is None:
            raise EmptyDataFrameError(f"DataFrame rong")
        thieu= self.COT_BAT_BUOC - set(df.columns)
        if thieu:
            raise ColumnsMissingError(f"Thieu cot: {sorted(thieu)}")
        for cot in self.COT_BAT_BUOC:
            if df[cot].isna().all():
                raise EmptyDataFrameError(f"Cot {cot} chua toan gia tri thieu")
        
    
    def lam_sach_911(self, df: pd.DataFrame) -> pd.DataFrame:
        df=df.drop_duplicates(supset = None, keep= "first")
        df["moc_thoi_gian"]=pd.to_datetime(df["timeStamp"],errors="coerce").dt.floor("h")
        df.drop(columns=["timeStamp"])
        
    
