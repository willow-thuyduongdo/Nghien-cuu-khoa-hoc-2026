"""Kiểm tra ở nơi khác: Đà Nẵng, Huế, TP.HCM (và Hà Nội cùng cách làm), vùng tròn bán kính 8 km, ô 90 m.

Chạy:  python src/cities.py tai       tải từ GEE -> reports/data/raw/cities/<tp>/ (ngày quang mây >= 90%)
       python src/cities.py           xếp hạng từng thành phố; cần bao nhiêu ngày ảnh để thứ hạng ổn định
Bộ biến rút gọn, giống nhau ở mọi nơi (không có footprint và đường): CAY, ISA (WorldCover), MATDO (GHS-BUILT-S),
CAO (GHS-BUILT-H), NUOC, CAUTRUC.
"""
import datetime as dt
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import core
import numpy as np
import pandas as pd
import rasterio
from core import RES, ROOT, XGB, anomaly, kendall_w, rank_all, shap_groups
from scipy import ndimage, stats

CITIES = {"Hà Nội": ("hanoi", 105.8525, 21.0287, 32648), "Đà Nẵng": ("danang", 108.2137, 16.0600, 32649),
          "Huế": ("hue", 107.5850, 16.4637, 32648), "TP.HCM": ("hcm", 106.6950, 10.7769, 32648)}
DIR = ROOT / "reports/data/raw/cities"
R, CELL = 8000, 90
G = {"CAY": ["TREE_PCT"], "ISA": ["ISA_wc"], "MATDO": ["GHS_S"], "CAO": ["GHS_H"], "NUOC": ["WATER_PCT", "D_WATER"], "CAUTRUC": ["ED_BUILT"]}


def fetch(city):
    import ee
    import urllib.request
    from download import NEW, landsat_variable
    slug, lon, lat, epsg = CITIES[city]
    out = DIR / slug
    out.mkdir(parents=True, exist_ok=True)
    aoi = ee.Geometry.Point([lon, lat]).buffer(R)
    box = aoi.bounds()

    def get(img, name, scale):
        f = out / name
        if not f.exists():
            for k in range(4):
                try:
                    urllib.request.urlretrieve(img.toFloat().getDownloadURL({"region": box, "scale": scale, "crs": f"EPSG:{epsg}", "format": "GEO_TIFF"}), f.with_suffix(".part"))
                    f.with_suffix(".part").replace(f)
                    break
                except Exception as e:
                    if k == 3:
                        print(city, name, str(e)[:100])
        return f
    get(ee.ImageCollection("ESA/WorldCover/v200").first().select("Map"), "wc.tif", 10)
    get(ee.Image("JRC/GHSL/P2023A/GHS_BUILT_S/2020").select("built_surface").divide(10000).resample("bilinear"), "ghs_s.tif", 90)
    get(ee.Image("JRC/GHSL/P2023A/GHS_BUILT_H/2018").select("built_height").resample("bilinear"), "ghs_h.tif", 90)
    ic = (ee.ImageCollection("LANDSAT/LC08/C02/T1_L2").merge(ee.ImageCollection("LANDSAT/LC09/C02/T1_L2")).filterBounds(aoi)
          .filterDate("2020-01-01", "2026-01-01").filter(ee.Filter.calendarRange(5, 9, "month")))

    def prep(i):
        cloud = i.select("QA_PIXEL").bitwiseAnd(0b11110).neq(0).focalMax(150, "circle", "meters")
        return landsat_variable(i, "LST", NEW).updateMask(cloud.Not().And(i.select("ST_QA").multiply(.01).lte(6))).toFloat()
    days = sorted({str(dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).date()) for t in ic.aggregate_array("system:time_start").getInfo()})

    def day(d):
        if (out / f"{d}.tif").exists():
            return d
        a = dt.date.fromisoformat(d)
        img = ic.filterDate(d, str(a + dt.timedelta(days=1))).map(prep).mosaic()
        f = img.mask().reduceRegion(ee.Reducer.mean(), aoi, 300, f"EPSG:{epsg}").values().get(0).getInfo()
        if (f or 0) >= 0.9:
            get(img.rename("LST"), f"{d}.tif", 30)
            return d
    with ThreadPoolExecutor(8) as ex:
        ok = [d for d in ex.map(day, days) if d]
    print(city, len(days), "ngày chụp,", len(ok), "ngày đạt", flush=True)


def table(city):
    slug, lon, lat, epsg = CITIES[city]
    d = DIR / slug
    with rasterio.open(d / "wc.tif") as s:
        wc, t = s.read(1), s.transform
    n = CELL // 10
    h, w = wc.shape[0] // n, wc.shape[1] // n
    wc = wc[:h * n, :w * n]
    block = lambda a: a.reshape(h, n, w, n).mean((1, 3))
    x = t.c + (np.arange(w) + .5) * CELL
    y = t.f - (np.arange(h) + .5) * CELL
    X, Y = np.meshgrid(x, y)
    built = wc == 50
    e = np.zeros(wc.shape, "float32")
    e[:, 1:] += built[:, 1:] != built[:, :-1]
    e[1:, :] += built[1:, :] != built[:-1, :]
    lab, _ = ndimage.label(wc == 80)
    big = np.isin(lab, np.flatnonzero(np.bincount(lab.ravel()) >= 100)[1:])
    c = {"TREE_PCT": block(wc == 10), "ISA_wc": block(built), "WATER_PCT": block(wc == 80),
         "D_WATER": block(ndimage.distance_transform_edt(~big) * 10), "ED_BUILT": block(ndimage.uniform_filter(e, 27) * 1000)}

    def sample(f):  # trung bình các pixel có tâm rơi vào ô
        with rasterio.open(f) as s:
            a, tt = s.read(1).astype("float64"), s.transform
        a[(a == 0) if f.name[0].isdigit() else np.zeros(a.shape, bool)] = np.nan
        if abs(tt.a - CELL) < 1:
            j = np.clip(((X - tt.c) / tt.a).astype(int), 0, a.shape[1] - 1)
            i = np.clip(((tt.f - Y) / -tt.e).astype(int), 0, a.shape[0] - 1)
            return a[i, j]
        cx, cy = tt.c + (np.arange(a.shape[1]) + .5) * tt.a, tt.f + (np.arange(a.shape[0]) + .5) * tt.e
        j, i = np.floor((cx - t.c) / CELL).astype(int), np.floor((t.f - cy) / CELL).astype(int)
        I, J = np.meshgrid(i, j, indexing="ij")
        ok = np.isfinite(a) & (I >= 0) & (I < h) & (J >= 0) & (J < w)
        k = I[ok] * w + J[ok]
        num, den = np.bincount(k, a[ok], h * w), np.bincount(k, minlength=h * w)
        return np.where(den >= 5, num / np.maximum(den, 1), np.nan).reshape(h, w)
    c |= {"GHS_S": sample(d / "ghs_s.tif"), "GHS_H": sample(d / "ghs_h.tif")}
    days = sorted(f.stem for f in d.glob("20*.tif"))
    c |= {f"LST_{k}": sample(d / f"{k}.tif") for k in days}
    T = pd.DataFrame({"x": X.ravel(), "y": Y.ravel(), **{k: np.asarray(v, float).ravel() for k, v in c.items()}})
    cx, cy = (x[0] + x[-1]) / 2, (y[0] + y[-1]) / 2
    T = T[(np.hypot(T.x - cx, T.y - cy) <= R) & (T.WATER_PCT < .5)].reset_index(drop=True)
    L = [f"LST_{k}" for k in days]
    A = T[L] - T[L].median()
    good = [k for k in L if T[k].notna().mean() > .85 and A[k].corr(A[[q for q in L if q != k]].median(axis=1), method="spearman") >= .75]
    return T, L, good


def fit(args):
    import xgboost as xgb
    city, cols, tag = args
    T, _, _ = CACHE.setdefault(city, table(city) if city not in CACHE else None)
    V = [c for v in G.values() for c in v]
    y = anomaly(T, list(cols))
    ok = y.notna() & T[V].notna().all(axis=1)
    m = xgb.XGBRegressor(**XGB).fit(T.loc[ok, V], y[ok])
    imp, sign, _, _ = shap_groups(m, T.loc[ok, V], G)
    return {"thanh_pho": city, "so_ngay": len(cols), "nhan": tag, **(imp / imp.sum())}


CACHE = {}


def full(city):
    T, L, good = table(city)
    V = [c for v in G.values() for c in v]
    y = anomaly(T, good)
    ok = y.notna() & T[V].notna().all(axis=1)
    imp, sign, f = rank_all(T.loc[ok, V], y[ok], T.loc[ok, ["x", "y"]].values, G, 1500)
    return city, len(L), good, imp, sign, f


def one_table(city):
    return city, table(city)[2]


def days_needed(reps=40):
    """Cần bao nhiêu ngày ảnh? Mỗi lần chia ngẫu nhiên các ngày thành hai nửa: một nửa làm chuẩn, nửa kia để rút k ngày.
    Hai nửa không trùng ngày nào, nên tỷ lệ khớp không bị lạc quan."""
    rng, jobs = np.random.default_rng(2026), []
    with ProcessPoolExecutor(6) as ex:
        for city, good in ex.map(one_table, ("Huế", "Đà Nẵng")):
            half = len(good) // 2
            for r in range(reps):
                o = list(rng.permutation(good))
                jobs.append((city, tuple(o[:half]), f"chuan_{r}"))
                jobs += [(city, tuple(o[half:half + k]), f"rut_{r}") for k in (1, 2, 3, 5, 8, 12) if k <= len(good) - half]
        D = pd.DataFrame(list(ex.map(fit, jobs, chunksize=5)))
    D[["loai", "lan"]] = D.nhan.str.split("_", expand=True)
    out = []
    for city, d in D.groupby("thanh_pho"):
        ref = d[d.loai == "chuan"].set_index("lan")[list(G)].astype(float)
        for k, q in d[d.loai == "rut"].groupby("so_ngay"):
            v = q.set_index("lan")[list(G)].astype(float)
            t3 = lambda s: set(s.nlargest(3).index)
            out.append({"thanh_pho": city, "so_ngay": k, "so_ngay_chuan": int(d[d.loai == "chuan"].so_ngay.iloc[0]), "so_lan": len(v), "dung_top1": np.mean([v.loc[i].idxmax() == ref.loc[i].idxmax() for i in v.index]),
                        "dung_ca_top3": np.mean([t3(v.loc[i]) == t3(ref.loc[i]) for i in v.index]), "tau_tb": np.mean([stats.kendalltau(v.loc[i], ref.loc[i])[0] for i in v.index]),
                        "sai_lech_ty_trong": np.mean([(v.loc[i] - ref.loc[i]).abs().max() for i in v.index])})
    O = pd.DataFrame(out)
    O.to_csv(RES / "bao_nhieu_ngay.csv", index=False, encoding="utf-8-sig")
    print(O.round(3).to_string(index=False))


def main():
    with ProcessPoolExecutor(8) as ex:
        F = list(ex.map(full, CITIES))
        jobs = []
        for city, _, good, *_ in F:
            jobs += [(city, (g,), "tung_ngay") for g in good] + [(city, tuple(good), "tat_ca")]
        D = pd.DataFrame(list(ex.map(fit, jobs, chunksize=4)))
    rows = []
    for city, n, good, imp, sign, f in F:
        rows.append(imp.rename_axis("phuong_phap").reset_index().assign(thanh_pho=city, so_ngay=len(good)))
        d = D[(D.thanh_pho == city) & (D.nhan == "tung_ngay")][list(G)]
        r = imp.rank(axis=1, ascending=False).astype(int)
        print(f"\n== {city}: {n} ngày đủ phủ, {len(good)} ngày đạt | n = {f['n']} | R² khối {f['r2_xgb_khoi']:.3f}, ngẫu nhiên {f['r2_xgb_ngau_nhien']:.3f} | W giữa các ngày {kendall_w(d) if len(d) > 1 else np.nan:.2f}")
        print(r.to_string()); print("chiều SHAP", sign.loc["xgb_shap"].round(2).to_dict())
        print("đứng đầu theo ngày", d.idxmax(axis=1).value_counts().to_dict())
    pd.concat(rows).to_csv(RES / "thanh_pho_xep_hang.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame([{"thanh_pho": c, "ngay_du_phu": n, "ngay_dat": len(g), **f} for c, n, g, _, _, f in F]).to_csv(RES / "thanh_pho_do_khop.csv", index=False, encoding="utf-8-sig")
    D.to_csv(RES / "thanh_pho_theo_ngay.csv", index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["tai"]:
        from download import init_ee
        init_ee()
        with ThreadPoolExecutor(4) as ex:
            list(ex.map(fetch, CITIES))
    elif sys.argv[1:] == ["ngay"]:
        days_needed()
    else:
        main()
