"""Gộp ESA WorldCover 2021 vào lưới: tỷ lệ cây, mặt nước, lớp 'built' (ứng viên ISA)."""
import numpy as np

from grid_common import RAW


def process(grid):
    wc = grid.read(RAW / "landcover/worldcover_2021.tif")
    valid = np.isfinite(wc) & (wc > 0)
    codes = {"TREE_PCT": 10, "WATER_PCT": 80, "ISA_worldcover": 50}
    return {name: grid.cell_mean(np.where(valid, (wc == code).astype("float32"), np.nan))
            for name, code in codes.items()}
