"""Lấy tác giả, tạp chí, tập, trang từ Crossref theo DOI -> docs/tong-quan/tham-khao.csv (dùng cho danh mục tài liệu của báo cáo).

Chạy:  python src/references.py
Mỗi DOI phải trả về đúng tên bài; nguồn phương pháp (nhóm PP) được kiểm bằng từ khóa trong tên.
"""
import html
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests

from core import ROOT

METHOD = {  # nguồn gốc của phương pháp và dữ liệu: chỉ dẫn để ghi công, không nằm trong 237 bài đã mã hóa
    "PP01": ("10.1177/1745691616658637", "multiverse"), "PP03": ("10.1073/pnas.2203150119", "researchers"),
    "PP04": ("10.1145/2939672.2939785", "xgboost"), "PP05": ("10.1023/a:1010933404324", "random forests"), "PP06": ("10.1038/s42256-019-0138-9", "trees"),
    "PP07": ("10.1111/j.1538-4632.1992.tb00261.x", "distance statistics"), "PP08": ("10.1111/j.1538-4632.1996.tb00936.x", "geographically weighted regression"),
    "PP09": ("10.1080/24694452.2017.1352480", "multiscale geographically"), "PP10": ("10.18637/jss.v017.i01", "relative importance"),
    "PP11": ("10.1080/13658810802443457", "geographical detectors"), "PP12": ("10.1111/ecog.02881", "validation strategies"), "PP13": ("10.1111/j.2517-6161.1995.tb02031.x", "false discovery"),
    "PP14": ("10.1016/j.rse.2017.06.031", "google earth engine"), "PP15": ("10.1080/17538947.2024.2390454", "human settlement"),
    "PP16": ("10.1093/biomet/37.1-2.17", "stochastic phenomena"), "PP17": ("10.1080/01431161.2018.1484962", "robustness of satellite"),
}


def get(a):
    ma, doi = a
    for k in range(5):
        try:
            r = requests.get(f"https://api.crossref.org/works/{doi}", headers={"User-Agent": "literature-check/1.0"}, timeout=30)
            if r.status_code == 200:
                m = r.json()["message"]
                au = [x.get("family") and f"{x['family']} {''.join(w[0] + '.' for w in re.split(r'[ -]+', x.get('given', '')) if w)}".strip() or x.get("name", "") for x in m.get("author", []) if x.get("family") or not any(z.get("family") for z in m["author"])]
                clean = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()
                y = (m.get("issued", {}).get("date-parts") or [[None]])[0][0]
                return {"ma": ma, "doi": doi, "tac_gia": "; ".join(au[:3]) + (" và cs." if len(au) > 3 else ""), "ten": clean((m.get("title") or [""])[0]), "nguon": clean((m.get("container-title") or m.get("institution") and [m["institution"][0]["name"]] or [m.get("publisher", "")])[0]),
                        "nam": y, "tap": m.get("volume", ""), "so": m.get("issue", ""), "trang": m.get("article-number") or m.get("page", "")}
            if r.status_code == 404:
                break
        except requests.RequestException:
            pass
        time.sleep(2 * (k + 1))
    return {"ma": ma, "doi": doi}


# Crossref ghi sai định dạng ở vài bài; tên sửa theo trang bài gốc
FIX = {"VN014": {"tac_gia": "Nguyen T.T."}, "VN022": {"tac_gia": "Trinh L.H.; Zablotskii V.R.; Zenkov I.V. và cs."},
       "VN020": {"ten": "Assessing Two Decades of Temperature Dynamics Across Local Climate Zones in Hanoi, Vietnam"},
       "PP04": {"ten": "XGBoost: A Scalable Tree Boosting System"}, "PP16": {"ten": "Notes on Continuous Stochastic Phenomena"}}


def main():
    d = pd.read_csv(ROOT / "docs/tong-quan/ma-hoa.csv")
    d = d[d.du_dieu_kien.astype(str).isin(["True", "1", "co", "có"])]
    print(len(d), "bài đủ điều kiện")
    jobs = list(zip(d.ma, d.doi)) + [(k, v[0]) for k, v in METHOD.items()]
    with ThreadPoolExecutor(5) as ex:
        T = pd.DataFrame(ex.map(get, jobs))
    T["tac_gia"] = T.tac_gia.fillna("").map(lambda s: re.sub(r"[A-ZÀ-Ỹ]{3,}", lambda w: w[0].title(), s))
    for k, v in FIX.items():
        for c, x in v.items():
            T.loc[T.ma == k, c] = x
    T.to_csv(ROOT / "docs/tong-quan/tham-khao.csv", index=False, encoding="utf-8-sig")
    print("thiếu:", T[T.ten.isna() | (T.ten == "")].ma.tolist(), "| không có tác giả:", T[T.tac_gia.fillna("") == ""].ma.tolist())
    for k, (_, w) in METHOD.items():
        t = T[T.ma == k].ten.iloc[0]
        print(k, "ĐẠT" if w in str(t).lower() else "SAI", t)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
