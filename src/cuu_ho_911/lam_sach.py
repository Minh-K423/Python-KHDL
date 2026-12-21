import pandas as pd
from .lop_co_so import EmptyDataFrameError, ColumnsMissingError, EmptyColumnsError

class Lam_sach_911:
    """loc du lieu loi va chuan hoa cac cuoc goi 911."""
    COT={"lat","lng","desc","zip","title","timeStamp","twp","addr"}
    
    def __init__(self, 
                 coor_limits: tuple[float, float, float, float]=(39.5, 41, -76.5, -74.5)) -> None:
        self.lat_min, self.lat_max, self.lng_min, self.lng_max = coor_limits
    
    @staticmethod
    def chuan_hoa_cot_zip(cot_zip: pd.Series) -> pd.Series:
        """Chuan hoa cot ma buu chinh thanh chuoi 5 chu so, dien 'KHONG_RO' neu thieu."""
        return(
            pd.to_numeric(cot_zip, errors="coerce").astype("Int64")
            .astype("string")
            .str.zfill(5)
            .fillna("KHONG_RO")
        )
    
    def kiem_tra_hop_le(self, df: pd.DataFrame) -> None:
        if df.empty:
            raise EmptyDataFrameError(f"DataFrame rong")
        thieu= self.COT - set(df.columns)
        if thieu:
            raise ColumnsMissingError(f"Thieu cot: {sorted(thieu)}")
        for cot in self.COT:
            if df[cot].isna().all():
                raise EmptyColumnsError(f"Cot {cot} chua toan gia tri thieu")
        
    
    def lam_sach_bang(self, df: pd.DataFrame) -> pd.DataFrame:
        self.kiem_tra_hop_le(df)
        kq_df=df.drop_duplicates(subset = None, keep= "first").copy()
        dung_vi_tri=(kq_df["lat"].between(self.lat_min,self.lat_max) 
                     & kq_df["lng"].between(self.lng_min,self.lng_max)
                     )
        kq_df=kq_df[dung_vi_tri].copy()
        kq_df["timeStamp"]=pd.to_datetime(kq_df["timeStamp"],errors="coerce")
        kq_df=kq_df.dropna(subset=["timeStamp"]).copy()
        kq_df["moc_thoi_gian"]=kq_df["timeStamp"].dt.floor("h")
        kq_df["zip"]=self.chuan_hoa_cot_zip(kq_df["zip"])
        kq_df["twp"]=kq_df["twp"].fillna("KHONG_RO").astype(str).str.strip().str.upper()        
        kq_df["addr"]=kq_df["addr"].fillna("KHONG_RO").astype(str).str.strip()
        kq_df["desc"]=kq_df["desc"].fillna("KHONG_RO").astype(str).str.strip()
        tach=kq_df["title"].str.split(":",n=1,expand=True)
        kq_df["nhom_su_co"]=tach[0].str.strip()
        kq_df["chi_tiet_su_co"]=(
            tach[1].fillna("").str.rstrip(" -").str.strip() if tach.shape[1] >1 else ""
        )
        return kq_df.drop(columns=["e"], errors="ignore").reset_index(drop=True)

def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """lam sach bang du lieu cuoc goi 911, khong lam thay doi bang goc.
    Tham so:
        df: bang du lieu tho ban dau.
    Tra ve:
        ban sao bang du lieu da duoc lam sach va chuan hoa.
    Ngoai le:
        EmptyDataFrameError: khi bang rong
        ColumnsMissingError: khi thieu mot trong cac cot bat buoc
        EmptyColumnError: Khi cot chua toan gia tri thieu
    """
    return Lam_sach_911().lam_sach_bang(df)

def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Doi chieu du lieu truoc va sau khi lam sach de dem so loai khuyet tat.
    Tham so:
        truoc: bang du lieu truoc khi duoc lam sach
        sau: bang du lieu sau khi lam sach
    Tra ve:
        mot tu dien co khoa la cac khuyet tat va gia tri la cac gia tri nguyen
    """
    ban_ghi_trung= int(truoc.duplicated().sum())
    khong_trung = truoc.drop_duplicates()
    loi_toa_do= ~(
        khong_trung["lat"].between(39.5,41)
        & khong_trung["lng"].between(-76.5,-74.5)
    )
    hop_le = khong_trung[~loi_toa_do]
    loi_thoi_gian = pd.to_datetime(hop_le["timeStamp"], errors="coerce").isna()
    hop_le_hon= hop_le[~loi_thoi_gian]
    loi_zip = (
        hop_le_hon["zip"].notna()
        & pd.to_numeric(hop_le_hon["zip"], errors="coerce").isna()
    )
    kieu_sai = int(loi_toa_do.sum() + loi_thoi_gian.sum() + loi_zip.sum())
    gia_tri_thieu= int(hop_le_hon[["zip", "twp"]].isna().sum().sum())
    twp_hop_le=hop_le_hon["twp"].dropna().astype(str)
    loi_twp= twp_hop_le != twp_hop_le.str.strip().str.upper()
    title_chuan_hoa = hop_le_hon["title"].dropna().astype(str)
    loi_title = title_chuan_hoa.str.endswith("-") | (
        title_chuan_hoa != title_chuan_hoa.str.strip()
    )
    danh_muc_chuan_hoa=int(loi_title.sum()+loi_twp.sum())
    return {
        "gia_tri_thieu": gia_tri_thieu,
        "ban_ghi_trung": ban_ghi_trung,
        "kieu_sai":kieu_sai,
        "danh_muc_chuan_hoa":danh_muc_chuan_hoa
    }

class HopNhatDuLieu:
    """Lop hop nhat bang cuoc goi 911 da lam sach voi bang thoi tiet theo gio"""
    cot_key={"moc_thoi_gian"}
    cot_bat_buoc_tt={
        "moc_thoi_gian",
        "Nhiet_do_c",
        "Tuyet_roi_cm",
        "Toc_do_gio_km/h",
        "Luong_mua_mm",
        "Do_am_%"
    }
    def hop_nhat(self, df_911: pd.DataFrame,df_tt:pd.DataFrame)->pd.DataFrame:
        """Ghep bang 911 va thoi tiet dua tren cot key la 'moc_thoi_gian' """
        if df_911.empty:
            raise EmptyDataFrameError("Bang du lieu 911 rong, khong the hop nhat")
        if df_tt.empty:
            raise EmptyDataFrameError("Bang du lieu thoi tiet rong, khong the hop nhat")
        thieu_911=self.cot_key - set(df_911.columns)
        if thieu_911:
            raise ColumnsMissingError(f"Bang 911 thieu cot bat buoc de hop nhat: {sorted(thieu_911)}")
        thieu_tt=self.cot_bat_buoc_tt - set(df_tt.columns)
        if thieu_tt:
            raise ColumnsMissingError(f"Bang thoi tiet thieu cot bat buoc: {sorted(thieu_tt)}")
        bang_911=df_911.copy()
        bang_tt=df_tt.copy()
        bang_tt["moc_thoi_gian"]=pd.to_datetime(bang_tt["moc_thoi_gian"]).dt.floor("h")
        df_ket_qua = pd.merge(bang_911,bang_tt,on="moc_thoi_gian",how="inner")
        return df_ket_qua
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}()"

def hop_nhat_du_lieu(df_911:pd.DataFrame, df_tt: pd.DataFrame)->pd.DataFrame:
    """Ham goi nhanh bo hop nhat du lieu"""
    return HopNhatDuLieu().hop_nhat(df_911,df_tt)

