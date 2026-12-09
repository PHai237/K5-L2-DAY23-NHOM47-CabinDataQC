"""Hợp đồng record dùng chung; không chứa checker hoặc trạng thái mutable."""

COT_REPORT = ("phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet")


def tao_co(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    """Giữ nguyên định dạng record của flag() gốc, gồm ép doi_tuong thành str."""
    return dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                muc=muc, bai=bai, chi_tiet=chi_tiet)
