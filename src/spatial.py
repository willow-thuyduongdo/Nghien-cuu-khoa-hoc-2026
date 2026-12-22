"""Cấu trúc không gian của LST: Moran's I, Gi* (FDR), tầm tương quan của phần dư OLS -> cỡ khối CV.

Chạy:  python src/spatial.py
Đầu ra (reports/data/results/): moran.csv, tuong_quan_theo_khoang_cach.csv, co_khoi.csv, gi_sao.parquet
"""
import sys

import numpy as np
import pandas as pd
from esda import G_Local, Moran
from libpysal.weights import KNN
from scipy import stats

from core import RES, dataset, load

SIZES = [1000, 1500, 2000, 3000, 4000, 5000]


def correlogram(z, xy, edges, pairs=3_000_000, seed=0):
    """Moran's I theo lớp khoảng cách, ước lượng từ cặp ô lấy ngẫu nhiên."""
    rng = np.random.default_rng(seed)
    i, j = rng.integers(0, len(z), (2, pairs))
    # thêm cặp gần nhau để các lớp ngắn đủ mẫu
    order = np.lexsort((xy[:, 1], xy[:, 0] // 500))
    a = rng.integers(0, len(z) - 60, pairs)
    i, j = np.r_[i, order[a]], np.r_[j, order[a + rng.integers(1, 60, pairs)]]
    keep = i != j
    i, j = i[keep], j[keep]
    d = np.hypot(*(xy[i] - xy[j]).T)
    b = np.digitize(d, edges) - 1
    z = (z - z.mean()) / z.std()
    return pd.DataFrame({"tu": edges[:-1], "den": edges[1:], "I": [(z[i] * z[j])[b == k].mean() for k in range(len(edges) - 1)],
                         "so_cap": [(b == k).sum() for k in range(len(edges) - 1)]})


def fdr(p, alpha=0.05):
    o = np.sort(p)
    ok = o <= alpha * np.arange(1, len(p) + 1) / len(p)
    return p <= (o[ok].max() if ok.any() else -1)


def main():
    d = load(90)
    X, y, xy, _ = dataset(d)
    A = np.column_stack([np.ones(len(X)), stats.zscore(X.values)])
    e = y.values - A @ np.linalg.lstsq(A, y.values, rcond=None)[0]
    w = KNN.from_array(xy, k=8)
    w.transform = "r"
    rng = np.random.default_rng(2026)
    rows = []
    for name, v in {"LST_ANOM": y.values, "phan_du_OLS": e, "LST_xao_tron": rng.permutation(y.values)}.items():
        m = Moran(v, w, permutations=199)
        rows.append({"chuoi": name, "I": m.I, "ky_vong": m.EI, "p_hoan_vi": m.p_sim, "n": len(v)})
    M = pd.DataFrame(rows)
    M.to_csv(RES / "moran.csv", index=False, encoding="utf-8-sig")
    print(M.round(4).to_string(index=False))

    edges = np.array([0, 250, 500, 750, 1000, 1500, 2000, 2500, 3000, 4000, 5000, 7000, 10000])
    C = pd.concat([correlogram(y.values, xy, edges).assign(chuoi="LST_ANOM"), correlogram(e, xy, edges).assign(chuoi="phan_du_OLS")])
    C.to_csv(RES / "tuong_quan_theo_khoang_cach.csv", index=False, encoding="utf-8-sig")
    r = C[C.chuoi == "phan_du_OLS"]
    print(C.pivot(index="den", columns="chuoi", values="I").round(3).to_string())
    reach = r.loc[r.I < 0.1, "tu"].min()
    size = next((s for s in SIZES if s >= reach), SIZES[-1])
    pd.DataFrame([{"tam_tuong_quan_m": reach, "co_khoi_m": size}]).to_csv(RES / "co_khoi.csv", index=False)
    print("tầm tương quan phần dư", reach, "m -> cỡ khối CV", size, "m")

    w2 = KNN.from_array(xy, k=8)
    g = G_Local(y.values, w2, transform="B", star=True, permutations=0)
    sig = fdr(2 * stats.norm.sf(np.abs(g.Zs)))
    out = d.loc[y.index, ["cell_id", "x", "y", "vanh_dai", "quan", "phuong"]].assign(LST_ANOM=y, z=g.Zs, cum=np.where(sig, np.sign(g.Zs), 0).astype(int))
    out.to_parquet(RES / "gi_sao.parquet", index=False)
    print("tỷ lệ cụm (lạnh / không / nóng):", out.cum.value_counts(normalize=True).sort_index().round(3).to_dict())
    print(out.groupby("quan").cum.agg(so_o="size", nong=lambda s: (s == 1).mean(), lanh=lambda s: (s == -1).mean()).sort_values("nong", ascending=False).round(2).to_string())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
