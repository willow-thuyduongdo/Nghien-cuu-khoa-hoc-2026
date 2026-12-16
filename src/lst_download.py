"""Tải LST trung vị theo mùa từ các ngày Landsat 8/9 sạch (scene_log.csv).

Với mỗi ngày: LST (°C) = ST_B10*0.00341802 + 149.0 - 273.15, loại pixel mây/bóng mây/mây ti/mây mỏng
theo QA_PIXEL, ghép 2 khung cùng ngày. Sau đó lấy TRUNG VỊ theo pixel qua các ngày trong mùa.
Đầu ra (EPSG:32648, 30 m): reports/data/raw/lst/lst_<mùa>_clear<ngưỡng>.tif
  với 3 band: LST_median, LST_mean (để kiểm tra độ nhạy), N_obs
"""
import ee

from gee_common import RAW, download, get_aoi, season_collections


def lst(img):
    return img.select("ST_B10").multiply(0.00341802).add(149.0).subtract(273.15).rename("LST")


aoi = get_aoi()
for season, thr, n_days, ic in season_collections(aoi, lst):
    dest = RAW / "lst" / f"lst_{season}_clear{thr}.tif"
    print(f"{dest.name}: {n_days} ngày")
    img = ee.Image.cat([ic.median().rename("LST_median"), ic.mean().rename("LST_mean"),
                        ic.count().rename("N_obs")])
    download(img, aoi, dest, 30)
