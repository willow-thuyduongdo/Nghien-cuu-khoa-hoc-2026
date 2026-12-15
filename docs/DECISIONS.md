# Nhật ký quyết định

Ghi mỗi quyết định quan trọng một dòng để sau này giải thích được trong báo cáo hoặc khi bảo vệ.

| Ngày | Quyết định | Lý do | Người quyết định |
|------|-----------|-------|------------------|
| 2026-12-16 | Tạo cấu trúc `docs/` và `reports/`; dữ liệu gốc để ngoài repo | Phiếu có thông tin cá nhân, repo chỉ chứa tài liệu nghiên cứu | Sinh viên |
| 2026-12-16 | Nội đô = trong Vành đai 3 | Chọn bởi sinh viên | Sinh viên |
| 2026-12-16 | Hệ tọa độ VN-2000 / UTM 48N (EPSG:3405) | Chọn bởi sinh viên. Ảnh Landsat gốc ở WGS 84 / UTM 48N, cần chuyển đổi khi xuất | Sinh viên |
| 2026-12-16 | Chỉ dùng Landsat 8/9, không dùng Landsat 7 | L7 có sọc thiếu dữ liệu từ 2003 (lỗi SLC), quỹ đạo trôi làm giờ chụp sớm dần, ngừng thu dữ liệu 01/2024 | Sinh viên |
| 2026-12-16 | Mùa nóng là chính, mùa khô mát (10–12) làm phần so sánh | Hà Nội mùa nóng nhiều mây nên có thể thiếu cảnh; mùa lạnh Giêng–Ba thường u ám. Chờ số liệu đếm cảnh | Chờ chốt |
| 2026-12-16 | Ngưỡng mây 10% tính trên khu vực nghiên cứu, không phải cả cảnh | Chỉ số CLOUD_COVER là của cả cảnh, không phản ánh khu vực nghiên cứu. Tạm giữ, xem lại sau khi đếm cảnh | Chờ chốt |
| 2026-12-16 | Ranh giới = hợp zone 1–3 của gói `USS_2026_1_9_vong_cung_vanh_dai.gpkg` (282,45 km²), lưu tại `reports/data/processed/boundary/` | Dùng dữ liệu sinh viên cung cấp. Lưu ý: vành đai 3 có 2 đoạn nối khép kín (thẳng 2,0 km; và 7,4 km theo đường chính), xem cột `gap_filled` trong layer `ring_roads` | Sinh viên |
| 2026-12-16 | Đơn vị đếm là NGÀY chụp, ghép 2 khung (row 45+46) cùng ngày; mây tính trên toàn khu vực | Khu vực nằm giữa hai khung, mỗi khung chỉ phủ một phần | Sinh viên |
| | | | |
