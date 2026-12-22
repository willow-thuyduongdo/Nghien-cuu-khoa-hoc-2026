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
