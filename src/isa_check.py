"""So các ứng viên bề mặt không thấm (ISA) với dữ liệu vector độc lập và xuất 150 điểm mẫu để kiểm bằng mắt.

Chạy:  python src/isa_check.py  -> processed/isa_so_sanh.csv, processed/isa_diem_mau.gpkg
- Bỏ sót: pixel 10 m có >= 90% là nhà hoặc đường (GBA, Overture) mà sản phẩm không gán 'built'.
- Nhận nhầm: pixel nằm trong mặt nước, ruộng, công viên, rừng của OSM, không có nhà hay đường, mà vẫn gán 'built'.
- Vi phạm cận dưới: ô 90 m có ISA nhỏ hơn (nhà ∪ đường) quá 0,1.
"""
import sys

import geopandas as gpd
import numpy as np
import pandas as pd
from rasterio.features import rasterize

from build_grid import OUT, RAW, Grid
from build_main import fine_raster, to10
from prepare import USS

sys.stdout.reconfigure(encoding="utf-8")
grid = Grid(90)
nha = fine_raster(grid, gpd.read_parquet(RAW / "footprints/gba_vanh_dai3.parquet").to_crs(3405).geometry)
duong = fine_raster(grid, gpd.read_parquet(RAW / "osm/duong.parquet").geometry)
hard = to10((nha == 1) | (duong == 1))
lu = gpd.read_file(USS / r"3_nguon_mo\[MO-OSM-2026][2.1] su_dung_dat_osm\du_lieu\hanoi_landuse_osm_2026.gpkg").to_crs(3405)
tag = lu[["landuse_tag", "leisure_tag", "natural_tag"]].fillna("").agg("|".join, axis=1)
soft = lu[tag.str.contains("water|farmland|orchard|meadow|grass|forest|wood|wetland|allotments|park|golf")]
print("đa giác OSM bề mặt thấm:", len(soft))
soft_r = rasterize(((g, 1) for g in soft.geometry), out_shape=grid.shape, transform=grid.transform, dtype="uint8") == 1

wc = grid.read(RAW / "landcover/worldcover_2021.tif")
dw = grid.read(RAW / "isa_candidates/dw_built_2020_2025_built_label_freq.tif")
dwp = grid.read(RAW / "isa_candidates/dw_built_2020_2025_built_prob_mean.tif")
ghs = grid.read(RAW / "isa_candidates/ghs_built_s_2020.tif") / 10000
cand = {"WorldCover (lớp 50)": wc == 50, "Dynamic World (tần suất ≥ 0,5)": dw >= .5,
        "Dynamic World (xác suất ≥ 0,5)": dwp >= .5, "GHS-BUILT-S (≥ 0,2)": ghs >= .2}
ref1, ref0 = (hard >= .9) & grid.inside, soft_r & (hard == 0) & grid.inside
d = pd.read_parquet(OUT / "chinh_90m.parquet")
col = {"WorldCover (lớp 50)": "ISA_wc", "Dynamic World (tần suất ≥ 0,5)": "ISA_dw", "GHS-BUILT-S (≥ 0,2)": "ISA_ghs"}
rows = []
for k, m in cand.items():
    om, co = 1 - m[ref1].mean(), m[ref0].mean()
    r = dict(nguon=k, bo_sot=om, nhan_nham=co, dung_can_bang=1 - (om + co) / 2)
    if k in col:
        v = d[col[k]]
        r |= dict(trung_binh=v.mean(), r_voi_nha_duong=v.corr(d.ISA_vec), vi_pham_can_duoi=(v < d.ISA_vec - .1).mean())
    rows.append(r)
t = pd.DataFrame(rows)
t.to_csv(OUT / "isa_so_sanh.csv", index=False, encoding="utf-8-sig", float_format="%.4f")
print(f"pixel chuẩn: không thấm {ref1.sum()}, thấm {ref0.sum()}")
print(t.round(3).to_string(index=False))

rng = np.random.default_rng(2026)
a, b = cand["WorldCover (lớp 50)"], cand["Dynamic World (tần suất ≥ 0,5)"]
strata = {"cả hai: xây dựng": a & b, "cả hai: không": ~a & ~b, "chỉ WorldCover": a & ~b, "chỉ Dynamic World": ~a & b}
pts = []
for name, m in strata.items():
    idx = rng.choice(np.flatnonzero(m & grid.inside), 38 if len(pts) < 76 else 37, replace=False)
    r, c = np.unravel_index(idx, grid.shape)
    pts += [(name, grid.x0 + 10 * cc + 5, grid.top - 10 * rr - 5) for rr, cc in zip(r, c)]
p = pd.DataFrame(pts, columns=["tang", "x", "y"]).sample(frac=1, random_state=1).reset_index(drop=True)
g = gpd.GeoDataFrame({"id": p.index + 1, "tang": p.tang, "khong_tham_1_0": pd.array([None] * len(p), dtype="Int64"), "ghi_chu": ""},
                     geometry=gpd.points_from_xy(p.x, p.y), crs=3405)
g.to_file(OUT / "isa_diem_mau.gpkg", driver="GPKG")
print(len(g), "điểm mẫu; tỷ lệ diện tích mỗi tầng:", {k: round(float(m[grid.inside].mean()), 3) for k, m in strata.items()})
