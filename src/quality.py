"""Kiểm tra chất lượng từng ngày Landsat và từng lượt ECOSTRESS TRƯỚC khi phân tích nhân tố.

Chạy:  python src/quality.py   -> reports/data/processed/chat_luong_anh.csv
Tiêu chí (đặt trước khi xem bất kỳ xếp hạng nhân tố nào):
- Landsat: tương quan không gian (Spearman, 300 m) giữa ngày đó và trung vị của các ngày CÒN LẠI phải >= 0,75.
  Ngày có mây mỏng lọt mặt nạ sẽ có mảng lạnh lớn và rớt tiêu chí này.
- ECOSTRESS: tìm độ dịch (±560 m) làm R² của LST theo lớp phủ (nước, cây, xây dựng) lớn nhất;
  nhận nếu đỉnh nằm trong vùng tìm (không chạm biên), R² >= 0,10 và >= 85% khu vực có dữ liệu;
  phân vị 1% của LST >= 22 °C (đêm: 20 °C), thấp hơn là còn mây.
  Lưu độ dịch để hiệu chỉnh. Giờ địa phương: đêm 19-6 h, sáng 6-12 h, chiều 12-19 h.
"""
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from rasterio.warp import Resampling, reproject
from scipy import ndimage, stats

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "reports/data/raw", ROOT / "reports/data/processed"


def read(path, band=1):
    with rasterio.open(path) as r:
        a = r.read(band, masked=True).astype("float32").filled(np.nan)
        return np.where(a == 0, np.nan, a), r.transform, r.crs


def coarse(a, k=10):
    h, w = (s // k * k for s in a.shape)
    b = a[:h, :w].reshape(h // k, k, w // k, k)
    n = np.isfinite(b).sum((1, 3))
    return np.where(n >= k * k / 2, np.nansum(b, (1, 3)) / np.maximum(n, 1), np.nan)


def landsat():
    files = sorted((RAW / "hot_days").glob("*.tif"))
    c = [coarse(read(f)[0]) for f in files]
    a = [x - np.nanmedian(x) for x in c]
    rows = []
    for i, f in enumerate(files):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")  # ô không có ngày nào
            rest = np.nanmedian([x for j, x in enumerate(a) if j != i], axis=0)
        ok = np.isfinite(a[i]) & np.isfinite(rest)
        r = stats.spearmanr(a[i][ok], rest[ok])[0]
        rows.append(dict(cam_bien="Landsat", anh=f.stem, buoi="sáng", lst_trung_vi=np.nanmedian(c[i]), chi_so=r,
                         dich_dong_m=0, dich_bac_m=0, dat=r >= 0.75))
    return rows


def eco(f):
    a, tr, crs = read(f)
    cover = []
    with rasterio.open(RAW / "landcover/worldcover_2021.tif") as wc:
        lc = wc.read(1)
        inside = np.zeros(a.shape, "float32")
        reproject((lc > 0).astype("float32"), inside, src_transform=wc.transform, src_crs=wc.crs,
                  dst_transform=tr, dst_crs=crs, resampling=Resampling.average)
        for code in (80, 10, 50):
            o = np.zeros(a.shape, "float32")
            reproject((lc == code).astype("float32"), o, src_transform=wc.transform, src_crs=wc.crs,
                      dst_transform=tr, dst_crs=crs, resampling=Resampling.average)
            cover.append(o)
    lo, hi = np.nanpercentile(a, [1, 99])
    y = np.clip(a, lo, hi)
    best = {}
    for dy in range(-8, 9):
        for dx in range(-8, 9):  # dịch lớp phủ theo ảnh, 70 m mỗi bước
            X = [ndimage.shift(c, (dy, dx), order=0) for c in cover]
            m = np.isfinite(y) & (ndimage.shift(inside, (dy, dx), order=0) > 0.9)
            A = np.column_stack([np.ones(m.sum())] + [x[m] for x in X])
            e = y[m] - A @ np.linalg.lstsq(A, y[m], rcond=None)[0]
            best[dy, dx] = 1 - e.var() / y[m].var()
    (dy, dx), r2 = max(best.items(), key=lambda kv: kv[1])
    share = np.isfinite(a)[inside > 0.5].mean()
    hour = int(f.stem[11:13])
    return dict(cam_bien="ECOSTRESS", anh=f.stem, buoi="đêm" if hour >= 19 or hour < 6 else "sáng" if hour < 12 else "chiều",
                lst_trung_vi=np.nanmedian(a), lst_p1=lo, chi_so=r2, r2_khong_dich=best[0, 0], phu=share,
                dich_dong_m=-dx * 70, dich_bac_m=dy * 70,  # dịch cần áp vào ẢNH để khớp lớp phủ
                dat=max(abs(dy), abs(dx)) < 8 and r2 >= 0.10 and share >= 0.85
                    and lo >= (20 if hour >= 19 or hour < 6 else 22))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ProcessPoolExecutor(8) as ex:
        rows = landsat() + list(ex.map(eco, sorted((RAW / "ecostress").glob("*.tif"))))
    d = pd.DataFrame(rows)
    d.to_csv(OUT / "chat_luong_anh.csv", index=False, encoding="utf-8-sig", float_format="%.3f")
    print(d.round(2).to_string(index=False))
