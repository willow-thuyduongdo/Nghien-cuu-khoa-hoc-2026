"""Tải các lớp dữ liệu còn lại từ Google Earth Engine (khu vực trong Vành đai 3).

1) Chỉ số Landsat theo mùa (cùng các ngày sạch với LST): NDVI, NDBI, MNDWI (trung vị) + N_obs
   -> reports/data/raw/indices/idx_<mùa>_clear<ngưỡng>.tif   (30 m, EPSG:32648)
2) Dynamic World: xác suất lớp 'built' (trung bình 2020-2025) và tần suất nhãn 'built'
   -> reports/data/raw/isa_candidates/dw_built_2020_2025.tif (10 m)
3) GHS-BUILT-S (JRC GHSL P2023A) mốc 2020: diện tích xây dựng m²/ô 100 m
   -> reports/data/raw/isa_candidates/ghs_built_s_2020.tif (100 m)
4) ESA WorldCover 2021 (10 m): nhãn lớp phủ
   -> reports/data/raw/landcover/worldcover_2021.tif
Dữ liệu thô không đưa lên git (xem .gitignore).
"""
import sys
import urllib.request
from pathlib import Path

import ee
import geopandas as gpd
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from gee_init import init_ee

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
init_ee()
aoi = ee.Geometry(gpd.read_file(ROOT / "reports/data/processed/boundary/vanh_dai_3_inside.geojson")
                  .geometry.iloc[0].__geo_interface__)
COL = {"L8": "LANDSAT/LC08/C02/T1_L2", "L9": "LANDSAT/LC09/C02/T1_L2"}
log = pd.read_csv(ROOT / "reports/data/processed/scene_log.csv", parse_dates=["date"])
RAW = ROOT / "reports/data/raw"


def download(img, dest, scale, crs="EPSG:32648", split=False):
    """Tải GeoTIFF. GEE giới hạn ~50 MB mỗi yêu cầu: với ảnh 10 m nhiều band, split=True
    tải từng band thành file riêng (<dest>_<band>.tif)."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if split:
        for b in img.bandNames().getInfo():
            download(img.select(b), dest.with_name(f"{dest.stem}_{b}.tif"), scale, crs)
        return
    if dest.exists():
        print("  đã có:", dest.name); return
    url = img.clip(aoi).toFloat().getDownloadURL(
        {"region": aoi, "scale": scale, "crs": crs, "format": "GEO_TIFF"})
    urllib.request.urlretrieve(url, dest)
    print("  ->", dest.relative_to(ROOT), f"({dest.stat().st_size/1e6:.1f} MB)")


# --- 1) Chỉ số Landsat ---
def idx_day(sat, day):
    d = ee.Date(day)
    ic = ee.ImageCollection(COL[sat]).filterBounds(aoi).filterDate(d, d.advance(1, "day"))

    def f(img):
        bad = img.select("QA_PIXEL").bitwiseAnd(0b11110).neq(0)
        sr = img.select(["SR_B3", "SR_B5", "SR_B4", "SR_B6"]).multiply(0.0000275).add(-0.2)
        g, nir, red, swir = sr.select("SR_B3"), sr.select("SR_B5"), sr.select("SR_B4"), sr.select("SR_B6")
        out = ee.Image.cat([nir.subtract(red).divide(nir.add(red)).rename("NDVI"),
                            swir.subtract(nir).divide(swir.add(nir)).rename("NDBI"),
                            g.subtract(swir).divide(g.add(swir)).rename("MNDWI")])
        return out.updateMask(bad.Not())
    return ic.map(f).mosaic()


seasons = {"nong": [5, 6, 7, 8, 9], "lanh": [11, 12, 1, 2]}
print("1) Chỉ số Landsat")
for thr in (90, 80):
    for name, months in seasons.items():
        dest = RAW / "indices" / f"idx_{name}_clear{thr}.tif"
        if dest.exists():
            print("  đã có:", dest.name); continue
        sel = log[(log.clear_pct >= thr) & log.month.isin(months)]
        ic = ee.ImageCollection([idx_day(r.sat, r.date.strftime("%Y-%m-%d")) for r in sel.itertuples()])
        img = ee.Image.cat([ic.median().rename(["NDVI", "NDBI", "MNDWI"]), ic.select("NDVI").count().rename("N_obs")])
        print(f"  {dest.name}: {len(sel)} ngày")
        download(img, dest, 30)

# --- 2) Dynamic World ---
print("2) Dynamic World built")
dw = (ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1").filterBounds(aoi).filterDate("2020-01-01", "2026-01-01"))
dw_img = ee.Image.cat([dw.select("built").mean().rename("built_prob_mean"),
                       dw.select("label").map(lambda i: i.eq(6)).mean().rename("built_label_freq"),
                       dw.select("built").count().rename("N_obs")])
download(dw_img, RAW / "isa_candidates" / "dw_built_2020_2025.tif", 10, split=True)

# --- 3) GHS-BUILT-S ---
print("3) GHS-BUILT-S 2020")
ghs = ee.Image("JRC/GHSL/P2023A/GHS_BUILT_S/2020").select(["built_surface", "built_surface_nres"])
download(ghs, RAW / "isa_candidates" / "ghs_built_s_2020.tif", 100)

# --- 4) WorldCover ---
print("4) ESA WorldCover 2021")
wc = ee.ImageCollection("ESA/WorldCover/v200").first().select("Map").rename("lc")
download(wc, RAW / "landcover" / "worldcover_2021.tif", 10)
print("Xong.")
