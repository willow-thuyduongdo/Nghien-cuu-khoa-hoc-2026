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
