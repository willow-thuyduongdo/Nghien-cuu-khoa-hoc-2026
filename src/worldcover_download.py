"""Tải ESA WorldCover 2021 (10 m): nhãn lớp phủ.

Đầu ra: reports/data/raw/landcover/worldcover_2021.tif
"""
import ee

from gee_common import RAW, download, get_aoi

aoi = get_aoi()
img = ee.ImageCollection("ESA/WorldCover/v200").first().select("Map").rename("lc")
download(img, aoi, RAW / "landcover" / "worldcover_2021.tif", 10)
