# Câu hỏi phản biện

Mỗi câu gồm câu trả lời ngắn, bằng chứng và **điểm yếu còn lại**. Khi bảo vệ, nên tự nói điểm yếu trước khi bị hỏi.

## A. Đề tài và dữ liệu

### 1. Vì sao không dùng ảnh trung vị 2000–2025 làm chính?
- **Trả lời.** Ảnh trung vị thiếu tới 52–62% ô ở vài mốc. Dữ liệu nhà cửa chỉ có quanh năm 2019–2021 nên không ghép được với năm 2000.
- **Bằng chứng.** NK-001, NK-020.
- **Điểm yếu.** Tám buổi sáng trời quang không đại diện cho mọi ngày hè.

### 2. SHAP cho LST đã có hàng trăm bài, đề tài này mới ở đâu?
- **Trả lời.** Không đề xuất thuật toán mới. Đề tài hỏi: kết luận “nhân tố nào đứng đầu” có đứng vững khi đổi cách phân tích không?
- **Bằng chứng.** NK-002, NK-003, NK-017; [GAP-ANALYSIS](../GAP-ANALYSIS.md).
- **Điểm yếu.** Chỉ được nói “chưa tìm thấy”, không nói “chưa ai làm”. Còn 22 bài đã chọn nhưng chưa lấy được, phần lớn thu phí.

### 3. Vì sao loại 2 trong 10 ngày ảnh? Có phải vì chúng cho kết quả xấu?
- **Trả lời.** Không. Tiêu chí dựa trên tương quan giữa bản đồ của các ngày, đặt trước khi xem xếp hạng. Hai ngày này chỉ đạt 0,30 và −0,11, các ngày khác 0,89–0,96.
- **Bằng chứng.** NK-007. Đa vũ trụ có một nhánh thêm lại 2 ngày này.
- **Điểm yếu.** Ngưỡng 0,75 do nhóm chọn, nhưng hai nhóm cách nhau rất xa nên ngưỡng khác cũng cho cùng kết quả.

### 4. Bề mặt không thấm lấy từ ảnh vệ tinh, có đúng không?
- **Trả lời.** So với dấu chân nhà và đường, WorldCover bỏ sót 7,6% và nhận nhầm 1,9%, tốt nhất trong các nguồn thử.
- **Bằng chứng.** NK-009, `isa_so_sanh.csv`.
- **Điểm yếu.** Chưa có người kiểm bằng mắt. 150 điểm mẫu đang chờ sinh viên.

### 5. LST có phải là cái nóng người dân cảm thấy không?
- **Trả lời.** Không. Đây là nhiệt độ của mái, mặt đường, tán cây. Ở châu Âu, 1% cây đi kèm LST thấp hơn 0,075 °C nhưng không khí chỉ thấp hơn 0,006 °C (GIAIPHAP001).
- **Điểm yếu.** Đề tài không có số đo nhiệt độ không khí ở Hà Nội.

## B. Kết quả chính

### 6. Mô hình xếp cây gần cuối, sao vẫn khuyên trồng cây?
- **Trả lời.** Thứ hạng trả lời câu “cây khác ruộng, cỏ thế nào khi lượng bê tông giữ nguyên”. Quy hoạch cần câu khác: “thay bê tông bằng cây thì sao”. Khi đó LST thấp hơn 0,55–0,77 °C cho mỗi 10% diện tích.
- **Bằng chứng.** NK-014, NK-016, `thay_the_lop_phu.csv`.
- **Điểm yếu.** Phần này thêm sau khi khóa thiết kế. Mô hình phi tuyến cho mức thấp hơn (0,34 °C). Đây là liên hệ, không phải hiệu quả đo trước và sau khi trồng.

### 7. Nhà cao có làm đêm nóng hơn không?
- **Trả lời.** Chưa kết luận được. Chiều cao đứng đầu ban đêm, nhưng khi thêm khoảng cách tới trung tâm thì tỷ trọng giảm từ 32% xuống 18%. Khi so các ô gần nhau, nó xuống hạng 6 trên 7.
- **Bằng chứng.** NK-016, `chieu_cao_ban_dem.csv`.
- **Điểm yếu.** Chỉ có 4 lượt ảnh đêm. Mô hình giải thích 51% khác biệt.

### 8. R² 0,85 có bị “học thuộc” không?
- **Trả lời.** Mô hình được kiểm trên các khối 1,5 km chưa thấy. Chia ngẫu nhiên cũng chỉ cao hơn 0,01.
- **Bằng chứng.** NK-012, `co_khoi_do_nhay.csv`, kiểm thử “không khối nào ở hai phần” trong `kiem_thu.py`.
- **Điểm yếu.** Chỉ kiểm trong Hà Nội. Không nói được mô hình dùng cho thành phố khác.

### 9. Sao không dùng kết quả MGWR, vốn hiện đại hơn GWR?
- **Trả lời.** Cửa sổ của mật độ xây dựng chạm mức nhỏ nhất cho phép, dấu hiệu mô hình đang bám nhiễu.
- **Bằng chứng.** NK-013, NK-022, `mgwr_bang_thong.csv`.
- **Điểm yếu.** Bản đồ GWR cũng chỉ nên đọc ở quy mô vài km.

## C. Điểm mới

### 10. Vì sao gọi kết quả là “mong manh” khi bê tông đứng đầu tới 74,3%?
- **Trả lời.** Ngưỡng “khá vững” đặt trước khi chạy là 75%. Kết quả thiếu 0,7 điểm, và nhóm không đổi ngưỡng sau khi thấy số. Điều vững là bê tông thuộc nhóm 3 đứng đầu (96%).
- **Bằng chứng.** NK-026, `dvt_tom_tat.csv`, mục 5 của kế hoạch đã khóa.
- **Điểm yếu.** Ngưỡng 75% và 90% là quy ước. Các nhánh nặng bằng nhau nên 74,3% không phải xác suất đúng.

### 11. Có phải nhóm chọn WorldCover vì nó cho kết quả đẹp?
- **Trả lời.** Không. WorldCover được chọn vì khớp dấu chân nhà và đường nhất, trước khi chạy đa vũ trụ. Nhưng đúng là nó thuận lợi nhất: bê tông đứng đầu 92%, còn ba nguồn kia 66–70%. Báo cáo nêu cả bốn.
- **Bằng chứng.** NK-009, NK-026, `dvt_theo_muc.csv`.
- **Điểm yếu.** Chưa kiểm tại chỗ 150 điểm. Chưa tách được khả năng WorldCover trùng tín hiệu với cây xanh.

### 12. Cách xếp hạng làm đổi kết luận nhiều nhất. Vậy nên tin cách nào?
- **Trả lời.** Không cách nào đúng cho mọi câu hỏi. Tương quan tính cả phần chung giữa các nhân tố; hoán vị chỉ tính phần riêng. Trong mô phỏng, hoán vị trên XGBoost tìm đúng phần riêng nhiều nhất. Nên dùng ít nhất hai cách và nói rõ câu hỏi.
- **Bằng chứng.** NK-018, NK-026, `dvt_doi_ket_luan.csv`: đổi cách xếp hạng làm đổi nhân tố đứng đầu 34%, đổi ngày ảnh 17%.
- **Điểm yếu.** Mô hình sai số không gian xếp mặt nước đứng đầu (42%) trên bê tông (39%). Nhóm chưa giải thích trọn vẹn khác biệt này.

### 13. Phép mô phỏng có thiên vị phương pháp hoán vị không?
- **Trả lời.** Có một phần. Đáp án được định nghĩa là phần đóng góp **riêng** của từng nhân tố. Tương quan và LMG cố ý tính cả phần chung nên chịu thiệt.
- **Bằng chứng.** NK-018, `mo_phong_tom_tat.csv`.
- **Điểm yếu.** Dữ liệu giả không có tương tác giữa các nhân tố.

### 14. Kết quả có đúng cho thành phố khác không?
- **Trả lời.** Không tự động đúng. Bề mặt không thấm đứng đầu ở Hà Nội và TP.HCM. Đà Nẵng là cây, Huế là chiều cao sát với bề mặt không thấm.
- **Bằng chứng.** NK-019, NK-022.
- **Điểm yếu.** Dữ liệu ở đó thô hơn; TP.HCM chỉ có 3 ngày ảnh.

### 15. Cần bao nhiêu ngày ảnh?
- **Trả lời.** Nên có 5–8 ngày. Dùng một ngày, nhóm 3 nhân tố đầu chỉ khớp 58–73% số lần.
- **Bằng chứng.** NK-022, `bao_nhieu_ngay.csv`.
- **Điểm yếu.** Mới thử ở hai thành phố miền Trung, chưa phải quy tắc chung.

## D. Đề xuất quy hoạch

### 16. Vì sao chọn Bạch Mai, Ô Chợ Dừa, Đống Đa?
- **Trả lời.** Qua 132 cách tính, tỷ lệ đồng thuận của ba phường là 87%, 84% và 79%, với sáng, chiều, đêm nặng bằng nhau.
- **Bằng chứng.** NK-021, NK-022, `phuong_uu_tien.csv`.
- **Điểm yếu.** Trọng số ảnh hưởng tới danh sách: nếu đếm mọi cách như nhau, Văn Miếu (90%) và Kim Liên (88%) vượt Đống Đa (86%). Không phường nào đạt mức “vững” (90%) khi cân ba thời điểm. Danh sách chưa tính tuổi, thu nhập, điều kiện nhà ở.

### 17. Mái mát có hiệu quả ở Hà Nội không?
- **Trả lời.** Đề tài không đo. Đây là hướng nên thử nghiệm, dựa trên bài ở nơi khác.
- **Điểm yếu.** Hai bài được dẫn mới đọc tóm tắt, và khí hậu khác Hà Nội.

## E. Cách làm việc

### 18. AI đã làm gì trong đề tài?
- **Trả lời.** Claude viết và chạy mã, đọc và mã hóa bài báo, soạn bản thảo. Sinh viên chọn đề tài, phạm vi, dữ liệu chính và duyệt kế hoạch.
- **Bằng chứng.** Toàn bộ `docs/nhat-ky/` và lịch sử commit.
- **Điểm yếu.** Sinh viên cần đọc lại các bài lõi, tự chạy lại ít nhất phân tích chính, và khai báo dùng AI theo quy định của trường.

### 19. Đã trích dẫn 237 bài, có đọc hết không?
- **Trả lời.** 125 bài có toàn văn, 112 bài chỉ có tóm tắt (ghi dấu [T]). Bài dài được đọc qua bản rút gọn.
- **Bằng chứng.** `docs/tong-quan/ma-hoa.csv`; 40 bài được ghi lại lần hai, kappa 0,93 cho nhân tố đứng đầu.
- **Điểm yếu.** Hai lượt ghi đều do AI làm và từng sai giống nhau. Khi rà lại 314 ô, 24% phải sửa hoặc bỏ (NK-024). Bảng hiện tại đã sửa, nhưng sinh viên vẫn nên tự kiểm một số ô.
