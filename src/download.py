"""Tải dữ liệu từ Google Earth Engine cho khu vực trong Vành đai 3. File đã có thì bỏ qua.

Chạy:  python src/download.py --login          đăng nhập GEE lần đầu
       python src/download.py check            kiểm tra kết nối
       python src/download.py                  tải tất cả
       python src/download.py lst ndvi         chỉ tải các lớp nêu tên

Các lớp (lưu trong reports/data/raw/):
  lst, ndvi, ndbi, mndwi  Landsat trung vị theo mùa, mốc 2000-2025 cách 5 năm, 30 m
                          -> seasonal/<BIẾN>/<biến>-median-<năm>-<s|w>.tif, 2 band: <BIẾN>, N_obs
  dynamic_world           xác suất và tần suất lớp 'built' 2020-2025, 10 m -> isa_candidates/
  ghs_built               GHS-BUILT-S 2020, m² xây dựng/ô 100 m            -> isa_candidates/
  worldcover              ESA WorldCover 2021, 10 m                         -> landcover/
  population              GHS-POP 2020, số người mỗi ô 100 m                -> population/
  hot_days                10 ngày mùa nóng quang mây 2020-2025, Landsat 8/9, 30 m -> hot_days/<ngày>.tif
                          band: LST, NDVI, NDBI, MNDWI, ST_unc (°C). PHÂN TÍCH CHÍNH.
  ecostress               LST ECOSTRESS từng lượt bay mùa nóng, 70 m -> ecostress/<ngày>_<giờ VN>.tif

Cách làm với Landsat:
- Mùa nóng (s): tháng 5-9 của năm Y. Mùa lạnh (w): tháng 11 năm Y-1 đến hết tháng 2 năm Y.
- Dùng MỌI ngày chụp trong mùa, che mây/bóng mây theo từng pixel (QA_PIXEL).
  Loại thêm quan sát có LST < 0 °C hoặc chỉ số nằm ngoài [-1, 1].
- Trước 2013: Landsat 5 + 7 (L7 có sọc thiếu dữ liệu từ 2003). Từ 2013: Landsat 8 + 9.
"""
import datetime as dt
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import ee
import geopandas as gpd
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "reports/data/raw"

YEARS = (2000, 2005, 2010, 2015, 2020, 2025)
OLD = {"sats": ["LT05", "LE07"], "T": "ST_B6",
       "green": "SR_B2", "red": "SR_B3", "nir": "SR_B4", "swir": "SR_B5"}
NEW = {"sats": ["LC08", "LC09"], "T": "ST_B10",
       "green": "SR_B3", "red": "SR_B4", "nir": "SR_B5", "swir": "SR_B6"}
# Ngày mùa nóng có >= 94% khu vực quang mây (reports/data/processed/scene_log.csv)
HOT_DAYS = ("2020-06-28", "2021-05-30", "2021-06-15", "2021-07-17", "2021-08-18", "2022-09-06",
            "2022-09-30", "2023-07-07", "2023-09-01", "2024-08-10")
INDICES = {"NDVI": ("nir", "red"), "NDBI": ("swir", "nir"), "MNDWI": ("green", "swir")}


def init_ee(login=False):
    """Khởi tạo GEE từ biến môi trường trong .env. Không in giá trị bí mật."""
    load_dotenv()
    project = os.getenv("GEE_PROJECT_ID")
    if not project:
        sys.exit("Thiếu GEE_PROJECT_ID trong .env")
    sa, key = os.getenv("GEE_SERVICE_ACCOUNT"), os.getenv("GEE_KEY_FILE")
    if sa and key:
        ee.Initialize(ee.ServiceAccountCredentials(sa, key), project=project)
        return "service account"
    if login:
        ee.Authenticate()
    ee.Initialize(project=project)
    return "OAuth"


def get_aoi():
    g = gpd.read_file(ROOT / "reports/data/processed/boundary/vanh_dai_3_inside.geojson")
    return ee.Geometry(g.geometry.iloc[0].__geo_interface__)


def save(img, aoi, dest, scale, split=False):
    """Tải GeoTIFF. GEE giới hạn ~50 MB mỗi yêu cầu: với ảnh 10 m nhiều band,
    split=True tải từng band thành file riêng (<dest>_<band>.tif)."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if split:
        for b in img.bandNames().getInfo():
            save(img.select(b), aoi, dest.with_name(f"{dest.stem}_{b}.tif"), scale)
        return
    if dest.exists():
        print("  đã có:", dest.name)
        return
    part = dest.with_name(dest.name + ".part")
    for attempt in range(1, 6):  # GEE thỉnh thoảng ngắt kết nối: thử lại tối đa 5 lần
        try:
            url = img.clip(aoi).toFloat().getDownloadURL(
                {"region": aoi, "scale": scale, "crs": "EPSG:32648", "format": "GEO_TIFF"})
            urllib.request.urlretrieve(url, part)
            break
        except (OSError, ee.EEException) as e:
            if attempt == 5:
                raise
            print(f"  lỗi ({e}), thử lại lần {attempt + 1}...", flush=True)
            time.sleep(10 * attempt)
    part.replace(dest)
    print(f"  -> {dest.name} ({dest.stat().st_size/1e6:.1f} MB)")


def landsat_variable(img, var, bands):
    if var == "LST":
        out = img.select(bands["T"]).multiply(0.00341802).add(149.0).subtract(273.15)
    else:
        a, b = (img.select(bands[k]).multiply(0.0000275).add(-0.2) for k in INDICES[var])
        out = a.subtract(b).divide(a.add(b))
    # loại giá trị phi vật lý: LST < 0 °C (mây sót), chỉ số ngoài [-1, 1] (phản xạ âm)
    out = out.updateMask(out.gte(0) if var == "LST" else out.abs().lte(1))
    bad = img.select("QA_PIXEL").bitwiseAnd(0b11110).neq(0)
    return out.rename(var).updateMask(bad.Not())


def season_range(year, season):
    if season == "s":
        return f"{year}-05-01", f"{year}-10-01"
    return f"{year - 1}-11-01", f"{year}-03-01"


def landsat(var, aoi):
    for year in YEARS:
        bands = OLD if year < 2013 else NEW
        for season in ("s", "w"):
            dest = RAW / "seasonal" / var / f"{var.lower()}-median-{year}-{season}.tif"
            if dest.exists():
                print("  đã có:", dest.name)
                continue
            daily, sensors = [], {}
            for sat in bands["sats"]:
                ic = (ee.ImageCollection(f"LANDSAT/{sat}/C02/T1_L2").filterBounds(aoi)
                      .filterDate(*season_range(year, season)))
                times = ic.aggregate_array("system:time_start").getInfo()
                days = sorted({dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).date() for t in times})
                if days:
                    sensors[sat] = len(days)
                for day in days:  # ghép các khung cùng ngày trước, để N_obs là số ngày
                    one = ic.filterDate(str(day), str(day + dt.timedelta(days=1)))
                    daily.append(one.map(lambda i: landsat_variable(i, var, bands)).mosaic())
            if not daily:
                print(f"  {dest.name}: KHÔNG có ảnh nào, bỏ qua")
                continue
            print(f"  {dest.name}: {len(daily)} ngày chụp {sensors}", flush=True)
            c = ee.ImageCollection(daily)
            save(ee.Image.cat([c.median().rename(var), c.count().rename("N_obs")]), aoi, dest, 30)


def hot_days(aoi):
    """Mỗi ngày một ảnh. Lọc chặt hơn bộ theo mùa: nới vùng mây thêm 150 m, bỏ pixel có
    sai số LST do nhà cung cấp ước tính (ST_QA) trên 6 K, bỏ pixel bão hòa phổ."""
    for day in HOT_DAYS:
        dest = RAW / "hot_days" / f"{day}.tif"
        if dest.exists():
            print("  đã có:", dest.name)
            continue
        d0 = dt.date.fromisoformat(day)
        ic = (ee.ImageCollection("LANDSAT/LC08/C02/T1_L2").merge(ee.ImageCollection("LANDSAT/LC09/C02/T1_L2"))
              .filterBounds(aoi).filterDate(str(d0), str(d0 + dt.timedelta(days=1))))

        def prep(i):
            out = ee.Image.cat([landsat_variable(i, v, NEW) for v in ("LST", "NDVI", "NDBI", "MNDWI")])
            unc = i.select("ST_QA").multiply(0.01).rename("ST_unc")
            cloud = i.select("QA_PIXEL").bitwiseAnd(0b11110).neq(0)
            near = cloud.focalMax(150, "circle", "meters")
            ok = near.Not().And(unc.lte(6)).And(i.select("QA_RADSAT").eq(0))
            return out.addBands(unc).updateMask(ok).toFloat()
        save(ic.map(prep).mosaic(), aoi, dest, 30)


def ecostress(aoi, min_clear=0.6):
    """Lượt bay tháng 5-9, 2020-2025, có >= min_clear khu vực quang mây. Ghép các tile cùng lượt."""
    ic = (ee.ImageCollection("NASA/ECOSTRESS/L2T_LSTE/V2").filterBounds(aoi)
          .filterDate("2020-01-01", "2026-01-01").filter(ee.Filter.calendarRange(5, 9, "month")))
    region = aoi.simplify(300)

    def good(i):
        lst = i.select("LST")
        return lst.subtract(273.15).updateMask(i.select("cloud").eq(0).And(lst.gt(280)).And(lst.lt(345))).rename("LST").toFloat()
    times = sorted(ic.aggregate_array("system:time_start").getInfo())
    passes = []
    for t in times:  # các tile cách nhau dưới 5 phút là cùng một lượt
        if passes and t - passes[-1][-1] < 300_000:
            passes[-1].append(t)
        else:
            passes.append([t])

    def one(p):
        sub = ic.filter(ee.Filter.And(ee.Filter.gte("system:time_start", p[0]), ee.Filter.lte("system:time_start", p[-1])))
        img = sub.map(good).mosaic()
        frac = img.mask().reduceRegion(ee.Reducer.mean(), region, 500, "EPSG:32648", bestEffort=True).get("LST").getInfo()
        when = dt.datetime.fromtimestamp(p[0] / 1000, dt.timezone.utc) + dt.timedelta(hours=7)
        name = f"{when:%Y-%m-%d_%H%M}.tif"
        if (frac or 0) >= min_clear:
            save(img, aoi, RAW / "ecostress" / name, 70)
        return name, round(frac or 0, 3)
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(one, passes))
    print(f"  {len(passes)} lượt; đạt ≥ {min_clear:.0%}: {sum(f >= min_clear for _, f in res)}")


def dynamic_world(aoi):
    dw = ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1").filterBounds(aoi).filterDate("2020-01-01", "2026-01-01")
    img = ee.Image.cat([dw.select("built").mean().rename("built_prob_mean"),
                        dw.select("label").map(lambda i: i.eq(6)).mean().rename("built_label_freq"),
                        dw.select("built").count().rename("N_obs")])
    save(img, aoi, RAW / "isa_candidates/dw_built_2020_2025.tif", 10, split=True)


def ghs_built(aoi):
    img = ee.Image("JRC/GHSL/P2023A/GHS_BUILT_S/2020").select(["built_surface", "built_surface_nres"])
    save(img, aoi, RAW / "isa_candidates/ghs_built_s_2020.tif", 100)


def population(aoi):
    save(ee.Image("JRC/GHSL/P2023A/GHS_POP/2020").select("population_count"), aoi, RAW / "population/ghs_pop_2020.tif", 100)


def worldcover(aoi):
    img = ee.ImageCollection("ESA/WorldCover/v200").first().select("Map").rename("lc")
    save(img, aoi, RAW / "landcover/worldcover_2021.tif", 10)


LAYERS = {
    "lst": lambda aoi: landsat("LST", aoi),
    "ndvi": lambda aoi: landsat("NDVI", aoi),
    "ndbi": lambda aoi: landsat("NDBI", aoi),
    "mndwi": lambda aoi: landsat("MNDWI", aoi),
    "dynamic_world": dynamic_world,
    "ghs_built": ghs_built,
    "worldcover": worldcover,
    "population": population,
    "hot_days": hot_days,
    "ecostress": ecostress,
}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    unknown = [a for a in args if a not in {*LAYERS, "check", "--login"}]
    if unknown:
        sys.exit(f"Không hiểu: {', '.join(unknown)}. Chọn trong: check, --login, {', '.join(LAYERS)}")
    mode = init_ee(login="--login" in args)
    if "check" in args or args == ["--login"]:
        n = ee.ImageCollection("LANDSAT/LC08/C02/T1_L2").limit(1).size().getInfo()
        print(f"Kết nối GEE thành công ({mode}), truy vấn thử trả về {n} ảnh.")
    else:
        aoi = get_aoi()
        for name in [a for a in args if a in LAYERS] or LAYERS:
            print(f"== {name}")
            LAYERS[name](aoi)
