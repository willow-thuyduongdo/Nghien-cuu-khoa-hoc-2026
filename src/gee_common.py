"""Phần dùng chung cho các script *_download.py lấy dữ liệu từ Google Earth Engine."""
import sys
import urllib.request
from pathlib import Path

import ee
import geopandas as gpd
import pandas as pd

from gee_init import init_ee

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "reports/data/raw"
COL = {"L8": "LANDSAT/LC08/C02/T1_L2", "L9": "LANDSAT/LC09/C02/T1_L2"}
# Mùa nóng: tháng 5-9. Mùa lạnh: tháng 11-2 (Hà Nội mùa đông; tháng 11 là giai đoạn chuyển mùa)
SEASONS = {"nong": [5, 6, 7, 8, 9], "lanh": [11, 12, 1, 2]}
THRESHOLDS = (90, 80)


def get_aoi():
    """Khởi tạo GEE và trả về ranh giới trong Vành đai 3 dạng ee.Geometry."""
    init_ee()
    g = gpd.read_file(ROOT / "reports/data/processed/boundary/vanh_dai_3_inside.geojson")
    return ee.Geometry(g.geometry.iloc[0].__geo_interface__)


def download(img, aoi, dest, scale, crs="EPSG:32648", split=False):
    """Tải GeoTIFF, bỏ qua nếu đã có. GEE giới hạn ~50 MB mỗi yêu cầu: với ảnh 10 m nhiều band,
    split=True tải từng band thành file riêng (<dest>_<band>.tif)."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if split:
        for b in img.bandNames().getInfo():
            download(img.select(b), aoi, dest.with_name(f"{dest.stem}_{b}.tif"), scale, crs)
        return
    if dest.exists():
        print("  đã có:", dest.name); return
    url = img.clip(aoi).toFloat().getDownloadURL(
        {"region": aoi, "scale": scale, "crs": crs, "format": "GEO_TIFF"})
    urllib.request.urlretrieve(url, dest)
    print(f"  -> {dest.name} ({dest.stat().st_size/1e6:.1f} MB)")


def season_collections(aoi, per_image):
    """Sinh (mùa, ngưỡng, số ngày, ImageCollection) từ các ngày sạch trong scene_log.csv.
    per_image: hàm biến một ảnh Landsat L2 thành ảnh biến cần tính (chưa che mây);
    các khung cùng ngày được che mây theo QA_PIXEL rồi ghép lại."""
    log = pd.read_csv(ROOT / "reports/data/processed/scene_log.csv", parse_dates=["date"])

    def masked(img):
        bad = img.select("QA_PIXEL").bitwiseAnd(0b11110).neq(0)
        return per_image(img).updateMask(bad.Not())

    def day_image(sat, day):
        d = ee.Date(day)
        ic = ee.ImageCollection(COL[sat]).filterBounds(aoi).filterDate(d, d.advance(1, "day"))
        return ic.map(masked).mosaic().set("system:time_start", d.millis())

    for thr in THRESHOLDS:
        for name, months in SEASONS.items():
            sel = log[(log.clear_pct >= thr) & log.month.isin(months)]
            ic = ee.ImageCollection([day_image(r.sat, r.date.strftime("%Y-%m-%d")) for r in sel.itertuples()])
            yield name, thr, len(sel), ic


def download_index(name, band_a, band_b):
    """Chỉ số chuẩn hóa (a - b) / (a + b): trung vị theo mùa + N_obs, 30 m.
    -> reports/data/raw/indices/<tên>_<mùa>_clear<ngưỡng>.tif"""
    aoi = get_aoi()

    def per_image(img):
        sr = img.select([band_a, band_b]).multiply(0.0000275).add(-0.2)
        a, b = sr.select(band_a), sr.select(band_b)
        return a.subtract(b).divide(a.add(b)).rename(name)

    for season, thr, n_days, ic in season_collections(aoi, per_image):
        dest = RAW / "indices" / f"{name.lower()}_{season}_clear{thr}.tif"
        print(f"{dest.name}: {n_days} ngày")
        img = ee.Image.cat([ic.median().rename(name), ic.count().rename("N_obs")])
        download(img, aoi, dest, 30)
