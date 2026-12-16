"""Tải NDBI trung vị theo mùa từ Landsat 8/9 (cùng các ngày sạch với LST).

NDBI = (SWIR1 - NIR) / (SWIR1 + NIR) = (B6 - B5) / (B6 + B5)
Đầu ra (EPSG:32648, 30 m): reports/data/raw/indices/ndbi_<mùa>_clear<ngưỡng>.tif
  với 2 band: NDBI, N_obs
"""
from gee_common import download_index

download_index("NDBI", "SR_B6", "SR_B5")
