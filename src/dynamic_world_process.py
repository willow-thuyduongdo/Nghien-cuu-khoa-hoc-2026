"""Gộp Dynamic World 'built' vào lưới (ứng viên ISA)."""
from grid_common import RAW


def process(grid):
    d = RAW / "isa_candidates"
    return {"ISA_dw_prob": grid.cell_mean(grid.read(d / "dw_built_2020_2025_built_prob_mean.tif")),
            "ISA_dw_freq": grid.cell_mean(grid.read(d / "dw_built_2020_2025_built_label_freq.tif"))}
