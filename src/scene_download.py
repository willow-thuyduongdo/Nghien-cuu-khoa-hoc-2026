"""Đếm NGÀY chụp Landsat 8/9 (Collection 2 Level 2) dùng được trên khu vực trong Vành đai 3.

Khu vực nằm giữa hai khung (path 127, row 45 và 46) của cùng một lần bay, nên ghép
các khung cùng ngày (mosaic) rồi tính trên TOÀN khu vực:
  clear_pct   = % diện tích khu vực có dữ liệu và không mây/bóng mây/mây ti/mây mỏng
  covered_pct = % diện tích khu vực có dữ liệu ảnh
  cloud_pct   = % diện tích khu vực bị mây/bóng mây (so với toàn khu vực)
Đầu ra: reports/data/processed/scene_log.csv
"""
import sys
from pathlib import Path

import ee
import geopandas as gpd
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from gee_init import init_ee

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
init_ee()

aoi_gdf = gpd.read_file(ROOT / "reports/data/processed/boundary/vanh_dai_3_inside.geojson")
aoi = ee.Geometry(aoi_gdf.geometry.iloc[0].__geo_interface__)
START, END = "2020-01-01", "2026-01-01"
cols = {"L8": "LANDSAT/LC08/C02/T1_L2", "L9": "LANDSAT/LC09/C02/T1_L2"}


def stats_for_day(sat, cid, day):
    day = ee.Date(day)
    ic = ee.ImageCollection(cid).filterBounds(aoi).filterDate(day, day.advance(1, "day"))
    img = ic.mosaic()
    qa = img.select("QA_PIXEL")
    valid = img.select("ST_B10").mask()                       # có dữ liệu nhiệt
    bad = (qa.bitwiseAnd(0b11110).neq(0))                      # bit1 mây dày/lan, 2 ti, 3 mây, 4 bóng
    clear = valid.And(bad.Not())
    r = (ee.Image.cat([valid.unmask(0).rename("cov"), bad.And(valid).unmask(0).rename("bad"),
                       clear.unmask(0).rename("clear")])
         .reduceRegion(ee.Reducer.mean(), aoi, 30, maxPixels=1e9))
    first = ic.first()
    return ee.Feature(None, {
        "sat": sat, "date": day.format("YYYY-MM-dd"), "n_frames": ic.size(),
        "scene_cloud_pct": ic.aggregate_mean("CLOUD_COVER"),
        "cov": r.get("cov"), "bad": r.get("bad"), "clear": r.get("clear"),
        "path": first.get("WRS_PATH"), "rows": ic.aggregate_array("WRS_ROW")})


rows = []
for sat, cid in cols.items():
    ic = ee.ImageCollection(cid).filterBounds(aoi).filterDate(START, END)
    days = ic.aggregate_array("system:time_start").getInfo()
    days = sorted({pd.to_datetime(t, unit="ms").strftime("%Y-%m-%d") for t in days})
    for i in range(0, len(days), 40):
        batch = ee.FeatureCollection([stats_for_day(sat, cid, d) for d in days[i:i + 40]])
        rows += [f["properties"] for f in batch.getInfo()["features"]]

df = pd.DataFrame(rows)
df["date"] = pd.to_datetime(df["date"])
for c, n in (("cov", "covered_pct"), ("bad", "cloud_pct"), ("clear", "clear_pct")):
    df[n] = (100 * df.pop(c)).round(1)
df["scene_cloud_pct"] = df.scene_cloud_pct.round(1)
df["rows"] = df.rows.apply(lambda x: "+".join(map(str, sorted(x))))
df = df.sort_values("date").reset_index(drop=True)
df["year"], df["month"] = df.date.dt.year, df.date.dt.month
df["season"] = pd.cut(df.month, [0, 4, 9, 12], labels=["Th1-4", "Nong_Th5-9", "KhoMat_Th10-12"])
out = ROOT / "reports/data/processed/scene_log.csv"
df.to_csv(out, index=False, encoding="utf-8-sig")
print("Tổng số ngày chụp phủ khu vực:", len(df), "->", out.relative_to(ROOT))
print("Khung ghép/ngày:", df.n_frames.value_counts().to_dict(), "| rows:", df.rows.value_counts().to_dict())
print("covered_pct (phân vị 10/50/90):", df.covered_pct.quantile([.1, .5, .9]).to_dict())
for thr in (90, 80):
    ok = df[df.clear_pct >= thr]
    print(f"\nNgày dùng được (clear_pct >= {thr}%): {len(ok)} | L8={int((ok.sat=='L8').sum())} L9={int((ok.sat=='L9').sum())}")
    print(ok.pivot_table(index="year", columns="season", values="date", aggfunc="count",
                         fill_value=0, observed=False).to_string())
