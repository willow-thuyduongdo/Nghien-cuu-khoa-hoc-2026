# Pha 5. Mô phỏng và đa vũ trụ

<a id="nk-015"></a>
## NK-015. Kiểm thử bắt được lỗi trước khi chạy (23/12/2026 02:46)

- **Lỗi.** Mô hình sai số không gian tự viết ước lượng lambda 0,98 trong khi đáp án đặt là 0,70.
- **Nguyên nhân.** Hồi quy phần dư theo phần dư của ô lân cận bị chệch, vì hai ô ảnh hưởng lẫn nhau.
- **Xử lý.** Dùng gói `spreg` (GMM), ra 0,707. Mọi kiểm thử nằm trong `src/kiem_thu.py`.
- **Giảm khối lượng tính.** CV ngẫu nhiên chỉ chạy trên 1/5 số bộ, chọn ngẫu nhiên, vì chỉ dùng để so R². Không ảnh hưởng xếp hạng.
