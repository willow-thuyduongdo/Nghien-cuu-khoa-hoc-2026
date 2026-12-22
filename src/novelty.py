"""Kiểm lại tính mới: tìm bài làm phân tích đa vũ trụ (hoặc tên gọi khác) cho LST và nhiệt đô thị.

Chạy:  python src/novelty.py  -> docs/tong-quan/kiem-tinh-moi.csv (tên bài có từ chỉ "đổi cách phân tích" VÀ từ chỉ nhiệt đô thị)
Truy vấn chỉ gồm từ khóa, không gửi thông tin cá nhân.
"""
import re
import time
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests
from literature import OUT, clean

METHOD = ["multiverse analysis", "specification curve", "many analysts", "vibration of effects", "analytical flexibility", "researcher degrees of freedom",
          "robustness of drivers", "sensitivity to modelling choices", "uncertainty of variable importance", "model multiplicity Rashomon"]
HEAT = ["land surface temperature", "urban heat island"]
A = re.compile(r"multiverse|specification curve|many.analyst|vibration of effect|flexib|degrees of freedom|robust|sensitiv|uncertain|rashomon|multiplicity|reproducib|consisten|inconsisten|conflict", re.I)
B = re.compile(r"surface temperature|heat island|urban heat|thermal environment|\bLST\b", re.I)


def get(url, p):
    for k in range(6):
        r = requests.get(url, params=p, headers={"User-Agent": "literature-check/1.0"}, timeout=40)
        if r.status_code == 200:
            return r.json()
        time.sleep(3 * (k + 1))
    return None


def crossref(q):
    j = get("https://api.crossref.org/works", {"query.bibliographic": f"{q[0]} {q[1]}", "rows": 60, "select": "DOI,title,issued"})
    time.sleep(1)
    return None if j is None else [("Crossref", q, i["DOI"].lower(), clean((i.get("title") or [""])[0]), (i.get("issued", {}).get("date-parts") or [[None]])[0][0]) for i in j["message"]["items"]]


def epmc(q):
    j = get("https://www.ebi.ac.uk/europepmc/webservices/rest/search", {"query": f'"{q[0]}" AND "{q[1]}"', "format": "json", "pageSize": 100})
    return None if j is None else [("Europe PMC", q, i.get("doi", "").lower(), clean(i.get("title")), i.get("pubYear")) for i in j["resultList"]["result"]]


if __name__ == "__main__":
    Q = [(m, h) for m in METHOD for h in HEAT]
    with ThreadPoolExecutor(2) as ex:
        a, b = ex.submit(lambda: [crossref(q) for q in Q]), ex.submit(lambda: [epmc(q) for q in Q])
        res = a.result() + b.result()
    print("truy vấn lỗi:", sum(r is None for r in res), "/", len(res))
    d = pd.DataFrame([x for r in res if r for x in r], columns=["nguon", "truy_van", "doi", "ten", "nam"])
    d.truy_van = d.truy_van.map(" + ".join)
    print("bản ghi:", len(d), "| khác nhau:", d.doi.nunique())
    k = d[d.ten.str.contains(A) & d.ten.str.contains(B)].groupby("doi").agg(ten=("ten", "first"), nam=("nam", "first"), nguon=("nguon", "first"), truy_van=("truy_van", "first")).reset_index()
    k.to_csv(OUT / "kiem-tinh-moi.csv", index=False, encoding="utf-8-sig")
    print(len(k)); print("\n".join(f"{r.nam} {r.doi} {r.ten[:150]}" for r in k.itertuples()))
    m = d[d.ten.str.contains(r"multiverse|specification curve|many.analyst|vibration of effect", case=False)].drop_duplicates("doi")
    print("--- có từ đa vũ trụ:"); print("\n".join(m.ten.str[:130]))
