"""Vẽ bản đồ kiểm tra -> reports/figures/

Chạy:  python src/figures.py
- lst_trung_vi_theo_mua.png: LST trung vị 6 mốc năm x 2 mùa (chỉ pixel có N_obs >= 3)
- luoi_90m_cac_bien.png: các biến chính trên lưới 90 m, kèm tương quan thô với LST và ô nghi thiếu footprint
"""
import sys

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio
from rasterio.features import geometry_mask

from build_grid import OUT, PERIODS, RAW, ROOT


def lst_maps():
    aoi = gpd.read_file(OUT / "boundary/vanh_dai_3_inside.geojson").to_crs(32648).geometry
    years = sorted({y for y, _ in PERIODS})
    fig, axes = plt.subplots(2, len(years), figsize=(3.6 * len(years), 8.5), layout="constrained")
    for i, s in enumerate(("s", "w")):
        maps = []
        for y in years:
            with rasterio.open(RAW / "seasonal/LST" / f"lst-median-{y}-{s}.tif") as src:
                med, cnt = src.read(masked=True).astype("float64").filled(np.nan)
                inside = geometry_mask(aoi, src.shape, src.transform, invert=True)
            ok = inside & (np.nan_to_num(cnt) >= 3) & np.isfinite(med)
            share = ok.sum() / inside.sum()
            maps.append((np.where(ok, med, np.nan), share))
            line = f"{y}-{s}: pixel có N_obs >= 3: {share:6.1%}"
            if ok.any():
                line += " | LST p2/p50/p98 (°C): " + " / ".join(f"{x:.1f}" for x in np.percentile(med[ok], [2, 50, 98]))
            print(line)
        # thang màu chung cho cả hàng (cùng mùa), tính trên các mốc đủ dữ liệu
        ref = np.concatenate([m[np.isfinite(m)] for m, share in maps if share >= 0.5])
        vmin, vmax = np.percentile(ref, [2, 98])
        for ax, y, (m, share) in zip(axes[i], years, maps):
            ax.set_facecolor("#e5e5e5")
            im = ax.imshow(m, cmap="inferno", vmin=vmin, vmax=vmax)
            ax.set_title(f"{y} {'mùa nóng' if s == 's' else 'mùa lạnh'}\n{share:.0%} pixel có N_obs ≥ 3")
            ax.set_xticks([]); ax.set_yticks([])
        fig.colorbar(im, ax=axes[i], shrink=.7, label="LST (°C)")
    out = ROOT / "reports/figures/lst_trung_vi_theo_mua.png"
    fig.savefig(out, dpi=80)
    print("Đã lưu", out.relative_to(ROOT))


def grid_maps():
    g = gpd.read_parquet(OUT / "grid_90m.parquet")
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


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    lst_maps()
    grid_maps()
