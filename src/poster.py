"""Dựng poster A1 dọc -> reports/final/poster-A1.pptx. Số liệu đọc từ reports/data/results/.

Chạy:  python src/poster.py    (chạy trước: report_figures.py, mv_summary.py)
"""
import sys

import pandas as pd
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

from core import COMMON, NAMES, RES, ROOT
from pptx_kit import BLUE, GREY, INK, NAVY, PALE, RED, WHITE, Deck, bars, card, picture, stat, text
from report_figures import CHOICE, pct
from report_multiverse import MV

csv = lambda n: pd.read_csv(RES / f"{n}.csv")
W, H, M, G = 23.39, 33.11, 1.0, .6
CW = (W - 2 * M - G) / 2


def main():
    d = Deck(W, H, 60, M, 3)
    s = d.slide("", number=False)
    card(s, 0, 0, W, 5.6, NAVY, MSO_SHAPE.RECTANGLE, "Nền tiêu đề")
    t = s.shapes.title; s.shapes._spTree.remove(t._element); s.shapes._spTree.append(t._element)
    t.left, t.top, t.width, t.height = Inches(M), Inches(.8), Inches(W - 2 * M), Inches(2.6)
    t.text = "Đô thị nóng vì đâu, và ta chắc đến mức nào?"
    r = t.text_frame.paragraphs[0].runs[0]; r.font.size = Pt(66); r.font.color.theme_color = WHITE
    text(s, M, 2.55, W - 2 * M, 1, "Đặc trưng không gian đô thị và nhiệt độ bề mặt trong Vành đai 3, Hà Nội, mùa nóng 2020–2024", 32, WHITE)
    text(s, M, 4.15, W - 2 * M, .8, "Nhóm sinh viên: ................................      Giảng viên hướng dẫn: ................................", 24, WHITE)

    def head(x, y, t):
        text(s, x, y, CW, .8, t, 34, NAVY, True)
    L, R = M, M + CW + G
    y = 6.2
    head(L, y, "Câu hỏi"); text(s, L, y + .8, CW, 2.6, ["Đặc điểm nào của đô thị đi cùng bề mặt nóng nhất?", "Kết luận đó có còn đúng khi đổi ngày ảnh, cỡ ô, nguồn dữ liệu hoặc phương pháp?", "Trong 237 bài đã đọc, chưa thấy bài nào thử đủ các lựa chọn này cho nhiệt độ bề mặt."], 24, gap=8)
    head(R, y, "Cách làm"); text(s, R, y + .8, CW, 2.6, ["- 34.879 ô vuông 90 m; 8 buổi sáng Landsat, 3 lượt chiều và 4 lượt đêm ECOSTRESS", "- 7 đặc điểm đô thị, 10 cách xếp hạng", "- Chạy mọi tổ hợp lựa chọn: **49.920 xếp hạng**", "- Kiểm tra trên các khối 1,5 km mô hình chưa thấy"], 24, gap=8)
    y = 10.2
    head(L, y, "1. Phía nam sông Hồng nóng thành mảng"); picture(s, "ban_do_nong", L, y + .95, w=CW, alt="Bản đồ nhiệt độ bề mặt và cụm nóng, mát")
    b = csv("chinh_bootstrap"); sh = {k: b[b.dich == k][COMMON].pipe(lambda v: v.div(v.sum(axis=1), axis=0)).median() for k in ("tb8", "eco_dem")}
    o = sh["tb8"].sort_values(ascending=False).index
    head(R, y, "2. Sáng và đêm khác nhau")
    text(s, R, y + .85, CW, .5, "Tỷ trọng đóng góp vào nhiệt độ bề mặt", 20, GREY)
    bars(s, R - .1, y + 1.25, CW + .1, 6.2, [NAMES[i] for i in o], {"Buổi sáng": sh["tb8"].loc[o].tolist(), "Tối và đêm": sh["eco_dem"].loc[o].tolist()}, "0%", 20, gap=40, alt="Bề mặt không thấm 54% buổi sáng, chiều cao 31% ban đêm")
    y = 18.3
    MV.poster(s, L, y, CW, head)
    w = csv("phuong_uu_tien").head(6)
    head(R, y, "4. Nơi nên khảo sát trước")
    text(s, R, y + .85, CW, .5, "Tỷ lệ đồng thuận qua 132 cách tính, ba thời điểm nặng bằng nhau", 20, GREY)
    bars(s, R - .1, y + 1.25, CW + .1, 5.0, [x.replace("Phường ", "").replace(" - Quốc Tử Giám", "") for x in w.phuong], {"Đồng thuận": w.dong_thuan.tolist()}, "0%", 22, highlight=[i for i, v in enumerate(w.dong_thuan) if v >= .75], vmax=1.05, alt="Bạch Mai 87%, Ô Chợ Dừa 84%, Đống Đa 79%")
    y = 25.2
    text(s, L, y, W - 2 * M, .8, "Thay 10% bê tông bằng lớp phủ khác, bề mặt buổi sáng mát hơn", 34, NAVY, True)
    c = csv("thay_the_lop_phu").query("dich == 'tb8' and khu_vuc == 'tat_ca' and mo_hinh == 'chi_lop_phu'").set_index("thay_bang").doi_LST_moi_10_diem
    for i, (k, n) in enumerate((("WATER_PCT", "mặt nước"), ("CROP_PCT", "ruộng, vườn"), ("TREE_PCT", "cây"), ("GRASS_PCT", "cỏ"))):
        cw = (W - 2 * M - 3 * .4) / 4
        stat(s, L + i * (cw + .4), y + 1, cw, 1.75, f"{-c[k]:.1f}".replace(".", ",") + " °C", n, 48, 24)
    y = 28.35
    card(s, L, y, W - 2 * M, 2.8, NAVY)
    text(s, L + .5, y + .35, W - 2 * M - 1, 2.4, [f"**{a}.** {b_}" for _, a, b_ in MV.takeaways()], 24, WHITE, gap=10)
    text(s, L, 31.85, W - 2 * M, .9, "Giới hạn: nhiệt độ bề mặt không phải nhiệt độ không khí; kết quả là mối liên hệ, không phải nguyên nhân; hiệu quả mái mát chưa được đo. Dữ liệu: Landsat (USGS), ECOSTRESS (NASA), ESA WorldCover, GHSL, OpenStreetMap.", 18, GREY)
    out = ROOT / "reports/final/poster-A1.pptx"
    d.p.core_properties.title, d.p.core_properties.author = "Poster: đô thị và nhiệt độ bề mặt tại Hà Nội", ""
    d.p.save(out); print("Đã lưu", out.name)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
