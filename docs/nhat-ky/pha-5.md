# Pha 5. Mô phỏng và đa vũ trụ

<a id="nk-015"></a>
## NK-015. Kiểm thử bắt được lỗi trước khi chạy (23/12/2026 02:46)

- **Lỗi.** Mô hình sai số không gian tự viết ước lượng lambda 0,98 trong khi đáp án đặt là 0,70.
- **Nguyên nhân.** Hồi quy phần dư theo phần dư của ô lân cận bị chệch, vì hai ô ảnh hưởng lẫn nhau.
- **Xử lý.** Dùng gói `spreg` (GMM), ra 0,707. Mọi kiểm thử nằm trong `src/kiem_thu.py`.
- **Giảm khối lượng tính.** CV ngẫu nhiên chỉ chạy trên 1/5 số bộ, chọn ngẫu nhiên, vì chỉ dùng để so R². Không ảnh hưởng xếp hạng.

<a id="nk-018"></a>
## NK-018. Phương pháp nào tìm đúng nhân tố đứng đầu? (23/12/2026 02:56)

- **Dự đoán.** Khi biến trùng thông tin như thật, không phương pháp nào đúng quá 80%.
- **Kết quả.** Sai. 16 trường hợp, mỗi trường hợp 50 lần (`results/mo_phong_tom_tat.csv`):

| Nhóm phương pháp | Đúng nhân tố đứng đầu, biến như thật |
|---|---|
| XGBoost permutation | 92–98% |
| RF permutation, mô hình sai số không gian | 80–86% |
| XGBoost SHAP, hệ số OLS | 74–86% |
| LMG, XGBoost gain, RF giảm tạp chất | 62–72% |
| Tương quan Spearman, GeoDetector | 52–61% |

- **Đối chứng.** Khi tách rời các biến, mọi phương pháp đều đúng từ 82%. Vậy nguyên nhân là biến trùng thông tin.
- **Điểm yếu.** Đáp án được định nghĩa là phần đóng góp **riêng** của từng nhân tố, cộng lại với nhau. Định nghĩa này bất lợi cho tương quan và LMG, vì chúng cố ý tính cả phần chung. Dữ liệu giả không có tương tác giữa các nhân tố.
- **Không đổi phân tích chính.** Dù permutation tốt nhất, SHAP vẫn là phương pháp chính như đã khóa; báo cả hai.

<a id="nk-026"></a>
## NK-026. Kết quả đa vũ trụ đầy đủ (23/12/2026 04:07)

**Đã chạy.** 4.992 bộ phân tích × 10 cách xếp hạng = 49.920 xếp hạng, đủ theo kế hoạch đã khóa. Tổng hợp bằng `src/mv_summary.py`, số nằm ở `results/dvt_*.csv`.

### So với dự đoán ghi trước
| Dự đoán | Kết quả | Đúng? |
|---|---|---|
| Cách đo tầm quan trọng làm đổi nhân tố đứng đầu nhiều hơn ngày ảnh | 34% so với 17% | Đúng |
| Chỉ số phổ lên đầu ở phần lớn nhánh của bộ B | Sáng 93%, chiều 75%, đêm 53% | Đúng, ban đêm sát nút |
| CV ngẫu nhiên cho R² cao hơn ít nhất 0,05 | Sáng 0,01–0,02; chiều 0,05–0,06; đêm 0,04–0,06 | Một phần |

### Kết quả chính (buổi sáng)
- Bề mặt không thấm đứng đầu ở **74,3%**, vào nhóm 3 đứng đầu ở 96%. Ngưỡng đặt trước là 75% nên phải gọi là **mong manh**, dù chỉ thiếu 0,7 điểm. Mình không đổi ngưỡng sau khi thấy số.
- Lựa chọn làm đổi nhân tố đứng đầu nhiều nhất: cách xếp hạng 34%, nguồn bề mặt không thấm 31%, xử lý nước 25%, khu vực 21%, bộ biến 19%, ngày ảnh 17%, cỡ ô 17%, thước đo chiều cao 8%.
- Ban đêm chiều cao đứng đầu 69%, cũng mong manh.

### Ba điều bất lợi, phải nói ra
1. **Nguồn chính là nguồn thuận lợi nhất.** WorldCover cho bề mặt không thấm đứng đầu 92%; ba nguồn kia chỉ 66–70%. Mình chọn WorldCover vì khớp dấu chân nhà nhất, trước khi có số này, nhưng người đọc cần biết.
2. **Mô hình sai số không gian không đồng ý.** Với cách này mặt nước đứng đầu 42%, bề mặt không thấm 39%.
3. **Chiều tác động của cây không ổn định.** Xét riêng thì cây đi cùng mát ở mọi bộ; theo SHAP chỉ 58%, theo hồi quy 62%. Lý do: khi đã có bề mặt không thấm và NDVI trong mô hình, cây chỉ còn được so với ruộng, cỏ và nước.

### Vì sao RQ3 trả lời “ổn định” mà ở đây ngày ảnh vẫn làm đổi 17%?
RQ3 giữ nguyên phân tích chính rồi mới đổi ngày ảnh. Ở đây mọi lựa chọn khác cũng thay đổi, nên có nhiều nhánh mà hai nhân tố đầu sát nhau. Hai con số trả lời hai câu hỏi khác nhau.

### Điều gì sẽ khiến đổi ý
Nếu 150 điểm kiểm tại chỗ cho thấy WorldCover sai nhiều hơn nguồn khác, phải tính lại phân tích chính với nguồn tốt hơn.

## Tóm tắt để phản biện (Pha 5)
- **Hỏi gì:** kết luận “bê tông là nhân tố số một” đến từ Hà Nội hay từ cách phân tích?
- **Trả lời:** cả hai. Việc bề mặt không thấm thuộc nhóm 3 đứng đầu là vững (96%). Việc nó đứng **số một** phụ thuộc cách phân tích (74,3%).
- **Điểm mạnh:** ngưỡng, các nhánh và dự đoán đều được khóa trước khi chạy.
- **Điểm yếu:** các nhánh do mình chọn và nặng bằng nhau, nên 74,3% không phải xác suất đúng. Thêm hoặc bớt một nhánh thì con số đổi. Kết quả nằm sát ngưỡng 75%.
