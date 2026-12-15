# Đánh giá khả thi và khoảng trống nghiên cứu

> Lưu ý: đây là khảo sát nhanh bằng tìm kiếm web (3 truy vấn), **chưa phải rà soát hệ thống**. Cần kiểm lại bằng Google Scholar/Scopus với các từ khóa ở cuối trước khi khẳng định "chưa ai làm".

## 1. Kết luận ngắn
- **Khả thi: Có.** Dữ liệu miễn phí (Landsat, footprint mở), công cụ miễn phí (GEE, Python, QGIS), một sinh viên làm được.
- **Khoảng trống: Có, nhưng ở mức "ứng dụng và kết hợp phương pháp", chưa phải đột phá lý thuyết.** Phương pháp đã phổ biến ở nơi khác, nhưng tôi chưa tìm thấy nghiên cứu nào cho nội đô Hà Nội kết hợp đủ các yếu tố của phiếu của bạn.

## 2. Đã có gì
| Nhóm | Ví dụ tìm thấy | Ý nghĩa với đề tài |
|------|----------------|--------------------|
| LST ở Hà Nội, không ML | Hà Nội mùa hè 1996–2016 bằng Landsat ([ENNRJ 2020](https://doaj.org/article/f9657e451ee04b18af1489c9be069e63)); loại sử dụng đất và SUHI nội đô 2016–2017 ([Remote Sensing 2018](https://doaj.org/article/f6a7088ba4164a56b4ab365dc2971241)) | Đã có nền tảng mô tả. Cái chưa có là bóc tách đóng góp |
| ML + SHAP ở đô thị Việt Nam | Đà Nẵng ([Sensors 2025](https://www.mdpi.com/1424-8220/25/4/1169)), Huế ([Duy Tân](https://files02.duytan.edu.vn/svruploads/dtu-duytan/upload/file/638979560999611255-3(72).-Machine-learning-based-geospatial-modeling-of-urban-land-surface-temperature-using-topographical-features-and-urban-morphology-(Hoàng-Nhật-Đức).pdf)), Hội An | Là mẫu phương pháp. Cũng nghĩa là "dùng SHAP cho LST" tự nó không còn mới |
| RF + SHAP cho hình thái đô thị | Bắc Kinh ([Urban Climate 2024](https://ricerca.uniba.it/retrieve/4f32aa11-b4b4-4fd2-a146-fc7b900f99e5/URBAN_CLIMATE_2024_b.pdf)) | Tham chiếu quốc tế |
| GWR cho LST | Addis Ababa ([PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10942972/)) | GWR đã được chứng minh có ích khi quan hệ không đồng nhất |

## 3. Chưa thấy gì (khoảng trống tiềm năng)
1. Chưa thấy nghiên cứu **Hà Nội nội đô giai đoạn 2020–2025** dùng ML xếp hạng đóng góp (RF/XGBoost + SHAP).
2. Chưa thấy nghiên cứu Hà Nội **kết hợp GWR/MGWR với SHAP** và đối chiếu hai kết quả.
3. Chưa thấy nghiên cứu Hà Nội nào kiểm định bằng **spatial block CV** và **ổn định theo nhiều ngày ảnh**.

## 4. Rủi ro về tính mới và cách tăng giá trị
| Rủi ro | Cách xử lý |
|--------|-----------|
| Giống các nghiên cứu Đà Nẵng, Huế, chỉ đổi địa điểm | Nhấn mạnh phần khác biệt: kết hợp GWR và SHAP, spatial CV, phân tích theo loại khu vực |
| SHAP chỉ là mức đóng góp cho dự đoán, không phải nhân quả | Nói rõ trong Hạn chế, dùng cụm từ "mức đóng góp", "liên hệ" |
| Kết quả phụ thuộc kích thước ô (MAUP) | Thử 2–3 kích thước ô, báo cáo độ nhạy |
| Thêm một câu hỏi riêng | Ví dụ: yếu tố chi phối khác nhau giữa khu phố cổ, khu chung cư mới và khu công nghiệp |

## 5. Rủi ro thực hiện
| Rủi ro | Mức | Cách xử lý |
|--------|-----|-----------|
| Hà Nội mùa nóng ẩm, mây nhiều, ít ảnh sạch | Cao | Mở rộng cửa sổ tháng, dùng cả Landsat 8 và 9, chấp nhận 1–2 cảnh/năm |
| Độ phủ footprint OSM ở Hà Nội không đầy đủ | Trung bình | Kiểm tra sớm, dùng bộ footprint mở khác nếu cần |
| Landsat chỉ chụp ban ngày (~10:30), 100 m | Trung bình | Ghi rõ là LST ban ngày; không kết luận về đảo nhiệt ban đêm |
| Đa cộng tuyến giữa NDBI, ISA, mật độ xây dựng | Cao | VIF, gộp hoặc bỏ biến, nêu rõ lựa chọn |
| Khối lượng lớn (GWR + ML + kiểm định) cho 1 sinh viên | Trung bình | Làm theo thứ tự ưu tiên: OLS rồi RF+SHAP rồi GWR, cắt bớt nếu thiếu thời gian |

## 6. Việc cần làm tiếp để khẳng định khoảng trống
Tìm trên Google Scholar và Scopus các chuỗi sau, đọc 20 kết quả đầu:
- `"Hanoi" "land surface temperature" "SHAP"`
- `"Hanoi" "land surface temperature" "geographically weighted regression"`
- `"Hanoi" "urban heat" "random forest" OR "XGBoost"`
- `"Hà Nội" "nhiệt độ bề mặt" "đảo nhiệt" (tiếng Việt, tạp chí trong nước)`
