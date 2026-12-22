"""Thống kê mô tả và các hệ số (Pearson, Spearman, VIF, OLS) trên lưới 90 m.

Chạy:  python src/analysis.py
Đầu ra: các file CSV trong reports/data/processed/thong_ke_90m/

- Mô tả: mọi biến trong lưới.
- Tương quan: LST với từng biến giải thích, cho các năm-mùa dùng được
  (bỏ 2000-w, 2015-w, 2020-w vì gần như không có pixel đủ 3 lần quan sát).
  Biến công trình và lớp phủ có mốc 2019-2021 nên chỉ ghép với LST 2020 và 2025.
- VIF và OLS: LST 2020-s, 2025-s, 2025-w. Mô hình "đầy đủ" dùng mọi biến trong FULL;
  mô hình "rút gọn" bỏ lần lượt biến có VIF lớn nhất cho tới khi mọi VIF <= VIF_MAX.
  Sai số chuẩn HC3. p-value CHƯA xét tự tương quan không gian.
"""
import sys

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy import stats

from build_grid import OUT, PERIODS, ROOT

sys.stdout.reconfigure(encoding="utf-8")
CELL = 90
VIF_MAX = 10
UNUSABLE = {"2000_w", "2015_w", "2020_w"}
INDICES = ["NDVI", "NDBI", "MNDWI"]
STATIC = ["TREE_PCT", "WATER_PCT", "ISA_worldcover", "ISA_dw_prob", "ISA_dw_freq", "BUILT_ghs2020",
          "BLD_DEN", "BLD_VOL", "BLD_H"]
# ISA: chưa chốt nguồn, tạm dùng WorldCover trong mô hình. BLD_H không vào mô hình (NaN ở ô không có công trình).
FULL = INDICES + ["TREE_PCT", "WATER_PCT", "ISA_worldcover", "BLD_DEN", "BLD_VOL"]
MODEL_PERIODS = ["2020_s", "2025_s", "2025_w"]


def columns_for(period, names):
    return {n: f"{n}_{period}" if n in INDICES else n for n in names}


def vif(X):
    return pd.Series(np.diag(np.linalg.inv(X.corr().values)), index=X.columns)


def ols(y, X):
    A = np.column_stack([np.ones(len(X)), X.values])
    inv = np.linalg.inv(A.T @ A)
    b = inv @ A.T @ y.values
    e = y.values - A @ b
    h = np.einsum("ij,jk,ik->i", A, inv, A)
    w = (e / (1 - h)) ** 2
    se = np.sqrt(np.diag(inv @ (A.T @ (A * w[:, None])) @ inv))
    n, k = A.shape
    t = b / se
    r2 = 1 - (e**2).sum() / ((y - y.mean()) ** 2).sum()
    coef = pd.DataFrame({
        "he_so": b, "sai_so_chuan_HC3": se, "t": t, "p": 2 * stats.t.sf(np.abs(t), n - k),
        "he_so_chuan_hoa": np.r_[np.nan, b[1:] * X.std().values / y.std()],
        "VIF": np.r_[np.nan, vif(X).values],
    }, index=["(hang_so)"] + list(X.columns))
    fit = {"n": n, "R2": r2, "R2_hieu_chinh": 1 - (1 - r2) * (n - 1) / (n - k),
           "RMSE": np.sqrt((e**2).mean())}
    return coef, fit


def main():
    g = pd.DataFrame(gpd.read_parquet(OUT / f"grid_{CELL}m.parquet").drop(columns="geometry"))
    periods = [f"{y}_{s}" for y, s in PERIODS if f"{y}_{s}" not in UNUSABLE]

    d = g.drop(columns=["cell_id", "inside_m2", "inside_frac"])
    desc = pd.DataFrame({
        "n": d.count(), "thieu_%": 100 * d.isna().mean(), "trung_binh": d.mean(), "do_lech_chuan": d.std(),
        "min": d.min(), "p25": d.quantile(.25), "trung_vi": d.median(), "p75": d.quantile(.75), "max": d.max(),
        "do_lech": d.skew(),
    })

    rows = []
    for p in periods:
        names = INDICES + (STATIC if p[:4] in ("2020", "2025") else [])
        for name, col in columns_for(p, names).items():
            pair = g[[f"LST_{p}", col]].dropna()
            rows.append({"nam_mua": p, "bien": name, "n": len(pair),
                         "pearson_r": stats.pearsonr(pair.iloc[:, 0], pair.iloc[:, 1])[0],
                         "spearman_rho": stats.spearmanr(pair.iloc[:, 0], pair.iloc[:, 1])[0]})
    corr = pd.DataFrame(rows)

    coefs, fits, matrices = [], [], {}
    for p in MODEL_PERIODS:
        cols = columns_for(p, FULL)
        data = g[[f"LST_{p}", *cols.values()]].dropna()
        y = data[f"LST_{p}"]
        X = data[list(cols.values())].set_axis(list(cols), axis=1)
        matrices[p] = X.corr()
        reduced = X
        while vif(reduced).max() > VIF_MAX:
            reduced = reduced.drop(columns=vif(reduced).idxmax())
        for label, M in (("day_du", X), ("rut_gon", reduced)):
            c, f = ols(y, M)
            coefs.append(c.rename_axis("bien").reset_index().assign(nam_mua=p, mo_hinh=label))
            fits.append({"nam_mua": p, "mo_hinh": label, "so_bien": M.shape[1], **f,
                         "bien_bi_loai": ", ".join(c_ for c_ in X if c_ not in M)})
    coefs = pd.concat(coefs)
    coefs = coefs[["nam_mua", "mo_hinh"] + [c for c in coefs if c not in ("nam_mua", "mo_hinh")]]
    fits = pd.DataFrame(fits)

    dest = OUT / f"thong_ke_{CELL}m"
    dest.mkdir(exist_ok=True)
    tables = {"mo_ta": desc.rename_axis("bien").reset_index(), "tuong_quan_voi_LST": corr,
              "OLS_do_khop": fits, "OLS_he_so": coefs}
    for p, m in matrices.items():
        tables[f"ma_tran_{p}"] = m.rename_axis("bien").reset_index()
    for name, table in tables.items():
        table.to_csv(dest / f"{name}.csv", index=False, encoding="utf-8-sig", float_format="%.4f")

    pd.set_option("display.width", 200)
    print(desc.round(2).to_string(), "\n")
    print(corr.pivot(index="bien", columns="nam_mua", values="pearson_r").round(2).to_string(), "\n")
    print(corr.pivot(index="bien", columns="nam_mua", values="spearman_rho").round(2).to_string(), "\n")
    print(fits.round(3).to_string(index=False), "\n")
    print(coefs.round(3).to_string(index=False))
    print("\nĐã lưu", dest.relative_to(ROOT))


if __name__ == "__main__":
    main()
