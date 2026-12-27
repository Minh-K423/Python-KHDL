import os
from pathlib import Path

import numpy as np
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

# Mau co dinh cho tung nhom, dung chung ca ba hinh (xam la moc so sanh)
MAU_NHOM = {"on_hoa": "#9e9e9e", "ret_tuyet": "#4c72b0", "nong_cuc_doan": "#c62828"}


class BieuDoTrungBinhNgay(BieuDo):
    """Bieu do cot: so cuoc goi trung binh moi ngay theo su co va thoi tiet."""

    ten_tep = "h1_trung_binh_ngay.png"

    def _ve(self, ax: Axes) -> None:
        """Ve moi nhom thoi tiet thanh mot loat cot, lech sang hai ben.

        Tham so:
            ax: vung ve cua matplotlib.
        """
        du_lieu, so_ngay = self._phan_tich.gan_nhan_ngay()
        cac_nhom = [nhom for nhom in TEN_NHOM if so_ngay[nhom] > 0]

        x = np.arange(len(self._cac_su_co))  # mot vi tri cho moi su co

        if not cac_nhom:
            ax.text(
                0.5,
                0.5,
                "Không có dữ liệu để hiển thị",
                ha="center",
                va="center",
                transform=ax.transAxes,
            )
        else:
            rong = 0.8 / len(cac_nhom)
            cao_nhat = 0.0

            for k, nhom in enumerate(cac_nhom):
                chieu_cao = [
                    self._phan_tich.trung_binh_ngay(du_lieu, so_ngay, su_co, nhom)
                    for su_co in self._cac_su_co
                ]
                lech = (k - (len(cac_nhom) - 1) / 2) * rong
                thanh = ax.bar(
                    x + lech,
                    chieu_cao,
                    width=rong,
                    label=TEN_NHOM[nhom],
                    color=MAU_NHOM[nhom],
                )
                ax.bar_label(thanh, fmt="%.1f", padding=2, fontsize=9)
                cao_nhat = max(cao_nhat, max(chieu_cao, default=0.0))

            ax.set_ylim(
                0, cao_nhat * 1.12 if cao_nhat > 0 else 1.0
            )  # chua cho cho so ghi tren dau cot
            ax.legend(title="Thời tiết")

        ax.set_xticks(x)
        ax.set_xticklabels(self._nhan_su_co)
        ax.set_xlabel("Loại sự cố")
        ax.set_ylabel("Số cuộc gọi trung bình mỗi ngày")
        ax.set_title("Số cuộc gọi trung bình mỗi ngày theo thời tiết")


class BieuDoPhanTramTang(BieuDo):
    """Bieu do cot: ngay cuc doan tang hay giam bao nhieu % so voi ngay on hoa."""

    ten_tep = "h2_phan_tram_thay_doi.png"

    def _ve(self, ax: Axes) -> None:
        """Ve cot phan tram thay doi cua ngay ret va ngay nong so voi ngay on hoa.

        Tham so:
            ax: vung ve cua matplotlib.
        """
        du_lieu, so_ngay = self._phan_tich.gan_nhan_ngay()
        cac_nhom = [
            nhom for nhom in ("ret_tuyet", "nong_cuc_doan") if so_ngay[nhom] > 0
        ]
        x = np.arange(len(self._cac_su_co))
        ax.axhline(0, color="black", linewidth=0.8)  # moc 0%: bang ngay on hoa

        if so_ngay["on_hoa"] == 0 or not cac_nhom:
            ax.text(
                0.5,
                0.5,
                "Không đủ dữ liệu để so sánh",
                ha="center",
                transform=ax.transAxes,
            )
        else:
            rong = 0.8 / len(cac_nhom)
            tat_ca = []
            for k, nhom in enumerate(cac_nhom):
                chieu_cao = []
                for su_co in self._cac_su_co:
                    moc = self._phan_tich.trung_binh_ngay(
                        du_lieu, so_ngay, su_co, "on_hoa"
                    )
                    cuc_doan = self._phan_tich.trung_binh_ngay(
                        du_lieu, so_ngay, su_co, nhom
                    )
                    chieu_cao.append(self._phan_tich.phan_tram_tang(cuc_doan, moc))
                lech = (k - (len(cac_nhom) - 1) / 2) * rong
                thanh = ax.bar(
                    x + lech,
                    chieu_cao,
                    width=rong,
                    label=TEN_NHOM[nhom],
                    color=MAU_NHOM[nhom],
                )
                ax.bar_label(thanh, fmt="%+.1f%%", padding=2, fontsize=9)
                tat_ca += chieu_cao
            thap, cao = min(0, min(tat_ca)), max(0, max(tat_ca))
            le = (cao - thap) * 0.12 or 1  # chua cho cho so ghi o ca hai dau cot
            ax.set_ylim(thap - le, cao + le)
            ax.legend(title="Thời tiết")

        ax.set_xticks(x)
        ax.set_xticklabels(self._nhan_su_co)
        ax.set_xlabel("Loại sự cố")
        ax.set_ylabel("Thay đổi so với ngày ôn hòa (%)")
        ax.set_title("Mức tăng cuộc gọi vào ngày thời tiết cực đoan")


class BieuDoTheoGio(BieuDo):
    """Bieu do duong: so cuoc goi tim mach va tai nan theo tung gio."""

    ten_tep = "h3_theo_gio.png"

    def _ve(self, ax: Axes) -> None:
        """Ve moi nhom thoi tiet thanh mot duong theo 24 gio, kem duong doc o gio cao diem.

        Tham so:
            ax: vung ve cua matplotlib.
        """
        du_lieu, so_ngay = self._phan_tich.gan_nhan_ngay()
        du_lieu = du_lieu[self._phan_tich.dk_tat_ca_su_co(du_lieu)]  # hai su co can xet
        cac_gio = list(range(24))

        co_duong = False
        for nhom, ten_nhom in TEN_NHOM.items():
            if so_ngay[nhom] == 0:
                continue
            gio = du_lieu.loc[
                du_lieu["nhom_thoi_tiet"] == nhom, self._cot_thoi_gian
            ].dt.hour
            trung_binh = [(gio == g).sum() / so_ngay[nhom] for g in cac_gio]
            ax.plot(
                cac_gio,
                trung_binh,
                marker="o",
                markersize=4,
                label=ten_nhom,
                color=MAU_NHOM[nhom],
            )
            co_duong = True

        try:
            gio_cao_diem, _, _ = self._phan_tich.tinh_gio_cao_diem(du_lieu)
            ax.axvline(
                gio_cao_diem,
                color="#c62828",
                linestyle="--",
                linewidth=1,
                label=f"giờ cao điểm: {gio_cao_diem}h",
            )
            co_duong = True
        except EmptyDataFrameError:
            if not co_duong:
                ax.text(
                    0.5,
                    0.5,
                    "Không có dữ liệu để hiển thị",
                    ha="center",
                    va="center",
                    transform=ax.transAxes,
                )

        ax.set_xticks(cac_gio)
        ax.set_xlabel("Giờ trong ngày")
        ax.set_ylabel("Số cuộc gọi trung bình mỗi ngày")
        ax.set_title("Cuộc gọi tim mạch và tai nạn theo giờ")
        if co_duong:
            ax.legend(title="Thời tiết")


def ve_bieu_do(
    df: pd.DataFrame, thu_muc_ra: str | Path, cau_hinh: dict[str, object] | None = None
) -> list[Path]:
    """Ve ca ba bieu do va luu thanh cac tep PNG.

    Tham so:
        df: bang du lieu da lam sach va hop nhat voi thoi tiet.
        thu_muc_ra: thu muc luu cac tep hinh PNG.
        cau_hinh: tu dien cau hinh phan tich (mac dinh doc tu `cau_hinh.yaml`).

    Tra ve:
        Danh sach duong dan cac tep PNG da luu.

    Ngoai le:
        EmptyDataFrameError: khi bang rong hoac khong co su co muc tieu can ve.
        ColumnsMissingError: khi thieu cot bat buoc.
        EmptyColumnsError: khi mot cot bat buoc chua toan gia tri thieu.
        YAMLError: khi cau hinh phan tich khong hop le.
    """
    phan_tich = tao_bo_phan_tich(df, cau_hinh=cau_hinh)
    if not phan_tich.dk_tat_ca_su_co(df).any():
        raise EmptyDataFrameError("Khong co cuoc goi nao thuoc hai nhom su co muc tieu")

    os.makedirs(thu_muc_ra, exist_ok=True)  # tao thu muc neu chua co
    thu_muc = Path(thu_muc_ra)

    cac_bieu_do = [
        BieuDoTrungBinhNgay(phan_tich),
        BieuDoPhanTramTang(phan_tich),
        BieuDoTheoGio(phan_tich),
    ]

    cac_duong_dan = []
    for bieu_do in cac_bieu_do:
        cac_duong_dan.append(bieu_do.luu(thu_muc))
    return cac_duong_dan
