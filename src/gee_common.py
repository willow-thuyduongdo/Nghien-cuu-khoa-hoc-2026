"""Phần dùng chung cho các script *_download.py lấy dữ liệu từ Google Earth Engine."""
import sys
import time
import urllib.request
from pathlib import Path

import ee
import geopandas as gpd

from gee_init import init_ee

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "reports/data/raw"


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
    part = dest.with_name(dest.name + ".part")
    for attempt in range(1, 6):  # GEE thỉnh thoảng ngắt kết nối: thử lại tối đa 5 lần
        try:
            url = img.clip(aoi).toFloat().getDownloadURL(
                {"region": aoi, "scale": scale, "crs": crs, "format": "GEO_TIFF"})
            urllib.request.urlretrieve(url, part)
            break
        except (OSError, ee.EEException) as e:
            if attempt == 5:
                raise
            print(f"  lỗi ({e}), thử lại lần {attempt + 1}...", flush=True)
            time.sleep(10 * attempt)
    part.replace(dest)
    print(f"  -> {dest.name} ({dest.stat().st_size/1e6:.1f} MB)")
