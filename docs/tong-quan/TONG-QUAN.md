# Tổng quan có hệ thống: nhân tố đô thị và nhiệt độ bề mặt

Tìm ngày 23/12/2026. Mã trong ngoặc (ví dụ VN014) là mã bài trong [ma-hoa.csv](ma-hoa.csv), có DOI, mức đã đọc và câu bằng chứng nguyên văn.

## 1. Quy trình
| Bước | Số bài |
|---|---|
| Bản ghi từ Europe PMC, DOAJ, Crossref | 3.248 |
| Sau khi bỏ trùng | 2.303 |
| Đạt tiêu chí sàng lọc | 1.560 |
| Chọn để đọc, theo hạn ngạch từng nhóm | 290 |
| Không lấy được nội dung | 22 |
| Đã đọc và mã hóa | 268 |
| **Đủ điều kiện** | **237** (125 có toàn văn, 112 chỉ tóm tắt) |

- **Mức đọc.** Bài dài được đọc qua bản rút gọn tối đa 30.000 ký tự, giữ các phần dữ liệu, phương pháp, kết quả, kết luận. Không phải mọi bài "toàn văn" đều được đọc từng chữ.
- **Người đọc.** Hai agent phụ (Sonnet 5.6) đọc và mã hóa. Mỗi bài phải kèm một câu trích nguyên văn, có script so từng chữ với bài gốc.
- **Kiểm lại.** 40 bài được mã hóa lần hai, độc lập. Nhân tố đứng đầu khớp 17/18 bài (kappa 0,93); chiều tác động khớp 82/87 (kappa 0,91). Cột "xử lý nước" yếu, kappa 0,46, nên số liệu của cột này chỉ để tham khảo ([do-nhat-quan.csv](do-nhat-quan.csv)).
- **DOI.** Cả 268 DOI đều trả về đúng tên bài trên Crossref.
- **Giới hạn.** Thiên về bài mở và tiếng Anh. Các bài chọn theo hạn ngạch nên **không** suy ra tỷ lệ cho toàn ngành. 22 bài chưa đọc phần lớn ở tạp chí thu phí (*Sustainable Cities and Society*, *Building and Environment*), trong đó có nhiều bài sát đề tài.

- **Đính chính 23/12/2026.** Đã đối chiếu lại toàn bộ 314 ô về chiều tác động và nhân tố đứng đầu với bài gốc: 240 đúng, 66 sai, 8 không kiểm được. Chỉ giữ ô đúng hoặc đã sửa. Chi tiết từng ô ở [dinh-chinh.csv](dinh-chinh.csv), lý do ở NK-024. Mọi số dưới đây là số sau đính chính.

## 2. Tài liệu đồng ý ở đâu
Trong 118 bài thực nghiệm:

| Nhóm nhân tố | Đứng đầu | Ghi làm nóng | Ghi làm mát |
|---|---|---|---|
| Bề mặt không thấm | 7 | 31 | 0 |
| NDBI | 7 | 13 | 0 |
| Mật độ xây dựng | 6 | 23 | 0 |
| Tỷ lệ cây xanh | 4 | 1 | 31 |
| NDVI | 8 | 1 | 31 |
| Mặt nước | 2 | 0 | 23 |
| Chiều cao, khối tích | 3 | 4 | 13 |

**Chiều** tác động ban ngày rất thống nhất: xây dựng làm nóng, cây và nước làm mát. Vùng khô là ngoại lệ: ở 65 trên 93 thành phố khô hạn, LST ban ngày giảm khi tỷ lệ không thấm tăng (HINHTHAI016), Cairo là "đảo mát" ban ngày (DEM014), nhiều đô thị Ấn Độ cũng vậy trước mùa mưa (DEM012).

## 3. Tài liệu mâu thuẫn ở đâu
**Thứ hạng** thì không thống nhất. 58 bài có xếp hạng chia cho 11 nhóm nhân tố khác nhau.
- *Cùng thành phố, cùng khu vực, ngược kết luận.* Trong vành đai 5 Bắc Kinh, ML005 thấy hình thái 3D mạnh ở cỡ ô lớn, ML014 thấy mạnh ở cỡ ô nhỏ (cả hai mới đọc tóm tắt).
- *Thứ hạng đổi theo thành phố.* ML017 (9 thành phố đồng bằng Châu Giang), HINHTHAI001 (62 thành phố).
- *Thứ hạng đổi theo năm.* VN001 (Đà Nẵng).
- *Thứ hạng đổi giữa ngày và đêm.* DEM009 (Thiên Tân): ban ngày là NDVI, ban đêm là chiều cao nhà và cây. GWR015 (Bắc Kinh): ban ngày NDVI nổi bật, ban đêm hình thái 3D mạnh hơn. DEM022 (New York): với **nhiệt độ tán cây**, nhà cao làm mát ban ngày, giữ ấm ban đêm.
- *Xử lý mặt nước.* VN014 (Hà Nội): bỏ pixel nước làm R² giữa LST và NDVI năm 2007 tăng từ 0,001 lên 0,316.

**Cách làm có giải thích được mâu thuẫn không?** Từ bảng mã hóa thì **chưa**: nhân tố đứng đầu không liên quan rõ tới cách đo (Cramér's V 0,32; p = 0,30), cỡ ô (p = 0,32), ngày/đêm (p = 0,27). Việc dùng chỉ số phổ có p = 0,03, nhưng thử năm lần thì ngưỡng phải là 0,01, nên chưa coi là bằng chứng. Các bài khác nhau cùng lúc ở quá nhiều điểm nên so giữa các bài không tách được nguyên nhân. Đây là lý do phải thử trên **cùng một** bộ dữ liệu.

## 4. Các bài ít báo cáo điều gì
Trong 64 bài thực nghiệm có toàn văn: 15 bài nêu cách kiểm định chéo, 26 bài nêu cách xử lý nước, 36 bài nêu số ngày ảnh. Trong 118 bài: 6 bài kiểm định theo không gian, 15 bài thử nhiều cỡ ô, 27 bài thử nhiều mô hình, 15 bài thay đổi từ ba lựa chọn trở lên.
Khi có so sánh, chia ngẫu nhiên cho kết quả đẹp hơn: R² giảm từ 0,40 còn 0,22 (ML024), và giảm rõ ở cả 5 cụm đô thị (ML026).

## 5. Hà Nội đã biết gì
| Bài | Phát hiện |
|---|---|
| VN004 (2025) | Tăng 10% thực vật gắn với LST thấp hơn 0,56 °C mùa hè, 0,30 °C mùa đông (tóm tắt) |
| VN014 (2020) | R² (bỏ nước) của NDBI và NDVI: 1996 là 0,68 và 0,68; 2007 là 0,16 và 0,32; 2016 là 0,77 và 0,52. NDBI chỉ rõ ràng hơn ở 2016 |
| VN007 (2026) | Tương quan LST–NDBI tăng từ 0,52 lên 0,75 trong 1998–2022 |
| VN020 (2025) | 2004–2024, LST ban ngày khu đô thị tăng 2,3–3,0 °C, ban đêm khoảng 0,18 °C |
| VN010 (2018) | Tỷ lệ loại sử dụng đất tương quan cao với LST nội thành (tóm tắt) |
| VN018, VN019 | Mô phỏng nhiệt độ **không khí** theo quy hoạch 2030: ban đêm khu mới có thể ấm thêm 1–3 °C |

Trong các bài đọc được, chưa có bài Hà Nội nào xếp hạng nhân tố hình thái bằng nhiều phương pháp, dùng CV không gian, hay dùng LST ban đêm độ phân giải cao.

## 6. Bài học phương pháp
- **Đa vũ trụ** đã quen thuộc ở y học, tâm lý: TINCAY013 đề xuất phương pháp; TINCAY023 chạy 5.357 tổ hợp; TINCAY028 bàn cách vẽ. TINCAY009 cho một kết quả giống tinh thần đề tài: độ lớn đổi mạnh nhưng thứ hạng gần như giữ nguyên.
- **Trong địa lý**, TINCAY003 (2021) đã dùng "specification curve" để *dạy* hồi quy không gian, với hai quyết định. Đây là tiền lệ gần nhất, phải trích dẫn.
- **Cỡ khối CV** quan trọng nhất trong CV không gian (TINCAY006). TINCAY002 cho rằng không nên dùng tầm tự tương quan để đặt khối, tức là trái với quy tắc của đề tài; vì vậy đề tài báo R² ở 5 cỡ khối.
- **Permutation** kém ổn định khi biến tương quan mạnh và ít mẫu (TINCAY008).
- **LST không phải nhiệt độ không khí.** Ở 392 đô thị châu Âu, thêm 1% cây giảm LST 0,075 °C nhưng chỉ giảm nhiệt độ không khí 0,006 °C (GIAIPHAP001).
- **Sai số LST Landsat 8** ban ngày khoảng 2–5 K tùy thuật toán (SANPHAM005); sản phẩm chuẩn 3,6 K (SANPHAM001). Đề tài dùng khác biệt trong cùng ảnh nên sai số chung bị triệt tiêu một phần.

## 7. Bài cần thận trọng khi trích dẫn
ML020, SEA006, SANPHAM015, HINHTHAI012, HINHTHAI049, DEM009, VN024, SEA003 có số liệu mâu thuẫn hoặc khó tin ngay trong bài. Không dùng làm bằng chứng đơn lẻ.
