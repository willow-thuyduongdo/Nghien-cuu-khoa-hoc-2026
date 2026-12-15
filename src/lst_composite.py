"""Tạo bản đồ LST trung vị theo mùa từ các ngày Landsat 8/9 sạch (scene_log.csv).

Với mỗi ngày: LST (°C) = ST_B10*0.00341802 + 149.0 - 273.15, loại pixel mây/bóng mây/mây ti/mây mỏng
theo QA_PIXEL, ghép 2 khung cùng ngày. Sau đó lấy TRUNG VỊ theo pixel qua các ngày trong mùa.
Đầu ra (lưới gốc Landsat, EPSG:32648, 30 m) trong reports/data/raw/lst/:
  lst_<mùa>_clear<ngưỡng>.tif  với 3 band: LST_median, LST_mean (để kiểm tra độ nhạy), N_obs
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
OUT = ROOT / "reports/data/raw/lst"
OUT.mkdir(parents=True, exist_ok=True)


def lst_day(sat, day):
    d = ee.Date(day)
    ic = ee.ImageCollection(COL[sat]).filterBounds(aoi).filterDate(d, d.advance(1, "day"))

    def f(img):
        bad = img.select("QA_PIXEL").bitwiseAnd(0b11110).neq(0)
        lst = img.select("ST_B10").multiply(0.00341802).add(149.0).subtract(273.15)
        return lst.updateMask(bad.Not()).rename("LST")
    return ic.map(f).mosaic().set("system:time_start", d.millis())


def composite(days):
    ic = ee.ImageCollection([lst_day(s, d) for s, d in days])
    return ee.Image.cat([ic.median().rename("LST_median"), ic.mean().rename("LST_mean"),
                         ic.count().rename("N_obs")]).clip(aoi).toFloat()


# Mùa nóng: tháng 5-9. Mùa lạnh: tháng 11-2 (Hà Nội mùa đông; tháng 11 là giai đoạn chuyển mùa)
seasons = {"nong": [5, 6, 7, 8, 9], "lanh": [11, 12, 1, 2]}
for thr in (90, 80):
    for name, months in seasons.items():
        sel = log[(log.clear_pct >= thr) & log.month.isin(months)]
        days = [(r.sat, r.date.strftime("%Y-%m-%d")) for r in sel.itertuples()]
        img = composite(days)
        url = img.getDownloadURL({"region": aoi, "scale": 30, "crs": "EPSG:32648",
                                  "format": "GEO_TIFF"})
        dest = OUT / f"lst_{name}_clear{thr}.tif"
        if dest.exists():
            print(f"{dest.name}: đã có, bỏ qua"); continue
        urllib.request.urlretrieve(url, dest)
        print(f"{dest.name}: {len(days)} ngày ({sel.sat.value_counts().to_dict()})")
