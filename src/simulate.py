"""Phép thử có đáp án: đặt sẵn mức đóng góp của từng nhân tố trên biến thật của Hà Nội, xem phương pháp nào tìm lại đúng.

Chạy:  python src/simulate.py [số lần lặp, mặc định 50]
Đầu ra: reports/data/results/mo_phong.parquet (mỗi dòng: 1 lần × 1 phương pháp), mo_phong_tom_tat.csv
Đáp án: tầm quan trọng thật của nhân tố = độ lệch chuẩn của phần LST do nhân tố đó tạo ra.
"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import core
import numpy as np
import pandas as pd
from core import COMMON, FACTORS, METHODS, RES, dataset, load, rank_all
from scipy import stats
from scipy.spatial import cKDTree

CASES = list(product(["tuyen_tinh", "phi_tuyen"], ["that", "tach_roi"], ["doc_lap", "khong_gian"], [0.3, 0.7]))
N = 6000


def smooth_noise(xy, rng, reach=1500):
    """Nhiễu có tự tương quan: tổng các nguồn Gauss đặt ngẫu nhiên, tầm khoảng 1,5 km."""
    c = rng.uniform(xy.min(0) - 2000, xy.max(0) + 2000, (2500, 2))
    a, tree, out = rng.normal(size=len(c)), cKDTree(c), np.zeros(len(xy))
    for i, js in enumerate(tree.query_ball_point(xy, 3 * reach / 2)):
        out[i] = (a[js] * np.exp(-((c[js] - xy[i]) ** 2).sum(1) / (2 * (reach / 2) ** 2))).sum()
    return stats.zscore(out)


def one(args):
    case, rep = args
    shape, dep, noise, r2 = case
    rng = np.random.default_rng([rep, CASES.index(case)])
    X, _, xy, G = dataset(load(150))
    i = np.sort(rng.choice(len(X), N, replace=False))
    X, xy = X.iloc[i].reset_index(drop=True), xy[i]
    if dep == "tach_roi":  # xáo từng biến để không còn trùng thông tin
        X = X.apply(lambda c: rng.permutation(c.values))
    # đáp án: 7 mức đóng góp khác nhau, hai nhân tố bằng 0, gán ngẫu nhiên; dấu ngẫu nhiên
    size = pd.Series(rng.permutation([1.0, 0.75, 0.55, 0.4, 0.25, 0.0, 0.0]), COMMON)
    signal = np.zeros(N)
    for g, v in FACTORS.items():
        part = np.zeros(N)
        for c in v:
            z = stats.zscore(X[c].values)
            if shape == "phi_tuyen":
                z = stats.zscore(1 / (1 + np.exp(-3 * (z - rng.uniform(-0.5, 0.5)))))
            part += rng.choice([-1, 1]) * z
        signal += size[g] * stats.zscore(part)
    e = smooth_noise(xy, rng) * np.sqrt(.8) + rng.normal(size=N) * np.sqrt(.2) if noise == "khong_gian" else rng.normal(size=N)
    y = pd.Series(signal / signal.std() * np.sqrt(r2) + stats.zscore(e) * np.sqrt(1 - r2))
    imp, _, fit = rank_all(X, y, xy, G, 1500, random_cv=False)
    rows = []
    for m in METHODS:
        s = imp.loc[m, COMMON]
        rows.append({"hinh_dang": shape, "bien": dep, "nhieu": noise, "r2_dat": r2, "lan": rep, "phuong_phap": m, "dung_top1": s.idxmax() == size.idxmax(),
                     "tau": stats.kendalltau(s, size)[0], "gia_vao_top3": size[s.nlargest(3).index].eq(0).any(), "r2_xgb_khoi": fit["r2_xgb_khoi"],
                     "that_top1": size.idxmax(), "tim_top1": s.idxmax()})
    return rows


def main():
    n, t = int(sys.argv[1]) if len(sys.argv) > 1 else 50, time.time()
    with ProcessPoolExecutor(18) as ex:
        R = pd.DataFrame([r for rs in ex.map(one, product(CASES, range(n)), chunksize=2) for r in rs])
    R.to_parquet(RES / "mo_phong.parquet", index=False)
    T = R.groupby(["bien", "hinh_dang", "nhieu", "r2_dat", "phuong_phap"])[["dung_top1", "tau", "gia_vao_top3"]].mean().reset_index()
    T.to_csv(RES / "mo_phong_tom_tat.csv", index=False, encoding="utf-8-sig")
    print(round(time.time() - t), "giây,", n, "lần mỗi trường hợp")
    for k in ("dung_top1", "tau", "gia_vao_top3"):
        print("\n", k); print(R.pivot_table(index="phuong_phap", columns=["bien", "nhieu"], values=k, aggfunc="mean").loc[METHODS].round(2).to_string())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
