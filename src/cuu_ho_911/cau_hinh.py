from pathlib import Path

import yaml

from .lop_co_so import PathNotFoundError, YAMLError

CAU_HINH = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"


def doc_cau_hinh(
    muc: str | None = "phan_tich", duong_dan: Path = CAU_HINH
) -> dict[str, object]:
    """Doc mot muc trong file cau_hinh.yaml.

    Tham so:
        muc: ten muc can doc (vi du "phan_tich" hoac "duong_dan"), truyen None de doc toan bo tep.
        duong_dan: duong dan toi file cau_hinh.yaml.

    Tra ve:
        Tu dien chua cac tham so cua muc can doc hoac toan bo cau hinh.

    Ngoai le:
        PathNotFoundError: khi khong tim thay tep `duong_dan`.
        YAMLError: khi tep YAML sai dinh dang, khong co muc can doc hoac gia tri khong phai dict.
    """
    if not duong_dan.is_file():
        raise PathNotFoundError(f"Khong tim thay file cau hinh: {duong_dan}")

    try:
        with duong_dan.open("r", encoding="utf-8") as tep:
            du_lieu = yaml.safe_load(tep)
    except yaml.YAMLError as exc:
        raise YAMLError(
            f"File cau hinh YAML khong hop le ({duong_dan}): {exc}"
        ) from exc

    if not isinstance(du_lieu, dict):
        raise YAMLError(f"Noi dung file {duong_dan} phai la dict")

    if muc is None:
        return du_lieu

    if muc not in du_lieu:
        raise YAMLError(f"File {duong_dan} khong co muc {muc}")

    noi_dung = du_lieu[muc]
    if not isinstance(noi_dung, dict):
        raise YAMLError(f"Muc {muc} trong {duong_dan} khong phai la dict")

    return noi_dung
