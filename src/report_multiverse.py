"""Phần chữ, slide và poster về đa vũ trụ (RQ3, RQ4). Mọi số đọc từ reports/data/results/dvt_*.csv."""
import pandas as pd

from core import COMMON, NAMES, RES
from report_figures import CHOICE, METHOD, pct, vn

csv = lambda n: pd.read_csv(RES / f"dvt_{n}.csv")
ISA_SRC = {"wc": "WorldCover", "dw": "Dynamic World", "ghs": "GHSL", "vec": "Dấu chân nhà và đường"}


class Data:
    def __init__(self):
        self.sm = csv("tom_tat").query("pham_vi == 'tat_ca'").set_index("thoi_diem")
        self.f = csv("tan_suat").query("pham_vi == 'tat_ca'").set_index(["thoi_diem", "nhan_to"])
        d = csv("doi_ket_luan")
        self.sw = {t: q.set_index("lua_chon") for t, q in d.groupby("thoi_diem")}
        self.order = self.sw["sang"].doi_top1.sort_values(ascending=False)
        v = csv("theo_muc")
        self.lv = v.set_index(["thoi_diem", "lua_chon", v.muc.astype(str)])
        self.st = csv("on_dinh").set_index(["thay_doi", "phuong_phap"])
        self.va = csv("phuong_sai")
        self.sg = csv("chieu").query("thoi_diem == 'sang'").set_index(["nhan_to", "phuong_phap"]).ty_le_duong

    def same(self, g, sign):
        """Tỷ lệ bộ phân tích buổi sáng cho đúng chiều `sign`: thấp nhất và cao nhất trong 4 cách đo chiều."""
        p = self.sg[g] if sign > 0 else 1 - self.sg[g]
        return f"{pct(p.min())[:-1]}–{pct(p.max())}"

    def isa(self, k, m):
        return self.lv.loc[("sang", k, str(m)), "ISA"]


def D():
    if not hasattr(D, "x"):
        D.x = Data()
    return D.x


def rq3(k):
    d = D()
    rows = [["Chỉ thay đổi", "Kendall's W: thấp nhất – cao nhất trong 10 cách xếp hạng", "Bề mặt không thấm đứng đầu"]]
    for key, name in (("ngay_anh", "Ngày ảnh (8 ngày riêng lẻ)"), ("co_o", "Cỡ ô (90, 120, 150, 300 m)"), ("trung_binh_hay_trung_vi", "Trung bình hay trung vị 8 ngày"), ("them_2_ngay_bi_loai", "Thêm lại 2 ngày còn mây")):
        if key not in d.st.index:
            print("thiếu", key); continue
        q = d.st.loc[key]
        rows.append([name, f"{vn(q.kendall_w.min(), 2)} – {vn(q.kendall_w.max(), 2)}", f"{int((q.hay_dung_dau == 'ISA').sum())} trên {len(q)} cách; trung bình {pct(q.ty_le.where(q.hay_dung_dau == 'ISA', 0).mean())} số mức"])
    k.p("Giữ nguyên mọi thứ của phân tích chính và chỉ thay ngày ảnh hoặc cỡ ô, thứ hạng **ổn định**. Kendall's W bằng 1 nghĩa là các thứ hạng giống hệt nhau, gần 0 là không liên quan.")
    k.table("Độ ổn định của thứ hạng buổi sáng khi chỉ thay một yếu tố", rows, [4.6, 5.8, 5.6])
    k.p(f"Kết quả này có điều kiện: mọi lựa chọn khác giữ như phân tích chính, trong đó có nguồn WorldCover. Khi các lựa chọn khác cũng thay đổi, đổi ngày ảnh làm đổi nhân tố đứng đầu trong {pct(d.order['target'])} trường hợp, đổi cỡ ô là {pct(d.order['cell'])}. Mục 5.6 cho thấy có những lựa chọn ảnh hưởng mạnh hơn.")


def rq4(k):
    d = D(); s, e = d.sm.loc["sang"], d.sm.loc["dem"]; o = d.order
    k.p(f"Trong toàn bộ cách phân tích buổi sáng, bề mặt không thấm đứng đầu ở {pct(s.ty_le, 1)} và nằm trong nhóm 3 đứng đầu ở {pct(d.f.loc[('sang', 'ISA'), 'top3'])}. Theo ngưỡng đặt trước, “đứng đầu” là kết luận **{s.muc}**, còn “thuộc nhóm 3 quan trọng nhất” là **{lev(d.f.loc[('sang', 'ISA'), 'top3'])}**. Ban đêm, chiều cao nhà đứng đầu ở {pct(e.ty_le)}, mức {e.muc}.")
    k.fig("da_vu_tru", "Tần suất mỗi nhân tố đứng đầu và vào nhóm 3 đứng đầu trong 49.920 xếp hạng.", "Biểu đồ cột cho ba thời điểm: buổi sáng và chiều bề mặt không thấm đứng đầu nhiều nhất, ban đêm là chiều cao.")
    k.p(f"Lựa chọn nào làm đổi kết luận nhiều nhất? Nhóm so từng cặp cách phân tích chỉ khác nhau đúng một lựa chọn. Buổi sáng, **{CHOICE[o.index[0]].lower()}** đứng đầu: đổi lựa chọn này thì xác suất đổi nhân tố số một là {pct(o.iloc[0])}. Tiếp theo là **{CHOICE[o.index[1]].lower()}** ({pct(o.iloc[1])}) và {CHOICE[o.index[2]].lower()} ({pct(o.iloc[2])}). Đổi ngày ảnh là {pct(o['target'])}, đổi cỡ ô là {pct(o['cell'])}.")
    k.fig("doi_ket_luan", "Xác suất đổi nhân tố đứng đầu khi chỉ thay một lựa chọn phân tích.", "Biểu đồ cột cho từng lựa chọn, buổi sáng và ban đêm.")
    k.table("Tỷ lệ bề mặt không thấm đứng đầu buổi sáng, theo từng nguồn dữ liệu", [["Nguồn bề mặt không thấm", "Đứng đầu", "Nhân tố hay thay thế nhất"]] + [[n, pct(d.isa("isa", m)), other(d, "isa", m)] for m, n in ISA_SRC.items()], [6.5, 3.5, 6])
    k.p(f"Cùng một khái niệm “bề mặt không thấm”, nhưng nguồn dữ liệu ảnh hưởng nhiều tới tần suất nó đứng đầu: {pct(d.isa('isa', 'wc'))} với WorldCover, so với {pct(min(d.isa('isa', m) for m in ISA_SRC))} ở nguồn thấp nhất. WorldCover khớp với dấu chân nhà và đường nhất nên được chọn làm nguồn chính, nhưng đây cũng là nguồn **thuận lợi nhất** cho kết luận của phân tích chính. Có thể nguồn kém chính xác làm nhân tố trông yếu đi, cũng có thể WorldCover trùng một phần với tín hiệu cây xanh vì được phân loại từ ảnh quang học. Đề tài chưa tách được hai khả năng này. Xử lý mặt nước cũng quan trọng: giữ cả ô mặt nước thì mặt nước đứng đầu ở {pct(d.lv.loc[('sang', 'water', 'giu'), 'NUOC'])}, bỏ ô có nước từ 50% thì còn {pct(d.lv.loc[('sang', 'water', 'bo50'), 'NUOC'])}.")
    m = d.lv.loc[("sang", "phuong_phap", "sem_beta")]
    k.p(f"Bề mặt không thấm là nhân tố hay đứng đầu nhất ở mọi mức của mọi lựa chọn, trừ {odd(d)}. Mô hình này đã trừ phần giống nhau giữa các ô lân cận: mặt nước đứng đầu ở {pct(m.NUOC)}, bề mặt không thấm ở {pct(m.ISA)}.")
    k.p(f"**Chiều tác động** buổi sáng ổn định với ba nhân tố: bề mặt không thấm đi cùng nóng ở {d.same('ISA', 1)} số bộ phân tích tùy cách đo, mật độ xây dựng {d.same('MATDO', 1)}, mặt nước đi cùng mát {d.same('NUOC', -1)}. Tỷ lệ cây thì không: đi cùng mát ở {pct(1 - d.sg['CAY', 'spearman'])} khi xét riêng, nhưng chỉ {pct(1 - d.sg['CAY', 'xgb_shap'])} theo SHAP và {pct(1 - d.sg['CAY', 'ols_beta'])} theo hồi quy. Khi mô hình đã có bề mặt không thấm hoặc NDVI, hệ số của cây chỉ còn so cây với ruộng, cỏ và nước, nên không được đọc thành “cây không làm mát”. Phép thay thế lớp phủ ở mục 5.2 trả lời câu hỏi đó đúng hơn.")
    t = d.va[d.va.thoi_diem == "sang"].groupby("lua_chon").tong.mean().sort_values(ascending=False)
    x = d.sw["tat_ca"].doi_top1.iloc[0]
    k.p(f"Phân rã phương sai cho cùng kết luận. Cách xếp hạng tham gia vào {pct(t['phuong_phap'])} biến động của thứ hạng buổi sáng, tính cả phần kết hợp với lựa chọn khác; mọi lựa chọn còn lại đều dưới {pct(t.drop('phuong_phap').max() + .005)}. Lớn hơn tất cả là thời điểm trong ngày: đổi giữa sáng, chiều và đêm thì nhân tố đứng đầu đổi trong {pct(x)} số cặp. Khác biệt này phù hợp với vật lý ngày và đêm, nhưng cũng lẫn khác biệt giữa hai cảm biến và các ngày chụp.")


def odd(d):
    """Các mức mà bề mặt không thấm không phải nhân tố hay đứng đầu nhất buổi sáng."""
    r = [(i[0], i[1]) for i, v in d.lv.loc["sang"][COMMON].astype(float).iterrows() if v.idxmax() != "ISA"]
    assert r == [("phuong_phap", "sem_beta")], r  # đổi kết quả thì phải viết lại câu này
    return "khi xếp hạng bằng mô hình sai số không gian"


def lev(p):
    return "vững" if p >= .9 else "khá vững" if p >= .75 else "mong manh" if p >= .5 else "không kết luận được"


def other(d, k, m):
    r = d.lv.loc[("sang", k, str(m)), COMMON].astype(float).drop("ISA")
    return f"{NAMES[r.idxmax()]} ({pct(r.max())})"


def discussion_mv(k):
    d = D(); o = d.order
    k.h(2, "6.1. Vì sao các nghiên cứu ra thứ hạng khác nhau")
    k.p(f"Trên cùng một thành phố, cùng ảnh, chỉ đổi {CHOICE[o.index[0]].lower()} đã làm đổi nhân tố đứng đầu trong {pct(o.iloc[0])} số trường hợp. Như vậy một phần mâu thuẫn trong tài liệu **có thể** đến từ cách phân tích chứ không phải từ thành phố. Đây là bằng chứng gián tiếp: so sánh trực tiếp giữa các bài (mục 2.3) chưa cho thấy liên hệ rõ.")
    k.p("Nguyên nhân là các đặc điểm đô thị đi cùng nhau. Mỗi phương pháp chia phần đóng góp chung theo một cách: tương quan tính trọn cho mọi nhân tố, hoán vị và mô hình hồi quy chỉ tính phần riêng. Không cách nào sai, nhưng chúng trả lời những câu hỏi khác nhau. Vì vậy bài báo nên nói rõ mình hỏi câu nào.")
    k.p("Nhóm cũng muốn nhấn mạnh phần **không** đổi: bề mặt không thấm gần như luôn nằm trong nhóm 3 đứng đầu, và chiều tác động của bề mặt không thấm, mật độ xây dựng, mặt nước hầu như không đổi. Vị trí số một thì đổi nhiều hơn. Nhận xét này gần với một nghiên cứu đa vũ trụ về tử vong, nơi độ lớn dao động mạnh nhưng thứ hạng giữa các nước gần như giữ nguyên [@TINCAY009].")


def prediction_rows():
    d = D(); o = d.order
    ok = o["phuong_phap"] > o["target"]
    b = d.sm.bo_B_pho_dung_dau
    return [["Buổi sáng, bề mặt không thấm hoặc mật độ xây dựng đứng đầu", "Bề mặt không thấm đứng đầu cả 10 cách", "Đúng"],
            ["Chiều cao làm mát ban ngày, làm ấm ban đêm", "Ban ngày gần bằng 0 khi tính cả vùng, mát nhẹ ở lõi; ban đêm chủ yếu là hiệu ứng vị trí", "Một phần"], ["Ban đêm gần nước ấm hơn", "Có", "Đúng"],
            ["Cách xếp hạng làm đổi nhân tố đứng đầu nhiều hơn ngày ảnh", f"{pct(o['phuong_phap'])} so với {pct(o['target'])}", "Đúng" if ok else "Sai"],
            ["R² khi chia ngẫu nhiên cao hơn chia khối ít nhất 0,05", r2_gap(), "Một phần"], ["Không phương pháp nào tìm đúng quá 80% khi các biến đi cùng nhau", "XGBoost hoán vị đạt 95%", "Sai"],
            ["Thêm chỉ số phổ thì chỉ số phổ đứng đầu ở phần lớn cách", f"Sáng {pct(b['sang'])}, chiều {pct(b['chieu'])}, đêm {pct(b['dem'])}", "Đúng" if b.min() > .5 else "Một phần"]]


def r2_gap():
    f = pd.read_parquet(RES / "da_vu_tru_do_khop.parquet").dropna(subset=["r2_xgb_ngau_nhien"])
    t = f.target.map({"eco_chieu": "chieu", "eco_dem": "dem"}).fillna("sang")
    g = (f.r2_xgb_ngau_nhien - f.r2_xgb_khoi).groupby([t, f.cell]).median().unstack()
    r = lambda x: f"{vn(g.loc[x].min(), 2)}–{vn(g.loc[x].max(), 2)}"
    assert g.loc["sang"].max() < .05 < g.loc["chieu"].median()
    return f"Trung vị theo cỡ ô: sáng {r('sang')}, chiều {r('chieu')}, đêm {r('dem')}"


class MV:
    @staticmethod
    def slides(deck, foot):
        from pptx_kit import GREY, NAVY, RED, bars, card, stat, text
        d = D(); o = d.order
        s = deck.slide(f"Buổi sáng, bê tông đứng đầu ở {pct(d.sm.ty_le['sang'], 1)} số cách phân tích: mức “{d.sm.muc['sang']}”", "Đây là kết quả trung tâm. Bề mặt không thấm gần như luôn ở nhóm 3 đứng đầu, nhưng vị trí số một thì phụ thuộc cách phân tích. Ngưỡng 90 và 75% đã đặt trước khi chạy.")
        text(s, .6, 1.75, 7.4, .35, "Tỷ lệ cách phân tích mà nhân tố đứng đầu", 14, GREY)
        g = [c for c in d.f.loc["sang"].top1.sort_values(ascending=False).index]
        bars(s, .5, 2.05, 7.7, 4.8, [NAMES[c] for c in g], {"Buổi sáng": [d.f.loc[("sang", c), "top1"] for c in g], "Tối và đêm": [d.f.loc[("dem", c), "top1"] for c in g]}, "0%", 14, gap=45, vmax=1, alt="Buổi sáng bề mặt không thấm đứng đầu nhiều nhất; ban đêm là chiều cao")
        stat(s, 8.6, 2.0, 4.1, 1.45, pct(d.f.loc[("sang", "ISA"), "top3"]), "số cách đưa bê tông vào nhóm 3 đứng đầu buổi sáng: vững" if d.f.loc[("sang", "ISA"), "top3"] >= .9 else "số cách đưa bê tông vào nhóm 3 đứng đầu buổi sáng", 32)
        stat(s, 8.6, 3.65, 4.1, 1.45, pct(d.sm.ty_le["dem"]), f"số cách đặt chiều cao nhà đứng đầu ban đêm: {d.sm.muc['dem']}", 32, c=RED)
        stat(s, 8.6, 5.3, 4.1, 1.45, "49.920", "xếp hạng, ngưỡng đánh giá đặt trước", 32)
        foot(s, "Nguồn: phân tích đa vũ trụ của đề tài.")
        s = deck.slide(f"{CHOICE[o.index[0]]} và {CHOICE[o.index[1]].lower()} làm đổi kết luận nhiều hơn ngày ảnh", "So từng cặp phân tích chỉ khác nhau đúng một lựa chọn. Ngày ảnh và cỡ ô, những thứ các bài hay thử nhất, lại không phải nguồn bất ổn lớn nhất.")
        text(s, .6, 1.75, 7.6, .35, "Xác suất đổi nhân tố đứng đầu buổi sáng khi chỉ thay một lựa chọn", 14, GREY)
        bars(s, .5, 2.05, 7.8, 4.8, [CHOICE[i] for i in o.index], {"Xác suất": o.tolist()}, "0%", 14, highlight=[0, 1], alt="; ".join(f"{CHOICE[i]} {pct(v)}" for i, v in o.items()))
        card(s, 8.7, 2.0, 4.05, 4.7)
        text(s, 8.95, 2.2, 3.6, .7, "Bê tông đứng đầu, theo nguồn dữ liệu", 16, NAVY, True)
        for i, (m, n) in enumerate(ISA_SRC.items()):
            text(s, 8.95, 3.05 + i * .62, 2.5, .5, n, 15); text(s, 11.5, 3.0 + i * .62, 1.1, .5, pct(d.isa("isa", m)), 20, NAVY, True)
        text(s, 8.95, 5.6, 3.6, 1, "WorldCover khớp với dấu chân nhà nhất, và cũng là nguồn thuận lợi nhất cho kết luận này.", 14, GREY)
        foot(s, "Nguồn: phân tích đa vũ trụ của đề tài.")

    @staticmethod
    def takeaways():
        d = D(); o = d.order
        return [("1", "Buổi sáng, bê tông là dấu hiệu rõ nhất của bề mặt nóng", f"Nó vào nhóm 3 đứng đầu ở {pct(d.f.loc[('sang', 'ISA'), 'top3'])} số cách phân tích, đứng đầu ở {pct(d.sm.ty_le['sang'], 1)}."),
                ("2", "“Nhân tố số một” phụ thuộc nhiều vào cách phân tích", f"Đổi cách xếp hạng thì {pct(o['phuong_phap'])} trường hợp đổi kết luận; đổi ngày ảnh là {pct(o['target'])}."),
                ("3", "Lõi đô thị và vùng ven cần giải pháp khác nhau", "Lõi: mái nhà và cây đường phố, bắt đầu từ Bạch Mai, Ô Chợ Dừa, Đống Đa. Vùng ven: giữ ruộng, cây, mặt nước.")]

    @staticmethod
    def poster(s, x, y, w, head):
        from pptx_kit import GREY, bars, text
        d = D(); o = d.order
        head(x, y, "3. Cách phân tích làm đổi kết luận")
        text(s, x, y + .85, w, .9, "Xác suất đổi nhân tố đứng đầu buổi sáng khi chỉ thay một lựa chọn", 20, GREY)
        bars(s, x - .1, y + 1.25, w + .1, 5.0, [CHOICE[i] for i in o.index], {"Xác suất": o.tolist()}, "0%", 20, highlight=[0, 1], alt="; ".join(f"{CHOICE[i]} {pct(v)}" for i, v in o.items()))
