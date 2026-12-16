"""Tải NDVI trung vị theo mùa từ Landsat 8/9 (cùng các ngày sạch với LST).

NDVI = (NIR - Red) / (NIR + Red) = (B5 - B4) / (B5 + B4)
Đầu ra (EPSG:32648, 30 m): reports/data/raw/indices/ndvi_<mùa>_clear<ngưỡng>.tif
  với 2 band: NDVI, N_obs
"""
from gee_common import download_index

download_index("NDVI", "SR_B5", "SR_B4")
