"""Gộp toàn bộ biến vào lưới ô vuông (mặc định 90 m, VN-2000 / UTM 48N - EPSG:3405).

Chạy:  python src/build_grid.py           (ô 90 m)
       python src/build_grid.py 120       (ô 120 m, kiểm tra độ nhạy)
File này chỉ điều phối; cách xử lý từng loại dữ liệu nằm trong các file *_process.py.
Quy tắc chung:
- Giữ ô có >= 50% diện tích nằm trong Vành đai 3. Mọi tỷ lệ tính trên phần ô nằm trong ranh giới.
- Biến Landsat: một cột cho mỗi năm-mùa (vd LST_2025_w), chỉ dùng pixel có N_obs >= 3.
- Ô có < 50% pixel hợp lệ -> NaN.
- ISA_*: ba ứng viên, CHƯA chọn nguồn.
Đầu ra: reports/data/processed/grid_<cỡ>m.parquet (GeoParquet, EPSG:3405)
"""
import sys

import shapely

import buildings_process
import dynamic_world_process
import ghs_built_process
import lst_process
import mndwi_process
import ndbi_process
import ndvi_process
import worldcover_process
from grid_common import OUT, ROOT, Grid

sys.stdout.reconfigure(encoding="utf-8")
CELL = int(sys.argv[1]) if len(sys.argv) > 1 else 90
grid = Grid(CELL)

cols = {}
for m in (lst_process, ndvi_process, ndbi_process, mndwi_process):
    cols |= m.process(grid)
for m in (worldcover_process, dynamic_world_process, ghs_built_process):
    cols |= m.process(grid)

g, keep, clip = grid.cells()
for i, (k, v) in enumerate(cols.items()):
    g.insert(2 + i, k, v.ravel()[keep])  # sau cell_id, geometry
bld, area_grid, area_src = buildings_process.process(clip, g.inside_m2.values)
for k, v in bld.items():
    g[k] = v

dest = OUT / f"grid_{CELL}m.parquet"
g.to_parquet(dest)
print(f"{len(g)} ô {CELL} m -> {dest.relative_to(ROOT)} ({dest.stat().st_size/1e6:.1f} MB)")
print(f"Diện tích trong ranh giới của các ô giữ lại: {g.inside_m2.sum()/1e6:.2f} / {grid.aoi.area/1e6:.2f} km²")
print(f"Diện tích chân công trình: trong lưới {area_grid/1e6:.2f} km² / nguồn {area_src/1e6:.2f} km²")
print(f"BLD_DEN lớn nhất: {g.BLD_DEN.max():.3f} | số ô > 1: {(g.BLD_DEN > 1.001).sum()}")
d = g.drop(columns=["cell_id", "geometry", "inside_m2", "inside_frac"])
s = d.describe().T[["min", "50%", "max"]]
s.insert(0, "thieu_%", 100 * d.isna().mean())
print(s.round(2).to_string())
