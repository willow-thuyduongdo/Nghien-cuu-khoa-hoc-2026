"""Gộp footprint GBA (đầu ra của footprints_process.py) vào lưới.

BLD_DEN = diện tích chân / diện tích ô trong ranh giới;
BLD_H   = độ cao trung bình theo diện tích chân (NaN nếu ô không có công trình);
BLD_VOL = tổng (diện tích chân x độ cao) / diện tích ô trong ranh giới (m3/m2).
"""
import geopandas as gpd
import numpy as np
import shapely

from grid_common import RAW


def process(clip, inside_m2):
    """clip: phần mỗi ô nằm trong ranh giới. Trả về (các cột, DT chân trong lưới, DT chân nguồn) - m²."""
    b = gpd.read_parquet(RAW / "footprints/gba_vanh_dai3.parquet").to_crs(3405)
    geoms = shapely.make_valid(b.geometry.values)
    bi, ci = shapely.STRtree(clip).query(geoms, predicate="intersects")
    a = shapely.area(shapely.intersection(geoms[bi], clip[ci]))
    h = b.height_m.values[bi]
    area = np.bincount(ci, a, len(clip))
    vol = np.bincount(ci, a * h, len(clip))
    with np.errstate(invalid="ignore", divide="ignore"):
        cols = {"BLD_DEN": area / inside_m2, "BLD_VOL": vol / inside_m2,
                "BLD_H": np.where(area > 0, vol / area, np.nan)}
    return cols, area.sum(), shapely.area(geoms).sum()
