from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path
from typing import Any

THU_MUC_GOC = Path(__file__).resolve().parent
THU_MUC_SRC = THU_MUC_GOC / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

CAC_GIAI_DOAN = ("nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca")


class PipelineExecutionError(Exception):
    """Loi khi chay pipeline, tuy vao noi dung loi ma tra ve ket qua khac nhau, co the co tep va cot lien quan."""

    def __init__(
        self,
        thong_bao: str,
        tep: str | Path | None = None,
        cot: str | None = None,
    ) -> None:
        self.tep = str(tep) if tep is not None else None
        self.cot = cot
        chi_tiet = []
        if self.tep:
            chi_tiet.append(f"tep='{self.tep}'")
        if self.cot:
            chi_tiet.append(f"cot='{self.cot}'")
        hau_to = f" ({', '.join(chi_tiet)})" if chi_tiet else ""
        super().__init__(f"{thong_bao}{hau_to}")


def _chuyen_gia_tri_yaml(gia_tri: str) -> Any:
    """Chuyen gia tri don gian trong YAML sang kieu Python tuong ung."""
    v = gia_tri.strip()
    if not v:
        return ""
    if (v.startswith('"') and v.endswith('"')) or (
        v.startswith("'") and v.endswith("'")
    ):
        return v[1:-1]
    if v.lower() == "true":
        return True
    if v.lower() == "false":
        return False
    if v.lower() in ("null", "none", "~"):
        return None
    try:
        return int(v)
    except ValueError:
        pass
    try:
        return float(v)
    except ValueError:
        pass
    return v


def _doc_yaml_du_phong(noi_dung: str) -> dict[str, Any]:
    """Bo phan tich YAML toi gian khi moi truong khong cai PyYAML."""
    ket_qua: dict[str, Any] = {}
    muc_hien_tai: dict[str, Any] | None = None
    khoa_list: str | None = None
    khoa_chuoi_nhieu_dong: str | None = None

    for dong_goc in noi_dung.splitlines():
        if not dong_goc.strip() or dong_goc.lstrip().startswith("#"):
            continue

        so_khoang_trang = len(dong_goc) - len(dong_goc.lstrip(" "))
        dong = dong_goc.strip()

        if so_khoang_trang == 0:
            khoa_list = None
            khoa_chuoi_nhieu_dong = None
            if ":" in dong:
                khoa, phan_con_lai = dong.split(":", 1)
                khoa = khoa.strip()
                phan_con_lai = phan_con_lai.strip()
                if phan_con_lai == "":
                    ket_qua[khoa] = {}
                    muc_hien_tai = ket_qua[khoa]
                else:
                    ket_qua[khoa] = _chuyen_gia_tri_yaml(phan_con_lai)
                    muc_hien_tai = None
            continue

        if muc_hien_tai is None:
            continue

        if khoa_chuoi_nhieu_dong is not None and so_khoang_trang >= 4:
            if muc_hien_tai[khoa_chuoi_nhieu_dong]:
                muc_hien_tai[khoa_chuoi_nhieu_dong] += " " + dong
            else:
                muc_hien_tai[khoa_chuoi_nhieu_dong] = dong
            continue

        if dong.startswith("- ") and khoa_list is not None:
            muc_hien_tai[khoa_list].append(_chuyen_gia_tri_yaml(dong[2:]))
            continue

        khoa_list = None
        khoa_chuoi_nhieu_dong = None

        if ":" in dong:
            khoa, phan_con_lai = dong.split(":", 1)
            khoa = khoa.strip()
            phan_con_lai = phan_con_lai.strip()
            if phan_con_lai in (">", "|"):
                muc_hien_tai[khoa] = ""
                khoa_chuoi_nhieu_dong = khoa
            elif phan_con_lai == "":
                muc_hien_tai[khoa] = []
                khoa_list = khoa
            else:
                muc_hien_tai[khoa] = _chuyen_gia_tri_yaml(phan_con_lai)

    return ket_qua


def doc_cau_hinh(duong_dan: Path) -> dict[str, Any]:
    """Doc tep cau hinh YAML, uu tien PyYAML va tu dong du phong."""
    # Kiem tra su ton tai cua tep cau hinh
    if not duong_dan.exists():
        raise PipelineExecutionError("Khong tim thay tep cau hinh", tep=duong_dan)

    noi_dung = duong_dan.read_text(encoding="utf-8")

    # Kiem tra xem co cai dat PyYAML khong, neu co thi dung no de doc YAML,
    # neu khong thi manually parse noi dung trong file cau hinh

    try:
        import yaml  # type: ignore[import-not-found]
        du_lieu = yaml.safe_load(noi_dung)
    except ModuleNotFoundError:
        du_lieu = _doc_yaml_du_phong(noi_dung)
    except Exception as exc:
        raise PipelineExecutionError(f"Tep cau hinh YAML khong hop le: {exc}", tep=duong_dan) from exc

    if not isinstance(du_lieu, dict):
        raise PipelineExecutionError("Noi dung tep cau hinh phai la anh xa khoa-gia tri", tep=duong_dan)
    return du_lieu


def ghep_duong_dan(duong_dan_tuong_doi: str | Path) -> Path:
    """Giai quyet duong dan tuong doi tinh tu thu muc goc du an."""
    p = Path(duong_dan_tuong_doi)
    if p.is_absolute():
        return p
    return THU_MUC_GOC / p


def thiet_lap_nhat_ky(duong_dan_log: Path) -> logging.Logger:
    """Cau hinh logging ghi chi tiet vao ket_qua/nhat_ky.log."""
    duong_dan_log.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("cuu_ho_911")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    logger.propagate = False

    handler = logging.FileHandler(duong_dan_log, mode="a", encoding="utf-8")
    handler.setFormatter(
        logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    )
    logger.addHandler(handler)
    return logger


def tao_bo_phan_tich_tham_so() -> argparse.ArgumentParser:
    """Tao ArgumentParser dung theo dac ta cua chay.py."""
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
    """Giai doan 1: Nap du lieu tho 911 va thoi tiet tu data/raw/."""
    from cuu_ho_911.nap import nap_du_lieu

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
        raise PipelineExecutionError("Khong tim thay tep du lieu thoi tiet", tep=rel_thoi_tiet)

    logger.info("Bat dau giai doan nap: 911=%s, thoi_tiet=%s", rel_911, rel_thoi_tiet)

    try:
        df_911 = nap_du_lieu(tep_911)
    except KeyError as exc:
        raise PipelineExecutionError("Thieu cot bat buoc khi nap du lieu 911", tep=rel_911, cot=str(exc)) from exc
    except Exception as exc:
        raise PipelineExecutionError(f"Loi khi nap du lieu 911: {exc}", tep=rel_911) from exc

    try:
        df_thoi_tiet = nap_du_lieu(tep_thoi_tiet)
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

    logger.info(
        "Da nap xong: 911=%d dong x %d cot; thoi_tiet=%d dong x %d cot",
        len(df_911),
        len(df_911.columns),
        len(df_thoi_tiet),
        len(df_thoi_tiet.columns),
    )
    print("[xong] nap")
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
    ) -> dict[str, Path]:

    """Giai doan 2: Lam sach du lieu va xuat ket qua vao data/processed/."""

    from cuu_ho_911.lam_sach import Lam_sach_911, lam_sach, thong_ke_lam_sach
    from cuu_ho_911.nap import nap_du_lieu

    duong_dan = cau_hinh.get("duong_dan", {})
    rel_911 = duong_dan.get("file_911", "data/raw/911.csv")
    rel_thoi_tiet = duong_dan.get(
        "file_thoi_tiet", "data/raw/open-meteo-40.18N75.36W70m.csv"
    )
    rel_processed = duong_dan.get("folder_processed", "data/processed")


    # Kiem tra xem du_lieu_nap da duoc truyen vao hay chua, 
    # neu chua thi goi ham nap_du_lieu de nap du lieu tu tep CSV thay vi dua vao du_lieu_nap
    if du_lieu_nap is None:
        tep_911 = ghep_duong_dan(rel_911)
        tep_thoi_tiet = ghep_duong_dan(rel_thoi_tiet)
        if not tep_911.exists():
            raise PipelineExecutionError("Khong tim thay tep du lieu 911", tep=rel_911)
        if not tep_thoi_tiet.exists():
            raise PipelineExecutionError("Khong tim thay tep du lieu thoi tiet", tep=rel_thoi_tiet)
        try:
            df_911 = nap_du_lieu(tep_911)
        except Exception as exc:
            raise PipelineExecutionError(f"Loi khi nap du lieu 911: {exc}", tep=rel_911) from exc
        try:
            df_thoi_tiet = nap_du_lieu(tep_thoi_tiet)
        except Exception as exc:
            raise PipelineExecutionError(
                f"Loi khi nap du lieu thoi tiet: {exc}", tep=rel_thoi_tiet
            ) from exc
    else:
        df_911 = du_lieu_nap["df_911"] # du_lieu_nap la mot dict tra ve tu chay_nap, chua df_911 va df_thoi_tiet, lay key "df_911" de lay DataFrame cuoc goi 911
        df_thoi_tiet = du_lieu_nap["df_thoi_tiet"] 

    logger.info("Bat dau giai doan lam-sach")

    # Kiem tra truoc de bao ro cot bi thieu hoac rong (tranh loi lop_co_so)
    thieu_cot = sorted(Lam_sach_911.COT - set(df_911.columns))
    if thieu_cot:
        raise PipelineExecutionError(
            "Thieu cot bat buoc khi lam sach du lieu 911",
            tep=rel_911,
            cot=", ".join(thieu_cot),
        )
    
    for cot in sorted(Lam_sach_911.COT):
        if df_911[cot].isna().all():
            raise PipelineExecutionError(
                "Cot chua toan gia tri thieu khi lam sach du lieu 911",
                tep=rel_911,
                cot=cot,
            )

    try:
        df_911_sach = lam_sach(df_911)
        thong_ke = thong_ke_lam_sach(df_911, df_911_sach)
    except KeyError as exc:
        raise PipelineExecutionError(
            "Thieu cot khi lam sach du lieu 911", tep=rel_911, cot=str(exc)
        ) from exc
    except Exception as exc:
        raise PipelineExecutionError(f"Loi khi lam sach du lieu 911: {exc}", tep=rel_911) from exc

    thu_muc_processed = ghep_duong_dan(rel_processed)
    thu_muc_processed.mkdir(parents=True, exist_ok=True)

    tep_911_sach = thu_muc_processed / "911_sach.csv"
    tep_thoi_tiet_sach = thu_muc_processed / "thoi_tiet_sach.csv"

    df_911_sach.to_csv(tep_911_sach, index=False)
    df_thoi_tiet.to_csv(tep_thoi_tiet_sach, index=False)

    logger.info(
        "Da lam sach xong: 911_sach=%d dong -> %s/%s; thoi_tiet_sach=%d dong -> %s/%s; thong_ke=%s",
        len(df_911_sach),
        rel_processed,
        tep_911_sach.name,
        len(df_thoi_tiet),
        rel_processed,
        tep_thoi_tiet_sach.name,
        thong_ke,
    )
    print("[xong] lam-sach")
    return {
        "911_sach": tep_911_sach,
        "thoi_tiet_sach": tep_thoi_tiet_sach,
    }


def chay_phan_tich(cau_hinh: dict[str, Any], logger: logging.Logger) -> None:
    """Giai doan 3: Phan tich du lieu da lam sach."""
    import cuu_ho_911.phan_tich as mod_phan_tich

    ham_chay = getattr(mod_phan_tich, "chay_phan_tich", None) or getattr(
        mod_phan_tich, "phan_tich", None
    )
    if ham_chay is None:
        raise PipelineExecutionError(
            "Chua cai dat ham phan tich", tep="src/cuu_ho_911/phan_tich.py"
        )

    logger.info("Bat dau giai doan phan-tich")
    ham_chay(cau_hinh)
    logger.info("Hoan tat giai doan phan-tich")
    print("[xong] phan-tich")


def chay_bieu_do(cau_hinh: dict[str, Any], logger: logging.Logger) -> None:
    """Giai doan 4: Ve bieu do tu ket qua phan tich."""
    import cuu_ho_911.bieu_do as mod_bieu_do

    ham_chay = getattr(mod_bieu_do, "chay_bieu_do", None) or getattr(
        mod_bieu_do, "ve_bieu_do", None
    )
    if ham_chay is None:
        raise PipelineExecutionError(
            "Chua cai dat ham ve bieu do", tep="src/cuu_ho_911/bieu_do.py"
        )

    logger.info("Bat dau giai doan bieu-do")
    ham_chay(cau_hinh)
    logger.info("Hoan tat giai doan bieu-do")
    print("[xong] bieu-do")


def main(argv: list[str] | None = None) -> int:
    """Diem vao chinh cua chuong trinh."""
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
        logger = thiet_lap_nhat_ky(ghep_duong_dan(rel_nhat_ky))
        logger.info(
            "Khoi chay pipeline: giai_doan=%s, cau_hinh=%s",
            args.giai_doan,
            args.cau_hinh,
        )

        if args.giai_doan == "nap":
            chay_nap(cau_hinh, logger)
        elif args.giai_doan == "lam-sach":
            chay_lam_sach(cau_hinh, logger)
        elif args.giai_doan == "phan-tich":
            chay_phan_tich(cau_hinh, logger)
        elif args.giai_doan == "bieu-do":
            chay_bieu_do(cau_hinh, logger)
        elif args.giai_doan == "tat-ca":
            du_lieu_nap = chay_nap(cau_hinh, logger)
            chay_lam_sach(cau_hinh, logger, du_lieu_nap=du_lieu_nap)
            chay_phan_tich(cau_hinh, logger)
            chay_bieu_do(cau_hinh, logger)

        return 0
    except PipelineExecutionError as exc:
        if logger is not None:
            logger.error("Loi pipeline: %s", exc)
        print(f"[loi] {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        if logger is not None:
            logger.exception("Loi khong mong doi: %s", exc)
        print(f"[loi] Loi he thong: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
