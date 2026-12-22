"""GWR tự viết (nhanh cho hơn 30.000 ô) và MGWR lưới 300 m.

Chạy:  python src/gwr.py test     so với gói mgwr trên mẫu nhỏ
       python src/gwr.py          GWR 90 m -> reports/data/results/gwr_90m.parquet, gwr_tom_tat.csv
       python src/gwr.py mgwr     MGWR 300 m -> reports/data/results/mgwr_300m.parquet, mgwr_bang_thong.csv
Nhân bisquare, băng thông thích nghi (k ô gần nhất). GWR 90 m chọn k theo CV có vùng đệm 500 m, vì AICc luôn chọn cửa sổ nhỏ nhất
khi phần dư tự tương quan (xem nhật ký NK-013); MGWR 300 m chọn theo AICc. Biến đã chuẩn hóa.
"""
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
from scipy import stats
from scipy.spatial import cKDTree

from core import RES, dataset, load

TOL = 1e-6  # chỉ số điều kiện 1.000


def fit(xy, X, y, k, tree=None, chunk=400, threads=16):
    """Trả về hệ số địa phương, đường chéo ma trận mũ, sai số chuẩn thô, số điều kiện địa phương."""
    A = np.column_stack([np.ones(len(X)), X])
    tree = tree or cKDTree(xy)
    n, p = A.shape

    def part(s):
        i = np.arange(s, min(s + chunk, n))
        dist, idx = tree.query(xy[i], k)
        w = (1 - (dist / (dist[:, -1:] * 1.0000001)) ** 2) ** 2
        Ai = A[idx]
        Aw = Ai * w[..., None]
        XtX = np.einsum("nkp,nkq->npq", Aw, Ai)
        sd = np.sqrt(np.maximum(np.einsum("nii->ni", XtX), 1e-12))
        ev, U = np.linalg.eigh(XtX / (sd[:, :, None] * sd[:, None, :]))
        # nghịch đảo giả: bỏ hướng gần suy biến (vùng mà một biến gần như không đổi, ví dụ không có nhà), hệ số tiến về 0
        good = ev > ev[:, -1:] * TOL
        inv = np.einsum("npk,nk,nqk->npq", U, np.where(good, 1 / np.where(good, ev, 1), 0), U) / (sd[:, :, None] * sd[:, None, :])
        b = np.einsum("npq,nkq,nk->np", inv, Aw, y[idx])
        h = np.einsum("np,npq,nq->n", A[i], inv, A[i])
        cov = np.einsum("npq,nkq,nkr,nrs->nps", inv, Aw, Aw, inv, optimize=True)
        return b, h, np.sqrt(np.einsum("nii->ni", cov)), np.sqrt(ev[:, -1] / np.maximum(ev[:, 0], 1e-12))

    with ThreadPoolExecutor(threads) as ex:
        parts = list(ex.map(part, range(0, n, chunk)))
    return tuple(np.concatenate(z) for z in zip(*parts))


def score(xy, X, y, k, tree=None, **kw):
    b, h, _, _ = fit(xy, X, y, k, tree, **kw)
    e = y - (np.column_stack([np.ones(len(X)), X]) * b).sum(1)
    n, tr = len(y), h.sum()
    return n * np.log((e**2).sum() / n) + n * np.log(2 * np.pi) + n * (n + tr) / (n - 2 - tr)


def buffer_cv(xy, X, y, k, buffer=500, sample=6000, chunk=300, threads=16):
    """R² dự đoán tại ô i khi bỏ mọi ô trong bán kính `buffer` quanh i. Kèm tỷ lệ ô có chỉ số điều kiện > 30 (không bỏ ô nào)."""
    A, tree = np.column_stack([np.ones(len(X)), X]), cKDTree(xy)
    ids = np.random.default_rng(0).choice(len(y), min(sample, len(y)), replace=False)
    near = tree.query_ball_point(xy[ids], buffer, return_length=True).max()

    def part(s):
        i = ids[s:s + chunk]
        dist, idx = tree.query(xy[i], k + near)
        out = dist > buffer
        rank = np.cumsum(out, 1)
        h = np.take_along_axis(dist, np.argmax(rank >= k, 1)[:, None], 1) * 1.0000001
        w = np.where(out & (dist < h), (1 - (dist / h) ** 2) ** 2, 0)
        Ai = A[idx]
        Aw = Ai * w[..., None]
        M = np.einsum("nkp,nkq->npq", Aw, Ai)
        sd = np.sqrt(np.maximum(np.einsum("nii->ni", M), 1e-12))
        ev, U = np.linalg.eigh(M / (sd[:, :, None] * sd[:, None, :]))
        good = ev > ev[:, -1:] * TOL
        inv = np.einsum("npk,nk,nqk->npq", U, np.where(good, 1 / np.where(good, ev, 1), 0), U) / (sd[:, :, None] * sd[:, None, :])
        return np.einsum("np,npq,nq->n", A[i], inv, np.einsum("nkq,nk->nq", Aw, y[idx]))

    with ThreadPoolExecutor(threads) as ex:
        p = np.concatenate(list(ex.map(part, range(0, len(ids), chunk))))
    t = y[ids]
    return 1 - ((t - p) ** 2).sum() / ((t - t.mean()) ** 2).sum()


def choose(xy, X, y, lo=60, hi=2000):
    """Tìm k tối ưu: lưới thô theo thang log rồi thu hẹp."""
    tree, seen = cKDTree(xy), {}
    grid = np.unique(np.geomspace(lo, min(hi, len(y) - 1), 10).astype(int))
    for _ in range(4):
        for k in grid:
            seen.setdefault(int(k), None)
            seen[int(k)] = seen[int(k)] or score(xy, X, y, int(k), tree)
        best, ks = min(seen, key=seen.get), sorted(seen)
        i = ks.index(best)
        grid = np.unique(np.linspace(ks[max(i - 1, 0)], ks[min(i + 1, len(ks) - 1)], 7).astype(int))
    return best, seen


def test():
    from mgwr.gwr import GWR
    from mgwr.sel_bw import Sel_BW
    X, y, xy, _ = dataset(load(300))
    i = np.random.default_rng(0).choice(len(y), 700, replace=False)
    Z, t, c = stats.zscore(X.values[i]), stats.zscore(y.values[i]), xy[i]
    ref = GWR(c, t[:, None], Z, 150).fit()
    b, h, se, _ = fit(c, Z, t, 150)
    print("sai khác hệ số lớn nhất", np.abs(ref.params - b).max(), "| vết ma trận mũ", ref.tr_S, h.sum(), "| AICc", ref.aicc, score(c, Z, t, 150))
    assert np.abs(ref.params - b).max() < 1e-6 and abs(ref.aicc - score(c, Z, t, 150)) < 1e-4
    bw = Sel_BW(c, t[:, None], Z).search()
    mine, _ = choose(c, Z, t, 40, 699)
    print("băng thông: mgwr", bw, "AICc", score(c, Z, t, int(bw)), "| tự viết", mine, "AICc", score(c, Z, t, mine))


def main(cell=90):
    t0 = time.time()
    X, y, xy, _ = dataset(load(cell))
    Z, t = stats.zscore(X.values), stats.zscore(y.values)
    ks = [60, 120, 250, 500, 1000, 2000, 3000, 4500, 6500]
    cv = pd.DataFrame([{"k": k, "r2_cv_dem_500m": buffer_cv(xy, Z, t, k), "aicc": score(xy, Z, t, k),
                        "dieu_kien_tren_30": (fit(xy, Z, t, k)[3] > 30).mean()} for k in ks])
    cv.to_csv(RES / "gwr_chon_bang_thong.csv", index=False, encoding="utf-8-sig")
    print(cv.round(3).to_string(index=False))
    k = int(cv.k[cv.r2_cv_dem_500m.idxmax()])
    b, h, se, cond = fit(xy, Z, t, k)
    e = t - (np.column_stack([np.ones(len(Z)), Z]) * b).sum(1)
    n, tr = len(t), h.sum()
    s = np.sqrt((e**2).sum() / (n - tr))
    p = Z.shape[1] + 1
    # hiệu chỉnh kiểm định bội theo da Silva và Fotheringham (2016): alpha = 0,05 / (số tham số hiệu dụng / p)
    crit = stats.t.ppf(1 - 0.05 / (tr / p) / 2, n - tr)
    out = pd.DataFrame({"x": xy[:, 0], "y": xy[:, 1], "dieu_kien": cond, "phan_du": e}, index=X.index)
    r2_ols = 1 - ((t - np.column_stack([np.ones(n), Z]) @ np.linalg.lstsq(np.column_stack([np.ones(n), Z]), t, rcond=None)[0]) ** 2).mean()
    rows = []
    for j, c in enumerate(X.columns, 1):
        sig = np.abs(b[:, j] / (se[:, j] * s)) > crit
        out[f"b_{c}"], out[f"yn_{c}"] = b[:, j], sig
        rows.append({"bien": c, "trung_vi": np.median(b[:, j]), "p10": np.quantile(b[:, j], .1), "p90": np.quantile(b[:, j], .9),
                     "duong_co_y_nghia": (sig & (b[:, j] > 0)).mean(), "am_co_y_nghia": (sig & (b[:, j] < 0)).mean()})
    out.to_parquet(RES / f"gwr_{cell}m.parquet")
    T = pd.DataFrame(rows).assign(k=k, n=n, r2_gwr=1 - (e**2).mean(), r2_ols=r2_ols, vet=tr, aicc=score(xy, Z, t, k),
                                  t_nguong=crit, ty_le_dieu_kien_tren_30=(cond > 30).mean())
    T.to_csv(RES / "gwr_tom_tat.csv", index=False, encoding="utf-8-sig")
    print(T.round(3).to_string(index=False), round(time.time() - t0), "giây")


def backfit(xy, X, y, lo=40, tol=1e-5, it=200):
    """MGWR bằng lặp lùi (Fotheringham và cộng sự 2017): mỗi biến một băng thông, chọn theo AICc của hồi quy một biến."""
    n = len(y)
    A = np.column_stack([np.ones(n), X])
    D = np.hypot(xy[:, :1] - xy[:, 0], xy[:, 1:] - xy[:, 1]).astype("float32")
    S = np.sort(D, 1)

    def weight(k):
        q = D / (S[:, [k - 1]] * 1.0000001)
        return np.where(q < 1, (1 - q**2) ** 2, 0).astype("float32")

    def uni(x, r, k):
        W = weight(k)
        den = W @ (x * x).astype("float32")
        b = (W @ (x * r).astype("float32")) / np.where(den > 1e-6, den, np.inf)
        h = (x * x / np.where(den > 1e-6, den, np.inf)).sum()
        e = r - x * b
        return b, n * np.log((e @ e) / n) + n * (n + h) / (n - 2 - h)

    def search(x, r, start=None):
        g = np.geomspace(lo, n, 8) if start is None else np.clip(start * np.array([.8, .93, 1, 1.08, 1.25]), lo, n)
        seen, g = {}, np.unique(g.astype(int))
        for _ in range(5 if start is None else 3):
            for k in g:
                if int(k) not in seen:
                    seen[int(k)] = uni(x, r, int(k))[1]
            ks = sorted(seen)
            i = ks.index(min(seen, key=seen.get))
            g = np.unique(np.linspace(ks[max(i - 1, 0)], ks[min(i + 1, len(ks) - 1)], 5).astype(int))
        return min(seen, key=seen.get)

    k0, _ = choose(xy, X, y, lo, n - 1)
    B = fit(xy, X, y, k0)[0]
    F, bw, same = A * B, [0] * A.shape[1], 0
    for step in range(it):
        old, prev = F.copy(), list(bw)
        for j in range(A.shape[1]):
            r = y - F.sum(1) + F[:, j]
            if same < 3 and step < 25:
                bw[j] = search(A[:, j], r, bw[j] or None)
            B[:, j] = uni(A[:, j], r, bw[j])[0]
            F[:, j] = A[:, j] * B[:, j]
        same = same + 1 if np.allclose(bw, prev, rtol=.02) else 0
        soc = np.sqrt(((F - old) ** 2).sum() / n / (F.sum(1) ** 2).sum())
        if soc < tol:
            break
    return B, bw, step + 1, 1 - ((y - F.sum(1)) ** 2).sum() / ((y - y.mean()) ** 2).sum()


def test_mgwr():
    import contextlib
    import io
    from mgwr.gwr import MGWR
    from mgwr.sel_bw import Sel_BW
    X, y, xy, _ = dataset(load(300))
    X = X[["TREE_PCT", "ISA_wc", "WATER_PCT"]]
    i = np.random.default_rng(0).choice(len(y), 400, replace=False)
    Z, t, c = stats.zscore(X.values[i]), stats.zscore(y.values[i]), xy[i]
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        sel = Sel_BW(c, t[:, None], Z, multi=True)
        sel.search(multi_bw_min=[40])
        m = MGWR(c, t[:, None], Z, sel).fit()
    B, bw, n, r = backfit(c, Z, t)
    print("MGWR băng thông: mgwr", sel.bw[0], "| tự viết", bw, "| R²", round(m.R2, 4), round(r, 4),
          "| tương quan hệ số", [round(np.corrcoef(m.params[:, j], B[:, j])[0, 1], 3) for j in range(4)],
          "| lệch trung bình", np.abs(m.params - B).mean(0).round(3))


def mgwr():
    X, y, xy, _ = dataset(load(300))
    B, bw, n, r = backfit(xy, stats.zscore(X.values), stats.zscore(y.values))
    names = ["hang_so", *X.columns]
    pd.DataFrame(np.column_stack([xy, B]), index=X.index, columns=["x", "y", *names]).to_parquet(RES / "mgwr_300m.parquet")
    T = pd.DataFrame({"bien": names, "bang_thong": bw, "trung_vi": np.median(B, 0), "p10": np.quantile(B, .1, 0),
                      "p90": np.quantile(B, .9, 0)}).assign(n=len(y), r2=r, so_vong=n)
    T.to_csv(RES / "mgwr_bang_thong.csv", index=False, encoding="utf-8-sig")
    print(T.round(3).to_string(index=False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {"test": test, "test_mgwr": test_mgwr, "mgwr": mgwr}.get(sys.argv[1] if len(sys.argv) > 1 else "", main)()
