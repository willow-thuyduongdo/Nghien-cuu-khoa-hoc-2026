# Pha 6. Kiểm tra ở nơi khác

<a id="nk-019"></a>
## NK-019. Hà Nội có giống thành phố khác không, và cần bao nhiêu ngày ảnh? (23/12/2026 02:56)

- **Cách làm.** Cùng một bộ biến mở, vùng tròn 8 km, cùng quy tắc lọc ngày. Đà Nẵng 31 ngày, Huế 16, Hà Nội 7, TP.HCM 3.
- **Kỳ vọng.** ISA đứng đầu ở mọi nơi.
- **Kết quả.** Chỉ đúng ở Hà Nội và TP.HCM. Đà Nẵng: cây đứng đầu (có thể vì vùng tròn gồm cả rừng đồi ven biển; chưa kiểm). Huế: chiều cao công trình và ISA gần ngang nhau.
- **Số ngày ảnh.** Dùng một ngày, bộ ba nhân tố đứng đầu khớp với kết quả đủ ngày ở 55% (Huế) và 90% (Đà Nẵng) số lần thử. Từ 3 ngày là 95%. Riêng nhân tố đứng đầu ở Huế vẫn chỉ khớp 50–80% kể cả với 12 ngày, vì hai nhân tố đầu gần bằng nhau.
- **Hướng dẫn rút ra.** Tối thiểu 3 ngày, nên có 8 ngày; nếu hai nhân tố sát nhau thì báo là "ngang nhau", đừng xếp hạng.
- **Điểm yếu.** Chiều cao lấy từ GHS-BUILT-H 100 m, thô hơn footprint. TP.HCM chỉ có 3 ngày nên không kết luận.

## Tóm tắt để phản biện
Kết quả Hà Nội **không** tự động đúng cho nơi khác. Phần này dùng dữ liệu thô hơn phân tích chính, nên chỉ so kiểu hình, không so con số.

<a id="nk-020"></a>
## NK-020. Phần phụ 2000–2025 theo vành đai (23/12/2026 02:59, ghi sau khi có kết quả)

- **Cách làm.** Trong từng mốc năm, lấy LST mùa nóng trừ trung vị toàn khu vực của chính mốc đó. Không so nhiệt độ tuyệt đối vì khác cảm biến và số ảnh. Mã: `src/long_term.py`, kết quả `results/dai_han_vanh_dai.csv`.
- **Chỉ 3 mốc dùng được:** 2000, 2005, 2015 (mỗi vành đai có từ 86% ô có số liệu). Mốc 2010 và 2025 chỉ có 37–59% ô; mốc 2020 chỉ có 23% ô trong Vành đai 1. Ba mốc này không kết luận.
- **Kết quả.** Vành đai 1 nóng hơn trung vị khu vực 5,2 °C (2000), 4,4 °C (2005), 3,7 °C (2015).
- **Cách hiểu có thể.** Khoảng cách hẹp lại vì vùng ngoài được xây thêm (NDBI tăng ở cả ba vành đai). Chưa chứng minh: ba mốc là quá ít, và ngày chụp khác nhau cũng tạo ra chênh lệch.

<a id="nk-022"></a>
## NK-022. Rà mã độc lập, sửa ba kết luận đã ghi trước đó (23/12/2026 03:15)

Một agent phụ (Sonnet) đọc toàn bộ mã và so nhật ký với CSV. Mình kiểm lại từng điểm trước khi sửa. Không tìm thấy rò rỉ dữ liệu hay công thức sai.

| Điều đã ghi | Vấn đề | Sau khi sửa |
|---|---|---|
| NK-021: bốn phường khá vững, gồm Cửa Nam 76% | Ô bị mây che được tính là "không nóng"; ngày 17/7/2021 có 7 phường thiếu quá nửa số ô | **Ba phường:** Bạch Mai 87%, Ô Chợ Dừa 84%, Đống Đa 79%. Cửa Nam còn 74%, mức mong manh |
| NK-019: từ 3 ngày ảnh là khớp 95% | Ngày được rút nằm luôn trong nhóm chuẩn nên tỷ lệ bị đẹp lên; Đà Nẵng 5 ngày chỉ 85% | Chia hai nửa không trùng ngày, 40 lần: 1 ngày 58–73%, 3 ngày 90–93%, 5 ngày 95–98%, 8 ngày 98–100% |
| NK-016: mật độ xây dựng có ảnh hưởng cục bộ (MGWR) | Băng thông chạm mức nhỏ nhất cho phép, và chọn theo AICc, tiêu chí đã bị loại ở NK-013 | Bỏ kết luận từ MGWR |
| NK-016: XGBoost cho −0,37 °C | Đó là của riêng nhóm ô 30–50% không thấm | Trung bình mọi ô: −0,34 °C |
| NK-018: nguyên nhân là biến trùng thông tin | Xáo trộn cũng làm mất cấu trúc không gian của biến | Chỉ nói "khi các biến không còn đi cùng nhau" |

- **Hướng dẫn mới về số ngày ảnh:** nên có từ 5 đến 8 ngày. Khi hai nhân tố đầu sát nhau (Huế), thêm ngày cũng không giúp: nhân tố đứng đầu chỉ khớp 35–48%.
- **Bài học.** Mục NK-019 và NK-021 được ghi quá nhanh. Từ nay, số nào vào báo cáo phải có người hoặc agent khác kiểm lại.
