"""Tải GHS-BUILT-S (JRC GHSL P2023A) mốc 2020: diện tích xây dựng m²/ô 100 m.

Đầu ra: reports/data/raw/isa_candidates/ghs_built_s_2020.tif
"""
import ee

from gee_common import RAW, download, get_aoi

aoi = get_aoi()
img = ee.Image("JRC/GHSL/P2023A/GHS_BUILT_S/2020").select(["built_surface", "built_surface_nres"])
download(img, aoi, RAW / "isa_candidates" / "ghs_built_s_2020.tif", 100)
