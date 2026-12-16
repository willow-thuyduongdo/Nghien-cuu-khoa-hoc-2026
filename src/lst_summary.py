"""Thống kê và vẽ nhanh các bản đồ LST trung vị theo mùa (6 mốc năm x 2 mùa)."""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import geopandas as gpd
import numpy as np
import rasterio
from rasterio.features import geometry_mask

from grid_common import OUT, PERIODS, RAW, ROOT

sys.stdout.reconfigure(encoding="utf-8")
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
