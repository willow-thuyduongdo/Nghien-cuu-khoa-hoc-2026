"""Gộp GHS-BUILT-S 2020 vào lưới (m² xây dựng trên ô 100 m -> tỷ lệ)."""
from grid_common import RAW


def process(grid):
    a = grid.read(RAW / "isa_candidates/ghs_built_s_2020.tif") / 10000.0
    return {"BUILT_ghs2020": grid.cell_mean(a)}
