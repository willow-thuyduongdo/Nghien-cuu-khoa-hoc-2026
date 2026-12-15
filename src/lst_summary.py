"""Thống kê và vẽ nhanh các bản đồ LST trung vị theo mùa."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "reports/data/raw/lst"
names = ["lst_nong_clear80", "lst_lanh_clear80", "lst_nong_clear90", "lst_lanh_clear90"]
fig, axes = plt.subplots(2, 4, figsize=(20, 9))
for j, n in enumerate(names):
    with rasterio.open(D / f"{n}.tif") as src:
        med, mean, cnt = [src.read(i + 1).astype("float64") for i in range(3)]
        nd = src.nodata
        for a in (med, mean, cnt):
            if nd is not None: a[a == nd] = np.nan
    inside = ~np.isnan(cnt) | ~np.isnan(med)
    cnt0 = np.nan_to_num(cnt, nan=0)
    tot = np.isfinite(cnt).sum()
    ok = (cnt0 >= 3) & np.isfinite(med)
    print(f"{n}: pixel trong khu vực={tot}, N>=3: {ok.sum()/tot:.1%}, N>=1: {(cnt0>=1).sum()/tot:.1%}, "
          f"N_median={np.nanmedian(cnt[cnt0>0]):.0f}")
    v = med[ok]
    print(f"   LST trung vị (°C) p2/p50/p98: {np.percentile(v,2):.1f} / {np.percentile(v,50):.1f} / {np.percentile(v,98):.1f}; "
          f"|median-mean| TB: {np.nanmean(np.abs(med[ok]-mean[ok])):.2f} °C")
    m = np.where(ok, med, np.nan)
    axes[0, j].imshow(m, cmap="inferno"); axes[0, j].set_title(f"{n}  LST trung vị"); axes[0, j].axis("off")
    axes[1, j].imshow(cnt, cmap="viridis"); axes[1, j].set_title("Số lần quan sát (N_obs)"); axes[1, j].axis("off")
fig.tight_layout()
out = ROOT / "reports/figures/lst_trung_vi_theo_mua.png"
fig.savefig(out, dpi=80)
print("Đã lưu", out.relative_to(ROOT))
