"""Chuẩn bị ranh giới và footprint công trình từ kho dữ liệu USS trên máy (đọc, không sửa).

Chạy:  python src/prepare.py boundary      ranh giới trong Vành đai 3 (đã có sẵn trong repo)
       python src/prepare.py footprints    footprint công trình trong ranh giới

- boundary: hợp zone 1-3 (trong VĐ1, giữa VĐ1-2, giữa VĐ2-3) -> processed/boundary/
  vanh_dai_3_inside.gpkg (EPSG:3405) và .geojson (EPSG:4326, dùng cho GEE).
- footprints: GlobalBuildingAtlas LoD1 2025 (CC BY-NC 4.0, phi thương mại, ghi công TUM), đối chiếu với
  bộ 'toa_chuan_dung'. Giữ công trình có điểm đại diện trong ranh giới, bỏ mảnh < 4 m²,
  không sửa hình học -> raw/footprints/
"""
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.geometry import box

ROOT = Path(__file__).resolve().parents[1]
USS = Path(r"C:\.work-directory\05-KGN\Urban-Surface-Subsurface-Assessment\20_du_lieu_chuan")
RINGS = USS / r"2_du_an_uss\[USS-2026][1.9] vong_cung_vanh_dai\USS_2026_1_9_vong_cung_vanh_dai.gpkg"
GBA = USS / r"3_nguon_mo\[MO-GBA-2025][2.3] toa_nha_do_cao\du_lieu"
BOUNDARY_OUT = ROOT / "reports/data/processed/boundary"
FOOTPRINT_OUT = ROOT / "reports/data/raw/footprints"


def boundary():
    BOUNDARY_OUT.mkdir(parents=True, exist_ok=True)
    rings = gpd.read_file(RINGS, layer="hanoi_rings_20261025__rings")
    inside = rings[rings.zone_id.isin([1, 2, 3])]
    geom = inside.geometry.union_all().buffer(0)
    g = gpd.GeoDataFrame({"name_vi": ["Trong Vành đai 3"]}, geometry=[geom], crs=rings.crs).to_crs(3405)
    g["area_km2"] = g.area / 1e6
    g.to_file(BOUNDARY_OUT / "vanh_dai_3_inside.gpkg", driver="GPKG")
    g.to_crs(4326).to_file(BOUNDARY_OUT / "vanh_dai_3_inside.geojson", driver="GeoJSON")
    print("Diện tích (km2, EPSG:3405):", round(g.area_km2.iloc[0], 2))
    print("Tổng 3 zone theo thuộc tính:", round(inside.area_km2.sum(), 2))


def footprints():
    FOOTPRINT_OUT.mkdir(parents=True, exist_ok=True)
    aoi = gpd.read_file(BOUNDARY_OUT / "vanh_dai_3_inside.geojson").to_crs(32648)
    aoi_geom = aoi.geometry.iloc[0]
    minx, miny, maxx, maxy = aoi.total_bounds

    def clip_points(g):
        g = g.cx[minx:maxx, miny:maxy]
        return g[g.geometry.representative_point().within(aoi_geom)].copy()

    parts = []
    for i in range(1, 7):
        g = gpd.read_parquet(GBA / "parts" / f"hanoi_gba_buildings_p0{i}.parquet")
        parts.append(clip_points(g))
        print(f"GBA p0{i}: {len(g):>7} tòa -> {len(parts[-1]):>7} trong khu vực")
    gba = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), geometry="geometry", crs=32648)
    n0 = len(gba)
    gba = gba[gba.geometry.area >= 4].copy()
    print(f"GBA: {n0} -> {len(gba)} sau khi bỏ mảnh < 4 m²")
    gba.to_parquet(FOOTPRINT_OUT / "gba_vanh_dai3.parquet")

    tc = gpd.read_parquet(GBA / "toa_chuan" / "toa_chuan_dung.parquet")
    tcc = clip_points(tc)
    tcc.to_parquet(FOOTPRINT_OUT / "toa_chuan_vanh_dai3.parquet")

    A = aoi_geom.area
    print(f"\nDiện tích khu vực: {A/1e6:.2f} km²")
    print(f"GBA: {len(gba)} tòa, tổng chân công trình {gba.geometry.area.sum()/1e6:.2f} km² "
          f"(mật độ xây dựng TB {gba.geometry.area.sum()/A:.1%}); độ cao trung vị {gba.height_m.median():.1f} m")
    print(f"toa_chuan: {len(tcc)} tòa, {tcc.geometry.area.sum()/1e6:.2f} km² ({tcc.geometry.area.sum()/A:.1%})")
    outside = aoi_geom.difference(box(*tc.total_bounds))
    print(f"Phần khu vực nằm NGOÀI hộp bao của toa_chuan: {outside.area/1e6:.1f} km² ({outside.area/A:.1%})")
    print("Nguồn footprint GBA trong khu vực:", gba.source.value_counts().to_dict())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    steps = {"boundary": boundary, "footprints": footprints}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        sys.exit("Chạy: python src/prepare.py boundary | footprints")
    steps[sys.argv[1]]()
