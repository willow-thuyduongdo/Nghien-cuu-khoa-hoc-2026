# Pha 4. Phân tích chính

<a id="nk-012"></a>
## NK-012. Nhân tố nào đứng đầu? (23/12/2026 02:46)

- **Kỳ vọng.** Ghi ở mục 8 của [kế hoạch](../KE-HOACH-PHAN-TICH.md) trước khi chạy.
- **Kết quả ban ngày (8 ngày Landsat).** Bề mặt không thấm (ISA) đứng đầu ở cả 10 phương pháp và cả 200 lần bootstrap; tỷ trọng SHAP 54% (khoảng tin cậy 95%: 49–59%). Mật độ xây dựng thứ hai, 16%. R² theo khối không gian 0,85.
- **Kết quả tối/đêm (4 lượt ECOSTRESS).** Chiều cao nhà lên đầu ở 96% số lần bootstrap (31%), ISA thứ hai (23%). R² 0,51.
- **Đoán đúng.** ISA đứng đầu ban ngày; ban đêm gần nước ấm hơn.
- **Đoán sai, 3 chỗ:**
  1. CV ngẫu nhiên chỉ cao hơn CV khối 0,01 ban ngày (0,863 và 0,853), không phải từ 0,05. Có thể do quan hệ LST–lớp phủ gần như giống nhau trên toàn khu vực. Ban đêm và chiều chênh 0,04–0,05.
  2. Ban ngày chiều cao gần như không làm mát khi tính chung cả khu vực (hệ số chuẩn hóa −0,02).
  3. Không ngờ chiều cao lại đứng đầu ban đêm.
- **Chỗ nghi ngờ phải kiểm.** Ban đêm, mô hình sai số không gian cho hệ số chiều cao chỉ 0,02, trong khi OLS cho 0,23. Nghĩa là chiều cao giải thích khác biệt **giữa các vùng** của thành phố, chưa chắc giải thích khác biệt giữa hai ô cạnh nhau. Có thể nó chỉ đang đại diện cho "gần trung tâm".
- **Tự phản biện.** Vì sao cây gần như không có vai trò? Xem NK-014.

<a id="nk-013"></a>
## NK-013. GWR chọn cửa sổ quá nhỏ (23/12/2026 02:46)

- **Vấn đề.** AICc, tiêu chí thông dụng, luôn chọn cửa sổ nhỏ nhất được phép (60 ô, khoảng 400 m). Khi đó 68% số ô có hệ số địa phương không tin được (chỉ số điều kiện trên 30).
- **Nguyên nhân.** Kênh nhiệt gốc 100 m được lấy mẫu lại, nên các ô kề nhau gần như cùng giá trị. AICc coi chúng là độc lập.
- **Hướng sai đã thử.** Lần đầu mình nghịch đảo ma trận trực tiếp; AICc nhảy từ 6 nghìn lên hơn 1 triệu. Đã sửa bằng nghịch đảo giả, kết quả vẫn khớp gói `mgwr` tới 12 chữ số.
- **Quyết định.** Chọn cửa sổ bằng cách dự đoán từng ô sau khi bỏ mọi ô trong 500 m quanh nó. Kết quả: k = 1.000 ô, R² dự đoán 0,863, còn 7% ô có hệ số không tin được. Đây là **thay đổi sau khi khóa**, ghi ở mục 9 của kế hoạch.
- **Độ chắc.** Vừa. Từ k = 500 tới 4.500, R² dự đoán gần như bằng nhau (0,858–0,863), nên bản đồ hệ số chỉ nên đọc ở quy mô vài km.
- **Ý nghĩa.** Bài GWR dùng AICc trên Landsat 30 m có thể đang vẽ bản đồ nhiễu.

<a id="nk-014"></a>
## NK-014. "Cây không quan trọng" là kết luận sai do cách đặt mô hình (23/12/2026 02:46)

- **Triệu chứng.** Tương quan riêng của cây với LST là −0,37, nhưng trong mô hình cây đứng gần cuối (3% SHAP) và hệ số còn hơi dương (+0,07).
- **Giải thích.** Tổng các lớp phủ bằng 100%. Khi ISA đã có trong mô hình, hệ số của cây nghĩa là "đổi ruộng, cỏ thành cây mà giữ nguyên ISA". Ruộng lúa mùa hè cũng mát, nên con số này gần 0.
- **Câu hỏi đúng cho quy hoạch** là "đổi bề mặt cứng thành cây thì sao", tức là lấy hệ số cây trừ hệ số ISA.
- **Việc làm.** Thêm phép phân tích thay thế lớp phủ (`src/substitution.py`). Đây là phần **thêm sau khi khóa**, có tính thăm dò.
- **Bài học.** Cùng một dữ liệu, một bài có thể viết "cây không ảnh hưởng" và bài khác viết "cây làm mát mạnh", và cả hai đều tính đúng.

<a id="nk-016"></a>
## NK-016. Chiều cao nhà ban đêm: thật hay chỉ là "gần trung tâm"? (23/12/2026 02:56)

- **Cách thử.** (a) Thêm khoảng cách tới Hoàn Kiếm. (b) Chỉ giữ khác biệt với trung bình trong bán kính 1 km và 3 km.
- **Kết quả.** (a) Tỷ trọng giảm từ 32% xuống 18%, khoảng cách tới trung tâm lên đầu. (b) Chiều cao tụt xuống hạng 6 trên 7. `results/chieu_cao_ban_dem.csv`.
- **Kết luận.** Chiều cao mô tả đúng kiểu hình "trung tâm ấm, ngoại vi mát" ban đêm, nhưng không phải bằng chứng rằng một tòa nhà cao làm ô của nó nóng hơn. Độ chắc: cao.
- **Bài học.** Nếu chỉ báo SHAP, báo cáo đã viết sai rằng "nhà cao là nguyên nhân chính của nóng đêm".

### Thay thế lớp phủ (nối NK-014)
Đổi 10 điểm % bề mặt không thấm đi kèm chênh lệch LST buổi sáng: nước −1,46 °C, ruộng −0,94, cây −0,77, cỏ −0,74 (`results/thay_the_lop_phu.csv`). Khi giữ nguyên nhà và đường, cây còn −0,55. Mô hình XGBoost cho −0,37. Ban đêm cây chỉ −0,13 và nước đổi chiều (+0,10).
VN004 ước tính cho Hà Nội −0,56 °C mỗi 10% thực vật mùa hè, cùng cỡ.

### MGWR 300 m
Bản tự viết khớp gói `mgwr` (tương quan hệ số từ 0,98). ISA có băng thông rất rộng (1.343 trên 2.875 ô), hệ số 0,47–0,49 ở hầu hết nơi: quan hệ gần như đồng đều toàn thành phố. Mật độ xây dựng thì cục bộ (băng thông 40 ô, hệ số 0,10–0,37).

## Tóm tắt để phản biện
Ban ngày bề mặt không thấm đứng đầu rất chắc. Ban đêm kết quả yếu hơn: R² 0,51, chỉ 4 lượt ảnh, và chiều cao nhà phần lớn đại diện cho vị trí trung tâm. Câu dễ bị hỏi: vì sao cây xếp gần cuối mà vẫn khuyên trồng cây (NK-014).
