# Lộ trình thực hiện đề tài

**Đề tài:** Khám phá mối liên hệ giữa các đặc trưng không gian đô thị và nhiệt độ bề mặt (LST) tại Hà Nội
**Hình thức:** cá nhân, năm học 2026–2027. Mốc thời gian dưới đây là ước lượng, cần chỉnh theo hạn nộp thực tế của khoa.

## Tình trạng ngày 23/12/2026

| GĐ | Tình trạng | Còn lại |
|---|---|---|
| 0. Phạm vi, công cụ | Xong | Giảng viên xác nhận phạm vi và RQ4–RQ5 |
| 1. Tổng quan | 237 bài đã mã hóa | Lấy 22 bài thu phí; sinh viên đọc lại bài lõi |
| 2. Dữ liệu | Xong | Sinh viên kiểm 150 điểm bề mặt không thấm |
| 3–4. Phân tích, mô hình | Xong | |
| 5. Kiểm định | Xong, thêm mô phỏng và đa vũ trụ | |
| 6. Báo cáo, slide, poster | Bản đầy đủ đầu tiên | Sửa theo góp ý; điền tên; khai báo dùng AI |

Phần dưới là lộ trình ban đầu, giữ để đối chiếu.

## Câu hỏi nghiên cứu (nên chốt ở Giai đoạn 0)
1. Trong nội đô Hà Nội, yếu tố đô thị nào giải thích LST nhiều nhất?
2. Mức đóng góp của từng yếu tố có khác nhau giữa các khu vực không (không đồng nhất không gian)?
3. Kết quả có ổn định giữa các ngày ảnh và các kích thước ô lưới không?

## Tổng quan 6 giai đoạn

| GĐ | Tên | Thời lượng | Sản phẩm chính |
|----|-----|-----------|----------------|
| 0 | Chốt phạm vi và công cụ | Tuần 1–2 | Ranh giới nội đô, danh sách biến, môi trường làm việc |
| 1 | Tổng quan tài liệu | Tuần 2–6 | Bảng tổng hợp ~30–40 bài, khoảng trống, giả thuyết |
| 2 | Thu thập và tiền xử lý dữ liệu | Tuần 5–10 | Lưới phân tích đầy đủ biến (CSV/GeoPackage) |
| 3 | Phân tích không gian và tương quan | Tuần 10–14 | Bản đồ LST, Moran's I, Gi*, Pearson/Spearman, VIF, OLS |
| 4 | Mô hình hóa và bóc tách nhân tố | Tuần 14–20 | GWR/MGWR, RF/XGBoost + SHAP, so sánh mô hình |
| 5 | Kiểm định và độ tin cậy | Tuần 20–22 | Spatial CV, ổn định theo ngày ảnh, nhạy cảm theo kích thước ô |
| 6 | Viết báo cáo và đề xuất | Tuần 22–28 | Báo cáo, poster/slide, bộ mã và dữ liệu |

## Chi tiết từng giai đoạn

### GĐ 0: Chốt phạm vi và công cụ
- Định nghĩa "nội đô": 12 quận cũ, hay trong Vành đai 3. Lưu thành file ranh giới (GeoJSON).
- Chốt danh sách biến cuối cùng và công thức từng biến (xem bảng biến bên dưới).
- Cài môi trường: Google Earth Engine (tải ảnh, tính LST), Python (geopandas, rasterio, scikit-learn, xgboost, shap, mgwr, esda/libpysal), QGIS để kiểm tra bản đồ.
- Dùng Git cho mã, dữ liệu thô lớn để ngoài repo.
- **Xong khi:** có 1 trang "Phạm vi + biến + câu hỏi" được thầy/cô hướng dẫn đồng ý.

### GĐ 1: Tổng quan tài liệu
- Ba nhóm cần đọc: (a) LST và đảo nhiệt đô thị ở Hà Nội và Việt Nam; (b) quan hệ hình thái đô thị với LST (tương quan, GWR); (c) ML có giải thích (RF/XGBoost + SHAP) cho LST.
- Lập bảng: khu vực, dữ liệu, biến, phương pháp, kết quả, hạn chế.
- Viết lại phần khoảng trống thành 1 đoạn rõ ràng (xem [GAP-ANALYSIS.md](GAP-ANALYSIS.md)).
- **Xong khi:** có bảng tổng hợp và chương Tổng quan bản nháp.

### GĐ 2: Dữ liệu
- Landsat 8/9 Collection 2 Level 2 (có sẵn LST trên GEE). Lọc tháng 5–9, mây thấp, chọn một số cảnh sạch mỗi năm 2020–2025.
- Chỉ số: NDVI, NDBI, MNDWI. ISA lấy từ sản phẩm mở hoặc ước tính từ chỉ số.
- Mật độ xây dựng: footprint công trình mở. Kiểm tra độ phủ OSM ở Hà Nội trước, nếu thiếu thì dùng bộ footprint khác.
- Chỉ số cấu trúc: tỷ lệ mảng, mật độ biên, phân mảnh (tính từ bản đồ phân loại lớp phủ).
- Gộp tất cả về lưới đồng nhất (khởi đầu 90 m hoặc 120 m, tức bội số của 30 m).
- **Xong khi:** một bảng dữ liệu, mỗi dòng một ô lưới và một ngày ảnh, kèm nhật ký các cảnh ảnh đã dùng.

### GĐ 3: Phân tích không gian và tương quan
- Bản đồ LST, phân bố các biến.
- Moran's I toàn cục, Getis-Ord Gi* để tìm cụm nóng/lạnh.
- Pearson/Spearman, VIF, hồi quy đa biến OLS làm mô hình nền.
- Kiểm tra phần dư OLS có tự tương quan không (lý do cần GWR).
- **Xong khi:** có chương Kết quả phần 1 cùng các bản đồ cụm nóng.

### GĐ 4: Mô hình hóa
- GWR hoặc MGWR (mỗi biến có băng thông riêng, thường thích hợp hơn GWR thường).
- Random Forest và/hoặc XGBoost; SHAP cho mức đóng góp và chiều tác động; đồ thị phụ thuộc từng biến để thấy ngưỡng.
- So sánh với OLS: R², RMSE trên tập kiểm tra theo khu vực.
- Đối chiếu kết luận của GWR và SHAP: có nhất quán không.
- **Xong khi:** có bảng xếp hạng yếu tố và bản đồ hệ số GWR.

### GĐ 5: Kiểm định
- Chia train/test theo khối không gian (spatial block CV), không chia ngẫu nhiên.
- Lặp lại với từng ngày ảnh, so sánh thứ hạng yếu tố.
- Thử các kích thước ô khác nhau để xem kết quả có đổi không (vấn đề MAUP).
- **Xong khi:** có phần Độ tin cậy và Hạn chế.

### GĐ 6: Viết và đề xuất
- Từ các yếu tố mạnh nhất, đề xuất theo loại khu vực (cụm nóng nào cần gì).
- Viết báo cáo, làm poster, dọn mã để tái lập kết quả.
- **Xong khi:** nộp báo cáo, và có thể chạy lại toàn bộ từ dữ liệu thô.

## Bảng biến dự kiến

| Nhóm | Biến | Nguồn |
|------|------|-------|
| Biến phụ thuộc | LST | Landsat 8/9 band nhiệt |
| Thực vật | NDVI | Landsat |
| Xây dựng | NDBI, ISA, mật độ xây dựng | Landsat, footprint mở |
| Nước | MNDWI, tỷ lệ mặt nước | Landsat |
| Cấu trúc | phân mảnh, mật độ biên, kích thước mảng | tính từ phân loại lớp phủ |

## Những việc nên hỏi thầy/cô hướng dẫn sớm
- Phạm vi nội đô và số năm/ngày ảnh cần thiết.
- Cần công bố hay chỉ nghiệm thu cấp khoa; điều này quyết định độ sâu GĐ 4–5.
- Yêu cầu định dạng báo cáo và hạn nộp từng mốc.
