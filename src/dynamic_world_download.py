"""Tải Dynamic World: xác suất lớp 'built' (trung bình 2020-2025), tần suất nhãn 'built', N_obs.

Đầu ra (10 m, mỗi band một file): reports/data/raw/isa_candidates/dw_built_2020_2025_<band>.tif
"""
import ee

from gee_common import RAW, download, get_aoi

aoi = get_aoi()
dw = ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1").filterBounds(aoi).filterDate("2020-01-01", "2026-01-01")
img = ee.Image.cat([dw.select("built").mean().rename("built_prob_mean"),
                    dw.select("label").map(lambda i: i.eq(6)).mean().rename("built_label_freq"),
                    dw.select("built").count().rename("N_obs")])
download(img, aoi, RAW / "isa_candidates" / "dw_built_2020_2025.tif", 10, split=True)
