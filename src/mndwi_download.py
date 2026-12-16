"""Tải MNDWI trung vị theo mùa từ Landsat 8/9 (cùng các ngày sạch với LST).

MNDWI = (Green - SWIR1) / (Green + SWIR1) = (B3 - B6) / (B3 + B6)
Đầu ra (EPSG:32648, 30 m): reports/data/raw/indices/mndwi_<mùa>_clear<ngưỡng>.tif
  với 2 band: MNDWI, N_obs
"""
from gee_common import download_index

download_index("MNDWI", "SR_B3", "SR_B6")
