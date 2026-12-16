"""Tạo ranh giới 'trong Vành đai 3' từ gói ranh giới các vành đai.

Đầu vào : layer `rings`, zone_id 1-3 (trong VĐ1, giữa VĐ1-2, giữa VĐ2-3).
Đầu ra  : reports/data/processed/boundary/vanh_dai_3_inside.gpkg  (EPSG:3405)
          reports/data/processed/boundary/vanh_dai_3_inside.geojson (EPSG:4326, dùng cho GEE)
"""
import sys
from pathlib import Path

import geopandas as gpd

sys.stdout.reconfigure(encoding="utf-8")
SRC = Path(r"C:\.work-directory\05-KGN\Urban-Surface-Subsurface-Assessment\20_du_lieu_chuan"
           r"\2_du_an_uss\[USS-2026][1.9] vong_cung_vanh_dai\USS_2026_1_9_vong_cung_vanh_dai.gpkg")
OUT = Path(__file__).resolve().parents[1] / "reports/data/processed/boundary"
OUT.mkdir(parents=True, exist_ok=True)

rings = gpd.read_file(SRC, layer="hanoi_rings_20261025__rings")
inside = rings[rings.zone_id.isin([1, 2, 3])]
geom = inside.geometry.union_all().buffer(0)
g = gpd.GeoDataFrame({"name_vi": ["Trong Vành đai 3"]}, geometry=[geom], crs=rings.crs)
g3405 = g.to_crs(3405)
g3405["area_km2"] = g3405.area / 1e6
g3405.to_file(OUT / "vanh_dai_3_inside.gpkg", driver="GPKG")
g3405.to_crs(4326).to_file(OUT / "vanh_dai_3_inside.geojson", driver="GeoJSON")
print("Diện tích (km2, EPSG:3405):", round(g3405.area_km2.iloc[0], 2))
print("Tổng 3 zone theo thuộc tính:", round(inside.area_km2.sum(), 2))
print("Loại hình học:", g3405.geometry.iloc[0].geom_type, "| số phần:", len(getattr(g3405.geometry.iloc[0], "geoms", [0])))
