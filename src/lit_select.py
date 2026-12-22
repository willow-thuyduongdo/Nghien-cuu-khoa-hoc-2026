"""Sàng lọc ứng viên theo luật ghi trước, rồi lấy toàn văn truy cập mở.

Chạy:  python src/lit_select.py select   -> docs/tong-quan/chon.csv, sang-loc.csv
       python src/lit_select.py fulltext -> văn bản thuần tại 02-research-data/tai-lieu/van-ban/ (không lên git)
Luật loại (áp theo thứ tự): không DOI; trước 2005; tóm tắt < 300 ký tự; không phải bài báo/tổng quan;
bị rút; sai chủ đề của nhóm. Trong mỗi nhóm lấy theo điểm: khớp chủ đề ở tên bài, có toàn văn mở,
trích dẫn mỗi năm, mới. Điểm chỉ dùng để chọn bài đọc, không dùng để đánh giá chất lượng.
"""
import io
import re
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import requests
from pypdf import PdfReader

from literature import CACHE, OUT, clean, get

TEXT = CACHE.parent / "van-ban"
QUOTA = {"VN": 45, "SEA": 28, "HINHTHAI": 55, "ML": 42, "GWR": 26, "DEM": 28, "SANPHAM": 16, "TINCAY": 32, "GIAIPHAP": 18}
ORDER = ["VN", "SEA", "GWR", "ML", "DEM", "SANPHAM", "HINHTHAI", "GIAIPHAP", "TINCAY"]
# Bài lõi gặp trong khảo sát OpenAlex 23/12/2026, bổ sung bằng tay theo DOI
SEEDS = {
    "VN": """10.3390/su11061768 10.3390/rs10121965 10.3390/s25041169 10.1007/s12145-024-01582-2 10.3390/s25175380
             10.1016/j.cacint.2025.100264 10.1007/s11069-025-07763-6 10.1155/adme/9049157 10.32526/ennrj.18.2.2020.17
             10.1134/s0001433822090067 10.29227/im-2025-02-34 10.1016/j.scs.2017.04.001 10.3390/buildings5030933
             10.1016/j.scs.2017.01.009 10.1111/j.1745-5871.2009.00607.x 10.1016/j.landusepol.2021.105405
             10.1007/s10661-015-4691-3 10.1007/s10661-024-13604-z 10.1007/s10661-023-11332-4 10.1007/s10661-025-14540-2
             10.1371/journal.pone.0328750 10.1016/j.asr.2026.08.108 10.1088/1755-1315/1633/1/012004 10.1016/j.proeng.2017.07.107
             10.1016/j.buildenv.2023.110430""",
    "SEA": "10.1016/j.scitotenv.2016.10.195 10.1038/s42949-026-00336-x 10.1007/s41748-026-01218-z 10.3390/earth7030076",
    "HINHTHAI": """10.1016/j.isprsjprs.2019.04.010 10.1016/j.jenvman.2020.110424 10.1016/j.envsoft.2016.06.021
             10.1016/j.landurbplan.2022.104499 10.1016/j.buildenv.2021.108578 10.1016/j.uclim.2023.101791
             10.1016/j.buildenv.2024.112101 10.1016/j.ecolind.2024.112056 10.3390/ijerph17249578""",
    "ML": """10.1016/j.scitotenv.2020.138229 10.1016/j.scs.2024.105763 10.1016/j.scs.2024.106046 10.3390/ijerph192315926
             10.1016/j.buildenv.2025.112673 10.1016/j.scs.2026.107457 10.3390/rs18091287 10.1016/j.scs.2026.107738""",
    "GWR": "10.1016/j.scs.2024.105194 10.1080/24694452.2024.2350982 10.1016/j.scs.2025.106913 10.1016/j.scs.2026.107418",
    "DEM": """10.1016/j.rse.2021.112544 10.1016/j.scs.2023.104432 10.1016/j.scs.2024.105507 10.1016/j.scs.2023.104841
             10.1016/j.scs.2024.105588 10.1016/j.scs.2026.107775 10.1080/15481603.2025.2527990 10.1016/j.rse.2022.113296""",
    "SANPHAM": "10.1016/j.scitotenv.2024.174928 10.1016/j.asr.2025.11.085 10.1007/s41324-021-00404-7",
    "TINCAY": "10.1016/j.scs.2024.105747 10.1080/13658816.2022.2131789 10.1080/03098265.2021.1901076",
}
LST = r"land surface temperature|surface temperature|\blst\b|heat island|urban heat|thermal environment"
URB = r"urban|city|cities|metropol|hanoi|ho chi minh|da nang"
NEED = {"VN": [LST, r"viet ?nam|hanoi|ha noi|ho chi minh|da nang|\bhue\b|can tho|hai phong|red river|mekong"],
        "SEA": [LST, URB, r"southeast asia|south-east asia|bangkok|jakarta|manila|kuala lumpur|singapore|tropical|malaysia|thailand|indonesia|philippines|cambodia"],
        "SANPHAM": [r"surface temperature|\blst\b", r"landsat|ecostress|satellite|modis|clear.sky"],
        "TINCAY": [r"spatial cross.?validation|spatial block|multiverse|specification curve|vibration of effects|shap|variable importance|feature importance|modifiable areal|scale effect",
                   r"spatial|remote sensing|environment|ecolog|climat|map|predict|machine learning|random forest|robust|analytic"],
        "GIAIPHAP": [r"cooling|cool roof|green roof|mitigat", URB]}
TITLE = {"VN": NEED["VN"][1], "SEA": NEED["SEA"][2], "HINHTHAI": r"morpholog|building|landscape|pattern|form|impervious|local climate zone|configuration|composition",
         "ML": r"shap|machine learning|explainable|interpretable|random forest|xgboost|boosting|nonlinear|driv|factor",
         "GWR": r"geographically|heterogene|geoshapley|detector|spatially varying|non-?stationar",
         "DEM": r"ecostress|night|diurnal|daytime|day and", "SANPHAM": r"validat|accura|assess|evaluat|emissivity|clear.sky|collection 2|bias",
         "TINCAY": r"cross.?validation|multiverse|specification curve|vibration|collinear|importance|shapley|areal unit|scale",
         "GIAIPHAP": r"cooling|cool roof|green roof|tree|water|park|blue"}


def seed_rows():
    def one(a):
        grp, doi = a
        try:
            w = get(f"https://api.openalex.org/works/doi:{doi}")
        except requests.RequestException as e:
            return {"doi": doi, "loi": str(e)[:60]}
        inv = w.get("abstract_inverted_index") or {}
        b, loc = w.get("biblio") or {}, w.get("best_oa_location") or {}
        return dict(doi=doi, ten=clean(w["title"]), nam=w["publication_year"], nhom=grp, nguon="OpenAlex", loai="seed",
                    tac_gia=", ".join(x["author"]["display_name"] for x in w["authorships"]),
                    tap_chi=((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "",
                    tap=b.get("volume") or "", so=b.get("issue") or "",
                    trang="-".join(x for x in (b.get("first_page"), b.get("last_page")) if x),
                    trich_dan=w["cited_by_count"], mo=w["open_access"]["is_oa"], pmcid="",
                    url=loc.get("pdf_url") or loc.get("landing_page_url") or "", rut=w.get("is_retracted"),
                    tom_tat=" ".join(k for _, k in sorted((p, k) for k, v in inv.items() for p in v)))
    with ThreadPoolExecutor(6) as ex:
        r = list(ex.map(one, [(g, d) for g, s in SEEDS.items() for d in s.split()]))
    bad = [x for x in r if "loi" in x]
    if bad:
        print("bài lõi không lấy được:", bad)
    return pd.DataFrame([x for x in r if "loi" not in x]).assign(loi_=True)


def select():
    d = pd.read_csv(OUT / "ung-vien.csv", keep_default_na=False)
    d["trich_dan"] = pd.to_numeric(d.trich_dan, errors="coerce").fillna(0)
    d["mo"] = d.mo.astype(str).eq("True")
    s = seed_rows()
    old = d[d.doi.isin(s.doi)].set_index("doi")
    for i, r in s.iterrows():  # giữ PMCID / tóm tắt đã có
        if r.doi in old.index:
            o = old.loc[r.doi] if old.loc[[r.doi]].shape[0] == 1 else old.loc[[r.doi]].iloc[0]
            s.at[i, "pmcid"] = o.pmcid
            if len(r.tom_tat) < 300:
                s.at[i, "tom_tat"] = o.tom_tat
    d = pd.concat([s, d[~d.doi.isin(s.doi)].assign(loi_=False)], ignore_index=True).fillna({"rut": False, "url": "", "pmcid": ""})
    text = (d.ten + " " + d.tom_tat).str.lower()

    def topic(g):
        need = NEED.get(g, [LST, URB])
        ok = np.logical_and.reduce([text.str.contains(p, regex=True) for p in need])
        return ok

    ok = {g: topic(g) for g in QUOTA}
    fits = np.logical_or.reduce([ok[g] & d.nhom.str.contains(g) for g in QUOTA])
    reason = np.select([d.doi == "", d.nam < 2005, (d.tom_tat.str.len() < 300) & ~d.loi_,
                        d.loai.str.contains("preprint|Editorial|Comment|Letter|Erratum|Correction|News", case=False),
                        d.rut.astype(bool) | d.loai.str.contains("Retract", case=False) | d.ten.str.contains(r"retract|corrigendum|erratum", case=False),
                        ~fits & ~d.loi_],
                       ["không DOI", "trước 2005", "tóm tắt quá ngắn", "loại bài không phù hợp", "bị rút/đính chính", "sai chủ đề"], "")
    d["ly_do_loai"] = reason
    e = d[d.ly_do_loai == ""].drop_duplicates("doi").copy()
    age = (2027 - e.nam).clip(1)
    e["diem"] = (e.loi_ * 10 + 1.2 * (e.pmcid != "") + 0.4 * e.mo + np.log1p(e.trich_dan / age) + 0.06 * (e.nam - 2015).clip(0, 11))
    chosen = []
    for g in ORDER:
        p = e[e.nhom.str.contains(g) & ~e.index.isin([i for c in chosen for i in c.index])].copy()
        p = p[ok[g][p.index] | p.loi_]
        p["diem"] += 1.5 * p.ten.str.lower().str.contains(TITLE[g], regex=True)
        chosen.append(p.sort_values("diem", ascending=False).head(QUOTA[g]).assign(nhom_chinh=g))
    c = pd.concat(chosen).reset_index(drop=True)
    c.insert(0, "ma", [f"{g}{i:03d}" for g, i in zip(c.nhom_chinh, c.groupby("nhom_chinh").cumcount() + 1)])
    c.drop(columns=["tom_tat", "loi_", "ly_do_loai", "nhom", "rut"]).to_csv(OUT / "chon.csv", index=False, encoding="utf-8-sig")
    c[["ma", "tom_tat"]].to_csv(CACHE.parent / "tom-tat.csv", index=False, encoding="utf-8-sig")
    tab = d.ly_do_loai.replace("", "đạt, vào xếp hạng").value_counts().rename_axis("ket_qua").reset_index(name="so_bai")
    tab.loc[len(tab)] = ["được chọn để đọc", len(c)]
    tab.to_csv(OUT / "sang-loc.csv", index=False, encoding="utf-8-sig")
    print(tab.to_string(index=False))
    print(c.groupby("nhom_chinh").agg(n=("ma", "size"), mo=("mo", "sum"), pmc=("pmcid", lambda x: (x != "").sum()), nam_tv=("nam", "median")))


def body_from_xml(xml):
    root = ET.fromstring(xml)
    out = []
    for sec in root.iter("body"):
        for el in sec.iter():
            if el.tag == "title":
                out.append("\n## " + " ".join("".join(el.itertext()).split()))
            elif el.tag == "p":
                out.append(" ".join("".join(el.itertext()).split()))
            elif el.tag == "table-wrap":
                out += [" | ".join(" ".join("".join(c.itertext()).split()) for c in tr) for tr in el.iter("tr")]
    return "\n".join(out)


def open_pdf(r):
    """PDF từ địa chỉ truy cập mở do OpenAlex công bố (bản nhà xuất bản hoặc kho lưu trữ hợp pháp)."""
    try:
        w = get(f"https://api.openalex.org/works/doi:{r.doi}")
        if not w["open_access"]["is_oa"]:
            return ""
        for u in dict.fromkeys(l["pdf_url"] for l in w.get("locations", []) if l.get("is_oa") and l.get("pdf_url")):
            try:
                x = requests.get(u, timeout=25)
                if x.ok and x.content[:4] == b"%PDF" and len(x.content) < 40e6:
                    t = "\n".join((pg.extract_text() or "") for pg in PdfReader(io.BytesIO(x.content)).pages[:40])
                    cut = max(t.rfind("\nReferences"), t.rfind("\nREFERENCES"))
                    t = t[:cut] if cut > len(t) * 0.4 else t
                    if len(t) > 6000 and len(set(r.ten.lower().split()) & set(t[:6000].lower().split())) >= 3:
                        return t
            except Exception:  # PDF hỏng hoặc trang từ chối: thử địa chỉ kế tiếp
                continue
    except requests.RequestException:
        pass
    return ""


def fulltext():
    TEXT.mkdir(parents=True, exist_ok=True)
    c = pd.read_csv(OUT / "chon.csv", keep_default_na=False).merge(
        pd.read_csv(CACHE.parent / "tom-tat.csv", keep_default_na=False), on="ma")

    def one(r):
        f, how, body = TEXT / f"{r.ma}.txt", "tóm tắt", ""
        if f.exists() and "MỨC: toàn văn" in f.read_text(encoding="utf-8")[:900]:
            return r.ma, "toàn văn"
        try:
            pmc = r.pmcid
            if not pmc:
                j = get("https://www.ebi.ac.uk/europepmc/webservices/rest/search",
                        {"query": f'DOI:"{r.doi}"', "format": "json", "resultType": "lite", "pageSize": 1})
                res = j["resultList"]["result"]
                pmc = res[0].get("pmcid", "") if res else ""
            if pmc:
                x = requests.get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmc}/fullTextXML", timeout=40)
                if x.ok:
                    body = body_from_xml(x.content)
        except (requests.RequestException, ET.ParseError):
            pass
        if len(body) <= 6000:
            body = open_pdf(r)
        if len(body) > 6000:
            how = "toàn văn"
        f.write_text(f"MÃ: {r.ma}\nDOI: {r.doi}\nTÊN: {r.ten}\nNĂM: {r.nam}\nTẠP CHÍ: {r.tap_chi}\nMỨC: {how}\n\n"
                     f"## TÓM TẮT\n{r.tom_tat}\n{body if how == 'toàn văn' else ''}", encoding="utf-8")
        return r.ma, how

    with ThreadPoolExecutor(8) as ex:
        s = pd.Series(dict(ex.map(one, c.itertuples())))
    print(s.value_counts().to_dict())
    print(pd.crosstab(s.index.str.replace(r"\d+", "", regex=True), s.values))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {"select": select, "fulltext": fulltext}[sys.argv[1]]()
