"""Gộp toàn bộ biến vào lưới ô vuông (mặc định 90 m, VN-2000 / UTM 48N - EPSG:3405).

Chạy:  python src/build_grid.py           (ô 90 m)
       python src/build_grid.py 120       (ô 120 m, kiểm tra độ nhạy)
Quy tắc:
- Giữ ô có >= 50% diện tích nằm trong Vành đai 3. Mọi tỷ lệ tính trên phần ô nằm trong ranh giới.
- LST và chỉ số Landsat: bỏ pixel có N_obs < 3, rồi lấy trung bình theo diện tích trong ô;
  ô có < 50% pixel hợp lệ -> NaN.
- Công trình: cắt footprint GBA theo ô. BLD_DEN = diện tích chân / diện tích ô trong ranh giới;
  BLD_H = độ cao trung bình theo diện tích chân (NaN nếu ô không có công trình);
  BLD_VOL = tổng (diện tích chân x độ cao) / diện tích ô trong ranh giới (m3/m2).
- ISA_*: ba ứng viên, CHƯA chọn nguồn.
Đầu ra: reports/data/processed/grid_<cỡ>m.parquet (GeoParquet, EPSG:3405)
"""
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
import shapely
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "reports/data/raw", ROOT / "reports/data/processed"
CELL = int(sys.argv[1]) if len(sys.argv) > 1 else 90
SUB = CELL // 10  # lưới phụ 10 m để tính tỷ lệ

aoi = gpd.read_file(OUT / "boundary/vanh_dai_3_inside.gpkg").to_crs(3405).geometry.iloc[0]
x0, y0, x1, y1 = aoi.bounds
x0, y0 = np.floor(x0 / CELL) * CELL, np.floor(y0 / CELL) * CELL
nx, ny = int(np.ceil((x1 - x0) / CELL)), int(np.ceil((y1 - y0) / CELL))
top = y0 + ny * CELL
T = from_origin(x0, top, 10, 10)
SH = (ny * SUB, nx * SUB)
inside = rasterize([(aoi, 1)], out_shape=SH, transform=T, dtype="uint8").astype(bool)


def blocks(a):
    return a.reshape(ny, SUB, nx, SUB)


def cell_mean(a, min_valid=0.5):
    ok = np.isfinite(a) & inside
    s = blocks(np.where(ok, a, 0.0)).sum((1, 3))
    n, d = blocks(ok).sum((1, 3)), blocks(inside).sum((1, 3))
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where((n > 0) & (n >= min_valid * d), s / n, np.nan)


def read(path, band=1):
    """Đọc một band và đưa về lưới phụ 10 m EPSG:3405 (láng giềng gần nhất)."""
    with rasterio.open(path) as src:
        a = src.read(band, masked=True).astype("float32").filled(np.nan)
        out = np.full(SH, np.nan, "float32")
        reproject(a, out, src_transform=src.transform, src_crs=src.crs, src_nodata=np.nan,
                  dst_transform=T, dst_crs="EPSG:3405", dst_nodata=np.nan,
                  resampling=Resampling.nearest)
    return out


cols = {}
for tag, f in {"nong": "nong_clear80", "lanh80": "lanh_clear80", "lanh90": "lanh_clear90"}.items():
    # mùa nóng: ngưỡng 80% và 90% chọn cùng 10 ngày nên chỉ cần một bộ
    p = RAW / "lst" / f"lst_{f}.tif"
    n = read(p, 3); good = n >= 3
    cols[f"LST_{tag}"] = cell_mean(np.where(good, read(p, 1), np.nan))
    cols[f"LST_mean_{tag}"] = cell_mean(np.where(good, read(p, 2), np.nan))
    q = RAW / "indices" / f"idx_{f}.tif"
    good = read(q, 4) >= 3
    for b, name in enumerate(["NDVI", "NDBI", "MNDWI"], 1):
        cols[f"{name}_{tag}"] = cell_mean(np.where(good, read(q, b), np.nan))

wc = read(RAW / "landcover/worldcover_2021.tif")
valid_wc = np.isfinite(wc) & (wc > 0)
for name, code in {"TREE_PCT": 10, "WATER_PCT": 80, "ISA_worldcover": 50}.items():
    cols[name] = cell_mean(np.where(valid_wc, (wc == code).astype("float32"), np.nan))
isa = RAW / "isa_candidates"
cols["ISA_dw_prob"] = cell_mean(read(isa / "dw_built_2020_2025_built_prob_mean.tif"))
cols["ISA_dw_freq"] = cell_mean(read(isa / "dw_built_2020_2025_built_label_freq.tif"))
cols["BUILT_ghs2020"] = cell_mean(read(isa / "ghs_built_s_2020.tif") / 10000.0)

xs = x0 + CELL * np.arange(nx)
ys = top - CELL * np.arange(1, ny + 1)
X, Y = np.meshgrid(xs, ys)
g = gpd.GeoDataFrame(geometry=shapely.box(X.ravel(), Y.ravel(), X.ravel() + CELL, Y.ravel() + CELL), crs=3405)
for k, v in cols.items():
    g[k] = v.ravel()
clip = shapely.intersection(g.geometry.values, aoi)
g["inside_m2"] = shapely.area(clip)
g["inside_frac"] = g.inside_m2 / CELL**2
g.insert(0, "cell_id", [f"c{CELL}_{int(x)}_{int(y)}" for x, y in zip(X.ravel(), Y.ravel())])
keep = g.inside_frac >= 0.5
clip = clip[keep.values]
g = g[keep].reset_index(drop=True)

b = gpd.read_parquet(RAW / "footprints/gba_vanh_dai3.parquet").to_crs(3405)
geoms = shapely.make_valid(b.geometry.values)
bi, ci = shapely.STRtree(clip).query(geoms, predicate="intersects")
a = shapely.area(shapely.intersection(geoms[bi], clip[ci]))
h = b.height_m.values[bi]
area = np.bincount(ci, a, len(g))
vol = np.bincount(ci, a * h, len(g))
g["BLD_DEN"] = area / g.inside_m2
g["BLD_VOL"] = vol / g.inside_m2
with np.errstate(invalid="ignore", divide="ignore"):
    g["BLD_H"] = np.where(area > 0, vol / area, np.nan)

dest = OUT / f"grid_{CELL}m.parquet"
g.to_parquet(dest)
print(f"{len(g)} ô {CELL} m -> {dest.relative_to(ROOT)} ({dest.stat().st_size/1e6:.1f} MB)")
print(f"Diện tích trong ranh giới của các ô giữ lại: {g.inside_m2.sum()/1e6:.2f} / {aoi.area/1e6:.2f} km²")
print(f"Diện tích chân công trình: trong lưới {area.sum()/1e6:.2f} km² / nguồn {shapely.area(geoms).sum()/1e6:.2f} km²")
print(f"BLD_DEN lớn nhất: {g.BLD_DEN.max():.3f} | số ô > 1: {(g.BLD_DEN > 1.001).sum()}")
d = g.drop(columns=["cell_id", "geometry", "inside_m2", "inside_frac"])
s = d.describe().T[["min", "50%", "max"]]
s.insert(0, "thieu_%", 100 * d.isna().mean())
print(s.round(2).to_string())
