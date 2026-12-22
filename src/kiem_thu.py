"""Kiểm thử phần lõi bằng dữ liệu giả có đáp án.  Chạy:  python src/kiem_thu.py"""
import sys

import numpy as np
import pandas as pd
from libpysal.weights import KNN
from scipy import stats

from core import COMMON, FACTORS, METHODS, block_folds, dataset, geodetector, kendall_w, lmg, load, r2, rank_all, sem_beta

sys.stdout.reconfigure(encoding="utf-8")
rng = np.random.default_rng(1)
X, _, xy, G = dataset(load(150))
i = rng.choice(len(X), 6000, replace=False)
X, xy = X.iloc[i], xy[i]
Z = stats.zscore(X.values)

y = Z @ rng.normal(size=Z.shape[1]) + rng.normal(size=len(Z))
part, total = lmg(X, y, G)
A = np.column_stack([np.ones(len(Z)), Z])
ols = r2(y, A @ np.linalg.lstsq(A, y, rcond=None)[0])
assert abs(part.sum() - ols) < 1e-9 and abs(total - ols) < 1e-9
print("LMG cộng đúng bằng R²:", round(part.sum(), 6), round(ols, 6))

fold, ids = block_folds(xy, 2000)
assert pd.Series(fold).groupby(ids).nunique().max() == 1
print("không khối nào nằm ở hai phần CV; số ô mỗi phần", np.bincount(fold))

w = KNN.from_array(xy, k=8); w.transform = "r"
u = rng.normal(size=len(Z)); e = u.copy()
for _ in range(60):
    e = u + 0.7 * w.sparse @ e
y2 = Z @ np.arange(1, 9) / 5 + e
b, lam = sem_beta(X, y2, xy)
true = np.linalg.lstsq(Z, y2 - e, rcond=None)[0] / y2.std()
print("lambda đặt 0,7 | ước lượng", round(lam, 3), "| lệch hệ số lớn nhất so với đáp án", round(np.abs(true - b.values).max(), 4))
assert abs(lam - 0.7) < 0.05 and np.abs(true - b.values).max() < 0.05

q = geodetector(X.iloc[:, :1], pd.Series(pd.qcut(X.iloc[:, 0].rank(), 6, labels=False).astype(float), X.index)).iloc[0]
assert q > 0.99
assert abs(kendall_w([[1, 2, 3, 4]] * 5) - 1) < 1e-9

imp, sign, fit = rank_all(X, rng.normal(size=len(X)), xy, G)
print("không có tín hiệu: R² theo khối", round(fit["r2_xgb_khoi"], 3), round(fit["r2_rf_khoi"], 3), "ngẫu nhiên", round(fit["r2_xgb_ngau_nhien"], 3))
assert fit["r2_xgb_khoi"] < 0.01
yt = -3 * Z[:, X.columns.get_loc("TREE_PCT")] + rng.normal(size=len(X))
imp, sign, fit = rank_all(X, yt, xy, G)
top = imp[COMMON].idxmax(axis=1)
print("chỉ cây có tác động (âm): đứng đầu theo", dict(top)); print("chiều", sign["TREE_PCT"].round(2).to_dict())
assert (top == "CAY").all() and (sign["TREE_PCT"].dropna() < 0).all() and list(imp.index) == METHODS
print("ĐẠT")
