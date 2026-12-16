"""Phần dùng chung khi gộp dữ liệu vào lưới ô vuông (VN-2000 / UTM 48N - EPSG:3405)."""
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
