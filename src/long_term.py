"""Phần phụ 2000-2025: LST mùa nóng theo vành đai so với trung vị toàn khu vực trong cùng mốc.

Chạy:  python src/long_term.py  -> reports/data/results/dai_han_vanh_dai.csv
Không so nhiệt độ tuyệt đối giữa các mốc vì khác cảm biến (Landsat 5/7 và 8/9) và số ngày quan sát.
"""
import sys

import pandas as pd
import geopandas as gpd

from core import PROC, RES, load


def main():
    g = pd.DataFrame(gpd.read_parquet(PROC / "grid_90m.parquet").drop(columns="geometry"))
    d = load(90)[["cell_id", "vanh_dai", "WATER_PCT", "loi"]]
    g = g.drop(columns=[c for c in ("WATER_PCT", "vanh_dai") if c in g]).merge(d, on="cell_id")
    g = g[g.WATER_PCT < .5]
    rows = []
    for y in (2000, 2005, 2010, 2015, 2020, 2025):
        c, n = f"LST_{y}_s", f"NDBI_{y}_s"
        a = g[c] - g[c].median()
        for v, q in g.groupby("vanh_dai"):
            rows.append({"nam": y, "vanh_dai": v, "LST_so_voi_trung_vi": a[q.index].mean(), "NDBI": q[n].mean(), "phu_o": q[c].notna().mean(), "phu_toan_vung": g[c].notna().mean()})
    T = pd.DataFrame(rows)
    T.to_csv(RES / "dai_han_vanh_dai.csv", index=False, encoding="utf-8-sig")
    print(T.pivot(index="nam", columns="vanh_dai", values=["LST_so_voi_trung_vi", "phu_o", "NDBI"]).round(2).to_string())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
