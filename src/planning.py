"""Đề xuất quy hoạch: phường ưu tiên, tỷ lệ đồng thuận và hướng can thiệp.

Chạy:  python src/planning.py
Đầu ra (reports/data/results/): phuong_uu_tien.csv, phuong_cac_cach.csv, phuong.gpkg

Điểm ưu tiên của một phường = trung bình hạng của (1) độ nóng và (2) mật độ người chịu nóng. Vì cách đo có nhiều lựa chọn
hợp lý, tính lại với 132 cách; tỷ lệ đồng thuận = phần các cách đưa phường vào nhóm 25% đứng đầu.
Hướng can thiệp dựa trên bề mặt hiện có: phần mái, phần nền cứng không phải mái, cây, nước. Chỉ nói "liên hệ", không nói nhân quả.
"""
import sys
from itertools import product

import core
import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from core import GOOD_DAYS, PROC, RES, ROOT, anomaly, load, target_columns

RAW = ROOT / "reports/data/raw"
MIN_CELLS = 20
MIN_COVER = 0.5  # phường phải có LST ở ít nhất nửa số ô thì cách tính dùng thời điểm đó mới được tính


def population(d):
    """Dân số mỗi ô 90 m: chia đều số người của ô GHS 100 m chứa tâm ô theo diện tích."""
    p = gpd.GeoSeries(gpd.points_from_xy(d.x, d.y), crs=3405).to_crs(32648)
    with rasterio.open(RAW / "population/ghs_pop_2020.tif") as s:
        v = np.array([a[0] for a in s.sample(zip(p.x, p.y))], float)
    return np.where(np.isfinite(v) & (v > 0), v, 0) * 0.81 * d.inside_frac.values


def main():
    d = load(90)
    d["dan"] = population(d)
    days = {"tb8": None, **{x: None for x in GOOD_DAYS}, "eco_chieu": None, "eco_dem": None}
    for t in days:
        cols, how, _ = target_columns(t)
        days[t] = anomaly(d, cols, how)
    d["nen_cung"] = (d.ISA_wc - d.BLD_DEN).clip(lower=0)
    size = d.groupby("phuong").size()
    keep = size.index[size >= MIN_CELLS]
    d = d[d.phuong.isin(keep)]

    def score(heat, stat, expo, water):
        q = d[d.WATER_PCT < .5] if water == "bo50" else d
        h = days[heat][q.index]
        g = h.groupby(q.phuong)
        hot = g.mean() if stat == "trung_binh" else (h > h.quantile(.8)).astype(float).where(h.notna()).groupby(q.phuong).mean()
        hot = hot.where(h.notna().groupby(q.phuong).mean() >= MIN_COVER)
        pop = q.groupby("phuong").dan.sum() / (q.groupby("phuong").inside_frac.sum() * 0.0081)  # người/km²
        r = hot.rank(pct=True)
        return r if expo == "chi_nong" else (r + pop.rank(pct=True)) / 2 if expo == "nong_va_nguoi" else (hot - hot.min()).mul(pop).rank(pct=True)

    specs = list(product(days, ["trung_binh", "ty_le_o_nong"], ["chi_nong", "nong_va_nguoi", "nhan"], ["bo50", "giu"]))
    S = pd.DataFrame({"|".join(s): score(*s) for s in specs}).loc[keep]
    top = (S.rank(ascending=False) <= np.ceil(S.notna().sum() / 4)).astype(float).where(S.notna())
    weight = pd.Series([1 / sum(x[0] in g for x in specs) for s in specs for g in [set(GOOD_DAYS) | {"tb8"} if s[0] in {*GOOD_DAYS, "tb8"} else {s[0]}]], S.columns)
    weight /= weight.sum()  # ba thời điểm (sáng, chiều, tối/đêm) nặng bằng nhau
    q = d[d.WATER_PCT < .5]
    g = q.groupby("phuong")
    T = pd.DataFrame({"quan": g.quan.agg(lambda s: s.mode()[0]), "km2": g.inside_frac.sum() * 0.0081, "nguoi_km2": g.dan.sum() / (g.inside_frac.sum() * 0.0081),
                      **{f"LST_{t}": days[t][q.index].groupby(q.phuong).mean() for t in ("tb8", "eco_chieu", "eco_dem")},
                      "khong_tham": g.ISA_wc.mean(), "mai": g.BLD_DEN.mean(), "nen_cung": g.nen_cung.mean(), "cay": g.TREE_PCT.mean(), "nuoc": d.groupby("phuong").WATER_PCT.mean()})
    T["diem_chinh"] = S["tb8|trung_binh|nong_va_nguoi|bo50"]
    T["dong_thuan"] = top.mul(weight, axis=1).sum(axis=1) / top.notna().mul(weight, axis=1).sum(axis=1)
    T["dong_thuan_khong_trong_so"] = top.mean(axis=1)  # mỗi cách tính như nhau, không cân ba thời điểm
    T["so_cach"] = top.notna().sum(axis=1)
    T["dong_thuan_sang"] = top[[c for c in S if not c.startswith("eco")]].mean(axis=1)
    T["dong_thuan_dem"] = top[[c for c in S if c.startswith("eco_dem")]].mean(axis=1)
    T["muc"] = pd.cut(T.dong_thuan, [-.01, .25, .5, .75, .9, 1.01], labels=["thấp", "không kết luận", "mong manh", "khá vững", "vững"])
    med = T.nen_cung.median()
    T["huong"] = np.select([(T.khong_tham >= .6) & (T.mai >= .3), (T.khong_tham >= .6) & (T.mai < .3), (T.khong_tham < .4)],
                           ["Mái mát, mái xanh, cây trên đường và sân nhỏ", "Bớt nền cứng ngoài nhà, trồng cây bóng mát", "Giữ ruộng, cây, mặt nước hiện có"],
                           "Kết hợp: giữ mảng xanh còn lại, thêm cây ở nền cứng")
    T = T.sort_values("dong_thuan", ascending=False)
    T.rename_axis("phuong").reset_index().to_csv(RES / "phuong_uu_tien.csv", index=False, encoding="utf-8-sig")
    S.rename_axis("phuong").reset_index().to_csv(RES / "phuong_cac_cach.csv", index=False, encoding="utf-8-sig", float_format="%.3f")
    z = gpd.read_parquet(RAW / "zones/zones.parquet")
    z = z[z.loai == "phuong"].merge(T.reset_index(names="ten"), on="ten")
    b = gpd.read_file(PROC / "boundary/vanh_dai_3_inside.gpkg").to_crs(3405)
    z = gpd.clip(gpd.GeoDataFrame(z, geometry="geometry", crs=3405), b)
    (RES / "phuong.gpkg").unlink(missing_ok=True)
    z.assign(muc=z.muc.astype(str)).to_file(RES / "phuong.gpkg", driver="GPKG")
    print(len(specs), "cách;", len(T), "phường; dân số trong vùng", round(d.dan.sum()))
    print(T[["quan", "km2", "nguoi_km2", "LST_tb8", "LST_eco_dem", "khong_tham", "mai", "cay", "dong_thuan", "dong_thuan_sang", "dong_thuan_dem", "muc", "huong"]].round(2).to_string())
    hot = d.assign(h=days["tb8"])
    hot = hot[hot.h.notna()]
    print("Tỷ lệ dân sống ở 20% ô nóng nhất:", round(hot[hot.h > hot.h.quantile(.8)].dan.sum() / hot.dan.sum(), 3))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
