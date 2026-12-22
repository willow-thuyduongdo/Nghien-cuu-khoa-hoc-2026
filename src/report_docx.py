"""Dựng báo cáo tổng kết -> reports/final/bao-cao-tong-ket.docx. Số liệu đọc từ reports/data/results/, trích dẫn từ docs/tong-quan/.

Chạy:  python src/report_docx.py    (chạy trước: report_figures.py, references.py, mv_summary.py)
"""
import json
import sys
from collections import defaultdict

import pandas as pd
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

from core import COMMON, NAMES, RES, ROOT
from docx_kit import Kit
from report_figures import CHOICE, METHOD, pct, vn

M = pd.read_csv(ROOT / "docs/tong-quan/ma-hoa.csv")
M = M[M.du_dieu_kien]
EMP = M[M.loai == "nhan_to"]
RANKED = pd.read_csv(ROOT / "docs/tong-quan/bai-co-xep-hang.csv")
NR, NG = len(RANKED), RANKED.top1.nunique()  # số bài có xếp hạng, số nhóm nhân tố từng đứng đầu
PV = pd.read_csv(ROOT / "docs/tong-quan/phuong-phap-va-ket-luan.csv").set_index("lua_chon").p_hoan_vi
SAYS = defaultdict(list)
for m, x in zip(EMP.ma, EMP.chieu):
    for g, s in (json.loads(x) if isinstance(x, str) else {}).items():
        SAYS[g, s].append(m)
C = lambda codes: "[@" + ",".join(codes) + "]"


def csv(name):
    return pd.read_csv(RES / f"{name}.csv")


def front(k):
    for t, s, b, a in (("BÁO CÁO TỔNG KẾT ĐỀ TÀI NGHIÊN CỨU KHOA HỌC SINH VIÊN", 13, 90, 60), ("Khám phá mối liên hệ giữa các đặc trưng không gian đô thị và nhiệt độ bề mặt tại Hà Nội", 22, 0, 24),
                       ("Nhân tố nào chi phối, và kết luận đó chắc đến đâu?", 15, 0, 90), ("Khu vực trong Vành đai 3 · Ảnh vệ tinh mùa nóng 2020–2024", 13, 0, 60),
                       ("Nhóm sinh viên: ........................................................", 13, 0, 6), ("Giảng viên hướng dẫn: ................................................", 13, 0, 90), ("Hà Nội, tháng 12 năm 2026", 13, 0, 0)):
        p = k.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(b), Pt(a)
        r = p.add_run(t); r.font.size, r.bold = Pt(s), s >= 15 or b == 90
    top = csv("dvt_tom_tat").query("pham_vi == 'tat_ca'").set_index("thoi_diem")
    k.h(1, "Tóm tắt", True)
    k.p("Đề tài tìm hiểu đặc điểm đô thị nào đi cùng nhiệt độ bề mặt (LST) cao ở Hà Nội, và kiểm tra kết luận đó có đứng vững khi thay đổi cách phân tích hay không. Khu vực là phần trong Vành đai 3 (282,45 km²), chia thành 34.879 ô vuông 90 m. Dữ liệu gồm 8 ngày Landsat buổi sáng, 3 lượt ECOSTRESS buổi chiều và 4 lượt buổi tối, đêm.")
    k.ul([f"**Buổi sáng, bề mặt không thấm là nhân tố đứng đầu.** Nó chiếm 54% tổng đóng góp trong mô hình chính (khoảng tin cậy 95%: 49–59%). Trong 42.240 cách xếp hạng cho buổi sáng, nó đứng đầu ở {pct(top.ty_le['sang'], 1)}, mức {top.muc['sang']} theo ngưỡng đặt trước.",
          f"**Ban đêm thì khác.** Chiều cao nhà đứng đầu ở {pct(top.ty_le['dem'])} số cách xếp hạng. Nhưng phần lớn tín hiệu này là do nhà cao tập trung gần trung tâm.",
          "**Kết quả khác nhau theo nơi.** Trong Vành đai 1, hầu hết bề mặt đã là bê tông nên mật độ nhà mới tạo ra khác biệt, còn nhà cao đi cùng bề mặt mát hơn vào buổi sáng.",
          mv_line(), "**Ba phường nên xem xét trước:** Bạch Mai, Ô Chợ Dừa và Đống Đa. Tỷ lệ đồng thuận của ba phường là 79–87% qua 132 cách tính."])
    k.p("Đóng góp chính là phép thử “đa vũ trụ”: chạy mọi tổ hợp của tám lựa chọn phân tích đã chốt trước, trên cùng một bộ dữ liệu. Trong 237 bài đã tổng hợp, nhóm chưa tìm thấy bài nào làm điều này cho nhân tố của LST đô thị. Mọi kết quả là **mối liên hệ**, không phải bằng chứng nhân quả, và LST không phải nhiệt độ không khí mà người dân cảm nhận.")
    k.toc()


def mv_line():
    d = csv("dvt_doi_ket_luan").query("thoi_diem == 'sang'").set_index("lua_chon").doi_top1.sort_values(ascending=False)
    return f"**Cách phân tích ảnh hưởng mạnh đến kết luận.** Buổi sáng, chỉ cần đổi {CHOICE[d.index[0]].lower()}, xác suất đổi nhân tố đứng đầu là {pct(d.iloc[0])}; đổi {CHOICE[d.index[1]].lower()} là {pct(d.iloc[1])}; đổi ngày ảnh là {pct(d['target'])}."


def intro(k):
    k.h(1, "1. Mở đầu", True)
    k.h(2, "1.1. Vì sao làm đề tài này")
    k.p("Ở Hà Nội, vùng xây dựng thường nóng hơn vùng nhiều cây và nước. Các nghiên cứu trước đã cho thấy điều đó bằng tương quan giữa LST với chỉ số thực vật và chỉ số xây dựng [@VN014,VN022,VN007]. Nhưng để quy hoạch, cần biết rõ hơn: trong các đặc điểm như bề mặt cứng, mật độ nhà, chiều cao, cây, nước, đường, đặc điểm nào quan trọng nhất, và ở đâu.")
    k.p("Tài liệu thế giới trả lời câu hỏi này không thống nhất. Ngay tại Bắc Kinh, hai nghiên cứu dùng cách làm gần giống nhau lại kết luận ngược nhau về cỡ ô mà hình thái 3D có vai trò lớn [@ML005,ML014]. Vì vậy đề tài hỏi thêm: kết luận “nhân tố nào quan trọng nhất” phản ánh thành phố đến đâu, và phản ánh lựa chọn của người phân tích đến đâu?")
    k.h(2, "1.2. Câu hỏi nghiên cứu")
    k.table("Năm câu hỏi và câu trả lời ngắn", [["Câu hỏi", "Trả lời ngắn", "Mục"],
            ["RQ1. Nhân tố nào liên quan mạnh nhất tới LST?", "Buổi sáng: bề mặt không thấm, sau đó là mật độ xây dựng", "5.2"],
            ["RQ2. Có khác nhau theo khu vực không?", "Có. Trong Vành đai 1, bề mặt không thấm đã gần kín nên mật độ nhà nổi lên", "5.3"],
            ["RQ3. Có ổn định theo ngày ảnh và cỡ ô không?", rq3_short(), "5.4"],
            ["RQ4. Lựa chọn phân tích nào làm đổi thứ hạng nhiều nhất?", rq4_short(), "5.6"],
            ["RQ5. Ngày và đêm khác nhau thế nào?", "Ban đêm chiều cao nhà đứng đầu, nhưng chủ yếu đại diện cho vị trí gần trung tâm", "5.5"]], [6.2, 8.3, 1.5])
    k.h(2, "1.3. Đóng góp")
    k.ul(["**Về phương pháp.** Áp dụng phân tích đa vũ trụ [@PP01,TINCAY013] cho nhân tố LST đô thị, và chấm điểm 10 cách xếp hạng bằng dữ liệu mô phỏng có đáp án.", "**Về Hà Nội.** Có LST ban đêm độ phân giải 70 m, có hình thái 2D và 3D, và kiểm định mô hình theo khối không gian.",
          "**Về ứng dụng.** Danh sách phường kèm tỷ lệ đồng thuận, để người dùng biết khuyến nghị nào chắc, khuyến nghị nào chưa."])


def review(k):
    k.h(1, "2. Tổng quan tài liệu")
    k.h(2, "2.1. Cách tìm và chọn")
    k.p("Nhóm tìm trên Europe PMC, DOAJ và Crossref ngày 23/12/2026, được 3.248 bản ghi. Sau khi bỏ trùng còn 2.303, đạt tiêu chí sàng lọc 1.560, chọn 290 bài để đọc theo hạn ngạch từng nhóm chủ đề. Đọc được 268 bài, trong đó **237 bài đủ điều kiện**: 125 bài có toàn văn, 112 bài chỉ có tóm tắt. Bài dài được đọc qua bản rút gọn tối đa 30.000 ký tự. Trong danh mục, bài chỉ đọc tóm tắt có dấu [T].")
    k.p("Hai trợ lý AI đọc và ghi vào một bảng chung; 40 bài được ghi lại lần hai một cách độc lập. Nhân tố đứng đầu khớp 17/18 bài (kappa 0,93), chiều tác động khớp 82/87 (kappa 0,91). Khớp nhau chưa có nghĩa là đúng: khi rà lại toàn bộ 314 ô về chiều tác động và nhân tố đứng đầu với bài gốc, 74 ô phải sửa hoặc bỏ. Lỗi thường gặp là coi độ thoáng bầu trời như chiều cao nhà, hoặc coi bài chỉ xét một nhân tố như bài có xếp hạng. Các bảng dưới đây chỉ dùng ô đã đối chiếu. Riêng cột “cách xử lý mặt nước” chỉ đạt kappa 0,46 nên chỉ để tham khảo.")
    names = {"VN": "Hà Nội và Việt Nam", "SEA": "Đông Nam Á, vùng nhiệt đới", "HINHTHAI": "Hình thái đô thị 2D, 3D", "ML": "Học máy và SHAP", "GWR": "Thống kê không gian, GWR", "DEM": "Ngày và đêm, ECOSTRESS", "SANPHAM": "Sản phẩm LST và sai số", "TINCAY": "Kiểm định và độ tin cậy", "GIAIPHAP": "Giải pháp giảm nhiệt"}
    k.table("Các nhóm tài liệu đã tổng hợp", [["Nhóm", "Số bài", "Tài liệu"]] + [[n, str((M.nhom_tim == g).sum()), C(M[M.nhom_tim == g].ma)] for g, n in names.items()], [5.5, 1.8, 8.7])
    k.h(2, "2.2. Các nghiên cứu đồng ý ở đâu")
    k.p("Trong 118 bài thực nghiệm, **chiều** tác động ban ngày rất thống nhất: xây dựng đi cùng nóng, cây và nước đi cùng mát.")
    ev = pd.read_csv(ROOT / "docs/tong-quan/bang-chung-nhan-to.csv").set_index("nhom")
    lab = {"ISA": "Bề mặt không thấm", "MATDO": "Mật độ xây dựng", "NDBI": "Chỉ số xây dựng NDBI", "CAY": "Tỷ lệ cây xanh", "NDVI": "Chỉ số thực vật NDVI", "NUOC": "Mặt nước", "CAO": "Chiều cao, khối tích nhà"}
    k.table("Chiều tác động ban ngày trong 118 bài thực nghiệm", [["Nhân tố", "Đứng đầu", "Đi cùng nóng", "Đi cùng mát"]] + [[n, str(ev.dung_dau[g]), f"{ev.chieu_duong[g]} {C(SAYS[g, '+']) if ev.chieu_duong[g] else ''}", f"{ev.chieu_am[g]} {C(SAYS[g, '-']) if ev.chieu_am[g] else ''}"] for g, n in lab.items()], [3.8, 1.8, 5.2, 5.2], 10,
            f"“Đứng đầu”: số bài xếp nhân tố này mạnh nhất, trong {NR} bài có xếp hạng.")
    k.p("Vùng khô là ngoại lệ. Ở khoảng hai phần ba thành phố khô hạn, LST ban ngày giảm khi tỷ lệ không thấm tăng [@HINHTHAI016]. Cairo và nhiều đô thị Ấn Độ trước mùa mưa cũng mát hơn vùng quanh vào ban ngày [@DEM014,DEM012].")
    k.h(2, "2.3. Mâu thuẫn ở đâu")
    k.p(f"**Thứ hạng** thì không thống nhất: {NR} bài có xếp hạng chia nhau cho {NG} nhóm nhân tố khác nhau. Thứ hạng đổi theo thành phố [@ML017,HINHTHAI001], theo năm [@VN001], và theo ngày hay đêm [@DEM009,GWR015].")
    k.p(f"Nhóm thử xem cách phân tích có giải thích được khác biệt giữa các bài không. Câu trả lời là **chưa có bằng chứng chắc**: nhân tố đứng đầu không liên quan rõ tới cách đo tầm quan trọng (p = {vn(PV['cach_do'], 2)}), cỡ ô (p = {vn(PV['co_o'], 2)}), hay ngày hoặc đêm (p = {vn(PV['ngay_dem'], 2)}). Việc dùng chỉ số phổ có dấu hiệu liên quan (p = {vn(PV['chi_so_pho'], 2)}), nhưng dấu hiệu này không còn khi tính tới việc thử năm lần. Việc nhóm đọc toàn văn hay chỉ tóm tắt cũng được thử (p = {vn(PV['muc_doc'], 2)}). Các bài khác nhau ở quá nhiều điểm cùng lúc, nên phải thử trên cùng một bộ dữ liệu.")
    k.h(2, "2.4. Các bài thường thiếu gì")
    k.p("Chỉ 15 trong 118 bài nêu có kiểm định chéo, trong đó 6 bài kiểm định theo không gian; 27 bài nêu cách xử lý mặt nước; 45 bài nêu số ngày ảnh. Điều này đáng chú ý, vì khi kiểm định theo không gian, R² có thể giảm nhiều, ví dụ từ 0,40 xuống 0,22 ở Vũ Hán [@ML024].")
    k.h(2, "2.5. Hà Nội đã biết gì, còn thiếu gì")
    k.p("Với Hà Nội, LST năm 2016 khớp với chỉ số xây dựng (R² 0,77) hơn chỉ số thực vật (0,52), nhưng năm 1996 hai chỉ số ngang nhau [@VN014]. Tương quan giữa LST và chỉ số xây dựng mạnh dần theo thời gian [@VN007]. Tăng 10% thực vật gắn với LST mùa hè thấp hơn 0,56 °C [@VN004]. Trong 20 năm, LST ban ngày ở khu xây dựng tăng 2,3–3,0 °C còn ban đêm khoảng 0,18 °C [@VN020]. Các bài đọc được chưa xếp hạng nhân tố hình thái bằng nhiều phương pháp, chưa kiểm định theo khối không gian, và chưa dùng LST ban đêm độ phân giải cao.")
    k.p("Phân tích đa vũ trụ đã quen thuộc trong tâm lý học và y học [@PP01,TINCAY023,TINCAY009]. Trong địa lý, tiền lệ gần nhất dùng “specification curve” để dạy hồi quy không gian với hai quyết định [@TINCAY003]. Với LST, một nghiên cứu so hai cách hồi quy và thấy vai trò của chỉ số thực vật không ổn định [@PP17]. Một nghiên cứu lớn cho thấy các nhóm dùng cùng dữ liệu vẫn có thể ra kết luận khác nhau [@PP03]. Nhóm chưa tìm thấy bài nào áp dụng cho nhân tố LST; một lần tìm trong một ngày chưa đủ để khẳng định là chưa ai làm.")


def data(k):
    k.h(1, "3. Khu vực và dữ liệu")
    k.p("Khu vực là phần trong Vành đai 3, rộng 282,45 km², gồm lõi đô thị phía nam sông Hồng và vùng còn nhiều ruộng ở Đông Anh, Gia Lâm. Khu vực được chia thành 34.879 ô vuông 90 m. Phân tích chính dùng 31.595 ô có mặt nước dưới 50%.")
    k.table("Dữ liệu sử dụng, tất cả đều miễn phí", [["Dữ liệu", "Dùng để tính", "Độ phân giải"],
            ["Landsat 8/9 Collection 2, 8 ngày mùa nóng 2020–2024, khoảng 10 giờ sáng", "LST buổi sáng, NDVI, NDBI, MNDWI", "30 m (kênh nhiệt gốc 100 m)"], ["ECOSTRESS, 3 lượt chiều và 4 lượt tối, đêm", "LST buổi chiều và ban đêm", "70 m"],
            ["ESA WorldCover 2021", "Bề mặt không thấm, cây, cỏ, ruộng, nước, độ phân mảnh", "10 m"], ["Dấu chân công trình có chiều cao", "Mật độ, chiều cao, khối tích nhà", "Từng nhà"], ["OpenStreetMap", "Tỷ lệ diện tích đường", "Vector"],
            ["Dynamic World; GHSL [@PP15]", "Nguồn thay thế để kiểm tra; dân số", "10 m; 100 m"]], [7, 5.8, 3.2], note="Ảnh được xử lý trên Google Earth Engine [@PP14].")
    k.h(2, "3.1. Nhiệt độ bề mặt")
    k.p("Từ 10 ngày Landsat ít mây, nhóm loại 2 ngày (30/5/2021 và 30/9/2022) vì bản đồ còn vệt mây mỏng, tương quan với các ngày khác chỉ 0,30 và −0,11. Với mỗi ngày, LST của từng ô được trừ đi trung vị của cả khu vực, rồi lấy trung bình 8 ngày. Con số này cho biết ô nóng hay mát hơn mức chung bao nhiêu độ. Cách làm này loại phần khác nhau do thời tiết giữa các ngày. Sai số tuyệt đối của LST Landsat ban ngày vào khoảng 2–5 °C tùy thuật toán [@SANPHAM005,SANPHAM001], nên chỉ dùng chênh lệch trong cùng một ảnh.")
    k.h(2, "3.2. Các đặc điểm đô thị")
    k.table("Bảy nhân tố trong phân tích chính", [["Nhân tố", "Đo bằng"], ["Cây xanh", "% diện tích ô có cây"], ["Bề mặt không thấm", "% diện tích ô là nhà, đường, sân bê tông"], ["Mật độ xây dựng", "% diện tích ô nằm dưới mái nhà"], ["Chiều cao", "Chiều cao nhà trung bình"], ["Đường", "% diện tích ô là đường"],
            ["Mặt nước", "% mặt nước và khoảng cách tới nước"], ["Phân mảnh", "Mức chia cắt của đất xây dựng (mật độ cạnh)"]], [5, 11])
    k.p("Bốn nguồn bề mặt không thấm cho giá trị trung bình rất khác nhau, từ 22% đến 57%. WorldCover khớp với dấu chân nhà nhất (bỏ sót 7,6%, nhận nhầm 1,9%) nên được chọn làm nguồn chính. Bảy nhân tố có mức trùng thông tin chấp nhận được (VIF lớn nhất 6,6). Nếu đưa tất cả biến đã tính vào cùng lúc, VIF lên tới 379.")


def methods(k):
    k.h(1, "4. Phương pháp")
    k.p("Thiết kế phân tích được ghi lại và khóa trên git **trước khi** xếp hạng nhân tố, kèm các dự đoán. Những thay đổi sau đó được ghi riêng (Phụ lục B).")
    k.h(2, "4.1. Mô hình và cách kiểm định")
    k.p("Mô hình chính là XGBoost [@PP04]. Đóng góp của từng nhân tố tính bằng SHAP [@PP06]: với mỗi ô, SHAP cho biết mỗi nhân tố cộng thêm hay bớt đi bao nhiêu độ so với mức trung bình. Ô gần nhau thường giống nhau, nên chia ngẫu nhiên để kiểm tra sẽ cho điểm quá đẹp. Nhóm chia khu vực thành khối vuông 1.500 m và kiểm tra trên các khối mô hình chưa thấy [@PP12]. Khoảng tin cậy tính bằng cách rút lại các khối, 200 lần cho buổi sáng, 100 lần cho buổi chiều và ban đêm.")
    k.h(2, "4.2. Mười cách xếp hạng")
    k.p("Để tránh phụ thuộc một phương pháp, nhóm dùng 10 cách: tương quan Spearman; hệ số chuẩn hóa OLS; phân rã R² kiểu LMG [@PP10]; mô hình sai số không gian; GeoDetector [@PP11]; SHAP, hoán vị và gain của XGBoost; hoán vị và MDI của rừng ngẫu nhiên [@PP05].")
    k.h(2, "4.3. Khác biệt theo không gian")
    k.p("Moran's I [@PP16] đo mức độ tụ cụm của LST. Gi* [@PP07] tìm cụm nóng, cụm mát, có hiệu chỉnh cho việc kiểm định nhiều ô cùng lúc [@PP13]. GWR [@PP08] ước lượng một bộ hệ số riêng cho từng nơi. Bản mở rộng MGWR [@PP09] cho mỗi nhân tố một phạm vi ảnh hưởng riêng. Mã GWR tự viết được đối chiếu với gói mgwr và cho kết quả trùng khớp.")
    k.h(2, "4.4. Mô phỏng có đáp án")
    k.p("Nhóm giữ nguyên biến thật của Hà Nội nhưng tự đặt mức đóng góp của từng nhân tố để tạo LST giả. Vì đã biết đáp án, có thể đếm mỗi phương pháp tìm đúng bao nhiêu lần. Có 16 trường hợp, mỗi trường hợp 50 lần, mỗi lần lấy ngẫu nhiên 6.000 ô của lưới 150 m.")
    k.h(2, "4.5. Đa vũ trụ")
    k.p("Một nhóm nghiên cứu khác, làm đúng, vẫn có thể chọn ngày ảnh, cỡ ô hay nguồn dữ liệu khác. Thay vì chọn một, nhóm chạy **tất cả**: 13 cách lấy ngày ảnh × 4 cỡ ô × 3 cách xử lý nước × 2 khu vực × 4 nguồn bề mặt không thấm × 2 cách đo chiều cao × 2 bộ biến × 10 cách xếp hạng = **49.920 xếp hạng**. Một kết luận được gọi là:")
    k.table("Các mức độ chắc của kết luận, đặt trước khi chạy", [["Đúng ở bao nhiêu cách phân tích", "Gọi là"], ["Từ 90%", "Vững"], ["75–90%", "Khá vững"], ["50–75%", "Mong manh"], ["Dưới 50%", "Không kết luận được"]], [8, 8])


def results(k):
    k.h(1, "5. Kết quả")
    k.h(2, "5.1. Nơi nào nóng")
    k.p("LST tụ cụm rất mạnh (Moran's I = 0,91). Có 29% số ô thuộc cụm nóng và 30% thuộc cụm mát. Tỷ lệ ô nóng cao nhất ở Đống Đa (94%), Thanh Xuân và Hai Bà Trưng (84%), thấp nhất ở Đông Anh (4%). Khoảng 57% dân số trong vùng sống ở 20% số ô nóng nhất.")
    k.fig("ban_do_nong", "Bề mặt nóng, mát buổi sáng và các cụm nóng, mát. Đường đen: Vành đai 1, 2, 3. Vùng trắng: mặt nước.", "Hai bản đồ Hà Nội trong Vành đai 3. Phần phía nam sông Hồng nóng hơn trung vị, phần Đông Anh phía bắc mát hơn.")
    k.h(2, "5.2. RQ1: Nhân tố nào liên quan mạnh nhất")
    k.p("Buổi sáng, mô hình giải thích được 85% khác biệt LST ở các khối chưa thấy. **Bề mặt không thấm** đóng góp 54% (49–59%), **mật độ xây dựng** 16% (12–22%). Cả 10 cách xếp hạng và cả 200 lần rút lại đều đặt bề mặt không thấm ở vị trí đầu.")
    k.fig("dong_gop", "Tỷ trọng đóng góp của bảy nhân tố (SHAP). Vạch đen: khoảng tin cậy 95%.", "Biểu đồ cột ngang cho ba thời điểm. Buổi sáng bề mặt không thấm 54%; buổi chiều 39%; ban đêm chiều cao 31%, không thấm 23%.")
    k.fig("hang_phuong_phap", "Thứ hạng nhân tố theo 10 cách tính. 1 là mạnh nhất.", "Bảng màu thứ hạng. Buổi sáng mọi phương pháp xếp bề mặt không thấm thứ nhất, mật độ xây dựng thứ hai. Ban đêm các phương pháp không thống nhất.", 15.5)
    k.p("LST tăng đều theo bề mặt không thấm, không thấy ngưỡng rõ. Từ ô gần như không có bê tông tới ô kín bê tông, phần cộng thêm trong mô hình chênh khoảng 7 °C.")
    k.fig("dap_ung", "Phần mỗi đặc điểm cộng vào LST buổi sáng. Dải nhạt: 80% số ô.", "Bốn đường: không thấm tăng từ âm 3,5 tới dương 3,3 độ; mật độ xây dựng tăng nhẹ; cây xanh gần như phẳng; mặt nước giảm nhẹ.")
    k.h(3, "Cây xếp gần cuối, vậy trồng cây có ích không?")
    k.p("Có. Thứ hạng thấp của cây là do cách đặt câu hỏi. Khi mô hình đã biết phần bê tông, phần cây còn lại chỉ phân biệt cây với ruộng và cỏ, vốn cũng mát. Câu hỏi có ích cho quy hoạch là: nếu 10% diện tích ô là cây **thay cho** bê tông thì sao? Khi đó LST thấp hơn 0,77 °C (0,74–0,80); nếu giữ nguyên nhà và đường là 0,55 °C.")
    k.fig("thay_the", "Chênh lệch LST buổi sáng khi lớp phủ khác thay cho 10% bề mặt không thấm. Vạch ngang: khoảng tin cậy 95%.", "Nước âm 1,46 độ, ruộng âm 0,93, cây âm 0,77, cỏ âm 0,74, đất trống âm 0,44 khi chỉ xét lớp phủ.", 14)
    k.p("Các con số này gần với tài liệu: 0,56 °C cho mỗi 10% thực vật mùa hè ở Hà Nội [@VN004], và 0,075 °C cho mỗi 1% cây ở 392 đô thị châu Âu [@GIAIPHAP001]. Mô hình phi tuyến của đề tài cho mức thấp hơn, trung bình 0,34 °C.")
    k.h(2, "5.3. RQ2: Khác nhau theo khu vực")
    k.p("Khi xét theo từng nơi (GWR), R² tăng từ 0,80 lên 0,91. Điểm khác biệt chính nằm ở lõi đô thị.")
    k.table("Quan hệ với LST buổi sáng theo vành đai (GWR)", [["Vùng", "Bề mặt không thấm trung bình", "Không thấm đi cùng nóng", "Mật độ nhà đi cùng nóng", "Nhà cao đi cùng mát"], ["Trong Vành đai 1", "80%", "37% số ô", "87%", "91%"], ["Vành đai 1–2", "48%", "79%", "83%", "38%"], ["Vành đai 2–3", "44%", "87%", "89%", "31%"]], [3.6, 3.4, 3.2, 3, 2.8],
            note="Các tỷ lệ là phần số ô có hệ số có ý nghĩa thống kê.")
    k.fig("ban_do_gwr", "Hệ số GWR theo từng nơi. Đỏ: đi cùng nóng; xanh: đi cùng mát.", "Ba bản đồ hệ số. Bề mặt không thấm đỏ gần khắp nơi trừ phía tây nam lõi; chiều cao nhà xanh nhạt ở toàn bộ phía nam sông Hồng.")
    k.ul(["**Trong Vành đai 1**, phần lớn các ô đều gần kín bê tông nên không còn khác biệt để so. Lúc này mật độ mái nhà mới tạo ra khác biệt.", "**Nhà cao** ở phía nam sông Hồng đi cùng bề mặt mát hơn một chút buổi sáng. Có thể do bóng đổ; dữ liệu chưa cho phép khẳng định. Ở Bắc Kinh, nhà cao trung bình trên 15 m cũng có xu hướng đi cùng LST thấp hơn [@ML005]; ở New York, nhà cao làm nhiệt độ tán cây ban ngày tăng ít hơn [@DEM022].",
          "Nhóm cũng chạy MGWR ở lưới 300 m, nhưng phạm vi ảnh hưởng của mật độ nhà chạm mức nhỏ nhất cho phép (40 ô). Vì vậy kết quả MGWR không được dùng để kết luận."])
    k.h(2, "5.4. RQ3: Có ổn định theo ngày ảnh và cỡ ô không"); rq3(k)
    k.h(2, "5.5. RQ5: Ngày và đêm")
    k.p("Ban đêm khu vực bớt chênh lệch hẳn: 90% số ô nằm trong khoảng ±1,5 °C, so với khoảng ±6 °C buổi sáng. Mô hình giải thích được 51% khác biệt ban đêm và 35% buổi chiều, thấp hơn buổi sáng (85%).")
    k.ul(["**Chiều cao nhà** đứng đầu ban đêm với 31% (25–37%), bề mặt không thấm 23%.", "**Mặt nước đổi vai.** Buổi sáng mát, ban đêm ấm hơn xung quanh: 10% mặt nước thay cho bê tông gắn với LST cao hơn 0,10 °C.", "**Cây** vẫn đi cùng mát nhưng yếu: 10% cây thay cho bê tông gắn với −0,13 °C."])
    k.p("Nhóm nghi ngờ chiều cao chỉ thay mặt cho “gần trung tâm” nên kiểm tra thêm. Khi đưa khoảng cách tới Hoàn Kiếm vào mô hình, tỷ trọng của chiều cao giảm từ 32% xuống 18% (32% là của một lần chạy, 31% ở trên là trung vị các lần rút lại). Khi chỉ so các ô trong bán kính 1–3 km với nhau, chiều cao tụt xuống hạng 6 trên 7. Vì vậy **không nên** kết luận rằng một tòa nhà cao làm ô của nó nóng hơn về đêm. Nếu chỉ dựa vào SHAP, báo cáo đã viết sai điều này.")
    k.h(2, "5.6. RQ4: Lựa chọn phân tích nào làm đổi kết luận"); rq4(k)
    k.h(2, "5.7. Phương pháp nào tìm đúng khi biết trước đáp án")
    k.p("Các đặc điểm đô thị thường đi cùng nhau: nơi nhiều bê tông cũng nhiều nhà. Khi đó các phương pháp khác nhau rõ. XGBoost hoán vị tìm đúng nhân tố mạnh nhất 95% số lần; tương quan Spearman và GeoDetector chỉ 54–58%. Khi xáo trộn để các đặc điểm không còn đi cùng nhau, mọi phương pháp đều đúng trung bình từ 83%.")
    k.fig("mo_phong", "Tỷ lệ tìm đúng nhân tố mạnh nhất trong dữ liệu mô phỏng (trung bình 8 trường hợp × 50 lần mỗi điểm).", "Biểu đồ chấm: XGBoost hoán vị 95%, mô hình sai số không gian 84%, rừng ngẫu nhiên hoán vị 83%, OLS và SHAP 80%, LMG 69%, MDI 65%, gain 64%, GeoDetector 58%, Spearman 54%.", 14.5)
    k.p("Cần đọc kết quả này cẩn thận. “Đáp án” được định nghĩa là phần đóng góp **riêng** của từng nhân tố. Định nghĩa này bất lợi cho tương quan và LMG, vốn cố ý tính cả phần chung.")
    k.h(2, "5.8. Kết quả có đúng cho thành phố khác không")
    k.p("Nhóm lặp lại bản rút gọn ở Đà Nẵng, Huế và TP.HCM với cùng một bộ dữ liệu mở. Bề mặt không thấm chỉ đứng đầu ở Hà Nội và TP.HCM. Ở Đà Nẵng, cây đứng đầu; ở Huế, chiều cao công trình đứng đầu, sát với bề mặt không thấm.")
    k.fig("thanh_pho", "Bốn thành phố: thứ hạng nhân tố và mức ổn định theo số ngày ảnh.", "Trái: bảng thứ hạng của bốn thành phố. Phải: với một ngày ảnh, nhóm ba nhân tố đứng đầu khớp 58% ở Huế và 73% ở Đà Nẵng; với 8 ngày đạt 98 đến 100%.")
    k.p("Nhóm chia ngẫu nhiên các ngày ảnh thành hai nửa không trùng nhau, lấy một nửa làm chuẩn rồi thử với ít ngày hơn ở nửa kia (40 lần). Với **một ngày**, nhóm ba nhân tố đứng đầu chỉ khớp ở 58% (Huế) và 73% (Đà Nẵng) số lần. Ba ngày đạt 90–93%, năm ngày 95–98%, **tám ngày 98–100%**. Riêng nhân tố đứng đầu ở Huế không ổn định dù thêm ngày (35–48%), vì hai nhân tố đầu gần bằng nhau. Trường hợp như vậy nên báo “ngang nhau”. TP.HCM chỉ có 3 ngày đạt nên không kết luận chắc.")
    k.h(2, "5.9. Phần phụ: từ năm 2000 tới nay")
    k.p("Trong 6 mốc năm, chỉ 2000, 2005 và 2015 có đủ dữ liệu (từ 86% số ô). Vùng trong Vành đai 1 nóng hơn trung vị khu vực 5,2 °C, 4,4 °C và 3,7 °C ở ba mốc này. Khoảng cách hẹp lại phù hợp với việc vùng ngoài được xây thêm, nhưng ba mốc là quá ít để kết luận xu hướng.")


def st_row(name):
    s = csv("dvt_on_dinh")
    return s[s.thay_doi == name].set_index("phuong_phap").reindex(list(METHOD))


def rq3_short():
    a, b = st_row("ngay_anh"), st_row("co_o")
    return f"Có, với phân tích chính. Kendall's W (SHAP): {vn(a.kendall_w['xgb_shap'], 2)} giữa 8 ngày, {vn(b.kendall_w['xgb_shap'], 2)} giữa 4 cỡ ô"


def rq4_short():
    d = csv("dvt_doi_ket_luan").query("thoi_diem == 'sang'").set_index("lua_chon").doi_top1.sort_values(ascending=False)
    return f"{CHOICE[d.index[0]]} ({pct(d.iloc[0])}), rồi {CHOICE[d.index[1]].lower()} ({pct(d.iloc[1])})"


from report_multiverse import discussion_mv, prediction_rows, rq3, rq4  # noqa: E402  (phần chữ viết sau khi có kết quả đa vũ trụ)


def discussion(k):
    k.h(1, "6. Thảo luận")
    discussion_mv(k)
    k.h(2, "6.2. So với tài liệu")
    k.ul(["**Phù hợp.** Ba nhân tố xây dựng (bề mặt không thấm, chỉ số xây dựng, mật độ xây dựng) đứng đầu ở " + str(int(RANKED.top1.isin(["ISA", "NDBI", "MATDO"]).sum())) + " trên " + str(NR) + " bài có xếp hạng, nhiều hơn mọi nhóm khác. Hà Nội cũng vậy. Chiều tác động của cây, nước, mật độ nhà giống đa số các bài.", "**Khác.** Ở Thiên Tân, một bài báo cáo chiều cao nhà và cây chi phối LST ban đêm [@DEM009]; bài này có vài số liệu không khớp nhau nên chỉ dùng để so sánh. Hà Nội cũng cho kết quả này khi nhìn thoáng qua, nhưng phép kiểm tra theo khoảng cách cho thấy phần lớn là hiệu ứng vị trí. Các bài khác nên thử phép kiểm tra này.",
          "**Trái với dự đoán của nhóm.** Chia ngẫu nhiên chỉ cho R² buổi sáng cao hơn chia khối 0,01, không phải 0,05 trở lên. Lý do có thể là bảy đặc điểm đã giải thích gần hết phần biến đổi theo không gian."])
    k.h(2, "6.3. Hạn chế")
    k.ul(["**LST không phải nhiệt độ không khí.** Ở châu Âu, vào ban ngày, 1% cây gắn với LST giảm 0,075 °C nhưng nhiệt độ không khí chỉ giảm 0,006 °C [@GIAIPHAP001]. Không được đọc các con số ở đây như mức mát mà người dân cảm nhận.", "**Liên hệ, không phải nhân quả.** Dữ liệu chụp tại một thời kỳ, không có so sánh trước và sau can thiệp.",
          "**Ít ngày ảnh.** Tám buổi sáng trời quang không đại diện cho mọi ngày hè. Ban đêm chỉ có 4 lượt, vào các giờ khác nhau.", "**Dữ liệu lệch năm.** Dấu chân nhà và WorldCover quanh năm 2021, còn ảnh nhiệt từ 2020 đến 2024.", "**Nguồn bề mặt không thấm chưa được kiểm tại chỗ.** Đã chuẩn bị 150 điểm mẫu nhưng chưa có người kiểm.",
          "**Đa vũ trụ không bao hết.** Các nhánh do nhóm chọn và được tính nặng như nhau. Tỷ lệ phần trăm mô tả tập lựa chọn này, không phải xác suất đúng.", "**Tổng quan thiên về bài mở và tiếng Anh.** Còn 22 bài đã chọn nhưng không lấy được nội dung, phần lớn thu phí và nhiều bài sát đề tài."])


def planning(k):
    k.h(1, "7. Đề xuất quy hoạch")
    k.p("Nhóm xếp ưu tiên các phường theo hai tiêu chí: bề mặt nóng và nhiều người sống. Vì có nhiều cách tính hợp lý, nhóm thử 132 cách (thời điểm, cách đo độ nóng, cách tính dân số, xử lý mặt nước). **Tỷ lệ đồng thuận** là phần các cách đưa phường vào nhóm 25% đứng đầu, trong đó sáng, chiều và đêm được tính nặng bằng nhau. Nếu đếm mọi cách như nhau, buổi sáng lấn át (9 trên 11 thời điểm) và tỷ lệ cao hơn: Ô Chợ Dừa và Bạch Mai 92%, Văn Miếu 90%, Kim Liên 88%, Đống Đa 86%. Vì vậy Văn Miếu và Kim Liên cũng đáng xem xét nếu chỉ quan tâm buổi sáng. Ngày nào phường bị mây che quá nửa số ô thì không tính ngày đó cho phường.")
    k.fig("phuong", "Tỷ lệ đồng thuận về phường ưu tiên.", "Bản đồ và biểu đồ cột: Bạch Mai 87%, Ô Chợ Dừa 84%, Đống Đa 79%, Cửa Nam 74%, Hoàn Kiếm 67%, các phường khác thấp hơn.")
    t = csv("phuong_uu_tien").head(7)
    k.table("Bảy phường có tỷ lệ đồng thuận cao nhất", [["Phường", "Đồng thuận", "Nóng hơn trung vị", "Người/km²", "Mái nhà", "Cây"]] + [[r.phuong.replace("Phường ", ""), f"{pct(r.dong_thuan)} ({r.muc})", vn(r.LST_tb8) + " °C", f"{r.nguoi_km2:,.0f}".replace(",", "."), pct(r.mai), pct(r.cay)] for r in t.itertuples()], [4.6, 3.8, 2.6, 2.2, 1.5, 1.3])
    k.table("Hướng can thiệp theo loại khu vực", [["Khu vực", "Đặc điểm", "Hướng nên xem xét", "Độ chắc"],
            ["Phường lõi: Bạch Mai, Ô Chợ Dừa, Đống Đa", "Bê tông 89–94%, mái 31–40%, cây 4–9%", "Mái mát, mái xanh; cây trên đường và sân nhỏ. Thử nghiệm quy mô nhỏ và đo trước, sau", "Vị trí: khá vững. Hiệu quả của mái: chưa đo trong đề tài"],
            ["Vùng xây dựng còn nhiều sân, bãi", "Nền cứng ngoài nhà nhiều", "Thay một phần nền cứng bằng cây bóng mát", "Vừa: 10% diện tích gắn với −0,55 đến −0,77 °C"], ["Đông Anh, Gia Lâm, bãi sông", "Bê tông 20–35%, còn ruộng, cây, nước", "Giữ ruộng, cây, mặt nước khi đô thị hóa", "Khá: quan hệ rõ ở hầu hết các ô"]], [3.7, 4, 4.8, 3.5], 10)
    k.p("Về mái mát, thử nghiệm ở Melbourne cho thấy sơn phản xạ làm bề mặt mái mát hơn 8,7–34,2 °C [@GIAIPHAP008]; mô hình cho vùng Seoul cuối thế kỷ này cho thấy mái mát phủ rộng có thể giảm căng thẳng nhiệt [@GIAIPHAP009]. Cả hai nơi có khí hậu khác Hà Nội, và nhóm mới đọc tóm tắt hai bài này. Về cây, mô phỏng cho các khu đô thị mới của Hà Nội cho thấy phủ xanh 30% bằng rừng hỗn giao giảm nhiệt độ không khí tới 0,5 °C [@VN018].")
    k.p("Danh sách phường chỉ dựa vào bề mặt nóng và số dân. Trước khi dùng, cần bổ sung người già, trẻ em, thu nhập, điều kiện nhà ở và đo nhiệt độ không khí tại chỗ.")


def conclusion(k):
    k.h(1, "8. Kết luận")
    k.ul(["Buổi sáng mùa nóng, bề mặt không thấm là nhân tố liên quan mạnh nhất tới LST trong Vành đai 3, tiếp theo là mật độ xây dựng.", "Trong lõi đô thị đã kín bê tông, mật độ mái nhà quan trọng hơn. Giải pháp nên khác với vùng ven.",
          "Ban đêm bức tranh khác hẳn. Không nên suy từ ảnh ban ngày ra ban đêm.", "Câu trả lời “nhân tố nào quan trọng nhất” phụ thuộc đáng kể vào cách phân tích. Nên báo kèm độ chắc, tối thiểu dùng hai cách xếp hạng và 8 ngày ảnh.", "Ba phường Bạch Mai, Ô Chợ Dừa, Đống Đa nên được khảo sát trước."])
    k.p("**Hướng tiếp theo:** đo nhiệt độ không khí tại ba phường, kiểm 150 điểm bề mặt không thấm, thêm ảnh ban đêm, và áp dụng phép thử đa vũ trụ cho thành phố khác.")


def appendix(k):
    k.h(1, "Phụ lục A. Danh sách kiểm tra khi báo cáo nhân tố LST", True)
    k.p("Rút ra từ kết quả đa vũ trụ, mô phỏng và những thông tin mà 118 bài thường không nêu.")
    k.table(None, [["Cần nêu", "Vì sao", "Đề tài này"], ["Số ngày ảnh, giờ chụp, cách gộp", "Một ngày ảnh có thể cho nhóm đứng đầu khác", "8 ngày sáng, 3 lượt chiều, 4 lượt đêm"], ["Cách xử lý mặt nước", "Đổi hệ số và thứ hạng", "Bỏ ô có nước từ 50%; thử 3 cách"],
            ["Nguồn bề mặt không thấm và kết quả kiểm", "Các nguồn lệch nhau nhiều", "So 4 nguồn; chưa kiểm tại chỗ"], ["Cỡ ô, và ít nhất một cỡ khác", "Thứ hạng có thể đổi", "90, 120, 150, 300 m"], ["Mức trùng thông tin giữa các biến", "Làm sai thứ hạng", "VIF tối đa 6,6"],
            ["Ít nhất hai cách xếp hạng, một cách là hoán vị", "Lựa chọn ảnh hưởng mạnh tới kết luận", "10 cách"], ["Kiểm định theo khối không gian và cỡ khối", "Chia ngẫu nhiên có thể quá lạc quan", "Khối 1,5 km; thử 0,5–5 km"],
            ["Phép thử “gần trung tâm”", "Chiều cao có thể chỉ thay mặt cho vị trí", "Có"], ["Khoảng tin cậy của thứ hạng", "Hai nhân tố sát nhau thì không nên xếp hạng", "Rút lại khối 200 lần"], ["Nói rõ LST khác nhiệt độ không khí", "Tránh hiểu quá mức", "Có"]], [5.4, 5.6, 5], 10)
    k.h(1, "Phụ lục B. Dự đoán ghi trước và kết quả")
    k.table(None, [["Dự đoán, ghi trước khi chạy", "Kết quả", "Đúng?"]] + prediction_rows(), [6.4, 7.6, 2], 10)
    k.p("Thay đổi sau khi khóa thiết kế: chọn cửa sổ GWR bằng kiểm định có vùng đệm thay cho AICc, vì AICc chọn cửa sổ quá nhỏ; thêm ba phép thử thăm dò (thay thế lớp phủ, chiều cao ban đêm, cỡ khối). Trước khi khóa, nhóm đã xem tương quan và OLS trên một bộ ảnh cũ, nên đây không phải đăng ký trước hoàn toàn.")
    k.h(1, "Phụ lục C. Dữ liệu, mã và công cụ AI")
    k.p("Mã, kết quả, bảng 237 bài và nhật ký quyết định nằm trong kho mã của đề tài. Trợ lý AI Claude viết và chạy mã, đọc và mã hóa tài liệu, và soạn bản thảo báo cáo này theo kế hoạch nhóm đã duyệt. Mỗi DOI được đối chiếu tên bài với Crossref. **Nhóm cần đọc lại các bài cốt lõi, kiểm các con số chính và khai báo việc dùng AI theo quy định của trường trước khi nộp.**")


def main():
    k = Kit()
    k.d.core_properties.title, k.d.core_properties.author, k.d.core_properties.language = "Đặc trưng không gian đô thị và nhiệt độ bề mặt tại Hà Nội", "", "vi-VN"
    for f in (front, intro, review, data, methods, results, discussion, planning, conclusion, appendix):
        f(k)
    rest = [m for m in M.ma if m not in k.order]
    print("bài chưa được trích dẫn:", rest)
    k.h(1, "Tài liệu tham khảo", True)
    k.p("Xếp theo thứ tự xuất hiện. [T]: nhóm mới đọc tóm tắt. [P]: nguồn gốc của phương pháp hoặc dữ liệu, dẫn để ghi công, không nằm trong 237 bài đã mã hóa.")
    k.references()
    out = ROOT / "reports/final/bao-cao-tong-ket.docx"
    k.d.save(out)
    print("Đã lưu", out.name, "|", len(k.order), "tài liệu,", k.nf, "hình,", k.nt, "bảng")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
