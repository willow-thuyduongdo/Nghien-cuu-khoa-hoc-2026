"""Tìm tài liệu theo chuỗi khóa cố định trên các nguồn mở, loại trùng, xuất danh sách ứng viên.

Chạy:  python src/literature.py search    -> docs/tong-quan/tim-kiem.csv, ung-vien.csv
Nguồn: Europe PMC và DOAJ (tìm đúng cụm từ trong tên + tóm tắt), Crossref (theo độ liên quan).
OpenAlex dùng cho khảo sát 23/12 nhưng có hạn mức theo ngày nên không làm nguồn chính.
Kết quả thô được lưu đệm ngoài repo; truy vấn chỉ gồm từ khóa, không gửi thông tin cá nhân.
"""
import hashlib
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/tong-quan"
CACHE = Path(r"C:\.work-directory\02-research-data\tai-lieu\cache")
L = "land surface temperature"
# (nhóm, các cụm từ phải cùng có mặt; cụm có "|" nghĩa là một trong các cụm)
QUERIES = [
    ("VN", ["hanoi|ha noi", f"{L}|heat island|surface temperature"]),
    ("VN", ["vietnam|viet nam", L]),
    ("VN", ["vietnam|viet nam", "urban heat|heat island"]),
    ("VN", ["ho chi minh|da nang|hue city|can tho|hai phong", f"{L}|heat island"]),
    ("SEA", ["southeast asia|south-east asia|bangkok|jakarta|manila|kuala lumpur|singapore", L]),
    ("SEA", ["tropical", "city|cities|urban", L, "heat island"]),
    ("HINHTHAI", ["urban morphology|urban form", L]),
    ("HINHTHAI", ["building height|building density|three-dimensional|3d", L, "urban"]),
    ("HINHTHAI", ["landscape metrics|landscape pattern|spatial configuration", L, "urban"]),
    ("HINHTHAI", ["impervious surface", L, "urban"]),
    ("HINHTHAI", ["local climate zone|local climate zones", L]),
    ("ML", ["shap|shapley", L]),
    ("ML", ["random forest|xgboost|gradient boosting", L, "urban", "driving factors|drivers|importance|influencing factors"]),
    ("GWR", ["geographically weighted", L]),
    ("GWR", ["geoshapley|geodetector|geographical detector", f"{L}|urban heat"]),
    ("DEM", ["ecostress", "urban|city|cities"]),
    ("DEM", ["nighttime|night-time|diurnal", L, "urban", "vegetation|building|morphology"]),
    ("SANPHAM", ["landsat", "surface temperature", "validation|accuracy", "emissivity|collection 2"]),
    ("SANPHAM", ["clear-sky bias|clear sky bias", "temperature"]),
    ("TINCAY", ["spatial cross-validation|spatial block cross-validation|spatial blocking"]),
    ("TINCAY", ["shap|shapley|variable importance|feature importance", "collinearity|multicollinearity|correlated features|correlated predictors"]),
    ("TINCAY", ["multiverse analysis|specification curve|vibration of effects"]),
    ("TINCAY", ["modifiable areal unit problem|scale effect", f"{L}|urban heat"]),
    ("GIAIPHAP", ["cooling effect|cooling effects", "urban", "trees|tree canopy|green space", L]),
    ("GIAIPHAP", ["cool roof|cool roofs|green roof|green roofs", "urban heat"]),
    ("GIAIPHAP", ["water bodies|lakes|blue space", "cooling effect|cooling", L]),
]
clean = lambda s: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s or "")).strip()


def get(url, params=None):
    f = CACHE / (hashlib.md5((url + json.dumps(params, sort_keys=True)).encode()).hexdigest() + ".json")
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    for i in range(4):
        r = requests.get(url, params=params, timeout=40)
        if r.status_code not in (429, 500, 502, 503):
            break
        time.sleep(3 * (i + 1))
    r.raise_for_status()
    f.write_text(r.text, encoding="utf-8")
    return r.json()


def europepmc(terms, n=200):
    q = " AND ".join("(" + " OR ".join(f'TITLE:"{t}" OR ABSTRACT:"{t}"' for t in g.split("|")) + ")" for g in terms)
    j = get("https://www.ebi.ac.uk/europepmc/webservices/rest/search",
            {"query": q, "format": "json", "resultType": "core", "pageSize": n})
    rows = []
    for w in j["resultList"]["result"]:
        ji = w.get("journalInfo") or {}
        types = (w.get("pubTypeList") or {}).get("pubType") or []
        rows.append(dict(doi=(w.get("doi") or "").lower(), nam=int(w.get("pubYear") or 0), ten=clean(w.get("title")).rstrip("."),
                         tac_gia=(w.get("authorString") or "").rstrip("."), tap_chi=(ji.get("journal") or {}).get("title") or "",
                         tap=ji.get("volume") or "", so=ji.get("issue") or "", trang=w.get("pageInfo") or "",
                         loai="; ".join(types), trich_dan=w.get("citedByCount"), pmcid=w.get("pmcid") or "",
                         mo=w.get("isOpenAccess") == "Y", url="", tom_tat=clean(w.get("abstractText")), nguon="EuropePMC"))
    return j["hitCount"], rows


def doaj(terms, n=100):
    q = " AND ".join("(" + " OR ".join(f'bibjson.title:"{t}" OR bibjson.abstract:"{t}"' for t in g.split("|")) + ")" for g in terms)
    j = get("https://doaj.org/api/search/articles/" + quote(q, safe=""), {"pageSize": n})
    rows = []
    for w in j["results"]:
        b = w["bibjson"]
        doi = next((i["id"] for i in b.get("identifier", []) if i.get("type", "").lower() == "doi" and i.get("id")), "")
        rows.append(dict(doi=doi.lower().replace("https://doi.org/", ""), nam=int(b.get("year") or 0), ten=clean(b.get("title")),
                         tac_gia=", ".join(a.get("name", "") for a in b.get("author", [])), tap_chi=(b.get("journal") or {}).get("title") or "",
                         tap=(b.get("journal") or {}).get("volume") or "", so=(b.get("journal") or {}).get("number") or "",
                         trang=b.get("start_page") or "", loai="journal article", trich_dan=None, pmcid="", mo=True,
                         url=next((x["url"] for x in b.get("link", []) if x.get("url")), ""), tom_tat=clean(b.get("abstract")), nguon="DOAJ"))
    return j["total"], rows


def crossref(terms, n=60):
    q = " ".join(g.split("|")[0] for g in terms)
    j = get("https://api.crossref.org/works", {"query.bibliographic": q, "rows": n, "filter": "type:journal-article"})["message"]
    need = [[t.lower() for t in g.split("|")] for g in terms]
    rows = []
    for w in j["items"]:
        text = clean(" ".join(w.get("title") or []) + " " + (w.get("abstract") or "")).lower()
        if sum(any(t in text for t in g) for g in need) < min(2, len(need)):  # Crossref tìm mờ nên lọc lại
            continue
        rows.append(dict(doi=w["DOI"].lower(), nam=((w.get("issued") or {}).get("date-parts") or [[0]])[0][0] or 0,
                         ten=clean(" ".join(w.get("title") or [])),
                         tac_gia=", ".join(f"{a.get('family', a.get('name', ''))} {a.get('given', '')}".strip() for a in w.get("author", [])),
                         tap_chi=" ".join((w.get("container-title") or [])[:1]), tap=w.get("volume") or "", so=w.get("issue") or "",
                         trang=w.get("page") or w.get("article-number") or "", loai="journal article",
                         trich_dan=w.get("is-referenced-by-count"), pmcid="", mo=False, url="",
                         tom_tat=clean(w.get("abstract")), nguon="Crossref"))
    return None, rows


def search():
    OUT.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    jobs = [(src, grp, terms) for src in (europepmc, doaj, crossref) for grp, terms in QUERIES]

    def one(job):
        src, grp, terms = job
        try:
            total, rows = src(terms)
        except requests.RequestException as e:
            return dict(nguon=src.__name__, nhom=grp, chuoi=" AND ".join(terms), tong=None, lay_ve=0, loi=str(e)[:80]), []
        return (dict(nguon=src.__name__, nhom=grp, chuoi=" AND ".join(terms), tong=total, lay_ve=len(rows), loi=""),
                [{**r, "nhom": grp} for r in rows])

    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(one, jobs))
    log = pd.DataFrame([r[0] for r in res]).assign(ngay=date.today())
    log.to_csv(OUT / "tim-kiem.csv", index=False, encoding="utf-8-sig")
    d = pd.DataFrame([r for _, rs in res for r in rs])
    raw = len(d)
    d = d[d.ten.str.len() > 10]
    d["khoa"] = d.ten.str.lower().str.replace(r"\W+", "", regex=True).str[:120]
    d["dai"] = d.tom_tat.str.len()
    d = d.sort_values("dai", ascending=False)
    first = lambda s: next((x for x in s if x not in ("", None) and x == x), "")
    d = d.groupby("khoa").agg({**{c: first for c in ("doi", "ten", "tac_gia", "tap_chi", "tap", "so", "trang", "loai", "pmcid", "url", "tom_tat")},
                               "nam": "max", "trich_dan": "max", "mo": "max",
                               "nhom": lambda s: "|".join(sorted(set(s))), "nguon": lambda s: "|".join(sorted(set(s)))}).reset_index(drop=True)
    d.sort_values(["nhom", "nam"], ascending=[True, False]).to_csv(OUT / "ung-vien.csv", index=False, encoding="utf-8-sig")
    print(log[["nguon", "nhom", "tong", "lay_ve", "loi", "chuoi"]].to_string(index=False, max_colwidth=70))
    print(f"\nthô {raw} -> {len(d)} sau loại trùng | DOI {(d.doi != '').sum()} | có tóm tắt {(d.tom_tat.str.len() > 200).sum()} "
          f"| mở {d.mo.sum()} | PMC {(d.pmcid != '').sum()}")
    print(d.nhom.str.split("|").explode().value_counts().to_dict())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    search()
