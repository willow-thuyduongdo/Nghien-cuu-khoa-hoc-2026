"""Bảng biến cho phân tích chính 2020-2025 (thay cho grid_<cỡ>m.parquet của bộ mốc 2000-2025).

Chạy:  python src/build_main.py            cỡ 90, 120, 150, 300 m (song song)
       python src/build_main.py 90         một cỡ
Đầu ra: reports/data/processed/chinh_<cỡ>m.parquet, mỗi dòng một ô:
  nhãn     cell_id, x, y, vanh_dai, quan, phuong, loi (1 = ngoài Đông Anh và Gia Lâm), inside_frac
  LST      LST_<ngày> cho 10 ngày Landsat; ECO_<ngày_giờ> cho lượt ECOSTRESS đạt kiểm tra (đã dịch vị trí)
  phổ      NDVI_, NDBI_, MNDWI_<ngày>
  hình thái (tỷ lệ 0-1, tính trên phần ô trong ranh giới)
    TREE_PCT, GRASS_PCT, CROP_PCT, WATER_PCT, BARE_PCT   WorldCover 2021
    ISA_wc, ISA_dw, ISA_ghs, ISA_vec                     ứng viên bề mặt không thấm; ISA_vec = nhà ∪ đường
    BLD_DEN, BLD_H, BLD_VOL, ROAD_PCT                    footprint GBA; ROAD_PCT = đường không trùng nhà
    D_WATER                                              khoảng cách (m) tới mặt nước >= 1 ha
    ED_BUILT, ED_TREE (m/ha), LPI_BUILT, LPI_TREE, NP_BUILT   cấu trúc trong cửa sổ 270 m quanh tâm ô
Ô có < 50% pixel hợp lệ -> NaN. BLD_H = 0 ở ô không có nhà.
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject
from scipy import ndimage

from build_grid import OUT, RAW, Grid, building_columns

FINE = 4  # mỗi pixel 10 m chia 4 x 4 = 2,5 m để tính đường và nhà
WIN = 27  # cửa sổ 270 m trên pixel 10 m


def read_shift(grid, path, de, dn):
    """Đọc ảnh và dịch (đông, bắc) mét trước khi đưa về lưới phụ."""
    with rasterio.open(path) as src:
        a = src.read(1, masked=True).astype("float32").filled(np.nan)
        a[a == 0] = np.nan
        t = src.transform
        out = np.full(grid.shape, np.nan, "float32")
        reproject(a, out, src_transform=from_origin(t.c + de, t.f + dn, t.a, -t.e), src_crs=src.crs, src_nodata=np.nan,
                  dst_transform=grid.transform, dst_crs="EPSG:3405", dst_nodata=np.nan, resampling=Resampling.nearest)
    return out


def fine_raster(grid, geoms):
    t = from_origin(grid.x0, grid.top, 10 / FINE, 10 / FINE)
    return rasterize(((g, 1) for g in geoms), out_shape=(grid.shape[0] * FINE, grid.shape[1] * FINE), transform=t, dtype="uint8")


def to10(a):
    h, w = a.shape
    return a.reshape(h // FINE, FINE, w // FINE, FINE).mean((1, 3), dtype="float32")


def structure(grid, mask, valid, rows, cols):
    """Mật độ biên (m/ha), tỷ lệ mảng lớn nhất, số mảng của `mask` trong cửa sổ 270 m quanh tâm từng ô."""
    v = valid.astype("float32")
    eh = np.zeros(mask.shape, "float32")
    eh[:, 1:] += (mask[:, 1:] != mask[:, :-1]) & valid[:, 1:] & valid[:, :-1]
    eh[1:, :] += (mask[1:, :] != mask[:-1, :]) & valid[1:, :] & valid[:-1, :]
    share = ndimage.uniform_filter(v, WIN, mode="constant")
    ed = ndimage.uniform_filter(eh, WIN, mode="constant") / np.maximum(share, 1e-6) * 10 / 0.01  # 10 m mỗi cạnh / 0,01 ha
    lpi, npatch = np.zeros(len(rows)), np.zeros(len(rows))
    h = WIN // 2
    for i, (r, c) in enumerate(zip(rows, cols)):
        s = np.s_[max(r - h, 0):r + h + 1, max(c - h, 0):c + h + 1]
        lab, n = ndimage.label(mask[s])
        npatch[i] = n
        if n:
            lpi[i] = np.bincount(lab.ravel())[1:].max() / max(valid[s].sum(), 1)
    return ed[rows, cols], lpi, npatch


def build(cell):
    grid = Grid(cell)
    g, keep, clip = grid.cells()
    cols = {}
    put = lambda k, a, mv=0.5: cols.__setitem__(k, grid.cell_mean(a, mv).ravel()[keep])
    for f in sorted((RAW / "hot_days").glob("*.tif")):
        for b, var in enumerate(("LST", "NDVI", "NDBI", "MNDWI"), 1):
            a = grid.read(f, b)
            put(f"{var}_{f.stem}", np.where(a == 0, np.nan, a))
    qc = pd.read_csv(OUT / "chat_luong_anh.csv")
    for r in qc[(qc.cam_bien == "ECOSTRESS") & (qc.dat | (qc.anh == "2021-08-31_0050"))].itertuples():
        put(f"ECO_{r.anh}", read_shift(grid, RAW / f"ecostress/{r.anh}.tif", r.dich_dong_m, r.dich_bac_m))

    wc = grid.read(RAW / "landcover/worldcover_2021.tif")
    valid = np.isfinite(wc) & (wc > 0) & grid.inside
    for name, code in {"TREE_PCT": 10, "GRASS_PCT": 30, "CROP_PCT": 40, "WATER_PCT": 80, "BARE_PCT": 60, "ISA_wc": 50}.items():
        put(name, np.where(valid, (wc == code).astype("float32"), np.nan))
    put("ISA_dw", grid.read(RAW / "isa_candidates/dw_built_2020_2025_built_label_freq.tif"))
    put("ISA_ghs", grid.read(RAW / "isa_candidates/ghs_built_s_2020.tif") / 10000)

    bld, _, _ = building_columns(clip, g.inside_m2.values)
    cols |= {"BLD_DEN": bld["BLD_DEN"], "BLD_VOL": bld["BLD_VOL"], "BLD_H": np.nan_to_num(bld["BLD_H"])}
    nha = fine_raster(grid, gpd.read_parquet(RAW / "footprints/gba_vanh_dai3.parquet").to_crs(3405).geometry)
    duong = fine_raster(grid, gpd.read_parquet(RAW / "osm/duong.parquet").geometry)
    put("ROAD_PCT", to10((duong == 1) & (nha == 0)))
    put("ISA_vec", to10((duong == 1) | (nha == 1)))

    lab, n = ndimage.label(wc == 80)
    big = np.isin(lab, np.flatnonzero(np.bincount(lab.ravel()) >= 100)[1:])
    put("D_WATER", ndimage.distance_transform_edt(~big).astype("float32") * 10)
    rr, cc = np.divmod(np.flatnonzero(keep), grid.nx)
    r10, c10 = rr * grid.sub + grid.sub // 2, cc * grid.sub + grid.sub // 2
    ed, lpi, npb = structure(grid, (wc == 50), valid, r10, c10)
    cols |= {"ED_BUILT": ed, "LPI_BUILT": lpi, "NP_BUILT": npb}
    ed, lpi, _ = structure(grid, (wc == 10), valid, r10, c10)
    cols |= {"ED_TREE": ed, "LPI_TREE": lpi}

    out = pd.DataFrame({"cell_id": g.cell_id, "x": g.geometry.centroid.x, "y": g.geometry.centroid.y, "inside_frac": g.inside_frac})
    pts = gpd.GeoDataFrame(geometry=gpd.points_from_xy(out.x, out.y), crs=3405)
    z = gpd.read_parquet(RAW / "zones/zones.parquet")
    for kind in ("vanh_dai", "quan", "phuong"):
        j = gpd.sjoin_nearest(pts, z[z.loai == kind], how="left")
        out[kind] = j[~j.index.duplicated()].ten.values
    out["loi"] = (~out.quan.isin(["ĐôngAnh", "GiaLâm"])).astype(int)
    out = pd.concat([out, pd.DataFrame(cols).astype("float32")], axis=1)
    out.to_parquet(OUT / f"chinh_{cell}m.parquet", index=False)
    return cell, len(out), out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sizes = [int(sys.argv[1])] if len(sys.argv) > 1 else [90, 120, 150, 300]
    with ProcessPoolExecutor(4) as ex:
        for cell, n, d in ex.map(build, sizes):
            print(f"{cell} m: {n} ô, {d.shape[1]} cột")
            if cell == sizes[0]:
                num = d.select_dtypes("number")
                print(num.describe().T[["min", "50%", "mean", "max"]].assign(thieu=100 * num.isna().mean()).round(2).to_string())
