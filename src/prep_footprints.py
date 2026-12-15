"""Chuẩn bị footprint công trình trong Vành đai 3 từ kho dữ liệu USS (đọc, không sửa).

Nguồn chính: GlobalBuildingAtlas LoD1 2025 (6 tệp GeoParquet cho toàn Hà Nội, EPSG:32648,
  CC BY-NC 4.0 - chỉ dùng phi thương mại, ghi công TUM).
Đối chiếu : bộ 'toa_chuan_dung' (đã làm sạch trong dự án USS, phủ gói 6 nội thành).
Lọc nhẹ  : giữ công trình có điểm đại diện nằm trong ranh giới; bỏ mảnh < 4 m²
           (cùng quy tắc với bộ toa_chuan). Không sửa hình học.
Đầu ra   : reports/data/raw/footprints/gba_vanh_dai3.parquet, toa_chuan_vanh_dai3.parquet
"""
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
BASE = Path(r"C:\.work-directory\05-KGN\Urban-Surface-Subsurface-Assessment\20_du_lieu_chuan\3_nguon_mo"
            r"\[MO-GBA-2025][2.3] toa_nha_do_cao\du_lieu")
OUT = ROOT / "reports/data/raw/footprints"
OUT.mkdir(parents=True, exist_ok=True)

aoi = gpd.read_file(ROOT / "reports/data/processed/boundary/vanh_dai_3_inside.geojson").to_crs(32648)
aoi_geom = aoi.geometry.iloc[0]
minx, miny, maxx, maxy = aoi.total_bounds


def clip_points(g):
    g = g.cx[minx:maxx, miny:maxy]
    pts = g.geometry.representative_point()
    return g[pts.within(aoi_geom)].copy()


parts = []
for i in range(1, 7):
    g = gpd.read_parquet(BASE / "parts" / f"hanoi_gba_buildings_p0{i}.parquet")
    c = clip_points(g)
    print(f"GBA p0{i}: {len(g):>7} tòa -> {len(c):>7} trong khu vực")
    parts.append(c)
gba = pd.concat(parts, ignore_index=True)
gba = gpd.GeoDataFrame(gba, geometry="geometry", crs=32648)
n0 = len(gba)
gba = gba[gba.geometry.area >= 4].copy()
print(f"GBA: {n0} -> {len(gba)} sau khi bỏ mảnh < 4 m²")
gba.to_parquet(OUT / "gba_vanh_dai3.parquet")

tc = gpd.read_parquet(BASE / "toa_chuan" / "toa_chuan_dung.parquet")
tcc = clip_points(tc)
tcc.to_parquet(OUT / "toa_chuan_vanh_dai3.parquet")
print(f"toa_chuan_dung: {len(tcc)} tòa trong khu vực")

A = aoi_geom.area / 1e6
print(f"\nDiện tích khu vực: {A:.2f} km²")
print(f"GBA: {len(gba)} tòa, tổng chân công trình {gba.geometry.area.sum()/1e6:.2f} km² "
      f"(mật độ xây dựng TB {gba.geometry.area.sum()/aoi_geom.area:.1%}); độ cao trung vị {gba.height_m.median():.1f} m")
print(f"toa_chuan: {len(tcc)} tòa, {tcc.geometry.area.sum()/1e6:.2f} km² ({tcc.geometry.area.sum()/aoi_geom.area:.1%})")
# Phần khu vực nằm ngoài hộp bao của toa_chuan (bộ làm sạch không phủ)
bb = tc.total_bounds
from shapely.geometry import box
outside = aoi_geom.difference(box(*bb))
print(f"Phần khu vực nằm NGOÀI hộp bao của toa_chuan: {outside.area/1e6:.1f} km² ({outside.area/aoi_geom.area:.1%})")
print("Nguồn footprint GBA trong khu vực:", gba.source.value_counts().to_dict())
