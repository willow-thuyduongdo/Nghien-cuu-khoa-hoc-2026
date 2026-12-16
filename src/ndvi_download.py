"""Tải NDVI trung vị theo mùa cho các mốc 2000, 2005, ..., 2025 (cách làm: xem gee_yearly.py).

Đầu ra: reports/data/raw/seasonal/NDVI/ndvi-median-<năm>-<s|w>.tif, 2 band: NDVI, N_obs
"""
from gee_yearly import download_yearly

download_yearly("NDVI")
