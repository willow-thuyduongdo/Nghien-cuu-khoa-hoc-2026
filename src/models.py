"""Phân tích chính (RQ1, RQ2, RQ5): xếp hạng nhân tố, bootstrap theo khối, đường đáp ứng, SHAP theo khu vực, ngày/đêm.

Chạy:  python src/models.py            (khoảng 1-2 phút, dùng nhiều tiến trình)
Đầu ra ở reports/data/results/: chinh_xep_hang.csv, chinh_do_khop.csv, chinh_bootstrap.csv, chinh_ols.csv, vif.csv,
shap_90m.parquet, duong_dap_ung.csv, tuong_tac.csv, shap_theo_khu_vuc.csv, ngay_dem.csv, sieu_tham_so.csv
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import core  # đặt số luồng trước khi nạp numpy
import numpy as np
import pandas as pd
import xgboost as xgb
from core import COMMON, RES, XGB, block_folds, dataset, load, r2, rank_all, shap_groups
from scipy import stats

BLOCK = int(pd.read_csv(RES / "co_khoi.csv").co_khoi_m[0])
save = lambda t, name, index=False: t.to_csv(RES / f"{name}.csv", index=index, encoding="utf-8-sig")


def boot(seed, target="tb8"):
    X, y, xy, G = dataset(load(90), target)
    _, ids = block_folds(xy, BLOCK)
    u = np.unique(ids)
    rng = np.random.default_rng(seed)
    where = pd.Series(np.arange(len(ids))).groupby(ids).indices
    i = np.concatenate([where[b] for b in rng.choice(u, len(u))])
    m = xgb.XGBRegressor(**{**XGB, "random_state": seed}).fit(X.iloc[i], y.iloc[i])
    Xi = X.iloc[i].reset_index(drop=True)
    imp, sign, _, _ = shap_groups(m, Xi, G, seed=seed)
    return {"lan": seed, "dich": target, **imp, **{f"chieu_{c}": s for c, s in sign.items()}}


def full_rank(target, variables="A"):
    X, y, xy, G = dataset(load(90), target, variables=variables)
    imp, sign, fit = rank_all(X, y, xy, G, BLOCK)
    return target, variables, imp, sign, fit


def curves(target):
    """SHAP trung bình theo 20 khoảng của từng biến (đường đáp ứng), tính trên mọi ô."""
    X, y, _, G = dataset(load(90), target)
    m = xgb.XGBRegressor(**XGB).fit(X, y)
    _, _, c, S = shap_groups(m, X, G, n=len(X))
    rows = []
    for v in X:
        b = pd.qcut(S[v].rank(method="first"), 20, labels=False)
        t = pd.DataFrame({"x": S[v], "shap": c[v], "b": b}).groupby("b").agg(x=("x", "mean"), shap=("shap", "mean"), p10=("shap", lambda s: s.quantile(.1)), p90=("shap", lambda s: s.quantile(.9)))
        rows.append(t.assign(bien=v, dich=target))
    out = None
    if target == "tb8":
        out = pd.DataFrame({g: c[v].sum(axis=1) for g, v in G.items()}).sort_index()
        S2 = X.sample(3000, random_state=0)
        I = np.abs(m.get_booster().predict(xgb.DMatrix(S2), pred_interactions=True)[:, :-1, :-1]).mean(0) * 2
        k = [(X.columns[i], X.columns[j], I[i, j]) for i in range(I.shape[0]) for j in range(i)]
        inter = pd.DataFrame(k, columns=["bien_1", "bien_2", "do_manh"]).sort_values("do_manh", ascending=False)
        inter["main_max"] = np.diag(I).max() / 2
        save(inter, "tuong_tac")
    return target, pd.concat(rows), out


def tune(kw):
    X, y, xy, G = dataset(load(90))
    fold, _ = block_folds(xy, BLOCK)
    p, par = np.zeros(len(y)), {**XGB, **kw}
    for f in range(5):
        p[fold == f] = xgb.XGBRegressor(**par).fit(X[fold != f], y[fold != f]).predict(X[fold == f])
    imp = shap_groups(xgb.XGBRegressor(**par).fit(X, y), X, G)[0]
    return {**kw, "r2_khoi": r2(y.values, p), "thu_tu": " > ".join(imp.sort_values(ascending=False).index)}


def ols_table():
    from analysis import ols, vif
    X, y, _, _ = dataset(load(90))
    coef, fit = ols(y, X)
    save(coef.rename_axis("bien").reset_index().assign(**fit), "chinh_ols")
    XB = dataset(load(90), variables="B")[0]
    save(pd.concat([vif(X).rename("VIF_A"), vif(XB).rename("VIF_B")], axis=1).rename_axis("bien").reset_index(), "vif")
    print(coef.round(3).to_string(), "\n", {k: round(v, 3) for k, v in fit.items()})


def main():
    ols_table()
    grid = [{}, {"max_depth": 3}, {"max_depth": 8}, {"learning_rate": .03, "n_estimators": 600}, {"min_child_weight": 50}, {"min_child_weight": 1},
            {"n_estimators": 100}, {"n_estimators": 800}]
    with ProcessPoolExecutor(18) as ex:
        fr = [ex.submit(full_rank, t, v) for t in ("tb8", "eco_chieu", "eco_dem") for v in "AB"]
        cu = [ex.submit(curves, t) for t in ("tb8", "eco_chieu", "eco_dem")]
        tu = [ex.submit(tune, g) for g in grid]
        bo = [ex.submit(boot, s, t) for t, n in (("tb8", 200), ("eco_dem", 100), ("eco_chieu", 100)) for s in range(n)]
        R = [f.result() for f in fr]
        C = [f.result() for f in cu]
        save(pd.DataFrame([f.result() for f in tu]), "sieu_tham_so")
        B = pd.DataFrame([f.result() for f in bo])
    rank = pd.concat([i.rename_axis("phuong_phap").reset_index().assign(dich=t, bo_bien=v) for t, v, i, _, _ in R])
    signs = pd.concat([s.rename_axis("phuong_phap").reset_index().assign(dich=t, bo_bien=v) for t, v, _, s, _ in R])
    save(rank, "chinh_xep_hang"); save(signs, "chinh_chieu"); save(B, "chinh_bootstrap")
    save(pd.DataFrame([{"dich": t, "bo_bien": v, **f} for t, v, _, _, f in R]), "chinh_do_khop")
    save(pd.concat([c for _, c, _ in C]), "duong_dap_ung")
    S = next(o for _, _, o in C if o is not None)
    d = load(90).loc[S.index]
    S = pd.concat([d[["cell_id", "x", "y", "vanh_dai", "quan", "phuong", "loi"]], S], axis=1)
    S.to_parquet(RES / "shap_90m.parquet", index=False)
    z = pd.concat([S.groupby(k)[COMMON].agg(lambda s: s.abs().mean()).assign(cap=k, so_o=S.groupby(k).size()).rename_axis("ten").reset_index()
                   for k in ("vanh_dai", "quan", "loi")])
    save(z, "shap_theo_khu_vuc")

    A = rank[rank.bo_bien == "A"]
    print(pd.DataFrame([{"dich": t, "bo": v, **f} for t, v, _, _, f in R]).round(3).to_string(index=False))
    for t in ("tb8", "eco_chieu", "eco_dem"):
        print("\n", t); print(A[A.dich == t].set_index("phuong_phap")[COMMON].rank(axis=1, ascending=False).astype(int).to_string())
        b = B[B.dich == t]
        share = b[COMMON].div(b[COMMON].sum(axis=1), axis=0)
        print("tỷ trọng SHAP, KTC 95%:", {g: tuple(share[g].quantile([.025, .5, .975]).round(3)) for g in COMMON})
        print("đứng đầu:", b[COMMON].idxmax(axis=1).value_counts(normalize=True).to_dict())
        print("chiều:", signs[(signs.dich == t) & (signs.bo_bien == "A")].set_index("phuong_phap").drop(columns=["dich", "bo_bien"]).round(2).to_string())
    print(pd.read_csv(RES / "sieu_tham_so.csv").to_string())
    print(pd.read_csv(RES / "tuong_tac.csv").head(6).to_string())
    print(z.round(2).to_string())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
