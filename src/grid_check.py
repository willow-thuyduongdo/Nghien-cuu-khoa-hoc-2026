"""Kiểm tra nhanh bảng lưới: bản đồ các biến chính, tương quan thô với LST, ô nghi thiếu footprint."""
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
g = gpd.read_parquet(ROOT / "reports/data/processed/grid_90m.parquet")

show = [("LST_2020_s", "inferno"), ("LST_2025_w", "inferno"), ("NDVI_2020_s", "YlGn"), ("NDBI_2020_s", "PuOr_r"),
        ("BLD_DEN", "magma_r"), ("BLD_H", "viridis"), ("ISA_worldcover", "Greys"), ("WATER_PCT", "Blues")]
fig, axes = plt.subplots(2, 4, figsize=(20, 10.5))
for ax, (c, cm) in zip(axes.ravel(), show):
    kw = {"vmax": g[c].quantile(.98)} if c == "BLD_H" else {}
    g.plot(column=c, ax=ax, cmap=cm, legend=True, linewidth=0, legend_kwds={"shrink": .6},
           missing_kwds={"color": "#9ecae1"}, **kw)
    ax.set_title(c + ("  (xanh nhạt = không có công trình)" if c == "BLD_H" else "")); ax.axis("off")
fig.tight_layout()
fig.savefig(ROOT / "reports/figures/luoi_90m_cac_bien.png", dpi=80)

print("Tương quan Spearman với LST (thô, chưa xét tự tương quan không gian):")
for tag in ("2020_s", "2025_w"):  # một mùa nóng, một mùa lạnh có nhiều dữ liệu
    v = [f"NDVI_{tag}", f"NDBI_{tag}", f"MNDWI_{tag}", "TREE_PCT", "WATER_PCT", "ISA_worldcover", "BLD_DEN", "BLD_H"]
    r = g[v].corrwith(g[f"LST_{tag}"], method="spearman")
    r.index = [i.replace(f"_{tag}", "") for i in r.index]
    print(f"  {tag}: " + ", ".join(f"{k} {x:+.2f}" for k, x in r.items()))
empty = g.BLD_DEN == 0
sus = empty & (g.ISA_worldcover >= 0.8)
print(f"\nÔ không có công trình nào: {empty.sum()} ({empty.mean():.1%})")
print(f"Trong đó WorldCover báo >= 80% 'built' (nghi GBA thiếu, hoặc là đường/sân bãi): {sus.sum()} ({sus.mean():.1%} tổng số ô)")
