"""Hình cho báo cáo, slide, poster -> reports/figures/bao-cao/*.png. Mọi số lấy từ reports/data/results/.

Chạy:  python src/report_figures.py [tên hình ...]     (không ghi tên = vẽ tất cả)
"""
import sys

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from matplotlib.patches import Patch

from core import COMMON, NAMES, PROC, RES, ROOT, load

OUT = ROOT / "reports/figures/bao-cao"
INK, INK2, GRID, AXIS, BLUE, ORANGE, GREY = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#257de0", "#f47230", "#c2c2c2"
SEQ = LinearSegmentedColormap.from_list("xanh", ["#f3f8fe", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
DIV = LinearSegmentedColormap.from_list("phan_ky", ["#0e3d7e", "#338ced", "#9dc8f7", "#efefef", "#f5a3a0", "#dc3c3d", "#7f1416"])
METHOD = {"spearman": "Tương quan Spearman", "ols_beta": "Hệ số OLS", "lmg": "Phân rã R² (LMG)", "sem_beta": "Mô hình sai số không gian", "geodetector": "GeoDetector",
          "xgb_shap": "XGBoost SHAP", "xgb_perm": "XGBoost hoán vị", "xgb_gain": "XGBoost gain", "rf_perm": "Rừng ngẫu nhiên hoán vị", "rf_mdi": "Rừng ngẫu nhiên MDI"}
TIMES = {"tb8": "Buổi sáng", "eco_chieu": "Buổi chiều", "eco_dem": "Tối và đêm"}
CHOICE = {"target": "Ngày ảnh", "cell": "Cỡ ô", "water": "Xử lý mặt nước", "extent": "Khu vực", "isa": "Nguồn bề mặt không thấm", "height": "Nguồn chiều cao",
          "variables": "Thêm chỉ số phổ", "phuong_phap": "Cách đo tầm quan trọng", "thoi_diem_trong_ngay": "Sáng, chiều hay đêm"}
plt.rcParams.update({"font.family": "Arial", "font.size": 9, "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK, "axes.edgecolor": AXIS,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left", "legend.frameon": False,
                     "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": .8, "figure.dpi": 100, "savefig.dpi": 220, "ytick.major.size": 0, "xtick.major.size": 0})


def vn(v, n=1):
    return f"{v:.{n}f}".replace(".", ",").replace("-", "−")


def pct(v, n=0):
    return vn(100 * v, n) + "%"


def raster(ax, x, y, v, **k):
    c = 90
    i, j = np.round((x - x.min()) / c).astype(int), np.round((y - y.min()) / c).astype(int)
    a = np.full((j.max() + 1, i.max() + 1), np.nan)
    a[j, i] = v
    ax.set_facecolor("white")
    m = ax.imshow(a, origin="lower", extent=[x.min() - 45, x.max() + 45, y.min() - 45, y.max() + 45], interpolation="nearest", **k)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    return m


def rings(ax, label=True):
    z = gpd.read_parquet(ROOT / "reports/data/raw/zones/zones.parquet")
    b = gpd.read_file(PROC / "boundary/vanh_dai_3_inside.gpkg").to_crs(3405)
    b.boundary.plot(ax=ax, color=INK, lw=.9)
    gpd.clip(z[(z.loai == "vanh_dai")].set_crs(3405, allow_override=True), b).boundary.plot(ax=ax, color=INK, lw=.6)
    ax.set_axis_off()


def scale(ax, x, y):
    """Thước 5 km và mũi tên hướng bắc; (x, y) là góc dưới phải của bản đồ."""
    ax.plot([x - 5000, x], [y, y], color=INK, lw=2, solid_capstyle="butt"); ax.text(x - 2500, y + 200, "5 km", ha="center", va="bottom", fontsize=8)
    ax.annotate("", (x - 2500, y + 3600), (x - 2500, y + 1700), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2)); ax.text(x - 2500, y + 3700, "B", ha="center", va="bottom", fontsize=8)


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight", facecolor="white", pad_inches=.06)
    plt.close(fig)
    print("Đã lưu", name)


def ban_do_nong():
    d = pd.read_parquet(RES / "gi_sao.parquet")
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 4.1), layout="constrained")
    m = raster(ax[0], d.x, d.y, d.LST_ANOM, cmap=DIV, vmin=-8, vmax=8)
    fig.colorbar(m, ax=ax[0], orientation="horizontal", shrink=.75, pad=.02, extend="both", label="Chênh lệch với trung vị khu vực (°C)").outline.set_visible(False)
    ax[0].set_title("a) Bề mặt nóng, mát buổi sáng")
    code = np.sign(d.cum) if pd.api.types.is_numeric_dtype(d.cum) else d.cum.map(lambda s: 1 if "nong" in s or "nóng" in s else -1 if "lanh" in s or "lạnh" in s else 0)
    raster(ax[1], d.x, d.y, code.astype(float), cmap=ListedColormap(["#338ced", "#efefef", "#dc3c3d"]), vmin=-1, vmax=1)
    ax[1].set_title("b) Cụm nóng, cụm mát (Gi*)")
    ax[1].legend(handles=[Patch(color="#dc3c3d", label=f"Cụm nóng, {pct((code > 0).mean())} số ô"), Patch(color="#338ced", label=f"Cụm mát, {pct((code < 0).mean())}"), Patch(color="#efefef", label="Không rõ")],
                 loc="upper center", bbox_to_anchor=(.5, 0), ncol=3, fontsize=7.5, handlelength=1, columnspacing=1)
    for a in ax:
        rings(a)
    scale(ax[0], d.x.max(), d.y.min() + 200)
    save(fig, "ban_do_nong")


def ban_do_don():
    d = pd.read_parquet(RES / "gi_sao.parquet")
    fig, ax = plt.subplots(figsize=(3.7, 5), layout="constrained")
    m = raster(ax, d.x, d.y, d.LST_ANOM, cmap=DIV, vmin=-8, vmax=8)
    fig.colorbar(m, ax=ax, orientation="horizontal", shrink=.85, pad=.02, extend="both", label="Chênh lệch với trung vị khu vực (°C)").outline.set_visible(False)
    rings(ax); scale(ax, d.x.max(), d.y.min() + 200)
    save(fig, "ban_do_don")


def dong_gop():
    b = pd.read_csv(RES / "chinh_bootstrap.csv")
    fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.7), sharey=True, sharex=True, layout="constrained")
    fit = pd.read_csv(RES / "chinh_do_khop.csv").query("bo_bien == 'A'").set_index("dich").r2_xgb_khoi
    for a, (t, name) in zip(ax, TIMES.items()):
        s = b[b.dich == t][COMMON]
        s = s.div(s.sum(axis=1), axis=0)
        q = s.quantile([.025, .5, .975])
        yy = np.arange(7)[::-1]
        top = q.loc[.5].idxmax()
        a.barh(yy, q.loc[.5], .55, color=[BLUE if c == top else "#9dc8f7" for c in COMMON])
        a.hlines(yy, q.loc[.025], q.loc[.975], color=INK, lw=1)
        for y0, c in zip(yy, COMMON):
            a.text(q.loc[.975, c] + .015, y0, pct(q.loc[.5, c]), va="center", fontsize=8)
        a.set_yticks(yy, [NAMES[c] for c in COMMON]); a.set_title(name)
        a.text(0, -.24, f"R² kiểm định theo khối: {vn(fit[t], 2)}", transform=a.transAxes, fontsize=8, color=INK2)
        a.xaxis.grid(True); a.set_xlim(0, .72); a.set_xticks([0, .2, .4, .6], ["0%", "20%", "40%", "60%"]); a.spines["left"].set_color(AXIS); a.spines["bottom"].set_visible(False)
    save(fig, "dong_gop")


def heat(ax, V, rows, cols, fmt="{:.0f}", vmin=1, vmax=7, cmap=None):
    cmap = cmap or SEQ.reversed()
    ax.imshow(V, cmap=cmap, vmin=vmin, vmax=vmax, aspect="auto")
    for i in range(V.shape[0]):
        for j in range(V.shape[1]):
            if np.isfinite(V[i, j]):
                r = cmap((V[i, j] - vmin) / (vmax - vmin))
                ax.text(j, i, fmt.format(V[i, j]), ha="center", va="center", color="white" if .3 * r[0] + .59 * r[1] + .11 * r[2] < .58 else INK, fontsize=8.5)
    ax.set_xticks(range(len(cols)), cols); ax.set_yticks(range(len(rows)), rows); ax.xaxis.tick_top(); ax.tick_params(colors=INK)
    ax.set_xticks(np.arange(-.5, len(cols)), minor=True); ax.set_yticks(np.arange(-.5, len(rows)), minor=True); ax.grid(which="minor", color="white", lw=2); ax.tick_params(which="minor", length=0)
    for s in ax.spines.values():
        s.set_visible(False)


SHORT = {"CAY": "Cây", "ISA": "Không\nthấm", "MATDO": "Mật độ\nxây dựng", "CAO": "Chiều\ncao", "DUONG": "Đường", "NUOC": "Nước", "CAUTRUC": "Phân\nmảnh"}


def hang_phuong_phap():
    d = pd.read_csv(RES / "chinh_xep_hang.csv").query("bo_bien == 'A'")
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.5), sharey=True, layout="constrained")
    for a, t in zip(ax, ("tb8", "eco_dem")):
        s = d[d.dich == t].set_index("phuong_phap").loc[list(METHOD), COMMON]
        heat(a, s.rank(axis=1, ascending=False).values, list(METHOD.values()), [SHORT[c] for c in COMMON])
        a.tick_params(axis="x", labelsize=7.5); a.set_title(TIMES[t], pad=6)
    save(fig, "hang_phuong_phap")


def dap_ung():
    d = pd.read_csv(RES / "duong_dap_ung.csv")
    fig, ax = plt.subplots(1, 4, figsize=(7.2, 2.3), sharey=True, layout="constrained")
    for a, (c, n) in zip(ax, {"ISA_wc": "Bề mặt không thấm", "BLD_DEN": "Mật độ xây dựng", "TREE_PCT": "Cây xanh", "WATER_PCT": "Mặt nước"}.items()):
        q = d[(d.bien == c) & (d.dich == "tb8")].sort_values("x").groupby("x", as_index=False)[["shap", "p10", "p90"]].mean()
        a.fill_between(q.x * 100, q.p10, q.p90, color=BLUE, alpha=.13, lw=0); a.plot(q.x * 100, q.shap, color=BLUE, lw=2)
        a.axhline(0, color=AXIS, lw=1); a.set_title(n, fontsize=9); a.set_xlabel("% diện tích ô", fontsize=8); a.yaxis.grid(True); a.spines["left"].set_visible(False)
    ax[0].set_ylabel("Phần cộng vào LST (°C)")
    save(fig, "dap_ung")


def ban_do_gwr():
    g = pd.read_parquet(RES / "gwr_90m.parquet")
    fig, ax = plt.subplots(1, 3, figsize=(7.2, 3.3), layout="constrained")
    for a, (c, n) in zip(ax, {"ISA_wc": "Bề mặt không thấm", "BLD_DEN": "Mật độ xây dựng", "BLD_H": "Chiều cao nhà"}.items()):
        v = g["b_" + c].where(g["yn_" + c].astype(bool))
        raster(a, g.x, g.y, np.where(v.isna(), 0, np.nan), cmap=ListedColormap(["#d9d9d9"]))
        m = raster(a, g.x, g.y, v, cmap=DIV, vmin=-.8, vmax=.8)
        a.set_title(f"{n}", fontsize=9.5); rings(a)
    fig.colorbar(m, ax=ax, orientation="horizontal", shrink=.5, pad=.02, extend="both", label="Hệ số GWR chuẩn hóa (xám: không có ý nghĩa thống kê)", format=lambda v, _: vn(v)).outline.set_visible(False)
    save(fig, "ban_do_gwr")


def thay_the():
    d = pd.read_csv(RES / "thay_the_lop_phu.csv").query("dich == 'tb8' and khu_vuc == 'tat_ca'")
    names = {"WATER_PCT": "Mặt nước", "CROP_PCT": "Ruộng, vườn", "TREE_PCT": "Cây", "GRASS_PCT": "Cỏ", "BARE_PCT": "Đất trống"}
    fig, a = plt.subplots(figsize=(6.2, 2.6), layout="constrained")
    for k, (m, c, l) in enumerate((("chi_lop_phu", BLUE, "Chỉ xét lớp phủ"), ("giu_nguyen_nha_duong", ORANGE, "Giữ nguyên nhà và đường"))):
        q = d[d.mo_hinh == m].set_index("thay_bang").loc[list(names)]
        y = np.arange(5)[::-1] + (.16 if k == 0 else -.16)
        a.hlines(y, q.thap, q.cao, color=c, lw=2); a.plot(q.doi_LST_moi_10_diem, y, "o", color=c, ms=7, mec="white", mew=1.3, label=l)
        for v, yy in zip(q.doi_LST_moi_10_diem, y):
            a.text(.03, yy, vn(v, 2), va="center", fontsize=8, color=INK)
    a.axvline(0, color=AXIS, lw=1); a.set_yticks(np.arange(5)[::-1], names.values()); a.set_xlim(-1.65, .25); a.set_xticks([-1.5, -1, -.5, 0], ["−1,5", "−1,0", "−0,5", "0"])
    a.set_xlabel("Chênh lệch LST (°C) khi 10% diện tích ô là lớp phủ này thay cho bề mặt không thấm"); a.xaxis.grid(True); a.spines["left"].set_visible(False); a.spines["bottom"].set_visible(False)
    a.legend(loc="upper center", bbox_to_anchor=(.4, 1.16), ncol=2, fontsize=8.5)
    save(fig, "thay_the")


def mo_phong():
    d = pd.read_csv(RES / "mo_phong_tom_tat.csv")
    q = d.groupby(["phuong_phap", "bien"]).dung_top1.mean().unstack()
    real = [c for c in q if c != "tach_roi"][0]
    q = q.sort_values(real)
    fig, a = plt.subplots(figsize=(6.4, 3.3), layout="constrained")
    y = np.arange(len(q))
    a.hlines(y, q[real], q.tach_roi, color=AXIS, lw=2)
    a.plot(q.tach_roi, y, "o", color=ORANGE, ms=8, mec="white", mew=1.3, label="Các biến tách rời nhau"); a.plot(q[real], y, "o", color=BLUE, ms=8, mec="white", mew=1.3, label="Các biến trùng nhau như ở Hà Nội")
    for yy, v in zip(y, q[real]):
        a.text(v - .02, yy, pct(v), ha="right", va="center", fontsize=8.5)
    a.set_yticks(y, [METHOD[m] for m in q.index]); a.set_xlim(.35, 1.02); a.set_xticks([.4, .6, .8, 1], ["40%", "60%", "80%", "100%"]); a.xaxis.grid(True)
    a.set_xlabel("Tỷ lệ lần thử tìm đúng nhân tố mạnh nhất"); a.legend(loc="upper center", bbox_to_anchor=(.42, 1.13), ncol=2, fontsize=8.5); a.spines["left"].set_visible(False); a.spines["bottom"].set_visible(False)
    save(fig, "mo_phong")


def da_vu_tru():
    f = pd.read_csv(RES / "dvt_tan_suat.csv").query("pham_vi == 'tat_ca'")
    fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.8), sharey=True, layout="constrained")
    y = np.arange(7)[::-1]
    for a, (t, n) in zip(ax, (("sang", "Buổi sáng"), ("chieu", "Buổi chiều"), ("dem", "Tối và đêm"))):
        q = f[f.thoi_diem == t].set_index("nhan_to").loc[COMMON]
        a.barh(y, q.top3, .55, color="#cce3fd", label="Vào nhóm 3 đứng đầu"); a.barh(y, q.top1, .55, color=BLUE, label="Đứng đầu")
        for yy, v, w in zip(y, q.top1, q.top3):
            if v >= .005:
                a.text(max(v, w) + .02, yy, pct(v), va="center", fontsize=8)
        a.set_yticks(y, [NAMES[c] for c in COMMON]); a.set_title(n); a.set_xlim(0, 1.2); a.set_xticks([0, .5, 1], ["0%", "50%", "100%"]); a.xaxis.grid(True); a.spines["bottom"].set_visible(False)
    h, l = ax[0].get_legend_handles_labels()
    fig.legend(h[::-1], [l[1] + " (số ghi cạnh cột)", l[0]], loc="outside lower center", ncol=2, fontsize=8.5)
    save(fig, "da_vu_tru")


def doi_ket_luan():
    d = pd.read_csv(RES / "dvt_doi_ket_luan.csv")
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.8), sharey=True, layout="constrained")
    m = d[d.thoi_diem == "sang"].set_index("lua_chon").doi_top1.sort_values()
    e = d[d.thoi_diem == "dem"].set_index("lua_chon").doi_top1
    for a, s, n in ((ax[0], m, "Buổi sáng"), (ax[1], e.reindex(m.index), "Tối và đêm")):
        y = np.arange(len(m))
        a.barh(y, s.fillna(0), .55, color=BLUE)
        for yy, v in zip(y, s):
            a.text((0 if np.isnan(v) else v) + .012, yy, "chỉ có một mức" if np.isnan(v) else pct(v), va="center", fontsize=8.5, color=INK2 if np.isnan(v) else INK)
        a.set_yticks(y, [CHOICE[i] for i in m.index]); a.set_title(n); a.xaxis.grid(True); a.set_xlim(0, max(m.max(), e.max()) * 1.2); a.xaxis.set_major_formatter(lambda v, _: pct(v)); a.spines["bottom"].set_visible(False)
    fig.supxlabel("Xác suất đổi nhân tố đứng đầu khi chỉ thay một lựa chọn", fontsize=9, color=INK2)
    save(fig, "doi_ket_luan")


def thanh_pho():
    d = pd.read_csv(RES / "thanh_pho_xep_hang.csv"); n = pd.read_csv(RES / "bao_nhieu_ngay.csv")
    cols = [c for c in COMMON if c in d]
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.7), width_ratios=[1.35, 1], layout="constrained")
    s = d[d.phuong_phap == "xgb_shap"].set_index("thanh_pho").loc[["Hà Nội", "TP.HCM", "Đà Nẵng", "Huế"], cols + ["so_ngay"]]
    heat(ax[0], s[cols].rank(axis=1, ascending=False).values, [f"{i} ({int(k)} ngày)" for i, k in s.so_ngay.items()], [SHORT[c] for c in cols], vmax=6)
    ax[0].tick_params(axis="x", labelsize=8); ax[0].set_title("a) Thứ hạng nhân tố (SHAP, buổi sáng)", pad=8)
    for c, (t, q) in zip((BLUE, ORANGE), n.groupby("thanh_pho", sort=False)):
        ax[1].plot(q.so_ngay, q.dung_ca_top3, "-o", color=c, lw=2, ms=6, mec="white", mew=1.2, label=t)
    ax[1].legend(loc="lower right", fontsize=8.5)
    ax[1].set_title("b) Khớp nhóm 3 nhân tố đứng đầu"); ax[1].set_ylim(.4, 1.04); ax[1].set_yticks([.4, .6, .8, 1], ["40%", "60%", "80%", "100%"]); ax[1].yaxis.grid(True); ax[1].set_xticks([1, 3, 5, 8, 12]); ax[1].set_xlabel("Số ngày ảnh được dùng"); ax[1].spines["left"].set_visible(False)
    save(fig, "thanh_pho")


def phuong():
    z = gpd.read_file(RES / "phuong.gpkg")
    t = pd.read_csv(RES / "phuong_uu_tien.csv").head(15)[::-1]
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 4), width_ratios=[1, 1.05], layout="constrained")
    m = z.plot(column="dong_thuan", ax=ax[0], cmap=SEQ, vmin=0, vmax=1, edgecolor="white", linewidth=.5)
    gpd.read_file(PROC / "boundary/vanh_dai_3_inside.gpkg").to_crs(3405).boundary.plot(ax=ax[0], color=INK, lw=.8)
    ax[0].set_axis_off(); ax[0].set_title("a) Tỷ lệ đồng thuận")
    cb = fig.colorbar(m.collections[0], ax=ax[0], orientation="horizontal", shrink=.8, pad=.02, ticks=[0, .25, .5, .75, 1]); cb.outline.set_visible(False); cb.ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    b = z.total_bounds
    for k in range((t.dong_thuan >= .75).sum()):
        q = z[z.ten == t.phuong.iloc[-1 - k]].geometry.iloc[0].representative_point()
        ax[0].text(q.x, q.y, str(k + 1), ha="center", va="center", color="white", fontsize=7.5, weight="bold")
    scale(ax[0], b[2], b[1] + 200)
    y = np.arange(len(t))
    ax[1].barh(y, t.dong_thuan, .6, color=[BLUE if v >= .75 else "#9dc8f7" for v in t.dong_thuan])
    for yy, v in zip(y, t.dong_thuan):
        ax[1].text(v + .015, yy, pct(v), va="center", fontsize=8.5)
    names = t.phuong.str.replace("Phường ", "").str.replace(" - Quốc Tử Giám", "").tolist()
    ax[1].set_yticks(y, [f"{len(t) - i}. {n}" if t.dong_thuan.iloc[i] >= .75 else n for i, n in enumerate(names)]); ax[1].text(0, -1, "Xanh đậm: đạt mức khá vững (từ 75%)", fontsize=8, color=INK2, va="top")
    ax[1].set_xlim(0, 1); ax[1].set_xticks([]); ax[1].spines["bottom"].set_visible(False); ax[1].set_title("b) 15 phường đứng đầu")
    save(fig, "phuong")


def tai_lieu():
    d = pd.read_csv(ROOT / "docs/tong-quan/bang-chung-nhan-to.csv")
    print(d.head(12).to_string())


ALL = [ban_do_nong, ban_do_don, dong_gop, hang_phuong_phap, dap_ung, ban_do_gwr, thay_the, mo_phong, da_vu_tru, doi_ket_luan, thanh_pho, phuong]
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    pick = sys.argv[1:]
    for f in ALL + [tai_lieu]:
        if f.__name__ in pick or (not pick and f is not tai_lieu):
            f()
