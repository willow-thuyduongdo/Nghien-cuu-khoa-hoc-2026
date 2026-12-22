"""Tổng hợp đa vũ trụ theo mục 5 của docs/KE-HOACH-PHAN-TICH.md.

Chạy:  python src/mv_summary.py            (đọc các file da_vu_tru*.parquet)
       python src/mv_summary.py tam        (thử mã trên phần đã chạy xong)
Đầu ra (reports/data/results/): dvt_tan_suat.csv, dvt_doi_ket_luan.csv, dvt_phuong_sai.csv, dvt_chieu.csv, dvt_tom_tat.csv, dvt_theo_muc.csv, dvt_on_dinh.csv
"""
import sys
from itertools import combinations

import core
import numpy as np
import pandas as pd
from core import COMMON, METHODS, RES, kendall_w

DIMS = ["target", "cell", "water", "extent", "isa", "height", "variables", "phuong_phap"]
TIME = {"eco_chieu": "chieu", "eco_dem": "dem"}
MAIN = {"CAY": "TREE_PCT", "ISA": "ISA", "MATDO": "BLD_DEN", "CAO": "CAO_KHOI", "DUONG": "ROAD_PCT", "NUOC": "WATER_PCT", "CAUTRUC": "ED_BUILT"}


def level(p):
    return "vững" if p >= .9 else "khá vững" if p >= .75 else "mong manh" if p >= .5 else "không kết luận được"


def switches(d, R, top, dims):
    """Mỗi chiều: xác suất đổi nhân tố đứng đầu, đổi bộ ba đứng đầu, và khoảng cách Kendall khi chỉ thay chiều đó."""
    out, codes = [], {k: pd.factorize(d[k])[0] for k in dims}
    top3 = (R <= 3) @ (1 << np.arange(R.shape[1]))
    iu = np.array(list(combinations(range(R.shape[1]), 2)))
    order = np.sign(R[:, iu[:, 0]] - R[:, iu[:, 1]]).astype("int8")
    for k in dims:
        n = codes[k].max() + 1
        if n < 2:
            continue
        key = pd.factorize(pd.MultiIndex.from_arrays([codes[o] for o in dims if o != k]))[0]
        pos = np.full((key.max() + 1, n), -1)
        pos[key, codes[k]] = np.arange(len(d))
        acc = []
        for a, b in combinations(range(n), 2):
            i = pos[(pos[:, a] >= 0) & (pos[:, b] >= 0)]
            i, j = i[:, a], i[:, b]
            acc.append([(top[i] != top[j]).mean(), (top3[i] != top3[j]).mean(), (order[i] != order[j]).mean(), len(i)])
        acc = np.array(acc)
        out.append({"lua_chon": k, "so_muc": n, "doi_top1": acc[:, 0].mean(), "doi_top3": acc[:, 1].mean(), "ty_le_cap_dao_thu_tu": acc[:, 2].mean(), "so_cap": int(acc[:, 3].sum())})
    return pd.DataFrame(out)


def variance(d, R, dims):
    """Tỷ lệ phương sai thứ hạng: bậc một (riêng một chiều) và tổng (gồm mọi tương tác có chiều đó)."""
    rows = []
    for g, name in enumerate(COMMON):
        y = pd.Series(R[:, g].astype(float), d.index)
        v = y.var(ddof=0)
        for k in dims:
            if d[k].nunique() > 1 and v > 0:
                first = y.groupby(d[k]).mean().var(ddof=0) / v
                total = y.groupby([d[o] for o in dims if o != k]).var(ddof=0).mean() / v
                rows.append({"nhan_to": name, "lua_chon": k, "bac_mot": first, "tong": total, "phuong_sai_hang": v})
    return pd.DataFrame(rows)


BASE = {"target": "tb8", "cell": 90, "water": "bo50", "extent": "tat_ca", "isa": "wc", "height": "BLD_H", "variables": "A"}


def by_level(D):
    """Nhân tố nào đứng đầu khi cố định một mức của một lựa chọn."""
    D = D.assign(top=D[COMMON].idxmax(axis=1))
    out = [D.groupby(["thoi_diem", k]).top.value_counts(normalize=True).unstack(fill_value=0).reindex(columns=COMMON, fill_value=0).reset_index().rename(columns={k: "muc"}).assign(lua_chon=k) for k in DIMS]
    return pd.concat(out)


def stability(D):
    """RQ3: giữ phân tích chính, chỉ đổi ngày ảnh hoặc cỡ ô; Kendall's W cho từng phương pháp."""
    rows = []
    for k, levels in (("ngay_anh", core.GOOD_DAYS), ("them_2_ngay_bi_loai", ["tb8", "tb10"]), ("trung_binh_hay_trung_vi", ["tb8", "tv8"]), ("co_o", [90, 120, 150, 300])):
        dim = "cell" if k == "co_o" else "target"
        for m in METHODS:
            q = D[(D.phuong_phap == m) & D[dim].isin(levels)]
            for o, v in BASE.items():
                if o != dim:
                    q = q[q[o] == v]
            if len(q) > 1:
                top = q[COMMON].idxmax(axis=1)
                rows.append({"thay_doi": k, "phuong_phap": m, "so_muc": len(q), "kendall_w": kendall_w(q[COMMON].values), "hay_dung_dau": top.mode()[0], "ty_le": (top == top.mode()[0]).mean()})
    return pd.DataFrame(rows)


def main():
    if sys.argv[1:] == ["tam"]:
        P = [pd.read_pickle(f) for f in sorted((RES / "_dvt").glob("*.pkl"))]
        D, S, F = (pd.concat([p[j] for p in P], ignore_index=True) for j in range(3))
    else:
        D, S, F = (pd.read_parquet(RES / f"da_vu_tru{x}.parquet") for x in ("", "_chieu", "_do_khop"))
    D["thoi_diem"] = D.target.map(TIME).fillna("sang")
    print(len(F), "bộ,", len(D), "xếp hạng")
    freq, sw, va, su = [], [], [], []
    for t in ("sang", "chieu", "dem"):
        for scope, methods in (("tat_ca", METHODS), ("bo_don_bien", [m for m in METHODS if m not in ("spearman", "geodetector")])):
            d = D[(D.thoi_diem == t) & D.phuong_phap.isin(methods)].reset_index(drop=True)
            if d.empty:
                continue
            V = d[COMMON].values.astype(float)
            R = pd.DataFrame(-V).rank(axis=1, method="average").values
            top = V.argmax(1)
            for g, name in enumerate(COMMON):
                freq.append({"thoi_diem": t, "pham_vi": scope, "nhan_to": name, "top1": (top == g).mean(), "top3": (R[:, g] <= 3).mean(), "hang_tb": R[:, g].mean(),
                             "hang_p5": np.quantile(R[:, g], .05), "hang_p95": np.quantile(R[:, g], .95)})
            su.append({"thoi_diem": t, "pham_vi": scope, "so_xep_hang": len(d), "kendall_w": kendall_w(V), "nhan_to_hay_dung_dau": COMMON[np.bincount(top, minlength=7).argmax()],
                       "ty_le": np.bincount(top, minlength=7).max() / len(top), "bo_B_pho_dung_dau": (d[d.variables == "B"].PHO > d[d.variables == "B"][COMMON].max(axis=1)).mean()})
            if scope == "tat_ca":
                sw.append(switches(d, R, top, DIMS).assign(thoi_diem=t))
                va.append(variance(d, R, DIMS).assign(thoi_diem=t))
    # đổi thời điểm (sáng / chiều / đêm) khi mọi lựa chọn khác giữ nguyên: dùng trung bình 8 ngày cho buổi sáng
    d = D[D.target.isin(["tb8", "eco_chieu", "eco_dem"])].reset_index(drop=True)
    V = d[COMMON].values.astype(float)
    sw.append(switches(d, pd.DataFrame(-V).rank(axis=1).values, V.argmax(1), DIMS).query("lua_chon == 'target'").assign(lua_chon="thoi_diem_trong_ngay", thoi_diem="tat_ca"))
    freq, sw, va, su = pd.concat([pd.DataFrame(freq)]), pd.concat(sw), pd.concat(va), pd.DataFrame(su)
    freq["muc_top1"] = freq.top1.map(level)
    su["muc"] = su.ty_le.map(level)

    S["thoi_diem"] = S.target.map(TIME).fillna("sang")
    S["ISA"], S["CAO_KHOI"] = S["ISA"].astype(float), S["CAO_KHOI"].astype(float)
    sg = []
    for (t, m), q in S.groupby(["thoi_diem", "phuong_phap"]):
        for g, c in MAIN.items():
            v = q[c].dropna()
            sg.append({"thoi_diem": t, "phuong_phap": m, "nhan_to": g, "ty_le_duong": (v > 0).mean(), "trung_vi": v.median(), "so_bo": len(v)})
    sg = pd.DataFrame(sg)

    F["thoi_diem"] = F.target.map(TIME).fillna("sang")
    cv = F.dropna(subset=["r2_xgb_ngau_nhien"])
    print("chênh R² ngẫu nhiên − khối:", (cv.r2_xgb_ngau_nhien - cv.r2_xgb_khoi).groupby([cv.thoi_diem, cv.cell]).median().round(3).to_dict())
    print(F.groupby("thoi_diem")[["r2_ols", "r2_xgb_khoi", "r2_rf_khoi"]].median().round(3).to_string())
    print(F[F.target.isin(["tb8", "tb10"])].groupby("target").r2_xgb_khoi.median().round(3).to_dict())
    lv, st = by_level(D), stability(D)
    for n, x in (("theo_muc", lv), ("on_dinh", st), ("tan_suat", freq), ("doi_ket_luan", sw), ("phuong_sai", va), ("chieu", sg), ("tom_tat", su)):
        if True:  # bản "tam" cũng ghi file để thử dựng báo cáo; chạy lại bản đủ để ghi đè
            x.to_csv(RES / f"dvt_{n}.csv", index=False, encoding="utf-8-sig")
    print(lv.round(2).to_string(index=False)); print(st.round(3).to_string(index=False) if len(st) else "chưa đủ bộ để tính độ ổn định")
    print(su.round(3).to_string(index=False)); print(freq[freq.pham_vi == "tat_ca"].pivot(index="nhan_to", columns="thoi_diem", values=["top1", "top3"]).loc[COMMON].round(3).to_string())
    print(sw.round(3).to_string(index=False))
    print(va.groupby(["thoi_diem", "lua_chon"])[["bac_mot", "tong"]].mean().unstack(0).round(3).to_string())
    print(sg.pivot_table(index="nhan_to", columns=["thoi_diem", "phuong_phap"], values="ty_le_duong").loc[COMMON].round(2).to_string())
    print(pd.crosstab(D[D.thoi_diem == "sang"].phuong_phap, D[D.thoi_diem == "sang"][COMMON].idxmax(axis=1), normalize="index").loc[METHODS].round(2).to_string())
    print(pd.crosstab(D[D.thoi_diem == "dem"].phuong_phap, D[D.thoi_diem == "dem"][COMMON].idxmax(axis=1), normalize="index").loc[METHODS].round(2).to_string())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
