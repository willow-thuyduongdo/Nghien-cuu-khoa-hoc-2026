"""Gộp LST vào lưới: bỏ pixel có N_obs < 3, lấy trung bình theo diện tích trong ô."""
import numpy as np

from grid_common import RAW, SEASON_FILES


def process(grid):
    cols = {}
    for tag, f in SEASON_FILES.items():
        p = RAW / "lst" / f"lst_{f}.tif"
        good = grid.read(p, 3) >= 3
        cols[f"LST_{tag}"] = grid.cell_mean(np.where(good, grid.read(p, 1), np.nan))
        cols[f"LST_mean_{tag}"] = grid.cell_mean(np.where(good, grid.read(p, 2), np.nan))
    return cols
