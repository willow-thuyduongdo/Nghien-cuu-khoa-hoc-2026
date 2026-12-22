"""Gộp toàn bộ biến vào lưới ô vuông (mặc định 90 m, VN-2000 / UTM 48N - EPSG:3405).

Chạy:  python src/build_grid.py           (ô 90 m)
       python src/build_grid.py 120       (ô 120 m, kiểm tra độ nhạy)
Quy tắc:
- Giữ ô có >= 50% diện tích nằm trong Vành đai 3. Mọi tỷ lệ tính trên phần ô nằm trong ranh giới.
- LST, NDVI, NDBI, MNDWI: một cột cho mỗi năm-mùa (vd LST_2025_w), chỉ dùng pixel có N_obs >= 3,
  lấy trung bình theo diện tích trong ô; ô có < 50% pixel hợp lệ -> NaN.
- TREE_PCT, WATER_PCT: từ WorldCover 2021. ISA_*, BUILT_ghs2020: ứng viên ISA, CHƯA chọn nguồn.
- Công trình (footprint GBA cắt theo ô):
  BLD_DEN = diện tích chân / diện tích ô trong ranh giới;
  BLD_H   = độ cao trung bình theo diện tích chân (NaN nếu ô không có công trình);
  BLD_VOL = tổng (diện tích chân x độ cao) / diện tích ô trong ranh giới (m3/m2).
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

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "reports/data/raw", ROOT / "reports/data/processed"
# Các mốc năm-mùa của bộ ảnh Landsat trong raw/seasonal/ (s = mùa nóng, w = mùa lạnh)
PERIODS = [(y, s) for y in (2000, 2005, 2010, 2015, 2020, 2025) for s in ("s", "w")]


class Grid:
    def __init__(self, cell):
        self.cell, self.sub = cell, cell // 10  # lưới phụ 10 m để tính tỷ lệ
        self.aoi = gpd.read_file(OUT / "boundary/vanh_dai_3_inside.gpkg").to_crs(3405).geometry.iloc[0]
        x0, y0, x1, y1 = self.aoi.bounds
        self.x0, y0 = np.floor(x0 / cell) * cell, np.floor(y0 / cell) * cell
        self.nx, self.ny = int(np.ceil((x1 - self.x0) / cell)), int(np.ceil((y1 - y0) / cell))
        self.top = y0 + self.ny * cell
        self.transform = from_origin(self.x0, self.top, 10, 10)
        self.shape = (self.ny * self.sub, self.nx * self.sub)
        self.inside = rasterize([(self.aoi, 1)], out_shape=self.shape, transform=self.transform,
                                dtype="uint8").astype(bool)

    def blocks(self, a):
        return a.reshape(self.ny, self.sub, self.nx, self.sub)

    def cell_mean(self, a, min_valid=0.5):
        ok = np.isfinite(a) & self.inside
        s = self.blocks(np.where(ok, a, 0.0)).sum((1, 3))
        n, d = self.blocks(ok).sum((1, 3)), self.blocks(self.inside).sum((1, 3))
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where((n > 0) & (n >= min_valid * d), s / n, np.nan)

    def read(self, path, band=1):
        """Đọc một band và đưa về lưới phụ 10 m EPSG:3405 (láng giềng gần nhất)."""
        with rasterio.open(path) as src:
            a = src.read(band, masked=True).astype("float32").filled(np.nan)
            out = np.full(self.shape, np.nan, "float32")
            reproject(a, out, src_transform=src.transform, src_crs=src.crs, src_nodata=np.nan,
                      dst_transform=self.transform, dst_crs="EPSG:3405", dst_nodata=np.nan,
                      resampling=Resampling.nearest)
        return out

    def cells(self):
        """Các ô có >= 50% diện tích trong ranh giới. Trả về (GeoDataFrame, mask ô giữ lại, phần ô trong ranh giới)."""
        c = self.cell
        xs = self.x0 + c * np.arange(self.nx)
        ys = self.top - c * np.arange(1, self.ny + 1)
        X, Y = np.meshgrid(xs, ys)
        g = gpd.GeoDataFrame(geometry=shapely.box(X.ravel(), Y.ravel(), X.ravel() + c, Y.ravel() + c), crs=3405)
        clip = shapely.intersection(g.geometry.values, self.aoi)
        g["inside_m2"] = shapely.area(clip)
        g["inside_frac"] = g.inside_m2 / c**2
        g.insert(0, "cell_id", [f"c{c}_{int(x)}_{int(y)}" for x, y in zip(X.ravel(), Y.ravel())])
        keep = (g.inside_frac >= 0.5).values
        return g[keep].reset_index(drop=True), keep, clip[keep]

    def seasonal_means(self, var, min_obs=3):
        """Trung bình theo ô của <var> cho từng năm-mùa, chỉ dùng pixel có N_obs >= min_obs."""
        cols = {}
        for year, s in PERIODS:
            p = RAW / "seasonal" / var / f"{var.lower()}-median-{year}-{s}.tif"
            good = self.read(p, 2) >= min_obs
            cols[f"{var}_{year}_{s}"] = self.cell_mean(np.where(good, self.read(p, 1), np.nan))
        return cols


def raster_columns(grid):
    cols = {}
    for var in ("LST", "NDVI", "NDBI", "MNDWI"):
        cols |= grid.seasonal_means(var)
    wc = grid.read(RAW / "landcover/worldcover_2021.tif")
    valid = np.isfinite(wc) & (wc > 0)
    for name, code in {"TREE_PCT": 10, "WATER_PCT": 80, "ISA_worldcover": 50}.items():
        cols[name] = grid.cell_mean(np.where(valid, (wc == code).astype("float32"), np.nan))
    isa = RAW / "isa_candidates"
    cols["ISA_dw_prob"] = grid.cell_mean(grid.read(isa / "dw_built_2020_2025_built_prob_mean.tif"))
    cols["ISA_dw_freq"] = grid.cell_mean(grid.read(isa / "dw_built_2020_2025_built_label_freq.tif"))
    cols["BUILT_ghs2020"] = grid.cell_mean(grid.read(isa / "ghs_built_s_2020.tif") / 10000.0)
    return cols


def building_columns(clip, inside_m2):
    """clip: phần mỗi ô nằm trong ranh giới. Trả về (các cột, DT chân trong lưới, DT chân nguồn) - m²."""
    b = gpd.read_parquet(RAW / "footprints/gba_vanh_dai3.parquet").to_crs(3405)
    geoms = shapely.make_valid(b.geometry.values)
    bi, ci = shapely.STRtree(clip).query(geoms, predicate="intersects")
    a = shapely.area(shapely.intersection(geoms[bi], clip[ci]))
    h = b.height_m.values[bi]
    area = np.bincount(ci, a, len(clip))
    vol = np.bincount(ci, a * h, len(clip))
    with np.errstate(invalid="ignore", divide="ignore"):
        cols = {"BLD_DEN": area / inside_m2, "BLD_VOL": vol / inside_m2,
                "BLD_H": np.where(area > 0, vol / area, np.nan)}
    return cols, area.sum(), shapely.area(geoms).sum()


def main(cell):
    grid = Grid(cell)
    g, keep, clip = grid.cells()
    for i, (k, v) in enumerate(raster_columns(grid).items()):
        g.insert(2 + i, k, v.ravel()[keep])  # sau cell_id, geometry
    bld, area_grid, area_src = building_columns(clip, g.inside_m2.values)
    for k, v in bld.items():
        g[k] = v

    dest = OUT / f"grid_{cell}m.parquet"
    g.to_parquet(dest)
    print(f"{len(g)} ô {cell} m -> {dest.relative_to(ROOT)} ({dest.stat().st_size/1e6:.1f} MB)")
    print(f"Diện tích trong ranh giới của các ô giữ lại: {g.inside_m2.sum()/1e6:.2f} / {grid.aoi.area/1e6:.2f} km²")
    print(f"Diện tích chân công trình: trong lưới {area_grid/1e6:.2f} km² / nguồn {area_src/1e6:.2f} km²")
    print(f"BLD_DEN lớn nhất: {g.BLD_DEN.max():.3f} | số ô > 1: {(g.BLD_DEN > 1.001).sum()}")
    d = g.drop(columns=["cell_id", "geometry", "inside_m2", "inside_frac"])
    s = d.describe().T[["min", "50%", "max"]]
    s.insert(0, "thieu_%", 100 * d.isna().mean())
    print(s.round(2).to_string())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 90)
