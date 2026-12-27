import numpy as np
import pandas as pd

from .cau_hinh import doc_cau_hinh
from .lop_co_so import (
    BoPhanLoai,
    ColumnsMissingError,
    EmptyColumnsError,
    EmptyDataFrameError,
    YAMLError,
)


class PhanTichCuuHo:
    """Tong hop, thong ke, mo ta va tra loi cau hoi phan tich."""

    def __init__(
        self, df: pd.DataFrame, phan_loai: BoPhanLoai, cau_hinh: dict[str, object]
    ) -> None:
        """Khoi tao bo phan tich voi du lieu, bo phan loai va cau hinh.

        Tham so:
            df: bang du lieu da lam sach va hop nhat tu 2 nguon.
            phan_loai: doi tuong `BoPhanLoai` dung de gan nhan thoi tiet.
            cau_hinh: tu dien tham so lay tu muc `phan_tich` cua file `cau_hinh.yaml`.

        Ngoai le:
            EmptyDataFrameError: khi bang du lieu truyen vao rong hoac None.
            YAMLError: khi cau hinh thieu khoa hoac sai dinh dang.
            ColumnsMissingError: khi bang thieu cot bat buoc theo cau hinh.
            EmptyColumnsError: khi mot cot bat buoc chua toan bo gia tri thieu.
        """
        if df is None or df.empty:
            raise EmptyDataFrameError("Bang du lieu bi rong")

        self._phan_loai = phan_loai
        self._cau_hinh = cau_hinh

        # Kiem tra cac ly do co bi trong khong

        can_lay_nhom = False
        for loai_tai_nan in ("tai_nan_y_te", "tai_nan_giao_thong"):
            thong_tin_tai_nan = cau_hinh.get(loai_tai_nan)
            if not isinstance(thong_tin_tai_nan, dict):
                raise YAMLError(f"Khoa {loai_tai_nan} phai la mot dict")

            chi_tiet_tai_nan = thong_tin_tai_nan.get("chi_tiet")
            if isinstance(chi_tiet_tai_nan, str):
                chi_tiet_tai_nan = [chi_tiet_tai_nan]
                # Kiem tra xem gia tri chi_tiet co phai la mot string

            if not isinstance(chi_tiet_tai_nan, list) or not chi_tiet_tai_nan:
                raise YAMLError(
                    f"Khoa {loai_tai_nan}.chi_tiet phai la mot danh sach khong rong"
                )

            if thong_tin_tai_nan.get("nhom"):
                can_lay_nhom = True

        cac_cot = [
            self._lay_cau_hinh("thoi_diem"),
            self._lay_cau_hinh("nhiet_do"),
            self._lay_cau_hinh("tuyet_roi"),
            self._lay_cau_hinh("ly_do"),
        ]

        if can_lay_nhom:
            cac_cot.append(self._lay_cau_hinh("nhom_su_co"))

        cot_thieu = [cot for cot in cac_cot if cot not in df.columns]
        if cot_thieu:
            raise ColumnsMissingError(f"Thieu cot bat buoc: {cot_thieu}")

        for cot in cac_cot:
            if df[cot].isna().all():
                raise EmptyColumnsError(f"Cot {cot} chua toan bo gia tri thieu")

        self._df = df.copy()
        cot_thoi_gian = self._lay_cau_hinh("thoi_diem")
        self._df[cot_thoi_gian] = pd.to_datetime(self._df[cot_thoi_gian])

    def _lay_cau_hinh(self, khoa: str) -> str:
        """Lay gia tri chuoi cua mot khoa tu cau hinh phan tich.

        Tham so:
            khoa: ten khoa cau hinh can lay.

        Tra ve:
            Gia tri chuoi hop le tuong ung voi `khoa`.

        Ngoai le:
            YAMLError: khi `khoa` khong ton tai, khong phai chuoi hoac rong.
        """
        gia_tri = self._cau_hinh.get(khoa)
        if not isinstance(gia_tri, str) or not gia_tri.strip():
            raise YAMLError(f"Khoa {khoa} bi thieu hoac bi sai")
        return gia_tri

    @property
    def cau_hinh(self) -> dict[str, object]:
        """Tra ve ban sao cau hinh phan tich.

        Tra ve:
            Tu dien ban sao cua cau hinh phan tich hien tai.
        """
        return dict(self._cau_hinh)

    def __len__(self) -> int:
        """Dem so dong cua bang du lieu dang phan tich.

        Tra ve:
            So dong cua bang du lieu `self._df`.
        """
        return len(self._df)

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta doi tuong `PhanTichCuuHo`.

        Tra ve:
            Chuoi tom tat so dong du lieu va bo phan loai.
        """
        return f"PhanTichCuuHo(so dong: {len(self._df)}, BoPhanLoai: {self._phan_loai})"

    @staticmethod
    def phan_tram_tang(cuc_doan: float, binh_thuong: float) -> float:
        """Tinh phan tram thay doi giua ngay cuc doan va ngay binh thuong.

        Tham so:
            cuc_doan: gia tri ngay so sanh (`ret_tuyet` hoac `nong_cuc_doan`).
            binh_thuong: gia tri lam moc so sanh (`on_hoa`).

        Tra ve:
            Phan tram chenh lech giua `cuc_doan` va `binh_thuong`, lam tron 2 chu so thap phan.
        """
        if binh_thuong <= 0:
            return 0.0
        ty_le = ((cuc_doan - binh_thuong) / binh_thuong) * 100.0
        return round(float(ty_le), 2)

    def gan_nhan_ngay(self) -> tuple[pd.DataFrame, dict[str, int]]:
        """Goi `BoPhanLoai` de gan nhan thoi tiet tung gio roi tong hop theo ngay.

        Tra ve:
            Cap `(df_ket_qua, so_ngay)` gom DataFrame co cot `nhom_thoi_tiet` va tu dien so ngay moi nhom.

        Ngoai le:
            YAMLError: khi thieu khoa ten cot trong cau hinh.
        """
        cot_thoi_gian = self._lay_cau_hinh("thoi_diem")
        cot_nhiet_do = self._lay_cau_hinh("nhiet_do")
        cot_tuyet = self._lay_cau_hinh("tuyet_roi")
        df_chinh = self._df.copy()
        df_chinh["_ngay"] = df_chinh[cot_thoi_gian].dt.date
        df_chinh["_nhan_gio"] = self._phan_loai.phan_loai_theo_gio(
            df_chinh[cot_nhiet_do], df_chinh[cot_tuyet]
        )
        df_chinh["_ret"] = df_chinh["_nhan_gio"] == "ret_tuyet"
        df_chinh["_nong"] = df_chinh["_nhan_gio"] == "nong_cuc_doan"
        df_chinh["_co_du_lieu"] = df_chinh["_nhan_gio"] != "khong_ro"
        bang = df_chinh.groupby("_ngay", as_index=False).agg(
            co_ret=("_ret", "any"),
            co_nong=("_nong", "any"),
            co_du_lieu=("_co_du_lieu", "any"),
        )
        bang["nhom_thoi_tiet"] = np.select(
            [~bang["co_du_lieu"], bang["co_ret"], bang["co_nong"]],
            ["khong_ro", "ret_tuyet", "nong_cuc_doan"],
            default="on_hoa",
        )
        dem_ngay = bang["nhom_thoi_tiet"].value_counts().to_dict()
        so_ngay = {
            nhom: int(dem_ngay.get(nhom, 0))
            for nhom in ("ret_tuyet", "nong_cuc_doan", "on_hoa")
        }
        df_ket_qua = df_chinh.merge(
            bang[["_ngay", "nhom_thoi_tiet"]], on="_ngay", how="left"
        )
        return df_ket_qua, so_ngay

    def dk_su_co(self, df: pd.DataFrame, khoa_su_co: str) -> pd.Series:
        """Loc cac dong khop `chi_tiet_su_co` va `nhom_su_co` neu co trong cau hinh.

        Tham so:
            df: bang du lieu can kiem tra.
            khoa_su_co: khoa su co trong cau hinh (`tai_nan_y_te` hoac `tai_nan_giao_thong`).

        Tra ve:
            Chuoi boolean `pd.Series` danh dau cac dong thoa dieu kien.

        Ngoai le:
            YAMLError: khi thieu khoa ten cot trong cau hinh.
        """
        thong_tin_tai_nan = self._cau_hinh[khoa_su_co]
        cot_ly_do = self._lay_cau_hinh("ly_do")

        chi_tiet_tai_nan = thong_tin_tai_nan["chi_tiet"]
        if isinstance(chi_tiet_tai_nan, str):
            chi_tiet_tai_nan = [chi_tiet_tai_nan]

        dieu_kien = df[cot_ly_do].isin(chi_tiet_tai_nan)

        nhom = thong_tin_tai_nan.get("nhom")
        if nhom:
            cot_nhom = self._lay_cau_hinh("nhom_su_co")
            ds_nhom = [nhom] if isinstance(nhom, str) else nhom
            dieu_kien &= df[cot_nhom].isin(ds_nhom)
        return dieu_kien

    def dk_tat_ca_su_co(self, df: pd.DataFrame) -> pd.Series:
        """Loc tat ca cuoc goi thuoc hai nhom su co muc tieu.

        Tham so:
            df: bang du lieu can loc.

        Tra ve:
            Chuoi boolean `pd.Series` danh dau cac dong thuoc su co y te hoac giao thong.
        """
        return self.dk_su_co(df, "tai_nan_y_te") | self.dk_su_co(
            df, "tai_nan_giao_thong"
        )

    def trung_binh_ngay(
        self,
        df_gan_nhan: pd.DataFrame,
        so_ngay: dict[str, int],
        su_co: str,
        nhom_thoi_tiet: str,
    ) -> float:
        """Tinh so cuoc goi trung binh moi ngay cho mot su co va mot nhom thoi tiet.

        Tham so:
            df_gan_nhan: bang du lieu da duoc gan nhan `nhom_thoi_tiet`.
            so_ngay: tu dien chua so ngay cua moi nhom thoi tiet.
            su_co: khoa su co dang xet (`tai_nan_y_te` hoac `tai_nan_giao_thong`).
            nhom_thoi_tiet: ten nhom thoi tiet dang xet.

        Tra ve:
            Trung binh so cuoc goi theo ngay (bang 0.0 neu nhom khong co ngay nao).
        """
        tong_ngay = so_ngay.get(nhom_thoi_tiet, 0)
        if tong_ngay == 0:
            return 0.0

        bo_loc = self.dk_su_co(df_gan_nhan, su_co) & (
            df_gan_nhan["nhom_thoi_tiet"] == nhom_thoi_tiet
        )
        return float(int(bo_loc.sum()) / tong_ngay)

    def tinh_gio_cao_diem(
        self, df: pd.DataFrame | None = None
    ) -> tuple[int, int, float]:
        """Tinh gio cao diem, so ca va ty le (%) tren hai nhom su co muc tieu.

        Tham so:
            df: bang du lieu can tinh (mac dinh dung `self._df`).

        Tra ve:
            Bo `(gio_cao_diem, so_ca_cao_diem, ty_le_phan_tram)`.

        Ngoai le:
            EmptyDataFrameError: khi khong co cuoc goi nao thuoc hai nhom su co muc tieu.
        """
        du_lieu = self._df if df is None else df
        du_lieu_su_co = du_lieu[self.dk_tat_ca_su_co(du_lieu)]
        if du_lieu_su_co.empty:
            raise EmptyDataFrameError("Du lieu de tinh gio cao diem bi rong")

        cot_thoi_gian = self._lay_cau_hinh("thoi_diem")
        dem_gio = du_lieu_su_co[cot_thoi_gian].dt.hour.value_counts()
        gio_cao_diem = int(dem_gio.idxmax())
        so_ca_cao_diem = int(dem_gio.max())
        ty_le_cao_diem = round(float(so_ca_cao_diem) / len(du_lieu_su_co) * 100.0, 2)
        return gio_cao_diem, so_ca_cao_diem, ty_le_cao_diem

    def tong_hop(self, theo: list[str]) -> pd.DataFrame:
        """Tong hop so lieu theo cac cot duoc chi dinh.

        Tham so:
            theo: danh sach ten cot dung de nhom.

        Tra ve:
            Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.

        Ngoai le:
            EmptyColumnsError: khi danh sach `theo` rong.
            ColumnsMissingError: khi mot ten cot trong `theo` khong co trong `self._df`.
        """
        if not theo:
            raise EmptyColumnsError("Danh sach cac cot nhom 'theo' bi rong")
        thieu = [cot for cot in theo if cot not in self._df.columns]
        if thieu:
            raise ColumnsMissingError(f"Cac cot khong ton tai: {thieu}")

        cot_nhiet = self._lay_cau_hinh("nhiet_do")
        cot_tuyet = self._lay_cau_hinh("tuyet_roi")

        bang = self._df.groupby(theo, as_index=False, dropna=False).agg(
            so_cuoc_goi=(cot_nhiet, "count"),
            nhiet_do_trung_binh=(cot_nhiet, "mean"),
            nhiet_do_trung_vi=(cot_nhiet, "median"),
            nhiet_do_lech=(cot_nhiet, "std"),
            tuyet_roi_trung_binh=(cot_tuyet, "mean"),
        )
        bang["nhiet_do_lech"] = bang["nhiet_do_lech"].fillna(0.0)

        tong = float(bang["so_cuoc_goi"].sum())
        if tong > 0:
            bang["ty_le"] = (bang["so_cuoc_goi"] / tong * 100.0).round(2)
        else:
            bang["ty_le"] = 0.0

        return bang

    def tra_loi_cau_hoi(self) -> dict[str, object]:
        """Tinh cac chi so de tra loi cau hoi phan tich.

        Tra ve:
            Tu dien chua cac chi so thong ke tra loi cau hoi nghien cuu.

        Ngoai le:
            EmptyDataFrameError: khi khong co du lieu su co muc tieu de tinh gio cao diem.
        """
        df_gan_nhan, so_ngay = self.gan_nhan_ngay()
        tim_on_hoa = self.trung_binh_ngay(
            df_gan_nhan, so_ngay, "tai_nan_y_te", "on_hoa"
        )
        tim_ret = self.trung_binh_ngay(
            df_gan_nhan, so_ngay, "tai_nan_y_te", "ret_tuyet"
        )
        tim_nong = self.trung_binh_ngay(
            df_gan_nhan, so_ngay, "tai_nan_y_te", "nong_cuc_doan"
        )
        xe_on_hoa = self.trung_binh_ngay(
            df_gan_nhan, so_ngay, "tai_nan_giao_thong", "on_hoa"
        )
        xe_ret = self.trung_binh_ngay(
            df_gan_nhan, so_ngay, "tai_nan_giao_thong", "ret_tuyet"
        )
        xe_nong = self.trung_binh_ngay(
            df_gan_nhan, so_ngay, "tai_nan_giao_thong", "nong_cuc_doan"
        )

        gio_cao_diem, so_ca_cao_diem, ty_le_cao_diem = self.tinh_gio_cao_diem(
            df_gan_nhan
        )
        return {
            "so_ngay_on_hoa": so_ngay["on_hoa"],
            "so_ngay_ret_tuyet": so_ngay["ret_tuyet"],
            "so_ngay_nong_cuc_doan": so_ngay["nong_cuc_doan"],
            "trung_binh_ngay_tim_mach_on_hoa": round(tim_on_hoa, 2),
            "trung_binh_ngay_tim_mach_ret_tuyet": round(tim_ret, 2),
            "trung_binh_ngay_tim_mach_nong_cuc_doan": round(tim_nong, 2),
            "%_tim_tang_ret_tuyet_so_voi_on_hoa": self.phan_tram_tang(
                tim_ret, tim_on_hoa
            ),
            "%_tim_tang_nong_cuc_doan_so_voi_on_hoa": self.phan_tram_tang(
                tim_nong, tim_on_hoa
            ),
            "trung_binh_ngay_tai_nan_on_hoa": round(xe_on_hoa, 2),
            "trung_binh_ngay_tai_nan_ret_tuyet": round(xe_ret, 2),
            "trung_binh_ngay_tai_nan_nong_cuc_doan": round(xe_nong, 2),
            "%_tai_nan_tang_ret_tuyet_so_voi_on_hoa": self.phan_tram_tang(
                xe_ret, xe_on_hoa
            ),
            "%_tai_nan_tang_nong_cuc_doan_so_voi_on_hoa": self.phan_tram_tang(
                xe_nong, xe_on_hoa
            ),
            "gio_cao_diem": gio_cao_diem,
            "so_ca_gio_cao_diem": so_ca_cao_diem,
            "ty_le_cuoc_goi_gio_cao_diem": ty_le_cao_diem,
        }


def tao_bo_phan_tich(
    df: pd.DataFrame, cau_hinh: dict[str, object] | None = None
) -> PhanTichCuuHo:
    """Khoi tao `PhanTichCuuHo` va `BoPhanLoai` tu cau hinh phan tich.

    Tham so:
        df: bang du lieu da lam sach va hop nhat.
        cau_hinh: tu dien cau hinh phan tich (mac dinh doc muc `phan_tich` trong `cau_hinh.yaml`).

    Tra ve:
        Doi tuong `PhanTichCuuHo` da duoc khoi tao voi tham so tuong ung.

    Ngoai le:
        PathNotFoundError: khi khong tim thay tep `cau_hinh.yaml`.
        YAMLError: khi tep hoac tu dien cau hinh thieu khoa/sai dinh dang.
        EmptyDataFrameError: khi bang `df` rong.
        ColumnsMissingError: khi `df` thieu cot bat buoc.
        EmptyColumnsError: khi mot cot bat buoc chua toan gia tri thieu.
    """
    if cau_hinh is None:
        cau_hinh = doc_cau_hinh("phan_tich")

    bo_phan_loai = BoPhanLoai(
        nguong_ret=float(cau_hinh["nguong_ret"]),
        nguong_tuyet=float(cau_hinh["nguong_tuyet"]),
        nguong_nong=float(cau_hinh["nguong_nong"]),
    )
    return PhanTichCuuHo(df=df, phan_loai=bo_phan_loai, cau_hinh=cau_hinh)


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach va hop nhat.
        theo: danh sach ten cot dung de nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.

    Ngoai le:
        EmptyDataFrameError: khi bang `df` rong.
        ColumnsMissingError: khi mot ten cot trong `theo` hoac cot bat buoc khong co trong `df`.
        EmptyColumnsError: khi danh sach `theo` rong hoac cot bat buoc toan gia tri thieu.
        YAMLError: khi cau hinh phan tich khong hop le.
    """
    return tao_bo_phan_tich(df).tong_hop(theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Phan tich du lieu va tra ve cac thong so de tra loi cau hoi nghien cuu.

    Tham so:
        df: bang du lieu da lam sach va hop nhat.

    Tra ve:
        Tu dien chua cac chi so ket qua phan tich.

    Ngoai le:
        EmptyDataFrameError: khi bang `df` rong hoac khong co su co muc tieu.
        ColumnsMissingError: khi `df` thieu cot phan tich bat buoc.
        EmptyColumnsError: khi mot cot phan tich bat buoc toan gia tri thieu.
        YAMLError: khi cau hinh phan tich khong hop le.
    """
    return tao_bo_phan_tich(df).tra_loi_cau_hoi()
