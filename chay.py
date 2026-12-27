from __future__ import annotations

import argparse
import json
import logging
import platform
import sys
import time
from pathlib import Path
from typing import Any

import pandas as pd

THU_MUC_GOC = Path(__file__).resolve().parent
THU_MUC_SRC = THU_MUC_GOC / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from cuu_ho_911.cau_hinh import doc_cau_hinh as doc_cau_hinh_yaml
from cuu_ho_911.lop_co_so import AllKindError, PathNotFoundError, YAMLError

CAC_GIAI_DOAN = ("nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca")


class PipelineExecutionError(Exception):
    """Loi khi chay pipeline, tuy vao noi dung loi ma tra ve ket qua khac nhau, co the co tep va cot lien quan."""

    def __init__(
        self,
        thong_bao: str,
        tep: str | Path | None = None,
        cot: str | None = None,
    ) -> None:
        """Khoi tao ngoai le khi thuc thi pipeline kem thong tin tep va cot lien quan.

        Tham so:
            thong_bao: mo ta nguyen nhan xay ra loi.
            tep: duong dan hoac ten tep lien quan den loi (neu co).
            cot: ten cot du lieu lien quan den loi (neu co).
        """
        self.tep = str(tep) if tep is not None else None
        self.cot = cot
        chi_tiet = []
        if self.tep:
            chi_tiet.append(f"tep='{self.tep}'")
        if self.cot:
            chi_tiet.append(f"cot='{self.cot}'")
        hau_to = f" ({', '.join(chi_tiet)})" if chi_tiet else ""
        super().__init__(f"{thong_bao}{hau_to}")


def doc_cau_hinh(duong_dan: Path) -> dict[str, Any]:
    """Doc toan bo tep cau hinh YAML thong qua `cuu_ho_911.cau_hinh`.

    Tham so:
        duong_dan: duong dan den tep cau hinh YAML.

    Tra ve:
        Tu dien chua toan bo noi dung cau hinh cua du an.

    Ngoai le:
        PipelineExecutionError: khi khong tim thay tep hoac tep YAML khong hop le.
    """
    try:
        return doc_cau_hinh_yaml(muc=None, duong_dan=duong_dan)
    except (PathNotFoundError, YAMLError) as exc:
        raise PipelineExecutionError(str(exc), tep=duong_dan) from exc


def ghep_duong_dan(duong_dan_tuong_doi: str | Path) -> Path:
    """Giai quyet duong dan tuong doi tinh tu thu muc goc du an.

    Tham so:
        duong_dan_tuong_doi: duong dan tuong doi hoac tuyet doi can chuan hoa.

    Tra ve:
        Doi tuong `Path` tro den vi tri tuyet doi tuong ung.
    """
    p = Path(duong_dan_tuong_doi)
    if p.is_absolute():
        return p
    return THU_MUC_GOC / p


def thiet_lap_nhat_ky(duong_dan_log: Path, che_do: str = "w") -> logging.Logger:
    """Cau hinh logging ghi chi tiet qua trinh chay vao tep nhat_ky.log va stderr.

    Tham so:
        duong_dan_log: duong dan tep log (vi du `ket_qua/nhat_ky.log`).
        che_do: che do mo tep log (`"w"` ghi de khi chay toan bo, `"a"` ghi noi khi chay le).

    Tra ve:
        Doi tuong `logging.Logger` da gan `FileHandler` va `StreamHandler` muc INFO.
    """
    duong_dan_log.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("cuu_ho_911")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    logger.propagate = False

    dinh_dang = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")

    file_handler = logging.FileHandler(duong_dan_log, mode=che_do, encoding="utf-8")
    file_handler.setFormatter(dinh_dang)
    logger.addHandler(file_handler)

    stream_handler = logging.StreamHandler(sys.stderr)
    stream_handler.setFormatter(dinh_dang)
    logger.addHandler(stream_handler)
    return logger


def _thiet_lap_logger_du_phong() -> logging.Logger:
    """Tao logger ghi ra stderr khi gap loi truoc luc thiet lap tep nhat ky.

    Tra ve:
        Doi tuong `logging.Logger` ghi ra `sys.stderr`.
    """
    logger = logging.getLogger("cuu_ho_911.du_phong")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    logger.propagate = False

    stream_handler = logging.StreamHandler(sys.stderr)
    stream_handler.setFormatter(
        logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    )
    logger.addHandler(stream_handler)
    return logger


def tao_bo_phan_tich_tham_so() -> argparse.ArgumentParser:
    """Tao `ArgumentParser` dung theo mieu ta dong lenh cua `chay.py`.

    Tra ve:
        Doi tuong `argparse.ArgumentParser` da khai bao `--giai-doan` va `--cau-hinh`.
    """
    parser = argparse.ArgumentParser(
        prog="chay.py",
        description="Chay quy trinh xu ly va phan tich du lieu cuu ho 911.",
    )

    parser.add_argument(
        "--giai-doan",
        required=True,
        choices=CAC_GIAI_DOAN,
        help="Giai doan can chay: nap, lam-sach, phan-tich, bieu-do, tat-ca.",
    )
    parser.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Duong dan tuong doi den tep cau hinh (mac dinh: cau_hinh.yaml).",
    )
    return parser


def chay_nap(
    cau_hinh: dict[str, Any],
    logger: logging.Logger,
) -> dict[str, Any]:
    """Nap du lieu tho 911 va thoi tiet tu `data/raw/`.

    Tham so:
        cau_hinh: tu dien cau hinh toan bo du an doc tu `cau_hinh.yaml`.
        logger: doi tuong logger ghi nhat ky qua trinh nap.

    Tra ve:
        Tu dien chua `df_911`, `df_thoi_tiet` va duong dan tuong doi cua hai tep nguon.

    Ngoai le:
        PipelineExecutionError: khi thieu tep nguon, thieu cot hoac loi khi doc CSV.
    """
    from cuu_ho_911.nap import NapCuocGoi911, NapThoiTiet

    duong_dan = cau_hinh.get("duong_dan", {})
    rel_911 = duong_dan.get("file_911", "data/raw/911.csv")
    rel_thoi_tiet = duong_dan.get(
        "file_thoi_tiet", "data/raw/open-meteo-40.18N75.36W70m.csv"
    )

    tep_911 = ghep_duong_dan(rel_911)
    tep_thoi_tiet = ghep_duong_dan(rel_thoi_tiet)

    if not tep_911.exists():
        raise PipelineExecutionError("Khong tim thay tep du lieu 911", tep=rel_911)
    if not tep_thoi_tiet.exists():
        raise PipelineExecutionError(
            "Khong tim thay tep du lieu thoi tiet", tep=rel_thoi_tiet
        )

    logger.info("Bat dau giai doan nap: 911=%s, thoi_tiet=%s", rel_911, rel_thoi_tiet)

    bo_nap_911 = NapCuocGoi911()
    try:
        df_911 = bo_nap_911.nap(tep_911)
    except KeyError as exc:
        raise PipelineExecutionError(
            "Thieu cot bat buoc khi nap du lieu 911", tep=rel_911, cot=str(exc)
        ) from exc
    except Exception as exc:
        raise PipelineExecutionError(
            f"Loi khi nap du lieu 911: {exc}", tep=rel_911
        ) from exc

    bo_nap_thoi_tiet = NapThoiTiet()
    try:
        df_thoi_tiet = bo_nap_thoi_tiet.nap(tep_thoi_tiet)
    except KeyError as exc:
        raise PipelineExecutionError(
            "Thieu cot bat buoc khi nap du lieu thoi tiet",
            tep=rel_thoi_tiet,
            cot=str(exc),
        ) from exc
    except Exception as exc:
        raise PipelineExecutionError(
            f"Loi khi nap du lieu thoi tiet: {exc}", tep=rel_thoi_tiet
        ) from exc

    tk_911 = bo_nap_911.thong_ke_loai
    tk_tt = bo_nap_thoi_tiet.thong_ke_loai
    logger.info(
        "Hoan tat giai doan nap: "
        "911 (vao=%d, ra=%d, bi_loai=%d, ly_do=khong loai dong o buoc nap, so_cot=%d); "
        "thoi_tiet (vao=%d, ra=%d, bi_loai=%d, ly_do=trung moc_thoi_gian khi doi mui gio UTC -> America/New_York (DST), so_cot=%d)",
        tk_911["so_dong_vao"],
        tk_911["so_dong_ra"],
        tk_911["so_dong_bi_loai"],
        len(df_911.columns),
        tk_tt["so_dong_vao"],
        tk_tt["so_dong_ra"],
        tk_tt["so_dong_bi_loai"],
        len(df_thoi_tiet.columns),
    )
    return {
        "df_911": df_911,
        "df_thoi_tiet": df_thoi_tiet,
        "rel_911": rel_911,
        "rel_thoi_tiet": rel_thoi_tiet,
    }


def chay_lam_sach(
    cau_hinh: dict[str, Any],
    logger: logging.Logger,
    du_lieu_nap: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Lam sach tung nguon vao `data/interim/` va hop nhat vao `data/processed/`.

    Tham so:
        cau_hinh: tu dien cau hinh toan bo du an.
        logger: doi tuong logger ghi nhat ky qua trinh lam sach.
        du_lieu_nap: ket qua tra ve tu `chay_nap` (mac dinh None se tu nap lai tu CSV).

    Tra ve:
        Tu dien chua duong dan cac tep trung gian/hop nhat, `df_hop_nhat`, so dong va `thong_ke_lam_sach`.

    Ngoai le:
        PipelineExecutionError: khi loi nap, loi lam sach hoac loi hop nhat du lieu.
    """

    from cuu_ho_911.lam_sach import HopNhatDuLieu, LamSach911, thong_ke_lam_sach
    from cuu_ho_911.nap import nap_du_lieu

    duong_dan = cau_hinh.get("duong_dan", {})
    rel_911 = duong_dan.get("file_911", "data/raw/911.csv")
    rel_thoi_tiet = duong_dan.get(
        "file_thoi_tiet", "data/raw/open-meteo-40.18N75.36W70m.csv"
    )
    rel_interim = duong_dan.get("folder_interim", "data/interim")
    rel_hop_nhat = duong_dan.get("file_hop_nhat", "data/processed/du_lieu_hop_nhat.csv")

    # Kiem tra xem du_lieu_nap da duoc truyen vao hay chua,
    # neu chua thi goi ham nap_du_lieu de nap du lieu tu tep CSV thay vi dua vao du_lieu_nap
    if du_lieu_nap is None:
        tep_911 = ghep_duong_dan(rel_911)
        tep_thoi_tiet = ghep_duong_dan(rel_thoi_tiet)
        if not tep_911.exists():
            raise PipelineExecutionError("Khong tim thay tep du lieu 911", tep=rel_911)
        if not tep_thoi_tiet.exists():
            raise PipelineExecutionError(
                "Khong tim thay tep du lieu thoi tiet", tep=rel_thoi_tiet
            )
        try:
            df_911 = nap_du_lieu(tep_911)
        except Exception as exc:
            raise PipelineExecutionError(
                f"Loi khi nap du lieu 911: {exc}", tep=rel_911
            ) from exc
        try:
            df_thoi_tiet = nap_du_lieu(tep_thoi_tiet)
        except Exception as exc:
            raise PipelineExecutionError(
                f"Loi khi nap du lieu thoi tiet: {exc}", tep=rel_thoi_tiet
            ) from exc
    else:
        df_911 = du_lieu_nap[
            "df_911"
        ]  # du_lieu_nap la mot dict tra ve tu chay_nap, chua df_911 va df_thoi_tiet, lay key "df_911" de lay DataFrame cuoc goi 911
        df_thoi_tiet = du_lieu_nap["df_thoi_tiet"]

    logger.info(
        "Bat dau giai doan lam-sach: 911_vao=%d dong, thoi_tiet_vao=%d dong",
        len(df_911),
        len(df_thoi_tiet),
    )

    bo_lam_sach = LamSach911()
    try:
        df_911_sach = bo_lam_sach.lam_sach_bang(df_911)
        thong_ke = thong_ke_lam_sach(df_911, df_911_sach)
    except AllKindError as exc:
        raise PipelineExecutionError(
            f"Loi khi lam sach du lieu 911: {exc}", tep=rel_911
        ) from exc
    except KeyError as exc:
        raise PipelineExecutionError(
            "Thieu cot khi lam sach du lieu 911", tep=rel_911, cot=str(exc)
        ) from exc
    except Exception as exc:
        raise PipelineExecutionError(
            f"Loi khi lam sach du lieu 911: {exc}", tep=rel_911
        ) from exc

    thu_muc_interim = ghep_duong_dan(rel_interim)
    thu_muc_interim.mkdir(parents=True, exist_ok=True)

    tep_911_sach = thu_muc_interim / "911_sach.csv"
    tep_thoi_tiet_sach = thu_muc_interim / "thoi_tiet_sach.csv"

    df_911_sach.to_csv(tep_911_sach, index=False)
    df_thoi_tiet.to_csv(tep_thoi_tiet_sach, index=False)

    bo_hop_nhat = HopNhatDuLieu()
    try:
        df_hop_nhat = bo_hop_nhat.hop_nhat(df_911_sach, df_thoi_tiet)
    except AllKindError as exc:
        raise PipelineExecutionError(
            f"Loi khi hop nhat du lieu: {exc}", tep=rel_hop_nhat
        ) from exc
    except Exception as exc:
        raise PipelineExecutionError(
            f"Loi khi hop nhat du lieu: {exc}", tep=rel_hop_nhat
        ) from exc

    tep_hop_nhat = ghep_duong_dan(rel_hop_nhat)
    tep_hop_nhat.parent.mkdir(parents=True, exist_ok=True)
    df_hop_nhat.to_csv(tep_hop_nhat, index=False)

    tk_loai_ls = bo_lam_sach.thong_ke_loai
    tk_loai_hn = bo_hop_nhat.thong_ke_loai
    logger.info(
        "Hoan tat buoc lam sach 911: vao=%d, ra=%d -> %s/%s, bi_loai=%d "
        "(ly_do: ban_ghi_trung=%d, toa_do_ngoai_vung=%d, thoi_gian_khong_hop_le=%d); "
        "thong_ke_khuyet_tat=%s",
        tk_loai_ls["so_dong_vao"],
        tk_loai_ls["so_dong_ra"],
        rel_interim,
        tep_911_sach.name,
        tk_loai_ls["so_dong_bi_loai"],
        tk_loai_ls["ban_ghi_trung"],
        tk_loai_ls["toa_do_ngoai_vung"],
        tk_loai_ls["thoi_gian_khong_hop_le"],
        thong_ke,
    )
    logger.info(
        "Hoan tat buoc hop nhat (giai doan lam-sach): vao_911=%d, vao_thoi_tiet=%d -> %s/%s, "
        "ra=%d -> %s, bi_loai=%d (ly_do: khong khop moc_thoi_gian khi inner join - cuoc goi nam ngoai khoang thoi tiet)",
        tk_loai_hn["so_dong_vao_911"],
        tk_loai_hn["so_dong_vao_thoi_tiet"],
        rel_interim,
        tep_thoi_tiet_sach.name,
        tk_loai_hn["so_dong_ra"],
        rel_hop_nhat,
        tk_loai_hn["so_dong_bi_loai"],
    )
    return {
        "911_sach": tep_911_sach,
        "thoi_tiet_sach": tep_thoi_tiet_sach,
        "du_lieu_hop_nhat": tep_hop_nhat,
        "df_hop_nhat": df_hop_nhat,
        "so_dong_tho": len(df_911),
        "so_dong_sach": len(df_hop_nhat),
        "thong_ke_lam_sach": thong_ke,
    }


def _duong_dan_tuong_doi(duong_dan: Path) -> str:
    """Chuyen duong dan sang chuan POSIX tuong doi so voi thu muc goc du an.

    Tham so:
        duong_dan: doi tuong `Path` can chuyen doi.

    Tra ve:
        Chuoi duong dan dang POSIX tuong doi (hoac tuyet doi neu nam ngoai thu muc goc).
    """
    try:
        return duong_dan.resolve().relative_to(THU_MUC_GOC).as_posix()
    except (
        ValueError
    ):  # Neu file nam o thu muc khac hoac noi khac khong trong thu muc du an
        return duong_dan.as_posix()


def ghi_tom_tat(
    cau_hinh: dict[str, Any],
    *,
    so_dong_tho: int | None = None,
    so_dong_sach: int | None = None,
    thong_ke_lam_sach: dict[str, int] | None = None,
    ket_qua: dict[str, Any] | None = None,
    hinh: list[str] | None = None,
    bang: list[str] | None = None,
    thoi_gian_chay_giay: float = 0.0,
) -> Path:
    """Ghi thong tin tong hop va ket qua chay pipeline vao `ket_qua/tom_tat.json`.

    Tham so:
        cau_hinh: tu dien cau hinh toan bo du an.
        so_dong_tho: so dong du lieu 911 tho truoc khi lam sach.
        so_dong_sach: so dong du lieu sau khi lam sach va hop nhat.
        thong_ke_lam_sach: tu dien dem cac loai khuyet tat da xu ly.
        ket_qua: tu dien cac chi so tra loi cau hoi phan tich.
        hinh: danh sach duong dan tuong doi den cac tep bieu do PNG.
        bang: danh sach duong dan tuong doi den cac tep bang tong hop CSV.
        thoi_gian_chay_giay: tong thoi gian thuc thi tinh bang giay.

    Tra ve:
        Duong dan den tep `tom_tat.json` vua ghi.

    Ngoai le:
        PipelineExecutionError: khi muc `thong_tin_du_an` trong cau hinh khong phai dict.
    """
    thong_tin = cau_hinh.get("thong_tin_du_an", {})
    if not isinstance(thong_tin, dict):
        raise PipelineExecutionError(
            "Muc 'thong_tin_du_an' trong tep cau hinh phai la dict"
        )

    duong_dan = cau_hinh.get("duong_dan", {})
    nguon_du_lieu = thong_tin.get("nguon_du_lieu")
    if not isinstance(nguon_du_lieu, list) or not nguon_du_lieu:
        nguon_du_lieu = [
            {
                "ten": "911 calls - Montgomery County (Kaggle)",
                "loai": "csv",
                "duong_dan": duong_dan.get("file_911", "data/raw/911.csv"),
            },
            {
                "ten": "Thoi tiet theo gio (Open-Meteo)",
                "loai": "csv",
                "duong_dan": duong_dan.get(
                    "file_thoi_tiet", "data/raw/open-meteo-40.18N75.36W70m.csv"
                ),
            },
        ]  # Khong co thi ghi thang vo luon

    rel_tom_tat = duong_dan.get("tom_tat", "ket_qua/tom_tat.json")
    tep_tom_tat = ghep_duong_dan(rel_tom_tat)

    # Khi chay giai doan doc lap, giu lai gia tri tu cac giai doan truoc neu da co
    du_lieu_cu: dict[str, Any] = {}
    if tep_tom_tat.is_file():
        try:
            with tep_tom_tat.open("r", encoding="utf-8") as tep:
                doc_duoc = json.load(tep)
            if isinstance(doc_duoc, dict):
                du_lieu_cu = doc_duoc
        except (OSError, json.JSONDecodeError):
            du_lieu_cu = {}

    tom_tat = {
        "nhom": str(thong_tin.get("nhom", "")),
        "thanh_vien": [str(tv) for tv in thong_tin.get("thanh_vien", [])],
        "cau_hoi": str(thong_tin.get("cau_hoi", "")),
        "nguon_du_lieu": nguon_du_lieu,
        "so_dong_tho": (
            int(so_dong_tho)
            if so_dong_tho is not None
            else int(du_lieu_cu.get("so_dong_tho", 0))
        ),
        "so_dong_sach": (
            int(so_dong_sach)
            if so_dong_sach is not None
            else int(du_lieu_cu.get("so_dong_sach", 0))
        ),
        "thong_ke_lam_sach": (
            thong_ke_lam_sach
            if thong_ke_lam_sach is not None
            else du_lieu_cu.get("thong_ke_lam_sach", {})
        ),
        "ket_qua": (ket_qua if ket_qua is not None else du_lieu_cu.get("ket_qua", {})),
        "hinh": (hinh if hinh is not None else du_lieu_cu.get("hinh", [])),
        "bang": (bang if bang is not None else du_lieu_cu.get("bang", [])),
        "seed": int(thong_tin.get("seed", 0)),
        "phien_ban_python": platform.python_version(),
        "thoi_gian_chay_giay": round(float(thoi_gian_chay_giay), 2),
    }

    tep_tom_tat.parent.mkdir(parents=True, exist_ok=True)
    with tep_tom_tat.open("w", encoding="utf-8") as tep:
        json.dump(tom_tat, tep, ensure_ascii=False, indent=2)

    return tep_tom_tat


def _doc_du_lieu_hop_nhat(cau_hinh: dict[str, Any]) -> pd.DataFrame:
    """Doc du lieu hop nhat tu `data/processed/` khi chay giai doan doc lap.

    Tham so:
        cau_hinh: tu dien cau hinh toan bo du an.

    Tra ve:
        Bang du lieu hop nhat da phan tich cot moc thoi gian thanh kieu datetime.

    Ngoai le:
        PipelineExecutionError: khi tep du lieu hop nhat chua ton tai hoac doc bi loi.
    """
    duong_dan = cau_hinh.get("duong_dan", {})
    rel_hop_nhat = duong_dan.get("file_hop_nhat", "data/processed/du_lieu_hop_nhat.csv")
    file_hop_nhat = ghep_duong_dan(rel_hop_nhat)

    if not file_hop_nhat.exists():
        raise PipelineExecutionError(
            "Chua co du lieu sau hop nhat; Hay chay giai doan lam sach truoc",
            tep=rel_hop_nhat,
        )

    cot_thoi_gian = str(cau_hinh.get("phan_tich", {}).get("thoi_diem", "moc_thoi_gian"))

    try:
        return pd.read_csv(file_hop_nhat, parse_dates=[cot_thoi_gian])
    except Exception as exc:
        raise PipelineExecutionError(
            f"Loi khi doc du lieu: {exc}", tep=rel_hop_nhat
        ) from exc


def chay_phan_tich(
    cau_hinh: dict[str, Any],
    logger: logging.Logger,
    df_hop_nhat: pd.DataFrame | None = None,
) -> dict[str, Any]:
    """Phan tich du lieu da hop nhat va xuat cac bang CSV vao `ket_qua/bang/`.

    Tham so:
        cau_hinh: tu dien cau hinh toan bo du an.
        logger: doi tuong logger ghi nhat ky qua trinh phan tich.
        df_hop_nhat: bang du lieu da hop nhat (mac dinh None se doc tu tep CSV da luu).

    Tra ve:
        Tu dien chua `ket_qua` phan tich va `bang` (danh sach duong dan cac tep CSV).

    Ngoai le:
        PipelineExecutionError: khi thieu muc `phan_tich` hoac xay ra loi trong qua trinh phan tich.
    """

    from cuu_ho_911.phan_tich import tao_bo_phan_tich

    duong_dan = cau_hinh.get("duong_dan", {})
    cau_hinh_pt = cau_hinh.get("phan_tich")
    if not isinstance(cau_hinh_pt, dict):
        raise PipelineExecutionError(
            "Thieu hoac sai muc 'phan_tich' trong file cau hinh"
        )

    if df_hop_nhat is None:
        df_hop_nhat = _doc_du_lieu_hop_nhat(cau_hinh)

    logger.info("Bat dau giai doan phan-tich: vao=%d dong", len(df_hop_nhat))

    try:
        bo_phan_tich = tao_bo_phan_tich(df_hop_nhat, cau_hinh=cau_hinh_pt)
        ket_qua = bo_phan_tich.tra_loi_cau_hoi()

        cot_nhom = str(cau_hinh_pt.get("nhom_su_co", "nhom_su_co"))
        cot_ly_do = str(cau_hinh_pt.get("ly_do", "chi_tiet_su_co"))
        cot_thoi_gian = str(cau_hinh_pt.get("thoi_diem", "moc_thoi_gian"))

        bang_nhom_su_co = bo_phan_tich.tong_hop([cot_nhom])
        bang_chi_tiet_su_co = bo_phan_tich.tong_hop([cot_nhom, cot_ly_do])

        df_gan_nhan, so_ngay = bo_phan_tich.gan_nhan_ngay()
        cac_nhom_thoi_tiet = ("on_hoa", "ret_tuyet", "nong_cuc_doan")

        # Bang trung binh ngay va % thay doi so voi on_hoa (ho tro bieu do h1, h2)
        dong_thoi_tiet: list[dict[str, Any]] = []
        for su_co in ("tai_nan_y_te", "tai_nan_giao_thong"):
            ten_hien_thi = cau_hinh_pt[su_co].get("ten_hien_thi", su_co)
            moc_on_hoa = bo_phan_tich.trung_binh_ngay(
                df_gan_nhan, so_ngay, su_co, "on_hoa"
            )
            for nhom in cac_nhom_thoi_tiet:
                tb = bo_phan_tich.trung_binh_ngay(df_gan_nhan, so_ngay, su_co, nhom)
                pt_tang = (
                    0.0
                    if nhom == "on_hoa"
                    else bo_phan_tich.phan_tram_tang(tb, moc_on_hoa)
                )
                dong_thoi_tiet.append(
                    {
                        "su_co": su_co,
                        "ten_hien_thi": ten_hien_thi,
                        "nhom_thoi_tiet": nhom,
                        "so_ngay": so_ngay[nhom],
                        "trung_binh_ngay": round(tb, 2),
                        "phan_tram_thay_doi_so_voi_on_hoa": pt_tang,
                    }
                )
        bang_thoi_tiet = pd.DataFrame(dong_thoi_tiet)

        # Bang trung binh cuoc goi muc tieu theo tung gio
        df_muc_tieu = df_gan_nhan[bo_phan_tich.dk_tat_ca_su_co(df_gan_nhan)]
        cac_bang_gio: list[pd.DataFrame] = []
        for nhom in cac_nhom_thoi_tiet:
            if so_ngay[nhom] == 0:
                continue
            gio = df_muc_tieu.loc[
                df_muc_tieu["nhom_thoi_tiet"] == nhom, cot_thoi_gian
            ].dt.hour
            dem = gio.value_counts().reindex(range(24), fill_value=0)
            cac_bang_gio.append(
                pd.DataFrame(
                    {
                        "nhom_thoi_tiet": nhom,
                        "gio": dem.index,
                        "so_cuoc_goi": dem.values,
                        "trung_binh_ngay": (dem.values / so_ngay[nhom]).round(4),
                    }
                )
            )
        bang_gio = (
            pd.concat(cac_bang_gio, ignore_index=True)
            if cac_bang_gio
            else pd.DataFrame(
                columns=["nhom_thoi_tiet", "gio", "so_cuoc_goi", "trung_binh_ngay"]
            )
        )
    except AllKindError as exc:
        raise PipelineExecutionError(
            f"Loi khi phan tich du lieu: {exc}",
            tep="src/cuu_ho_911/phan_tich.py",
        ) from exc

    rel_bang = duong_dan.get("folder_bang", "ket_qua/bang")
    thu_muc_bang = ghep_duong_dan(rel_bang)
    thu_muc_bang.mkdir(parents=True, exist_ok=True)

    cac_bang = {
        "tong_hop_nhom_su_co.csv": bang_nhom_su_co,
        "tong_hop_chi_tiet_su_co.csv": bang_chi_tiet_su_co,
        "tong_hop_theo_thoi_tiet.csv": bang_thoi_tiet,
        "tong_hop_theo_gio.csv": bang_gio,
    }
    ds_bang: list[str] = []
    for ten_tep, bang in cac_bang.items():
        duong_dan_tep = thu_muc_bang / ten_tep
        bang.to_csv(duong_dan_tep, index=False, encoding="utf-8")
        ds_bang.append(_duong_dan_tuong_doi(duong_dan_tep))

    so_dong_vao_pt = len(df_hop_nhat)
    so_dong_muc_tieu = len(df_muc_tieu)
    so_dong_ngoai_muc_tieu = so_dong_vao_pt - so_dong_muc_tieu
    so_dong_khong_ro = int((df_gan_nhan["nhom_thoi_tiet"] == "khong_ro").sum())
    chi_tiet_bang = ", ".join(
        f"{ten_tep} ({len(bang)} dong)" for ten_tep, bang in cac_bang.items()
    )
    logger.info(
        "Hoan tat giai doan phan-tich: vao=%d, ra=%d dong su co muc tieu; "
        "bi_loai=%d (ly_do: khong thuoc 2 nhom su co muc tieu=%d, nhom_thoi_tiet khong_ro=%d); "
        "bang=%s (%s); ket_qua=%s",
        so_dong_vao_pt,
        so_dong_muc_tieu,
        so_dong_ngoai_muc_tieu,
        so_dong_ngoai_muc_tieu,
        so_dong_khong_ro,
        rel_bang,
        chi_tiet_bang,
        ket_qua,
    )
    return {
        "ket_qua": ket_qua,
        "bang": ds_bang,
    }


def chay_bieu_do(
    cau_hinh: dict[str, Any],
    logger: logging.Logger,
    df_hop_nhat: pd.DataFrame | None = None,
) -> list[str]:
    """Ve cac bieu do tu du lieu hop nhat va luu vao `ket_qua/hinh/`.

    Tham so:
        cau_hinh: tu dien cau hinh toan bo du an.
        logger: doi tuong logger ghi nhat ky qua trinh ve bieu do.
        df_hop_nhat: bang du lieu da hop nhat (mac dinh None se doc tu tep CSV da luu).

    Tra ve:
        Danh sach duong dan tuong doi den cac tep bieu do PNG da tao.

    Ngoai le:
        PipelineExecutionError: khi thieu muc `phan_tich` hoac xay ra loi khi ve bieu do.
    """
    from cuu_ho_911.bieu_do import ve_bieu_do
    from cuu_ho_911.phan_tich import tao_bo_phan_tich

    duong_dan = cau_hinh.get("duong_dan", {})
    cau_hinh_pt = cau_hinh.get("phan_tich")
    if not isinstance(cau_hinh_pt, dict):
        raise PipelineExecutionError(
            "Thieu hoac sai muc 'phan_tich' trong file cau hinh"
        )

    if df_hop_nhat is None:
        df_hop_nhat = _doc_du_lieu_hop_nhat(cau_hinh)

    rel_hinh = duong_dan.get("folder_hinh", "ket_qua/hinh")
    thu_muc_hinh = ghep_duong_dan(rel_hinh)

    so_dong_vao_bd = len(df_hop_nhat)
    logger.info(
        "Bat dau giai doan bieu-do: vao=%d dong -> %s", so_dong_vao_bd, rel_hinh
    )
    try:
        bo_phan_tich = tao_bo_phan_tich(df_hop_nhat, cau_hinh=cau_hinh_pt)
        df_gan_nhan, _ = bo_phan_tich.gan_nhan_ngay()
        so_dong_muc_tieu = int(bo_phan_tich.dk_tat_ca_su_co(df_gan_nhan).sum())
        so_dong_khong_ro = int((df_gan_nhan["nhom_thoi_tiet"] == "khong_ro").sum())
        cac_tep = ve_bieu_do(df_hop_nhat, thu_muc_hinh, cau_hinh=cau_hinh_pt)
    except AllKindError as exc:
        raise PipelineExecutionError(
            f"Loi khi ve bieu do: {exc}",
            tep="src/cuu_ho_911/bieu_do.py",
        ) from exc

    so_dong_ngoai_muc_tieu = so_dong_vao_bd - so_dong_muc_tieu
    ds_hinh = [_duong_dan_tuong_doi(tep) for tep in cac_tep]
    logger.info(
        "Hoan tat giai doan bieu-do: vao=%d, ra=%d dong su co muc tieu (%d tep: %s); "
        "bi_loai=%d (ly_do: khong thuoc 2 nhom su co muc tieu=%d, nhom_thoi_tiet khong_ro=%d)",
        so_dong_vao_bd,
        so_dong_muc_tieu,
        len(ds_hinh),
        ", ".join(ds_hinh),
        so_dong_ngoai_muc_tieu,
        so_dong_ngoai_muc_tieu,
        so_dong_khong_ro,
    )
    return ds_hinh


def main(argv: list[str] | None = None) -> int:
    """Diem vao chinh dieu phoi cac giai doan xu ly cua chuong trinh.

    Tham so:
        argv: danh sach tham so dong lenh tuy chon (mac dinh None doc tu `sys.argv`).

    Tra ve:
        Ma thoat chuong trinh (`0` neu thanh cong, khac `0` neu co loi).
    """
    bat_dau = time.perf_counter()
    parser = tao_bo_phan_tich_tham_so()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 1

    logger: logging.Logger | None = None
    try:
        duong_dan_cau_hinh = ghep_duong_dan(args.cau_hinh)
        cau_hinh = doc_cau_hinh(duong_dan_cau_hinh)

        rel_nhat_ky = cau_hinh.get("duong_dan", {}).get(
            "nhat_ky", "ket_qua/nhat_ky.log"
        )
        che_do_log = "w" if args.giai_doan == "tat-ca" else "a"
        logger = thiet_lap_nhat_ky(ghep_duong_dan(rel_nhat_ky), che_do=che_do_log)
        logger.info(
            "Khoi chay pipeline: giai_doan=%s, cau_hinh=%s",
            args.giai_doan,
            args.cau_hinh,
        )

        if args.giai_doan == "nap":
            chay_nap(cau_hinh, logger)
        elif args.giai_doan == "lam-sach":
            kq_lam_sach = chay_lam_sach(cau_hinh, logger)
            ghi_tom_tat(
                cau_hinh,
                so_dong_tho=kq_lam_sach["so_dong_tho"],
                so_dong_sach=kq_lam_sach["so_dong_sach"],
                thong_ke_lam_sach=kq_lam_sach["thong_ke_lam_sach"],
                thoi_gian_chay_giay=time.perf_counter() - bat_dau,
            )
        elif args.giai_doan == "phan-tich":
            kq_phan_tich = chay_phan_tich(cau_hinh, logger)
            ghi_tom_tat(
                cau_hinh,
                ket_qua=kq_phan_tich["ket_qua"],
                bang=kq_phan_tich["bang"],
                thoi_gian_chay_giay=time.perf_counter() - bat_dau,
            )
        elif args.giai_doan == "bieu-do":
            ds_hinh = chay_bieu_do(cau_hinh, logger)
            ghi_tom_tat(
                cau_hinh,
                hinh=ds_hinh,
                thoi_gian_chay_giay=time.perf_counter() - bat_dau,
            )
        elif args.giai_doan == "tat-ca":
            du_lieu_nap = chay_nap(cau_hinh, logger)
            kq_lam_sach = chay_lam_sach(cau_hinh, logger, du_lieu_nap=du_lieu_nap)
            df_hop_nhat = kq_lam_sach["df_hop_nhat"]
            kq_phan_tich = chay_phan_tich(cau_hinh, logger, df_hop_nhat=df_hop_nhat)
            ds_hinh = chay_bieu_do(cau_hinh, logger, df_hop_nhat=df_hop_nhat)
            tep_tom_tat = ghi_tom_tat(
                cau_hinh,
                so_dong_tho=kq_lam_sach["so_dong_tho"],
                so_dong_sach=kq_lam_sach["so_dong_sach"],
                thong_ke_lam_sach=kq_lam_sach["thong_ke_lam_sach"],
                ket_qua=kq_phan_tich["ket_qua"],
                hinh=ds_hinh,
                bang=kq_phan_tich["bang"],
                thoi_gian_chay_giay=time.perf_counter() - bat_dau,
            )
            logger.info("Da ghi tom_tat.json: %s", _duong_dan_tuong_doi(tep_tom_tat))

        return 0
    except PipelineExecutionError as exc:
        active_logger = logger if logger is not None else _thiet_lap_logger_du_phong()
        active_logger.error("Loi pipeline: %s", exc)
        return 1
    except Exception as exc:
        active_logger = logger if logger is not None else _thiet_lap_logger_du_phong()
        active_logger.exception("Loi he thong khong mong doi: %s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
