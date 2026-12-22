# Nhật ký quyết định

Ghi mỗi quyết định quan trọng một dòng để sau này giải thích được trong báo cáo hoặc khi bảo vệ.

| Ngày | Quyết định | Lý do | Người quyết định | Nhật ký |
|---|---|---|---|---|
| 2026-12-16 | Tạo cấu trúc `docs/` và `reports/`; dữ liệu gốc để ngoài repo | Phiếu có thông tin cá nhân, repo chỉ chứa tài liệu nghiên cứu | Sinh viên | |
| 2026-12-16 | Nội đô = trong Vành đai 3 | Chọn bởi sinh viên | Sinh viên | |
| 2026-12-16 | Hệ tọa độ VN-2000 / UTM 48N (EPSG:3405) | Chọn bởi sinh viên. Ảnh Landsat gốc ở WGS 84 / UTM 48N, cần chuyển đổi khi xuất | Sinh viên | |
| 2026-12-16 | Chỉ dùng Landsat 8/9, không dùng Landsat 7 | L7 có sọc thiếu dữ liệu từ 2003 (lỗi SLC), quỹ đạo trôi làm giờ chụp sớm dần, ngừng thu dữ liệu 01/2024 | Sinh viên | |
| 2026-12-16 | Dùng LST **trung vị theo mùa**, cho cả mùa nóng (tháng 5–9, 10 ngày) và mùa lạnh (tháng 11–2, 9 ngày ở ngưỡng sạch 80%, 6 ngày ở 90%) | Bù cho số ngày sạch ít; so sánh cấu trúc đô thị giữa hai mùa. Pixel cần ≥ 3 lần quan sát. Hạn chế: LST chỉ ban ngày (~10:30) nên chưa đo được giữ/thoát nhiệt thực sự | Sinh viên | |
| 2026-12-16 | Ngưỡng mây 10% tính trên khu vực nghiên cứu, không phải cả cảnh | Chỉ số CLOUD_COVER là của cả cảnh, không phản ánh khu vực nghiên cứu. Tạm giữ, xem lại sau khi đếm cảnh | Chờ chốt | |
| 2026-12-16 | Ranh giới = hợp zone 1–3 của gói `USS_2026_1_9_vong_cung_vanh_dai.gpkg` (282,45 km²), lưu tại `reports/data/processed/boundary/` | Dùng dữ liệu sinh viên cung cấp. Lưu ý: vành đai 3 có 2 đoạn nối khép kín (thẳng 2,0 km; và 7,4 km theo đường chính), xem cột `gap_filled` trong layer `ring_roads` | Sinh viên | |
| 2026-12-16 | Đơn vị đếm là NGÀY chụp, ghép 2 khung (row 45+46) cùng ngày; mây tính trên toàn khu vực | Khu vực nằm giữa hai khung, mỗi khung chỉ phủ một phần | Sinh viên | |
| 2026-12-16 | Giữ nguyên giai đoạn 2020–2025, không mở rộng sang 2026 | Đúng phạm vi phiếu đã đăng ký. GEE đã có ảnh Landsat và Dynamic World tới tháng 12/2026 nhưng cố ý không dùng. Hạn chế cần nêu: GBA (ảnh nguồn ~2019), WorldCover 2021 và GHS 2020 cũ hơn phần lớn dữ liệu LST | Sinh viên | |
| 2026-12-16 | Ô lưới phân tích 90 m (EPSG:3405); giữ ô có ≥ 50% diện tích trong ranh giới | Bội số của pixel Landsat 30 m. Sẽ chạy thêm 120 m để kiểm tra độ nhạy. Kênh nhiệt gốc 100 m nên các ô kề nhau không độc lập | Sinh viên | |
| 2026-12-16 | Chuyển dữ liệu Landsat sang bộ theo mùa tại các mốc 2000, 2005, 2010, 2015, 2020, 2025; dùng mọi ngày chụp, che mây theo pixel. **Thay thế** bộ trung vị gộp 2020–2025 theo ngày quang mây và các quyết định liên quan (giai đoạn 2020–2025, chỉ dùng Landsat 8/9) | Cần so sánh theo thời gian. 2000–2010 dùng Landsat 5 + 7 (L7 có sọc từ 2003), từ 2015 dùng Landsat 8/9. Hạn chế: khác cảm biến giữa các mốc; 2000-w, 2015-w, 2020-w gần như không có pixel đủ 3 lần quan sát | Sinh viên | |
| 2026-12-23 | Phân tích chính dùng 10 ngày mùa nóng quang mây ≥ 94%, 2020–2025, Landsat 8/9. Bộ mốc 2000–2025 thành phần phụ. **Thay thế** quyết định cuối ngày 2026-12-16 | Ảnh trung vị thiếu nhiều ô; đúng phiếu đã ký; khớp mốc footprint | Sinh viên | NK-001 |
| 2026-12-23 | Điểm mới: phân tích đa vũ trụ cho nhân tố LST, kèm mô phỏng có đáp án và so sánh ngày/đêm. Thêm RQ4, RQ5 | "GWR + SHAP" đã phổ biến | Sinh viên duyệt; chờ ý kiến giảng viên | NK-002, NK-003, NK-004 |
| 2026-12-23 | Chỉ trích dẫn bài đã đối chiếu DOI và bài gốc; ghi mức đã đọc | Công cụ tìm kiếm từng gán nhầm kết quả | Claude đề xuất, sinh viên duyệt | NK-005 |
| 2026-12-23 | Phân tích chính còn **8 ngày** Landsat (loại 2021-05-30 và 2022-09-30); 7 lượt ECOSTRESS | Hai ngày bị loại còn mây mỏng, tương quan 0,30 và −0,11 với các ngày khác | Claude, theo tiêu chí số | NK-007, NK-008 |
| 2026-12-23 | ISA chính = WorldCover; Dynamic World, GHS và vector để kiểm độ nhạy | Bỏ sót 7,6%, nhận nhầm 1,9%, tốt nhất trong các ứng viên | Claude; **chờ giảng viên xác nhận** | NK-009 |
| 2026-12-23 | Khóa bộ biến, các nhánh đa vũ trụ và tiêu chí "vững" trong `docs/KE-HOACH-PHAN-TICH.md` | Tránh chọn nhánh sau khi thấy kết quả | Claude, theo kế hoạch đã duyệt | NK-010, NK-011 |
| 2026-12-23 | GWR chọn cửa sổ bằng CV có vùng đệm 500 m, không dùng AICc; không kết luận từ MGWR | AICc luôn chọn cửa sổ nhỏ nhất vì các ô kề nhau gần như trùng giá trị | Claude | NK-013, NK-022 |
| 2026-12-23 | Đề xuất cây xanh dựa trên phép “thay lớp phủ”, không dựa trên thứ hạng | Thứ hạng của cây không trả lời câu hỏi quy hoạch | Claude; **chờ giảng viên xác nhận** | NK-014, NK-016 |
| 2026-12-23 | Chỉ nêu ba phường ưu tiên ở mức “khá vững” | Các phường khác dưới ngưỡng 75% đặt trước | Claude, theo tiêu chí số | NK-021, NK-022 |
