"""Dựng slide bảo vệ -> reports/final/slide-bao-ve.pptx. Số liệu đọc từ reports/data/results/.

Chạy:  python src/slides.py    (chạy trước: report_figures.py, mv_summary.py)
"""
import sys

import pandas as pd
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

from core import COMMON, NAMES, RES, ROOT
from pptx_kit import BLUE, GREY, INK, LIGHT, NAVY, PALE, RED, WHITE, Deck, bars, card, picture, stat, table, text
from report_figures import CHOICE, METHOD, pct, vn
from report_multiverse import MV

csv = lambda n: pd.read_csv(RES / f"{n}.csv")
SRC = "Nguồn: kết quả của đề tài. "


def main():
    d = Deck(13.333, 7.5)
    foot = lambda s, t: text(s, .6, 6.98, 11, .3, t, 11, GREY, name="Nguồn")

    s = d.slide("Đô thị nóng vì đâu, và ta chắc đến mức nào?", dark=True, number=False)
    t = s.shapes.title
    from pptx.util import Inches, Pt
    t.left, t.top, t.width, t.height = Inches(.8), Inches(1.9), Inches(7.2), Inches(2.1)
    r = t.text_frame.paragraphs[0].runs[0]; r.font.size = Pt(44); r.font.color.theme_color = WHITE
    text(s, .8, 4.15, 6.8, 1, "Đặc trưng không gian đô thị và nhiệt độ bề mặt trong Vành đai 3, Hà Nội", 20, WHITE)
    text(s, .8, 5.9, 6.8, .9, ["Nhóm sinh viên: ..............................", "Giảng viên hướng dẫn: ..............................  ·  12/2026"], 14, WHITE)
    card(s, 8.6, .8, 4.1, 5.9, WHITE)
    picture(s, "ban_do_don", 8.8, 1.0, w=3.7, alt="Bản đồ nhiệt độ bề mặt buổi sáng của Hà Nội trong Vành đai 3: phía nam sông Hồng nóng, phía bắc mát")
    s.notes_slide.notes_text_frame.text = "Chào hội đồng. Đề tài hỏi hai câu: đặc điểm đô thị nào đi cùng bề mặt nóng, và kết luận đó có đứng vững khi đổi cách phân tích không."

    ev = pd.read_csv(ROOT / "docs/tong-quan/bang-chung-nhan-to.csv")
    e = ev.set_index("nhom"); up, dn, nr, ng = e.chieu_duong["ISA"], e.chieu_am["ISA"], ev.dung_dau.sum(), (ev.dung_dau > 0).sum()
    s = d.slide("Các nghiên cứu đồng ý cái gì làm nóng, nhưng không đồng ý cái gì quan trọng nhất", f"Chiều tác động rất thống nhất: {up} trên {up + dn} bài có chiều rõ đều ghi bề mặt không thấm đi cùng nóng. Nhưng hỏi nhân tố nào đứng đầu thì {nr} bài chia ra {ng} nhóm. Lưu ý: các bài được chọn theo hạn ngạch chủ đề, nên biểu đồ không đại diện cho mọi bài trên thế giới.")
    lab = {"ISA": "Bề mặt không thấm", "CAY": "Tỷ lệ cây xanh", "NDBI": "Chỉ số xây dựng", "MATDO": "Mật độ xây dựng", "NDVI": "Chỉ số thực vật", "CAO": "Chiều cao nhà", "KHAC": "Khác", "DIAHINH": "Địa hình", "KTXH": "Kinh tế, dân số", "CAUTRUC": "Cấu trúc cảnh quan", "NUOC": "Mặt nước"}
    q = ev[ev.dung_dau > 0].set_index("nhom").dung_dau.sort_values(ascending=False); q = q.reindex([i for i in q.index if i != "KHAC"] + ["KHAC"])
    text(s, .6, 1.75, 7, .35, f"Số bài xếp nhân tố này đứng đầu ({nr} bài). Đậm: nhóm xây dựng", 14, GREY)
    bars(s, .5, 2.05, 7.2, 4.8, [lab[i] for i in q.index], {"Số bài": q.tolist()}, "0", 14, highlight=[i for i, n in enumerate(q.index) if n in ("ISA", "NDBI", "MATDO")], alt="Biểu đồ cột: " + "; ".join(f"{lab[i]} {v} bài" for i, v in q.items()))
    stat(s, 8.3, 1.85, 4.4, 1.45, "237 bài", "đã đọc và ghi vào một bảng chung (125 bài có toàn văn)", 32)
    stat(s, 8.3, 3.5, 4.4, 1.45, f"{up} trên {up + dn}", "bài có chiều rõ: bê tông đi cùng nóng", 32)
    stat(s, 8.3, 5.15, 4.4, 1.6, f"{ng} nhóm", "nhân tố khác nhau được xếp thứ nhất", 32, c=RED)
    foot(s, f"Nguồn: tổng quan của đề tài, 118 bài thực nghiệm, {nr} bài có xếp hạng.")

    s = d.slide("Nhóm chạy hết các cách đã chốt trước, thay vì chọn một cách", "Mỗi nhà nghiên cứu phải chọn ngày ảnh, cỡ ô, nguồn dữ liệu, phương pháp. Mỗi lựa chọn đều hợp lý. Chúng tôi chạy hết để xem kết luận có đổi không. Danh sách lựa chọn và ngưỡng 'vững' được khóa trên git trước khi chạy.")
    ch = [("13", "cách lấy ngày ảnh"), ("4", "cỡ ô: 90–300 m"), ("3", "cách xử lý mặt nước"), ("2", "khu vực: tất cả, lõi"), ("4", "nguồn bề mặt không thấm"), ("2", "cách đo chiều cao"), ("2", "bộ biến"), ("10", "cách xếp hạng")]
    for i, (n, l) in enumerate(ch):
        x, y = .6 + (i % 4) * 3.05, 1.9 + (i // 4) * 1.55
        card(s, x, y, 2.85, 1.3); text(s, x + .2, y + .15, .85, .9, n, 32, BLUE, True, anchor=MSO_ANCHOR.MIDDLE); text(s, x + 1.0, y + .15, 1.7, 1, l, 15, anchor=MSO_ANCHOR.MIDDLE)
    card(s, .6, 5.2, 5.9, 1.5, NAVY); text(s, .9, 5.35, 5.4, .75, "49.920 xếp hạng", 34, WHITE, True); text(s, .9, 6.05, 5.4, .5, "trên cùng một bộ dữ liệu của Hà Nội", 16, WHITE)
    text(s, 6.95, 5.25, 5.8, 1.5, ["**Vững:** đúng ở từ 90% số cách", "**Khá vững:** 75–90%", "**Mong manh:** 50–75%"], 16)

    s = d.slide("Dữ liệu miễn phí, chia Hà Nội thành 34.879 ô vuông 90 m", "Hai trong mười ngày Landsat bị loại vì mây mỏng. LST của mỗi ngày trừ đi trung vị khu vực ngày đó để bỏ ảnh hưởng thời tiết.")
    table(s, .6, 1.9, [3.4, 5.0, 3.7], [["Dữ liệu", "Dùng để đo", "Số lượng"], ["Landsat 8/9", "Nhiệt độ bề mặt buổi sáng", "8 ngày, 2020–2024"], ["ECOSTRESS", "Nhiệt độ bề mặt chiều và đêm", "3 lượt chiều, 4 lượt đêm"], ["ESA WorldCover", "Bề mặt không thấm, cây, nước, ruộng", "10 m"], ["Dấu chân công trình", "Mật độ và chiều cao nhà", "Từng nhà"], ["OpenStreetMap", "Diện tích đường", "Vector"]], 16, .55)
    text(s, .6, 5.6, 12, 1.2, ["- Mô hình được kiểm tra trên các khối 1,5 km chưa từng thấy, để tránh điểm số quá đẹp.", "- Chênh lệch nhiệt độ được so trong cùng một ngày, nên bớt phụ thuộc thời tiết."], 17)

    s = d.slide("Phía nam sông Hồng nóng thành một mảng lớn", "Moran's I 0,91: ô nóng nằm cạnh ô nóng. Đống Đa có 94% số ô thuộc cụm nóng, Đông Anh 4%.")
    picture(s, "ban_do_nong", .6, 1.6, h=5.25, alt="Bản đồ nhiệt độ bề mặt và bản đồ cụm nóng, cụm mát")
    for i, (a, b) in enumerate((("94%", "số ô ở Đống Đa thuộc cụm nóng"), ("4%", "số ô ở Đông Anh thuộc cụm nóng"), ("57%", "dân số sống ở 20% số ô nóng nhất"))):
        stat(s, 10.1, 1.75 + i * 1.7, 2.65, 1.5, a, b, 30, 13)
    foot(s, SRC + "Landsat, trung bình 8 buổi sáng.")

    b = csv("chinh_bootstrap"); sh = {t: b[b.dich == t][COMMON].pipe(lambda v: v.div(v.sum(axis=1), axis=0)).median() for t in ("tb8", "eco_dem")}
    s = d.slide("Buổi sáng, bề mặt không thấm chiếm hơn nửa phần giải thích", "Khoảng tin cậy 95% của bề mặt không thấm là 49–59%. Cả 10 cách xếp hạng và cả 200 lần rút lại đều đặt nó đầu tiên. Mô hình giải thích 85% khác biệt ở các khối chưa thấy.")
    v = sh["tb8"].sort_values(ascending=False)
    text(s, .6, 1.6, 7, .35, "Tỷ trọng đóng góp vào nhiệt độ bề mặt buổi sáng", 14, GREY)
    bars(s, .5, 1.95, 7.6, 4.8, [NAMES[i] for i in v.index], {"Tỷ trọng": v.tolist()}, "0%", 15, highlight=[0], alt="Bề mặt không thấm 54%, mật độ xây dựng 16%, các nhân tố khác dưới 10%")
    stat(s, 8.6, 1.95, 4.1, 1.4, "10 trên 10", "cách xếp hạng đặt nó đầu tiên", 32); stat(s, 8.6, 3.6, 4.1, 1.4, "85%", "khác biệt nhiệt độ được mô hình giải thích", 32); stat(s, 8.6, 5.25, 4.1, 1.4, "+7 °C", "từ ô không bê tông tới ô kín bê tông", 32, c=RED)
    foot(s, SRC + "XGBoost và SHAP, 31.595 ô.")

    s = d.slide("Cây xếp gần cuối bảng, nhưng thay bê tông bằng cây vẫn gắn với bề mặt mát hơn", "Đây là câu hội đồng dễ hỏi. Thứ hạng thấp vì mô hình đã biết phần bê tông; phần còn lại chỉ so cây với ruộng và cỏ, vốn cũng mát. Câu hỏi đúng cho quy hoạch là thay thế.")
    c = csv("thay_the_lop_phu").query("dich == 'tb8' and khu_vuc == 'tat_ca'"); k = ["WATER_PCT", "CROP_PCT", "TREE_PCT", "GRASS_PCT", "BARE_PCT"]
    f = lambda m: (-c[c.mo_hinh == m].set_index("thay_bang").loc[k].doi_LST_moi_10_diem).tolist()
    text(s, .6, 1.75, 7.6, .35, "Bề mặt mát hơn bao nhiêu °C khi thay 10% bê tông trong ô", 14, GREY)
    bars(s, .5, 2.05, 7.8, 4.75, ["Mặt nước", "Ruộng, vườn", "Cây", "Cỏ", "Đất trống"], {"Chỉ xét lớp phủ": f("chi_lop_phu"), "Giữ nguyên nhà và đường": f("giu_nguyen_nha_duong")}, "0.00", 14, gap=45, alt="Nước 1,46 và 1,20; ruộng 0,93 và 0,71; cây 0,77 và 0,55; cỏ 0,74 và 0,50; đất trống 0,44 và 0,28")
    card(s, 8.7, 2.0, 4.0, 3.9)
    text(s, 8.95, 2.2, 3.55, 3.6, ["**Gần với tài liệu**", "Hà Nội: 0,56 °C cho 10% thực vật (2025)", "392 đô thị châu Âu: 0,75 °C cho 10% cây (2024)", "**Nhưng** nhiệt độ không khí ở châu Âu chỉ giảm 0,06 °C. Bề mặt mát không có nghĩa là người đi đường mát tương ứng."], 16, gap=10)
    foot(s, SRC + "So sánh: Nguyen và cs. (2025), doi 10.1016/j.cacint.2025.100264; Du và cs. (2024), doi 10.1088/1748-9326/ad30a3.")

    s = d.slide("Trong lõi đô thị đã kín bê tông, mật độ nhà mới tạo ra khác biệt", "Trong Vành đai 1, bề mặt không thấm trung bình 80%. Khi mọi ô đều giống nhau thì nhân tố đó không phân biệt được nữa. Nhà cao đi cùng bề mặt mát hơn buổi sáng, có thể do bóng đổ.")
    picture(s, "ban_do_gwr", .6, 1.6, w=8.0, alt="Ba bản đồ hệ số GWR cho bề mặt không thấm, mật độ xây dựng và chiều cao nhà")
    table(s, .6, 5.45, [2.6, 1.8, 1.8, 1.8], [["Phần ô có quan hệ rõ", "Không thấm", "Mật độ nhà", "Nhà cao: mát"], ["Trong Vành đai 1", "37%", "87%", "91%"], ["Vành đai 2–3", "87%", "89%", "31%"]], 14, .42)
    card(s, 9.0, 1.75, 3.75, 4.95); text(s, 9.25, 1.95, 3.3, 4.6, ["**Ý nghĩa cho quy hoạch**", "- **Lõi:** gần hết chỗ để bớt bê tông. Nên xét mái nhà và cây đường phố.", "- **Vùng ven:** giữ ruộng, cây, mặt nước trước khi bê tông hóa.", "- **Nhà cao** đi cùng bề mặt mát hơn buổi sáng. Có thể do bóng đổ, chưa chứng minh."], 17, gap=12)
    foot(s, SRC + "GWR, cửa sổ 1.000 ô.")

    s = d.slide("Ban đêm, chiều cao nhà lên đầu, nhưng chủ yếu vì nhà cao nằm gần trung tâm", "Ban đêm chỉ có 4 lượt ảnh, mô hình giải thích 51%. Khi thêm khoảng cách tới Hoàn Kiếm, tỷ trọng chiều cao giảm từ 32 xuống 18%. Khi chỉ so các ô gần nhau, chiều cao xuống hạng 6 trên 7. Nếu dừng ở SHAP, chúng tôi đã kết luận sai.")
    v = sh["eco_dem"].loc[sh["tb8"].sort_values(ascending=False).index]
    text(s, .6, 1.75, 7, .35, "Tỷ trọng đóng góp", 14, GREY)
    bars(s, .5, 2.0, 7.4, 4.85, [NAMES[i] for i in v.index], {"Buổi sáng": sh["tb8"].loc[v.index].tolist(), "Tối và đêm": v.tolist()}, "0%", 14, gap=45, alt="So sánh sáng và đêm: không thấm 54% và 23%, chiều cao 8% và 31%")
    card(s, 8.3, 1.95, 4.45, 3.95)
    text(s, 8.55, 2.15, 4, .8, "Phép thử “gần trung tâm”: tỷ trọng của chiều cao ban đêm", 16, NAVY, True)
    text(s, 8.55, 3.1, 1.9, .8, "32%", 40, INK, True); text(s, 10.6, 3.1, 1.9, .8, "18%", 40, RED, True)
    text(s, 8.55, 3.85, 1.8, .7, "ban đầu", 14, GREY); text(s, 10.6, 3.85, 2.0, .7, "khi thêm khoảng cách tới trung tâm", 14, GREY)
    text(s, 8.55, 4.85, 4, 1.8, ["Mặt nước cũng đổi vai: mát buổi sáng, ấm hơn xung quanh ban đêm."], 16)
    foot(s, SRC + "Landsat 8 ngày; ECOSTRESS 4 lượt đêm.")

    MV.slides(d, foot)

    s = d.slide("Khi biết trước đáp án, tương quan đơn giản chỉ đúng khoảng một nửa", "Chúng tôi tạo dữ liệu giả từ biến thật của Hà Nội, tự đặt nhân tố mạnh nhất, rồi xem phương pháp nào tìm ra. Đáp án được định nghĩa là phần đóng góp riêng, nên bất lợi cho tương quan và LMG.")
    m = csv("mo_phong_tom_tat"); m = m[m.bien != "tach_roi"].groupby("phuong_phap").dung_top1.mean().sort_values(ascending=False)
    text(s, .6, 1.75, 8, .35, "Tỷ lệ tìm đúng nhân tố mạnh nhất, khi các đặc điểm đi cùng nhau như ở Hà Nội", 14, GREY)
    bars(s, .5, 2.05, 8, 4.8, [METHOD[i] for i in m.index], {"Đúng": m.tolist()}, "0%", 14, highlight=[0], vmax=1.1, alt="XGBoost hoán vị 95%, cuối cùng là GeoDetector 58% và Spearman 54%")
    card(s, 8.9, 2.0, 3.85, 3.6); text(s, 9.15, 2.2, 3.4, 4.3, ["**Khuyến nghị**", "- Dùng ít nhất hai cách xếp hạng, trong đó có một cách hoán vị.", "- Không chỉ dựa vào tương quan hay GeoDetector khi các biến đi cùng nhau.", "- Hai nhân tố sát nhau thì báo “ngang nhau”."], 16, gap=10)
    foot(s, SRC + "8 trường hợp × 50 lần thử.")

    w = csv("phuong_uu_tien").head(8)
    s = d.slide("Ba phường nên khảo sát trước: Bạch Mai, Ô Chợ Dừa, Đống Đa", "Chúng tôi xếp ưu tiên theo 132 cách tính. Sáng, chiều, đêm được tính nặng bằng nhau; theo cách này không phường nào đạt mức vững 90%. Nếu đếm mọi cách như nhau thì Văn Miếu và Kim Liên cũng rất cao, vì buổi sáng chiếm 9 trên 11 thời điểm. Danh sách mới dựa vào bề mặt nóng và dân số, chưa có tuổi, thu nhập, điều kiện nhà ở.")
    text(s, .6, 1.6, 7, .35, "Tỷ lệ đồng thuận: vào nhóm 25% ưu tiên nhất, ba thời điểm nặng bằng nhau", 14, GREY)
    bars(s, .5, 1.95, 6.6, 4.85, [x.replace("Phường ", "").replace(" - Quốc Tử Giám", "") for x in w.phuong], {"Đồng thuận": w.dong_thuan.tolist()}, "0%", 15, highlight=[i for i, v in enumerate(w.dong_thuan) if v >= .75], vmax=1, alt="Bạch Mai 87%, Ô Chợ Dừa 84%, Đống Đa 79%, Cửa Nam 74%")
    table(s, 7.5, 1.95, [2.1, 3.15], [["Khu vực", "Hướng nên xem xét"], ["Phường lõi", "Mái mát, mái xanh, cây đường phố; làm thử và đo trước, sau"], ["Khu nhiều sân, bãi", "Thay một phần nền cứng bằng cây bóng mát"], ["Đông Anh, Gia Lâm", "Giữ ruộng, cây, mặt nước khi đô thị hóa"]], 15, .85)
    text(s, 7.5, 5.7, 5.25, 1.1, "Hiệu quả của mái mát chưa được đo trong đề tài này.", 14, GREY)
    foot(s, SRC + "Dân số: GHS-POP 2020.")

    s = d.slide("Những điều đề tài chưa trả lời được", "Nên tự nói ra trước khi hội đồng hỏi. Kiểm tra ở Đà Nẵng và Huế cho thấy không được mang kết quả Hà Nội áp thẳng sang nơi khác.")
    it = [("Bề mặt, không phải không khí", "Nhiệt độ bề mặt đổi nhiều hơn nhiều so với nhiệt độ người dân cảm nhận."), ("Liên hệ, không phải nguyên nhân", "Không có so sánh trước và sau can thiệp."), ("Ít ngày ảnh", "8 buổi sáng trời quang, 4 lượt đêm ở các giờ khác nhau."), ("Chưa kiểm tại chỗ", "150 điểm mẫu bề mặt không thấm đang chờ người kiểm."), ("Không tự động đúng nơi khác", "Đà Nẵng: cây đứng đầu. Huế: chiều cao công trình."), ("Tổng quan còn thiếu", "22 bài đã chọn nhưng chưa lấy được nội dung.")]
    for i, (a, b_) in enumerate(it):
        x, y = .6 + (i % 3) * 4.1, 1.75 + (i // 3) * 2.5
        card(s, x, y, 3.9, 2.25); text(s, x + .25, y + .25, 3.4, .7, a, 18, NAVY, True); text(s, x + .25, y + 1.0, 3.4, 1.15, b_, 15)

    s = d.slide("Ba điều cần nhớ", dark=True, notes="Kết thúc và mời câu hỏi.")
    for i, (n, a, b_) in enumerate(MV.takeaways()):
        y = 1.6 + i * 1.75
        card(s, .6, y, .9, .9, WHITE, MSO_SHAPE.OVAL); text(s, .6, y, .9, .9, n, 28, NAVY, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
        text(s, 1.85, y - .05, 10.8, .55, a, 24, WHITE, True); text(s, 1.85, y + .5, 10.8, .8, b_, 17, WHITE)
    out = ROOT / "reports/final/slide-bao-ve.pptx"
    d.p.core_properties.title, d.p.core_properties.author = "Đặc trưng không gian đô thị và nhiệt độ bề mặt tại Hà Nội", ""
    d.p.save(out); print("Đã lưu", out.name, len(d.p.slides), "slide")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
