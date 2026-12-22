"""Phần dùng chung: đọc bảng biến, biến đích, CV theo khối, 10 cách đo tầm quan trọng của nhân tố.

Định nghĩa theo docs/KE-HOACH-PHAN-TICH.md. Không chạy trực tiếp.
"""
import contextlib
import io
import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
from itertools import combinations
from math import factorial
from pathlib import Path

import numpy as np
import pandas as pd
import spreg
import xgboost as xgb
from libpysal.weights import KNN
from scipy import stats
from sklearn.ensemble import RandomForestRegressor

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "reports/data/processed"
RES = ROOT / "reports/data/results"
RES.mkdir(parents=True, exist_ok=True)

GOOD_DAYS = ["2020-06-28", "2021-06-15", "2021-07-17", "2021-08-18", "2022-09-06", "2023-07-07", "2023-09-01", "2024-08-10"]
CLOUDY = ["2021-05-30", "2022-09-30"]
ECO_DAY = ["2021-09-28_1324", "2022-07-23_1539", "2023-05-17_1734"]
ECO_NIGHT = ["2020-07-14_0538", "2020-07-16_1900", "2023-05-23_0059", "2023-08-31_2331"]
FACTORS = {"CAY": ["TREE_PCT"], "ISA": ["ISA_wc"], "MATDO": ["BLD_DEN"], "CAO": ["BLD_H"], "DUONG": ["ROAD_PCT"],
           "NUOC": ["WATER_PCT", "D_WATER"], "CAUTRUC": ["ED_BUILT"]}
COMMON = list(FACTORS)
SPECTRAL = ["NDVI", "NDBI", "MNDWI"]
NAMES = {"CAY": "Cây xanh", "ISA": "Bề mặt không thấm", "MATDO": "Mật độ xây dựng", "CAO": "Chiều cao / khối tích",
         "DUONG": "Đường", "NUOC": "Mặt nước", "CAUTRUC": "Phân mảnh đất xây dựng", "PHO": "Chỉ số phổ"}
XGB = dict(n_estimators=300, learning_rate=0.06, max_depth=5, subsample=0.8, colsample_bytree=0.8, min_child_weight=10,
           tree_method="hist", n_jobs=1, random_state=2026)
RF = dict(n_estimators=100, min_samples_leaf=20, max_features=1 / 3, n_jobs=1, random_state=2026)
METHODS = ["spearman", "ols_beta", "lmg", "sem_beta", "geodetector", "xgb_shap", "xgb_perm", "xgb_gain", "rf_perm", "rf_mdi"]


def load(cell=90):
    return pd.read_parquet(PROC / f"chinh_{cell}m.parquet")


def anomaly(d, cols, how="mean"):
    """LST từng ảnh trừ trung vị khu vực của ảnh đó, rồi gộp. Cần ít nhất một nửa số ảnh."""
    a = d[cols] - d[cols].median()
    out = a.mean(axis=1) if how == "mean" else a.median(axis=1)
    return out.where(a.notna().sum(axis=1) >= max(1, len(cols) / 2))


def target_columns(name):
    L = [f"LST_{x}" for x in GOOD_DAYS]
    return {"tb8": (L, "mean", GOOD_DAYS), "tv8": (L, "median", GOOD_DAYS),
            "tb10": (L + [f"LST_{x}" for x in CLOUDY], "mean", GOOD_DAYS + CLOUDY),
            "eco_chieu": ([f"ECO_{x}" for x in ECO_DAY], "mean", GOOD_DAYS),
            "eco_dem": ([f"ECO_{x}" for x in ECO_NIGHT], "mean", GOOD_DAYS)}.get(name) or ([f"LST_{name}"], "mean", [name])


TARGETS = ["tb8", "tv8", "tb10", *GOOD_DAYS, "eco_chieu", "eco_dem"]


def dataset(d, target="tb8", water="bo50", extent="tat_ca", isa="wc", height="BLD_H", variables="A"):
    """Trả về X, y, toạ độ, nhóm nhân tố cho một bộ lựa chọn. Trung vị khu vực tính sau khi lọc ô."""
    m = np.ones(len(d), bool)
    if water == "bo50":
        m &= d.WATER_PCT.values < 0.5
    elif water == "bo_het":
        m &= d.WATER_PCT.values == 0
    if extent == "loi":
        m &= d.loi.values == 1
    d = d[m]
    cols, how, days = target_columns(target)
    y = anomaly(d, cols, how)
    groups = {k: list(v) for k, v in FACTORS.items()}
    groups["ISA"], groups["CAO"] = [f"ISA_{isa}"], [height]
    if water == "bo_het":
        groups["NUOC"] = ["D_WATER"]
    X = d[[c for v in groups.values() for c in v]].copy()
    if variables == "B":
        for s in SPECTRAL:
            X[s] = d[[f"{s}_{x}" for x in days]].mean(axis=1)
        groups["PHO"] = SPECTRAL
    ok = y.notna() & X.notna().all(axis=1)
    return X[ok].astype("float64"), y[ok].astype("float64"), d.loc[ok, ["x", "y"]].values, groups


def block_folds(xy, size, k=5, seed=2026):
    """Chia ô vuông `size` mét vào k phần, mỗi khối nằm trọn trong một phần, cân theo số ô."""
    b = np.floor((xy - xy.min(0)) / size).astype(int)
    ids = b[:, 0] * 10000 + b[:, 1]
    u, inv, n = np.unique(ids, return_inverse=True, return_counts=True)
    rng = np.random.default_rng(seed)
    fold, load_ = np.zeros(len(u), int), np.zeros(k)
    for i in sorted(range(len(u)), key=lambda i: (-n[i], rng.random())):
        fold[i] = load_.argmin()
        load_[fold[i]] += n[i]
    return fold[inv], ids


def r2(y, p):
    return 1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum()


def lmg(X, y, groups):
    """Phân rã R² kiểu Shapley (LMG) theo nhóm biến. Tổng đúng bằng R² của OLS."""
    C = np.corrcoef(np.column_stack([X.values, y]), rowvar=False)
    pos = {c: i for i, c in enumerate(X.columns)}
    G = [[pos[c] for c in v] for v in groups.values()]
    p, val = len(G), {0: 0.0}
    for mask in range(1, 2**p):
        i = [j for g in range(p) if mask >> g & 1 for j in G[g]]
        val[mask] = C[i, -1] @ np.linalg.lstsq(C[np.ix_(i, i)], C[i, -1], rcond=None)[0]
    w = [factorial(s) * factorial(p - s - 1) / factorial(p) for s in range(p)]
    out = [sum(w[bin(m).count("1")] * (val[m | 1 << g] - val[m]) for m in range(2**p) if not m >> g & 1) for g in range(p)]
    return pd.Series(out, groups), val[2**p - 1]


def geodetector(X, y, bins=6):
    q, sst = {}, ((y - y.mean()) ** 2).sum()
    for c in X:
        lab = pd.qcut(X[c].rank(method="average"), bins, labels=False, duplicates="drop")
        q[c] = 1 - ((y - y.groupby(lab).transform("mean")) ** 2).sum() / sst
    return pd.Series(q)


def sem_beta(X, y, xy, k=8):
    """Hệ số chuẩn hóa của mô hình sai số không gian (GMM, gói spreg), trọng số 8 ô gần nhất chuẩn hóa theo hàng."""
    w = KNN.from_array(xy, k=k)
    w.transform = "r"
    with contextlib.redirect_stdout(io.StringIO()):
        m = spreg.GM_Error(stats.zscore(np.asarray(y))[:, None], stats.zscore(X.values), w)
    return pd.Series(m.betas[1:-1, 0], X.columns), float(m.betas[-1, 0])


def shap_groups(model, X, groups, n=2000, seed=0):
    """SHAP theo nhóm: cộng SHAP các biến cùng nhóm trong từng ô, rồi trung bình trị tuyệt đối. Kèm chiều tác động."""
    S = X.sample(min(n, len(X)), random_state=seed)
    c = pd.DataFrame(model.get_booster().predict(xgb.DMatrix(S, nthread=1), pred_contribs=True)[:, :-1], columns=X.columns, index=S.index)
    imp = pd.Series({g: c[v].sum(axis=1).abs().mean() for g, v in groups.items()})
    sign = pd.Series({x: stats.spearmanr(c[x], S[x])[0] if S[x].nunique() > 1 else np.nan for x in X})
    return imp, sign, c, S


def perm_drop(model, X, y, groups, rng, n=4000):
    """Mức tăng MSE (chia phương sai y) khi xáo cả nhóm biến cùng lúc, trên phần kiểm tra."""
    if len(X) > n:
        i = rng.choice(len(X), n, replace=False)
        X, y = X.iloc[i], y[i]
    A, pos = X.values, {c: j for j, c in enumerate(X.columns)}
    predict = lambda a: model.predict(pd.DataFrame(a, columns=X.columns))
    base, out = ((y - predict(A)) ** 2).mean(), {}
    for g, v in groups.items():
        B, j = A.copy(), [pos[c] for c in v]
        B[:, j] = A[rng.permutation(len(A))][:, j]
        out[g] = (((y - predict(B)) ** 2).mean() - base) / y.var()
    return pd.Series(out)


def by_group(s, groups, how):
    return pd.Series({g: getattr(s[v].abs(), how)() for g, v in groups.items()})


def rank_all(X, y, xy, groups, block=2000, k=5, seed=2026, random_cv=True):
    """Tính cả 10 cách đo. Trả về bảng (phương pháp × nhân tố), chiều tác động, và R²."""
    Y, rng, imp, sign, fit = np.asarray(y), np.random.default_rng(seed), {}, {}, {"n": len(X)}
    rho = pd.Series({c: stats.spearmanr(X[c], Y)[0] for c in X})
    imp["spearman"], sign["spearman"] = by_group(rho, groups, "max"), rho
    beta = pd.Series(np.linalg.lstsq(stats.zscore(X.values), stats.zscore(Y), rcond=None)[0], X.columns)
    imp["ols_beta"], sign["ols_beta"] = by_group(beta, groups, "max"), beta
    imp["lmg"], fit["r2_ols"] = lmg(X, Y, groups)
    b, fit["lambda"] = sem_beta(X, Y, xy)
    imp["sem_beta"], sign["sem_beta"] = by_group(b, groups, "max"), b
    imp["geodetector"] = by_group(geodetector(X, pd.Series(Y, X.index)), groups, "max")

    fold, _ = block_folds(xy, block, k, seed)
    pred, pred_rf, px, pr, gain, mdi = np.zeros(len(Y)), np.zeros(len(Y)), [], [], [], []
    for f in range(k):
        tr, te = fold != f, fold == f
        m = xgb.XGBRegressor(**XGB).fit(X[tr], Y[tr])
        r = RandomForestRegressor(**RF).fit(X[tr], Y[tr])
        pred[te], pred_rf[te] = m.predict(X[te]), r.predict(X[te])
        px.append(perm_drop(m, X[te], Y[te], groups, rng))
        pr.append(perm_drop(r, X[te], Y[te], groups, rng))
        gain.append(pd.Series(m.get_booster().get_score(importance_type="total_gain")).reindex(X.columns).fillna(0))
        mdi.append(pd.Series(r.feature_importances_, X.columns))
    fit["r2_xgb_khoi"], fit["r2_rf_khoi"] = r2(Y, pred), r2(Y, pred_rf)
    if random_cv:
        rf_, pred = rng.integers(0, k, len(Y)), np.zeros(len(Y))
        for f in range(k):
            pred[rf_ == f] = xgb.XGBRegressor(**XGB).fit(X[rf_ != f], Y[rf_ != f]).predict(X[rf_ == f])
        fit["r2_xgb_ngau_nhien"] = r2(Y, pred)
    full = xgb.XGBRegressor(**XGB).fit(X, Y)
    fit["r2_xgb_trong_mau"] = r2(Y, full.predict(X))
    imp["xgb_shap"], sign["xgb_shap"], _, _ = shap_groups(full, X, groups)
    imp["xgb_perm"], imp["rf_perm"] = sum(px) / k, sum(pr) / k
    imp["xgb_gain"], imp["rf_mdi"] = by_group(sum(gain), groups, "sum"), by_group(sum(mdi), groups, "sum")
    return pd.DataFrame(imp).T.loc[METHODS], pd.DataFrame(sign).T, fit


def kendall_w(R):
    """Kendall's W cho bảng (người chấm × đối tượng) các giá trị tầm quan trọng."""
    r = pd.DataFrame(R).rank(axis=1).values
    m, n = r.shape
    return 12 * ((r.sum(0) - r.sum(0).mean()) ** 2).sum() / (m**2 * (n**3 - n))
