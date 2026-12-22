"""Phân tích thăm dò thêm sau khi khóa thiết kế (NK-014, NK-016).

Chạy:  python src/substitution.py
1. thay_the_lop_phu.csv      LST đổi bao nhiêu khi 10 điểm % bề mặt không thấm được thay bằng cây, cỏ, ruộng, nước (OLS, bootstrap khối)
2. thay_the_theo_muc.csv     như trên, theo mức ISA ban đầu và theo khu vực (XGBoost, dự đoán trước và sau khi thay)
3. chieu_cao_ban_dem.csv     chiều cao nhà có chỉ đại diện cho "gần trung tâm" không
4. co_khoi_do_nhay.csv       R² theo cỡ khối CV
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import core
import numpy as np
import pandas as pd
import xgboost as xgb
from core import RES, XGB, block_folds, dataset, load, r2, shap_groups
from scipy import stats
from scipy.spatial import cKDTree

COVER = ["TREE_PCT", "GRASS_PCT", "CROP_PCT", "WATER_PCT", "BARE_PCT"]
FORM = ["BLD_DEN", "BLD_H", "ROAD_PCT"]
T3 = ["tb8", "eco_chieu", "eco_dem"]
HOAN_KIEM = (105.8525, 21.0287)


def frame(target):
    d = load(90)
    X, y, xy, G = dataset(d, target)
    return d.loc[X.index], X, y, xy, G


def boot_ols(y, X, ids, n=300, seed=0):
    A = np.column_stack([np.ones(len(X)), X.values])
    u, inv = np.unique(ids, return_inverse=True)
    M = np.zeros((len(u), A.shape[1], A.shape[1]))
    v = np.zeros((len(u), A.shape[1]))
    np.add.at(M, inv, A[:, :, None] * A[:, None, :])
    np.add.at(v, inv, A * y.values[:, None])
    rng = np.random.default_rng(seed)
    draw = lambda w: np.linalg.solve(np.tensordot(w, M, 1), w @ v)
    B = np.array([draw(np.bincount(rng.integers(0, len(u), len(u)), minlength=len(u)).astype(float)) for _ in range(n)])
    return draw(np.ones(len(u)))[1:], np.quantile(B, [.025, .975], 0)[:, 1:]


def swap(target):
    """Nền so sánh = ISA, nên hệ số của mỗi lớp phủ là chênh lệch so với bề mặt không thấm."""
    d, X, y, xy, _ = frame(target)
    _, ids = block_folds(xy, 1500)
    rows = []
    for name, cols in {"chi_lop_phu": COVER, "giu_nguyen_nha_duong": COVER + FORM}.items():
        for ext, m in {"tat_ca": np.ones(len(d), bool), "loi": d.loi.values == 1, "ngoai_loi": d.loi.values == 0}.items():
            b, ci = boot_ols(y[m], d.loc[m, cols], ids[m])
            rows += [{"dich": target, "mo_hinh": name, "khu_vuc": ext, "thay_bang": c, "doi_LST_moi_10_diem": b[i] / 10,
                      "thap": ci[0, i] / 10, "cao": ci[1, i] / 10} for i, c in enumerate(cols) if c in COVER]
    return pd.DataFrame(rows)


def swap_ml(target):
    d, X, y, xy, _ = frame(target)
    m = xgb.XGBRegressor(**{**XGB, "n_jobs": 4}).fit(X, y)
    d = d.assign(muc=pd.cut(X.ISA_wc, [.1, .3, .5, .7, .9, 1.01], labels=["10-30%", "30-50%", "50-70%", "70-90%", "trên 90%"], right=False))
    ok = X.ISA_wc >= .1
    A = X[ok].copy()
    A.ISA_wc -= .1
    A.TREE_PCT += .1
    dy = pd.Series(m.predict(A) - m.predict(X[ok]), A.index)
    g = dy.groupby(d.loc[ok, "muc"], observed=True)
    return pd.DataFrame({"trung_binh": g.mean(), "p10": g.quantile(.1), "p90": g.quantile(.9), "so_o": g.size()}).reset_index().assign(dich=target)


def height(target):
    """Thêm khoảng cách tới Hoàn Kiếm; và chỉ giữ khác biệt cục bộ bằng cách trừ trung bình trong bán kính R."""
    import pyproj
    d, X, y, xy, G = frame(target)
    c = pyproj.Transformer.from_crs(4326, 3405, always_xy=True).transform(*HOAN_KIEM)
    dist = np.hypot(*(xy - c).T)
    fold, _ = block_folds(xy, 1500)

    def run(name, X, y, G):
        p = np.zeros(len(y))
        for f in range(5):
            p[fold == f] = xgb.XGBRegressor(**XGB).fit(X[fold != f], y[fold != f]).predict(X[fold == f])
        imp, sign, _, _ = shap_groups(xgb.XGBRegressor(**XGB).fit(X, y), X, G)
        beta = np.linalg.lstsq(stats.zscore(X.values), stats.zscore(y.values), rcond=None)[0]
        s = imp / imp.sum()
        return {"dich": target, "truong_hop": name, "r2_khoi": r2(y.values, p), "chieu_cao_shap": s["CAO"], "hang_chieu_cao": int(s.rank(ascending=False)["CAO"]),
                "he_so_chuan_hoa": beta[list(X.columns).index("BLD_H")], "chieu_shap": sign["BLD_H"], "thu_tu": " > ".join(s.sort_values(ascending=False).index)}

    rows = [run("goc", X, y, G), run("them_khoang_cach_trung_tam", X.assign(D_TT=dist), y, {**G, "VITRI": ["D_TT"]})]
    tree = cKDTree(xy)
    for R in (1000, 3000):
        near = tree.sparse_distance_matrix(tree, R, output_type="coo_matrix").tocsr()
        near.data[:] = 1
        near.setdiag(1)
        n = np.asarray(near.sum(1)).ravel()
        loc = lambda a: a - (near @ a) / n
        Z = pd.DataFrame({k: loc(X[k].values) for k in X}, index=X.index)
        rows.append(run(f"khac_biet_trong_{R}m", Z, pd.Series(loc(y.values), y.index), G))
    return pd.DataFrame(rows)


def blocks(args):
    target, size = args
    _, X, y, xy, _ = frame(target)
    fold, ids = block_folds(xy, size)
    p = np.zeros(len(y))
    for f in range(5):
        p[fold == f] = xgb.XGBRegressor(**XGB).fit(X[fold != f], y[fold != f]).predict(X[fold == f])
    return {"dich": target, "co_khoi_m": size, "so_khoi": len(np.unique(ids)), "r2": r2(y.values, p)}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    save = lambda t, n: (t.to_csv(RES / f"{n}.csv", index=False, encoding="utf-8-sig"), print(f"\n{n}\n", t.round(3).to_string(index=False)))
    with ProcessPoolExecutor(6) as ex:
        a, b, c = [[ex.submit(f, t) for t in T3] for f in (swap, swap_ml, height)]
        e = [ex.submit(blocks, (t, s)) for t in T3 for s in (500, 1000, 1500, 3000, 5000)]
        save(pd.concat([f.result() for f in a]), "thay_the_lop_phu")
        save(pd.concat([f.result() for f in b]), "thay_the_theo_muc")
        save(pd.concat([f.result() for f in c]), "chieu_cao_ban_dem")
        save(pd.DataFrame([f.result() for f in e]), "co_khoi_do_nhay")
