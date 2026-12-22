# Kế hoạch phân tích, khóa trước khi chạy

**Khóa lúc:** 23/12/2026 02:29 (giờ máy). Commit chứa file này là bằng chứng thời điểm. Sau khi khóa, mọi thay đổi ghi vào mục 9, không sửa các mục trên.

## 1. Những gì đã xem trước khi khóa
Phải nói rõ, vì đây không phải đăng ký trước "sạch":
- Tương quan, VIF, OLS trên bộ ảnh trung vị 2000–2025 (R² khoảng 0,70; NDVI gần như không tương quan).
- Bản đồ LST của 10 ngày Landsat và các lượt ECOSTRESS (để tìm mây), R² giữa lớp phủ và từng ảnh ECOSTRESS.
- Tương quan **giữa các biến giải thích** với nhau.

**Chưa xem:** bất kỳ xếp hạng nhân tố, SHAP, GWR hay hồi quy nào trên bộ 8 ngày và ECOSTRESS. Thời gian chạy được đo bằng biến đích giả lập.

## 2. Dữ liệu và phân tích chính
| Thành phần | Lựa chọn chính | Lý do |
|---|---|---|
| Biến đích | `LST_ANOM`: LST từng ngày trừ trung vị khu vực ngày đó, rồi lấy trung bình 8 ngày đạt | Bỏ khác biệt thời tiết giữa các ngày; NK-007 |
| Khu vực | Trong Vành đai 3, ô có nước < 50% | Ô phần lớn là nước không phải bề mặt đô thị |
| Cỡ ô | 90 m | Bội số 30 m, gần độ phân giải kênh nhiệt gốc (100 m) |
| Mô hình | XGBoost, SHAP theo nhóm | Nắm được quan hệ phi tuyến |
| Kiểm định | CV theo khối không gian, 5 phần | Ô kề nhau giống nhau; chia ngẫu nhiên cho R² quá lạc quan |

**Bộ biến A (hình thái, can thiệp được), 8 biến, 7 nhân tố.** Chọn theo VIF, không nhìn LST. VIF lớn nhất của bộ này báo trong kết quả.

| Nhân tố | Biến |
|---|---|
| CAY (cây) | `TREE_PCT` |
| ISA (không thấm) | `ISA_wc` |
| MATDO (mật độ xây dựng) | `BLD_DEN` |
| CAO (chiều cao) | `BLD_H` |
| DUONG (đường) | `ROAD_PCT` |
| NUOC (nước) | `WATER_PCT`, `D_WATER` |
| CAUTRUC (phân mảnh) | `ED_BUILT` |

Phần còn lại (ruộng, cỏ, đất trống) là nền so sánh, nên không đưa vào để tránh tổng bằng 1. Loại `BLD_VOL` (tương quan 0,95 với mật độ), `LPI_BUILT` (0,92 với ISA), `LPI_TREE` (0,80 với cây).
**Bộ biến B** = A + NDVI, NDBI, MNDWI (gộp thành nhân tố PHO). Kết luận quy hoạch chỉ dựa trên A, vì NDBI cũng là số đo của chính bề mặt đó, không phải thứ có thể quy hoạch.

**Siêu tham số cố định.** XGBoost: 300 cây, tốc độ 0,06, sâu 5, `min_child_weight` 10, lấy mẫu 0,8. RF: 100 cây, lá ≥ 20 ô, 1/3 số biến mỗi lần chia. Có một phép thử độ nhạy siêu tham số ở phân tích chính.
**Cỡ khối CV.** Khoảng cách nhỏ nhất trong {1; 1,5; 2; 3; 4; 5 km} mà Moran's I của phần dư OLS xuống dưới 0,1.

## 3. Phân tích theo câu hỏi
- **RQ1:** SHAP theo nhóm của phân tích chính; đối chiếu permutation, phân rã R² (LMG), OLS (HC3), mô hình sai số không gian. Khoảng tin cậy bằng bootstrap theo khối (200 lần).
- **RQ2:** Moran's I, Gi* (FDR 5%), GWR 90 m, MGWR lưới 300 m, SHAP theo vành đai và quận.
- **RQ3:** Kendall's W giữa 8 ngày và giữa 4 cỡ ô; báo cả trường hợp thêm 2 ngày bị loại.
- **RQ4:** đa vũ trụ (mục 4).
- **RQ5:** chạy lại phân tích chính với ECOSTRESS chiều và tối/đêm.

## 4. Các nhánh đa vũ trụ
Mỗi nhánh phải là lựa chọn mà một nhóm nghiên cứu hợp lý có thể dùng.

| Chiều | Các mức | Vì sao hợp lý |
|---|---|---|
| 1. Biến đích (13) | trung bình 8 ngày; trung vị 8 ngày; trung bình cả 10 ngày; từng ngày trong 8 ngày; ECOSTRESS chiều; ECOSTRESS tối/đêm | Nhiều bài dùng một ngày (ML001, ML009); VN001 thấy thứ hạng đổi theo năm |
| 2. Cỡ ô (4) | 90, 120, 150, 300 m | GWR015, ML009, ML005 cho thấy kết quả đổi theo cỡ ô |
| 3. Nước (3) | bỏ ô nước ≥ 50%; giữ mọi ô; bỏ mọi ô có nước | VN014: bỏ nước làm hệ số NDVI tại Hà Nội đổi dấu |
| 4. Khu vực (2) | toàn bộ trong Vành đai 3; lõi (bỏ Đông Anh, Gia Lâm) | GWR008, ML012: nhân tố khác nhau giữa lõi và ngoại vi hoặc giữa thành phố |
| 5. Nguồn ISA (4) | WorldCover, Dynamic World, GHS-BUILT-S, vector | NK-009: trung bình từ 17% đến 57% |
| 6. Chiều cao (2) | `BLD_H`; `BLD_VOL` | Cả hai đều phổ biến trong tài liệu hình thái 3D |
| 7. Bộ biến (2) | A; B | Phần lớn bài đưa chỉ số phổ vào cùng hình thái |
| 8. Phương pháp (10) | tương quan Spearman; hệ số chuẩn hóa OLS; LMG; hệ số chuẩn hóa mô hình sai số không gian; q GeoDetector; XGBoost SHAP; XGBoost permutation; XGBoost gain; RF permutation; RF giảm tạp chất | Các cách đo gặp trong bài đã mã hóa |

Tổng: 13 × 4 × 3 × 2 × 4 × 2 × 2 = 4.992 bộ dữ liệu, nhân 10 phương pháp = **49.920 xếp hạng**. Nếu quá 3 giờ thì lấy ngẫu nhiên một nửa số bộ, cân theo từng chiều (hạt giống 2026).
Permutation tính trên phần kiểm tra. CV ngẫu nhiên và không gian chạy cả hai, để báo chênh lệch R².

**Quy ước xếp hạng.** Nhân tố nhiều biến: SHAP cộng theo từng ô rồi lấy trị tuyệt đối; các cách đo khác cộng (LMG, gain, tạp chất) hoặc lấy lớn nhất (tương quan, hệ số, q). Permutation xáo cả nhóm cùng lúc. So sánh giữa các nhánh trên 7 nhân tố chung; PHO báo riêng.

## 5. Đo gì từ đa vũ trụ
1. Tần suất mỗi nhân tố đứng đầu, đứng trong top 3; tỷ lệ cùng chiều tác động.
2. **Xác suất đổi nhân tố đứng đầu khi chỉ thay một chiều**, giữ nguyên các chiều khác. Đây là chỉ số chính của RQ4.
3. Phân rã phương sai của thứ hạng theo từng chiều (bậc một và tổng).
4. Kendall's W chung và trong từng nhóm.

**Tiêu chí "vững".** Vững: đúng ở ≥ 90% số nhánh. Khá vững: 75–90%. Mong manh: 50–75%. Không kết luận được: < 50%. Các mức trong một chiều có trọng số bằng nhau. Báo riêng ban ngày (Landsat) và ban đêm (ECOSTRESS), vì đó là hai hiện tượng vật lý khác nhau chứ không phải hai cách đo cùng một thứ.

## 6. Mô phỏng có đáp án
- Lấy biến thật của Hà Nội (lưới 150 m), tự đặt mức đóng góp của từng nhân tố, cộng nhiễu có tự tương quan không gian. Mức đóng góp thật = độ lệch chuẩn của phần LST do nhân tố đó tạo ra.
- Thay đổi: tuyến tính hoặc phi tuyến; biến trùng thông tin như thật hoặc đã tách rời; nhiễu độc lập hoặc có không gian; R² 0,3 và 0,7. Mỗi tổ hợp 50 lần, đáp án rút ngẫu nhiên.
- Đo: tỷ lệ tìm đúng nhân tố đứng đầu, Kendall tau với đáp án, tỷ lệ xếp nhân tố có đóng góp bằng 0 vào top 3.
- Phép thử âm: LST không liên quan tới biến nào thì R² kiểm tra phải ≤ 0.

## 7. Nối với tài liệu
Trong các bài thực nghiệm có xếp hạng, kiểm tra nhân tố đứng đầu có liên quan tới: cách đo tầm quan trọng, có đưa chỉ số phổ hay không, ngày/đêm, cỡ ô. Dùng Cramér's V và kiểm định hoán vị. Đây là phân tích **thăm dò**: các bài khác thành phố, khác bộ biến, và nhiều bài không báo đủ thông tin.

## 8. Dự đoán ghi trước
| Dự đoán | Độ chắc |
|---|---|
| Ban ngày, ISA hoặc MATDO đứng đầu ở phân tích chính | Cao |
| CAO làm mát ban ngày (bóng đổ), làm ấm ban đêm | Vừa |
| Ban đêm NUOC đổi chiều: gần nước ấm hơn | Vừa |
| Cách đo tầm quan trọng làm đổi nhân tố đứng đầu nhiều hơn ngày ảnh | Vừa |
| CV ngẫu nhiên cho R² cao hơn CV không gian ít nhất 0,05 | Cao |
| Khi biến trùng thông tin như thật, không phương pháp nào tìm đúng nhân tố đứng đầu quá 80% | Vừa |
| Bộ B đưa PHO lên đầu ở phần lớn nhánh | Cao |

## 9. Thay đổi sau khi khóa
| Thời điểm | Thay đổi | Lý do | Mã nhật ký |
|---|---|---|---|
| 23/12/2026 02:46 | GWR 90 m chọn cửa sổ bằng CV có vùng đệm 500 m thay cho AICc | AICc chọn cửa sổ nhỏ nhất, 68% ô có hệ số không tin được | NK-013 |
| 23/12/2026 02:46 | Làm rõ: ô cần có ít nhất một nửa số ngày ảnh để tính `LST_ANOM` | Chưa ghi trong bản khóa | NK-012 |
| 23/12/2026 02:46 | Thêm phân tích thay thế lớp phủ (thăm dò) | Hệ số của cây dễ bị hiểu sai khi ISA có trong mô hình | NK-014 |
| 23/12/2026 02:46 | CV ngẫu nhiên chỉ chạy trên 1/5 số bộ đa vũ trụ | Giảm thời gian; chỉ dùng để so R², không ảnh hưởng xếp hạng | NK-015 |
| 23/12/2026 03:15 | Thêm kiểm tra chiều cao ban đêm và 5 cỡ khối CV (thăm dò) | Nghi chiều cao chỉ đại diện cho vị trí trung tâm | NK-016 |
| 23/12/2026 03:15 | Ghi bù: bootstrap của ECOSTRESS chạy 100 lần, không phải 200 | Giảm thời gian; Landsat vẫn 200 lần | NK-022 |
| 23/12/2026 03:15 | Ghi bù: mỗi lần mô phỏng lấy ngẫu nhiên 6.000 ô của lưới 150 m | Giảm thời gian | NK-022 |
| 23/12/2026 03:15 | Kết quả MGWR không dùng để kết luận | Băng thông chạm mức nhỏ nhất cho phép (40 ô) | NK-022 |
