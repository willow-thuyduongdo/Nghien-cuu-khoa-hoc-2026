"""Tải LST / NDVI / NDBI / MNDWI trung vị theo mùa cho các mốc 5 năm (2000-2025).

- Mùa nóng (s): tháng 5-9 của năm Y. Mùa lạnh (w): tháng 11 năm Y-1 đến hết tháng 2 năm Y.
- Dùng MỌI ngày chụp trong mùa, che mây/bóng mây theo từng pixel (QA_PIXEL).
  Loại thêm quan sát có LST < 0 °C hoặc chỉ số nằm ngoài [-1, 1].
- Trước 2013: Landsat 5 + 7 (L7 có sọc thiếu dữ liệu từ 2003). Từ 2013: Landsat 8 + 9.
- Đầu ra (30 m, EPSG:32648): reports/data/raw/seasonal/<BIẾN>/<biến>-median-<năm>-<s|w>.tif
  với 2 band: <BIẾN>, N_obs (số ngày quan sát hợp lệ của pixel).
"""
import datetime as dt

import ee

from gee_common import RAW, download, get_aoi

YEARS = (2000, 2005, 2010, 2015, 2020, 2025)
OLD = {"sats": ["LT05", "LE07"], "T": "ST_B6",
       "green": "SR_B2", "red": "SR_B3", "nir": "SR_B4", "swir": "SR_B5"}
NEW = {"sats": ["LC08", "LC09"], "T": "ST_B10",
       "green": "SR_B3", "red": "SR_B4", "nir": "SR_B5", "swir": "SR_B6"}
INDICES = {"NDVI": ("nir", "red"), "NDBI": ("swir", "nir"), "MNDWI": ("green", "swir")}


def variable(img, var, bands):
    if var == "LST":
        out = img.select(bands["T"]).multiply(0.00341802).add(149.0).subtract(273.15)
    else:
        a, b = (img.select(bands[k]).multiply(0.0000275).add(-0.2) for k in INDICES[var])
        out = a.subtract(b).divide(a.add(b))
    # loại giá trị phi vật lý: LST < 0 °C (mây sót), chỉ số ngoài [-1, 1] (phản xạ âm)
    out = out.updateMask(out.gte(0) if var == "LST" else out.abs().lte(1))
    bad = img.select("QA_PIXEL").bitwiseAnd(0b11110).neq(0)
    return out.rename(var).updateMask(bad.Not())


def season_range(year, season):
    if season == "s":
        return f"{year}-05-01", f"{year}-10-01"
    return f"{year - 1}-11-01", f"{year}-03-01"


def download_yearly(var):
    aoi = get_aoi()
    for year in YEARS:
        bands = OLD if year < 2013 else NEW
        for season in ("s", "w"):
            dest = RAW / "seasonal" / var / f"{var.lower()}-median-{year}-{season}.tif"
            if dest.exists():
                print("  đã có:", dest.name); continue
            daily, sensors = [], {}
            for sat in bands["sats"]:
                ic = (ee.ImageCollection(f"LANDSAT/{sat}/C02/T1_L2").filterBounds(aoi)
                      .filterDate(*season_range(year, season)))
                times = ic.aggregate_array("system:time_start").getInfo()
                days = sorted({dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).date() for t in times})
                if days:
                    sensors[sat] = len(days)
                for day in days:  # ghép các khung cùng ngày trước, để N_obs là số ngày
                    one = ic.filterDate(str(day), str(day + dt.timedelta(days=1)))
                    daily.append(one.map(lambda i: variable(i, var, bands)).mosaic())
            if not daily:
                print(f"  {dest.name}: KHÔNG có ảnh nào, bỏ qua"); continue
            print(f"  {dest.name}: {len(daily)} ngày chụp {sensors}", flush=True)
            c = ee.ImageCollection(daily)
            img = ee.Image.cat([c.median().rename(var), c.count().rename("N_obs")])
            download(img, aoi, dest, 30)
