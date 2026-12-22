"""Chuẩn bị ranh giới và footprint công trình từ kho dữ liệu USS trên máy (đọc, không sửa).

Chạy:  python src/prepare.py boundary      ranh giới trong Vành đai 3 (đã có sẵn trong repo)
       python src/prepare.py footprints    footprint công trình trong ranh giới
       python src/prepare.py roads         đường (Overture Maps, gốc OSM) -> raw/osm/duong.parquet
       python src/prepare.py zones         vành đai, quận, phường -> raw/zones/zones.parquet

- boundary: hợp zone 1-3 (trong VĐ1, giữa VĐ1-2, giữa VĐ2-3) -> processed/boundary/
  vanh_dai_3_inside.gpkg (EPSG:3405) và .geojson (EPSG:4326, dùng cho GEE).
- footprints: GlobalBuildingAtlas LoD1 2025 (CC BY-NC 4.0, phi thương mại, ghi công TUM), đối chiếu với
  bộ 'toa_chuan_dung'. Giữ công trình có điểm đại diện trong ranh giới, bỏ mảnh < 4 m²,
  không sửa hình học -> raw/footprints/
- roads: đường xe chạy trong Overture (gốc OSM, giấy phép ODbL), đổi thành dải theo bề rộng có sẵn
  hoặc bề rộng mặc định theo cấp đường (giả định, xem WIDTH).
- zones: vành đai (USS), quận trước 2025 (GADM 4.1) và phường/xã mới (USS), chỉ dùng để gán nhãn ô lưới.
"""
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pyarrow.compute as pc
import pyarrow.dataset as ds
import shapely
from pyarrow import fs
from shapely.geometry import box

ROOT = Path(__file__).resolve().parents[1]
USS = Path(r"C:\.work-directory\05-KGN\Urban-Surface-Subsurface-Assessment\20_du_lieu_chuan")
RINGS = USS / r"2_du_an_uss\[USS-2026][1.9] vong_cung_vanh_dai\du_lieu\hanoi_rings_20261025.gpkg"
GBA = USS / r"3_nguon_mo\[MO-GBA-2025][2.3] toa_nha_do_cao\du_lieu"
BOUNDARY_OUT = ROOT / "reports/data/processed/boundary"
FOOTPRINT_OUT = ROOT / "reports/data/raw/footprints"


def boundary():
    BOUNDARY_OUT.mkdir(parents=True, exist_ok=True)
    rings = gpd.read_file(RINGS, layer="rings")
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


WIDTH = {"motorway": 24, "trunk": 21, "primary": 16, "secondary": 12, "tertiary": 9, "unclassified": 6,
         "residential": 5, "living_street": 4, "service": 4}  # m, giả định khi nguồn không ghi bề rộng


OVERTURE = "overturemaps-us-west-2/release/2026-12-16.0/theme=transportation/type=segment"


def roads():
    aoi = gpd.read_file(BOUNDARY_OUT / "vanh_dai_3_inside.geojson")
    x0, y0, x1, y1 = aoi.total_bounds
    s3 = fs.S3FileSystem(anonymous=True, region="us-west-2")
    box_ = ((pc.field("bbox", "xmin") < x1) & (pc.field("bbox", "xmax") > x0) &
            (pc.field("bbox", "ymin") < y1) & (pc.field("bbox", "ymax") > y0))
    t = ds.dataset(OVERTURE, filesystem=s3).to_table(
        columns=["class", "subclass", "subtype", "width_rules", "road_flags", "geometry"], filter=box_).to_pandas()
    t = t[(t.subtype == "road") & t["class"].isin(list(WIDTH))]
    tunnel = t.road_flags.map(lambda f: f is not None and any("is_tunnel" in list(x["values"]) for x in f))
    t = t[~tunnel]

    def width(r):
        if r.width_rules is not None and len(r.width_rules):
            return min(max(float(r.width_rules[0]["value"]), 3), 60)
        return WIDTH[r["class"]] * (0.5 if r["class"] in ("motorway", "trunk", "primary") else 1)  # OSM vẽ mỗi chiều một đường

    g = gpd.GeoDataFrame({"highway": t["class"].values, "width_m": t.apply(width, axis=1).values},
                         geometry=shapely.from_wkb(t.geometry.values), crs=4326).to_crs(3405)
    print("chiều dài (km):", (g.length.groupby(g.highway).sum() / 1000).round().to_dict())
    g["geometry"] = g.buffer(g.width_m / 2, cap_style="flat")
    dest = ROOT / "reports/data/raw/osm"
    dest.mkdir(parents=True, exist_ok=True)
    g.to_parquet(dest / "duong.parquet")
    print(len(g), "đoạn đường; có bề rộng thật:", int(t.width_rules.map(lambda w: w is not None and len(w) > 0).sum()))


def zones():
    aoi = gpd.read_file(BOUNDARY_OUT / "vanh_dai_3_inside.gpkg").to_crs(3405).geometry.iloc[0]
    src = {"vanh_dai": (gpd.read_file(RINGS, layer="rings"), "ring"),
           "quan": (gpd.read_file(USS / r"3_nguon_mo\[MO-GADM-2022][1.9] ranh_quan_huyen_gadm41\du_lieu\hanoi_districts_gadm41.gpkg"), "NAME_2"),
           "phuong": (gpd.read_file(USS / r"2_du_an_uss\[USS-2026][1.9] ranh_126_xa_phuong\du_lieu\ranh_xa_phuong_hanoi_126.gpkg"), "ten")}
    parts = []
    for kind, (g, col) in src.items():
        g = g.to_crs(3405)
        g["geometry"] = g.geometry.make_valid()
        g = g[g.intersects(aoi)]
        parts.append(gpd.GeoDataFrame({"loai": kind, "ten": g[col].astype(str).values}, geometry=g.geometry.values, crs=3405))
    out = pd.concat(parts, ignore_index=True)
    dest = ROOT / "reports/data/raw/zones"
    dest.mkdir(parents=True, exist_ok=True)
    out.to_parquet(dest / "zones.parquet")
    print(out.groupby("loai").size().to_dict())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    steps = {"boundary": boundary, "footprints": footprints, "roads": roads, "zones": zones}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        sys.exit("Chạy: python src/prepare.py boundary | footprints | roads | zones")
    steps[sys.argv[1]]()
