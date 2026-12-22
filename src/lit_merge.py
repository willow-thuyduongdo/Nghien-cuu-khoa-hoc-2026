"""Gộp bảng mã hóa, đối chiếu DOI với Crossref, đo độ nhất quán giữa hai người đọc, thống kê bằng chứng.

Chạy:  python src/lit_merge.py
Đầu ra ở docs/tong-quan/: ma-hoa.csv (mỗi bài một dòng), do-nhat-quan.csv, bang-chung-nhan-to.csv, phuong-phap-va-ket-luan.csv,
                          tai-lieu-tham-khao.csv (chỉ bài đủ điều kiện, DOI đã đối chiếu)
"""
import difflib
import glob
import html
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import requests

from lit_batch import CODED
from lit_select import TEXT
from literature import CACHE, OUT

DOI = CACHE / "doi"
DOI.mkdir(exist_ok=True)
norm = lambda s: re.sub(r"[\W_]+", " ", html.unescape(re.sub(r"<[^>]+>", "", s)).lower()).strip()


def read(pattern):
    rows = {}
    for f in sorted(glob.glob(str(CODED / pattern))):
        for line in open(f, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                rows[r["ma"]] = r
    return rows


def crossref(doi):
    f = DOI / (re.sub(r"\W", "_", doi) + ".json")
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    for i in range(5):
        r = requests.get(f"https://api.crossref.org/works/{doi}", timeout=40)
        if r.status_code == 404:
            return {}
        if r.ok:
            m = r.json()["message"]
            keep = {k: m.get(k) for k in ("title", "author", "issued", "container-title", "volume", "issue", "page", "article-number", "type", "update-to", "relation", "publisher")}
            f.write_text(json.dumps(keep), encoding="utf-8")
            return keep
        time.sleep(2 * (i + 1))
    return None


def kappa(a, b):
    a, b = pd.Series(a, dtype=str), pd.Series(b, dtype=str)
    po = (a == b).mean()
    pe = sum((a == c).mean() * (b == c).mean() for c in set(a) | set(b))
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0


def cramers(a, b, n=5000, seed=0):
    """Cramér's V và p hoán vị."""
    (ia, ka), (ib, kb) = [(lambda f: (f[0], len(f[1])))(pd.factorize(np.asarray(v))) for v in (a, b)]
    e = np.outer(np.bincount(ia, minlength=ka), np.bincount(ib, minlength=kb)) / len(ia)
    v = lambda j: np.sqrt((((np.bincount(ia * kb + j, minlength=ka * kb).reshape(ka, kb) - e) ** 2) / e).sum() / len(ia) / max(min(ka, kb) - 1, 1))
    rng, obs = np.random.default_rng(seed), v(ib)
    return obs, (1 + sum(v(rng.permutation(ib)) >= obs - 1e-12 for _ in range(n))) / (n + 1)


def correct(A):
    """Áp dụng kết quả rà lại toàn bộ cột chiều và nhân tố đứng đầu (docs/tong-quan/dinh-chinh.csv, nhật ký NK-024)."""
    f = OUT / "dinh-chinh.csv"
    if not f.exists():
        return
    d = pd.read_csv(f, dtype=str, keep_default_na=False)
    for r in d[d.ket_luan != "dung"].itertuples():  # dòng không kiểm được cũng bỏ, chỉ giữ dòng đã đối chiếu
        a = A[r.ma]
        if r.muc == "chieu":
            a["chieu"].pop(r.nhom, None)
            if r.gia_tri_dung:
                a["chieu"][r.nhom_dung or r.nhom] = r.gia_tri_dung
        elif r.nhom_dung:
            a["nhom"] = [r.nhom_dung] + [g for g in a["nhom"] if g != r.nhom_dung]
        else:  # bài không thật sự xếp hạng cho LST ban ngày
            a["nhom"] = []
    print("đính chính:", d.ket_luan.value_counts().to_dict())


def main():
    c = pd.read_csv(OUT / "chon.csv", keep_default_na=False).set_index("ma")
    A, X = read("lo-[AB]?.jsonl"), read("lo-X?.jsonl")
    level = {}
    for m in A:
        t = (TEXT / f"{m}.txt").read_text(encoding="utf-8")
        level[m] = "toan_van" if len(t.partition("## TÓM TẮT")[2]) > 8000 else "tom_tat"
    with ThreadPoolExecutor(3) as ex:
        meta = dict(zip(A, ex.map(lambda m: crossref(c.doi[m]), A)))
    raw = {m: json.loads(json.dumps(r)) for m, r in A.items()}  # độ nhất quán tính trên bản ghi gốc, trước khi đính chính
    correct(A)
    rows = []
    for m, r in A.items():
        d = meta[m] or {}
        t = (d.get("title") or [""])[0]
        sim = difflib.SequenceMatcher(None, norm(t), norm(c.ten[m])).ratio() if t else np.nan
        rows.append({"ma": m, "doi": c.doi[m], "ten": html.unescape(re.sub(r"<[^>]+>", "", c.ten[m])), "nam": c.nam[m], "tap_chi": c.tap_chi[m], "nhom_tim": c.nhom_chinh[m],
                     "muc_doc": level[m], "doi_khop_ten": sim, **{k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v) for k, v in r.items() if k != "ma"}})
    M = pd.DataFrame(rows)
    M.to_csv(OUT / "ma-hoa.csv", index=False, encoding="utf-8-sig")
    print(len(M), "bài mã hóa,", int(M.du_dieu_kien.sum()), "đủ điều kiện;", M[M.du_dieu_kien].muc_doc.value_counts().to_dict())
    print("DOI không khớp tên hoặc không có trên Crossref:\n", M[~(M.doi_khop_ten > .85)][["ma", "doi", "ten", "doi_khop_ten"]].to_string())

    ms, out = list(X), []
    for k in ["loai", "du_dieu_kien", "ngay_dem", "mua", "don_vi", "cach_gop", "so_ngay_anh", "cv", "xu_ly_nuoc"]:
        po, ka = kappa([str(raw[m][k]) for m in ms], [str(X[m][k]) for m in ms])
        out.append({"cot": k, "so_bai": len(ms), "ty_le_khop": po, "kappa": ka})
    both = [m for m in ms if raw[m]["nhom"] and X[m]["nhom"]]
    out.append({"cot": "nhan_to_dung_dau", "so_bai": len(both), "ty_le_khop": np.mean([raw[m]["nhom"][0] == X[m]["nhom"][0] for m in both]), "kappa": kappa([raw[m]["nhom"][0] for m in both], [X[m]["nhom"][0] for m in both])[1]})
    sg = [(raw[m]["chieu"][g], X[m]["chieu"][g]) for m in ms for g in set(raw[m]["chieu"]) & set(X[m]["chieu"])]
    out.append({"cot": "chieu_tac_dong", "so_bai": len(sg), "ty_le_khop": np.mean([a == b for a, b in sg]), "kappa": kappa(*zip(*sg))[1]})
    pd.DataFrame(out).to_csv(OUT / "do-nhat-quan.csv", index=False, encoding="utf-8-sig")

    E = [r for r in A.values() if r["du_dieu_kien"] and r["loai"] == "nhan_to"]
    G = ["CAY", "NDVI", "ISA", "NDBI", "MATDO", "CAO", "NUOC", "MNDWI", "CAUTRUC", "DIAHINH", "KTXH", "VITRI", "KHAC"]
    pd.DataFrame([{"nhom": g, "dung_dau": sum(r["nhom"][:1] == [g] for r in E), "trong_top3": sum(g in r["nhom"] for r in E),
                   **{n: sum(r["chieu"].get(g) == s for r in E) for n, s in (("chieu_duong", "+"), ("chieu_am", "-"), ("phi_tuyen", "phi_tuyen"), ("khong_ro", "khong_ro"))}} for g in G]).to_csv(OUT / "bang-chung-nhan-to.csv", index=False, encoding="utf-8-sig")

    low = lambda v: " ".join(map(str, v or [])).lower()
    def measure(r):
        q = low(r["do_quan_trong"])
        return "SHAP" if "shap" in q else "GeoDetector" if "geodetector" in q or "q_" in q else "RF/GBM" if re.search("importance|permut|gain|đóng góp|dong_gop", q) else "hoi_quy" if "he_so" in q else "tuong_quan" if "tuong_quan" in q else "khac"
    R = pd.DataFrame([{"ma": r["ma"], "top1": r["nhom"][0], "cach_do": measure(r), "ho": {"CAY": "Cây/NDVI", "NDVI": "Cây/NDVI", "ISA": "Xây dựng/ISA", "NDBI": "Xây dựng/ISA", "MATDO": "Xây dựng/ISA", "CAO": "Hình thái 3D/cấu trúc", "CAUTRUC": "Hình thái 3D/cấu trúc"}.get(r["nhom"][0], "Khác"),
                       "ngay_dem": r["ngay_dem"] or "khong_neu", "chi_so_pho": bool({"NDVI", "NDBI", "MNDWI"} & (set(r["nhom"]) | set(r["chieu"]))),
                       "co_o": "khong_neu" if not r["co_o_m"] else "<=100" if np.min(r["co_o_m"]) <= 100 else "101-500" if np.min(r["co_o_m"]) <= 500 else ">500",
                       "muc_doc": level[r["ma"]]} for r in E if r["nhom"]])
    res = []
    for k in ["cach_do", "ngay_dem", "chi_so_pho", "co_o", "muc_doc"]:
        s = R[R[k] != "khong_neu"]
        v, p = cramers(s.ho, s[k])
        res.append({"lua_chon": k, "so_bai": len(s), "cramers_v": v, "p_hoan_vi": p})
    pd.DataFrame(res).to_csv(OUT / "phuong-phap-va-ket-luan.csv", index=False, encoding="utf-8-sig")
    R.to_csv(OUT / "bai-co-xep-hang.csv", index=False, encoding="utf-8-sig")
    print(len(E), "bài thực nghiệm,", len(R), "bài có xếp hạng"); print(pd.DataFrame(res).round(3).to_string(index=False))
    print(R.ho.value_counts().to_dict(), R.top1.value_counts().to_dict()); print(pd.crosstab(R.cach_do, R.ho).to_string())
    print(pd.read_csv(OUT / "bang-chung-nhan-to.csv").to_string(index=False)); print(pd.DataFrame(out).round(2).to_string(index=False))
    ne = lambda k: sum(r[k] is not None for r in E)
    full = [r for r in E if level[r["ma"]] == "toan_van"]
    print("trong", len(E), "bài thực nghiệm (toàn văn", len(full), "):", {k: (ne(k), sum(r[k] is not None for r in full)) for k in ("cv", "xu_ly_nuoc", "so_ngay_anh", "co_o_m")},
          "| CV không gian", sum(r["cv"] == "khong_gian" for r in E), "| một ngày ảnh", sum(r["so_ngay_anh"] == 1 for r in full), "| thử nhiều cỡ ô", sum("co_o" in r["do_nhay"] for r in E),
          "| thử nhiều mô hình", sum("mo_hinh" in r["do_nhay"] for r in E), "| từ 3 chiều độ nhạy", sum(len(r["do_nhay"]) >= 3 for r in E))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
