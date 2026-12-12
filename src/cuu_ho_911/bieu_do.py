from pathlib import Path

import pandas as pd
from matplotlib.axes import Axes

from .lop_co_so import BieuDo, EmptyDataFrameError
from .phan_tich import tao_bo_phan_tich

# Ma nhom trong du lieu -> ten hien thi tren bieu do
TEN_NHOM = {
    "on_hoa": "Ôn hòa",
    "ret_tuyet": "Rét có tuyết",
    "nong_cuc_doan": "Nóng cực đoan",
}
# Moi nhom thoi tiet mot mau khac nhau de ba hinh thong nhat voi nhau
MAU_NHOM = {"on_hoa": "tab:green", "ret_tuyet": "tab:blue", "nong_cuc_doan": "tab:red"}
DO_RONG_COT = 0.25


class BieuDoTrungBinhNgay(BieuDo):
    """Bieu do cot: so cuoc goi trung binh moi ngay theo su co va thoi tiet."""

    ten_tep = "h1_trung_binh_ngay.png"

    def _ve(self, truc: Axes) -> None:
        """Ve cac cot dung canh nhau, moi mau la mot nhom thoi tiet."""
        du_lieu, so_ngay = self._phan_tich.gan_nhan_ngay()
        so_thu_tu_cot = 0

        for nhom, ten_nhom in TEN_NHOM.items():
            if so_ngay[nhom] == 0:
                continue
            vi_tri = []
            chieu_cao = []
            for i, su_co in enumerate(self._cac_su_co):
                dung_su_co = du_lieu[self._cot_ly_do] == su_co
                dung_nhom = du_lieu["nhom_thoi_tiet"] == nhom
                so_cuoc_goi = (dung_su_co & dung_nhom).sum()

                # Dich cot sang phai de cac nhom khong de len nhau
                vi_tri.append(i + so_thu_tu_cot * DO_RONG_COT)
                chieu_cao.append(so_cuoc_goi / so_ngay[nhom])

            cot = truc.bar(vi_tri, chieu_cao, width=DO_RONG_COT,
                           label=ten_nhom, color=MAU_NHOM[nhom])
            truc.bar_label(cot, fmt="%.1f")  # ghi so tren dau cot
            so_thu_tu_cot += 1

        # Dat ten su co vao giua cum cot
        giua_cum = (so_thu_tu_cot - 1) * DO_RONG_COT / 2
        truc.set_xticks([giua_cum, 1 + giua_cum], self._cac_su_co)
        truc.set_title("Số cuộc gọi trung bình mỗi ngày")
        truc.set_xlabel("Loại sự cố")
        truc.set_ylabel("Cuộc gọi/ngày")
        truc.legend(title="Thời tiết")


class BieuDoPhanTramTang(BieuDo):
    """Bieu do cot: ngay cuc doan tang hay giam bao nhieu % so voi ngay on hoa."""

    ten_tep = "h2_phan_tram_thay_doi.png"

    def _ve(self, truc: Axes) -> None:
        """Ve cot phan tram thay doi cho ngay ret va ngay nong."""
        du_lieu, so_ngay = self._phan_tich.gan_nhan_ngay()
        so_thu_tu_cot = 0
        for nhom in ("ret_tuyet", "nong_cuc_doan"):
            vi_tri = []
            chieu_cao = []
            for i, su_co in enumerate(self._cac_su_co):
                dung_su_co = du_lieu[self._cot_ly_do] == su_co
                goi_on_hoa = (dung_su_co & (du_lieu["nhom_thoi_tiet"] == "on_hoa")).sum()
                goi_cuc_doan = (dung_su_co & (du_lieu["nhom_thoi_tiet"] == nhom)).sum()
                if so_ngay[nhom] == 0 or goi_on_hoa == 0:
                    continue
                moc = goi_on_hoa / so_ngay["on_hoa"]
                cuc_doan = goi_cuc_doan / so_ngay[nhom]
                vi_tri.append(i + so_thu_tu_cot * DO_RONG_COT)
                chieu_cao.append(self._phan_tich.phan_tram_tang(cuc_doan, moc))
            if not chieu_cao:
                continue
            cot = truc.bar(vi_tri, chieu_cao, width=DO_RONG_COT,
                           label=TEN_NHOM[nhom], color=MAU_NHOM[nhom])
            truc.bar_label(cot, fmt="%+.1f%%")
            so_thu_tu_cot += 1
        if so_thu_tu_cot == 0:
            truc.text(0.5, 0.5, "Không đủ dữ liệu để so sánh",
                      ha="center", transform=truc.transAxes)
        else:
            truc.legend(title="Thời tiết")
        giua_cum = max(so_thu_tu_cot - 1, 0) * DO_RONG_COT / 2
        truc.set_xticks([giua_cum, 1 + giua_cum], self._cac_su_co)
        truc.axhline(0, color="black", linewidth=0.8)  # duong moc 0%
        truc.set_title("Thay đổi so với ngày ôn hòa")
        truc.set_xlabel("Loại sự cố")
        truc.set_ylabel("Thay đổi (%)")


class BieuDoTheoGio(BieuDo):
    """Bieu do duong: so cuoc goi tim mach va tai nan theo tung gio."""

    ten_tep = "h3_theo_gio.png"

    def _ve(self, truc: Axes) -> None:
        """Ve moi nhom thoi tiet thanh mot duong."""
        du_lieu, so_ngay = self._phan_tich.gan_nhan_ngay()

        # Chi giu hai loai su co can xet
        du_lieu = du_lieu[du_lieu[self._cot_ly_do].isin(self._cac_su_co)]
        cac_gio = list(range(24))

        for nhom, ten_nhom in TEN_NHOM.items():
            if so_ngay[nhom] == 0:
                continue
            cuoc_goi_nhom = du_lieu[du_lieu["nhom_thoi_tiet"] == nhom]
            gio_cua_cuoc_goi = cuoc_goi_nhom[self._cot_thoi_gian].dt.hour
            trung_binh = []
            for gio in cac_gio:
                so_cuoc_goi = (gio_cua_cuoc_goi == gio).sum()
                trung_binh.append(so_cuoc_goi / so_ngay[nhom])
            truc.plot(cac_gio, trung_binh, marker="o",
                      label=ten_nhom, color=MAU_NHOM[nhom])
        truc.set_title("Cuộc gọi tim mạch và tai nạn theo giờ")
        truc.set_xlabel("Giờ trong ngày")
        truc.set_ylabel("Cuộc gọi/ngày")
        truc.set_xticks(cac_gio)
        truc.set_ylim(bottom=0)
        truc.legend(title="Thời tiết")


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve ca ba bieu do.
    Tham so:
        df: bang du lieu da lam sach va hop nhat voi thoi tiet.
        thu_muc_ra: thu muc luu hinh.
    Tra ve:
        Danh sach duong dan cac tep PNG.
    Ngoai le:
        EmptyDataFrameError: khi bang rong khong co su co can ve.
        ColumnsMissingError: khi thieu cot bat buoc.
    """
    phan_tich = tao_bo_phan_tich(df)
    cau_hinh = phan_tich.cau_hinh
    cac_su_co = [cau_hinh["tai_nan_y_te"], cau_hinh["tai_nan_giao_thong"]]
    if not df[cau_hinh["ly_do"]].isin(cac_su_co).any():
        raise EmptyDataFrameError(f"Khong co cuoc goi nao thuoc su co: {cac_su_co}")

    thu_muc = Path(thu_muc_ra)
    thu_muc.mkdir(parents=True, exist_ok=True)

    cac_bieu_do = [
        BieuDoTrungBinhNgay(phan_tich),
        BieuDoPhanTramTang(phan_tich),
        BieuDoTheoGio(phan_tich),
    ]

    cac_duong_dan = []
    for bieu_do in cac_bieu_do:
        cac_duong_dan.append(bieu_do.luu(thu_muc))
    return cac_duong_dan