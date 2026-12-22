# Vấn đề gặp phải

| Mã | Phát hiện | Triệu chứng | Nguyên nhân | Xử lý | Ảnh hưởng tới kết quả | Trạng thái |
|---|---|---|---|---|---|---|
| VD-01 | 23/12/2026 | Ảnh trung vị mùa nóng thiếu 52–62% ô (2025, 2010) | Mây nhiều, cần ≥ 3 lần quan sát | Chuyển sang 10 ngày sạch (NK-001) | Lớn nếu giữ bộ cũ | Đóng |
| VD-02 | 23/12/2026 | Có ô LST mùa nóng chỉ 10–18 °C | Nghi còn sót mây | Siết lọc bằng ST_QA và khoảng cách tới mây ở Pha 2 | Kéo thấp LST, làm méo tương quan | Đóng: 2 ngày còn mây đã loại (NK-007) |
| VD-03 | 23/12/2026 | NDVI gần như không tương quan với LST (r từ −0,05 đến 0,11 mùa nóng) | Nghi do mặt nước: NDVI thấp nhưng mát | Tách ô nước và so sánh | Có thể dẫn tới kết luận sai về cây xanh | Đóng: đúng là do mặt nước. Giữ mọi ô, ρ = −0,32; bỏ ô có nước từ 50%, ρ = −0,72; bỏ mọi ô có nước, ρ = −0,80 |
| VD-04 | 23/12/2026 | Khoảng 40% khu vực thuộc Đông Anh (90 km²) và Gia Lâm (24 km²) | Vành đai 3 vòng qua tả ngạn sông Hồng | Thêm nhánh "lõi đô thị" | "Nội đô" gồm nhiều đất nông nghiệp | Đóng: có nhánh “lõi đô thị” trong đa vũ trụ |
| VD-05 | 23/12/2026 | `src/prepare.py` không tìm thấy file vành đai | Kho USS đổi cấu trúc thư mục | Trỏ lại đường dẫn; ranh giới dựng lại lệch 0 m² | Không | Đóng |
| VD-06 | 23/12/2026 | NDVI, NDBI, MNDWI trùng thông tin (VIF tới 76) | Tính từ chung vài kênh phổ | Hai bộ biến: hình thái, và hình thái + phổ | Hệ số có thể đổi dấu | Đóng: tách bộ A và B; kết luận dùng bộ A |
| VD-07 | 23/12/2026 | Repo GitHub đang công khai | Thiết lập của repo | Không đưa CCCD, điện thoại, ngày sinh; rà trước mỗi lần push | Riêng tư | Theo dõi |
| VD-08 | 23/12/2026 02:11 | OpenAlex từ chối truy vấn | Hết hạn mức miễn phí theo ngày | Đổi sang Europe PMC, DOAJ, Crossref; không gửi email của sinh viên để lấy khóa | Danh sách bài khác khảo sát ban đầu; bài lõi được thêm bằng tay theo DOI | Đóng |
| VD-09 | 23/12/2026 02:17 | Hai ngày "sạch" 2021-05-30 và 2022-09-30 có mảng lạnh lớn, LST xuống tới 2 °C | Mây mỏng lọt qua mặt nạ QA_PIXEL | Loại theo tiêu chí tương quan với các ngày còn lại (0,30 và −0,11, so với 0,89–0,96) | Lớn: hai ngày này đảo ngược quan hệ LST–xây dựng | Đóng (NK-007) |
| VD-10 | 23/12/2026 02:19 | Nhiều lượt ECOSTRESS có sọc, lệch vị trí hoặc còn mây | Đặc điểm cảm biến trên trạm ISS | Tiêu chí trong `src/quality.py`, hiệu chỉnh độ dịch | Số đêm dùng được ít hơn 11 như dự tính | Đóng: giữ 7 trên 95 lượt (NK-008) |
| VD-11 | 23/12/2026 02:46 | Mô hình sai số không gian tự viết ước lượng lambda 0,98, đáp án là 0,70 | Công thức bị chệch vì hai ô ảnh hưởng lẫn nhau | Chuyển sang gói `spreg` (NK-015) | Bắt được trước khi chạy thật | Đóng |
| VD-12 | 23/12/2026 02:46 | GWR chọn cửa sổ nhỏ nhất, 68% ô có hệ số không tin được | Ô kề nhau gần như cùng giá trị, AICc coi là độc lập | Chọn cửa sổ bằng CV có vùng đệm 500 m (NK-013) | Lớn: đổi hẳn bản đồ hệ số | Đóng |
| VD-13 | 23/12/2026 03:15 | Ô bị mây che bị tính là “không nóng” khi xếp hạng phường | Lỗi mã trong `planning.py` | Bỏ phường có dưới một nửa số ô trong ngày đó (NK-022) | Danh sách từ 4 còn 3 phường | Đóng |
| VD-14 | 23/12/2026 03:15 | Phép thử “cần bao nhiêu ngày ảnh” cho kết quả quá đẹp | Ngày thử nằm luôn trong nhóm chuẩn | Chia hai nửa không trùng ngày (NK-022) | Khuyến nghị từ 3 lên 5–8 ngày | Đóng |
| VD-15 | 23/12/2026 03:15 | MGWR chọn cửa sổ nhỏ nhất được phép (40 ô) | Cùng nguyên nhân VD-12 | Không dùng MGWR để kết luận | Bỏ một kết luận về mật độ xây dựng | Đóng |
| VD-16 | 23/12/2026 | Chưa ai kiểm ISA ngoài thực địa hoặc trên ảnh rõ nét | Cần người thật | 150 điểm mẫu sẵn ở `isa_diem_mau.gpkg` | ISA là nhân tố đứng đầu nên sai số ở đây quan trọng | **Mở, cần sinh viên** |
| VD-17 | 23/12/2026 | 22 bài sát đề tài chưa đọc được | Thu phí | Danh sách ở `docs/tong-quan/BAI-CAN-LAY.md` | Có thể làm yếu nhận định về tính mới | **Mở, cần sinh viên** |
| VD-18 | 23/12/2026 03:34 | 3 trên 20 ô kiểm ngẫu nhiên trong bảng mã hóa tài liệu bị sai | Hướng dẫn mã hóa xếp SVF chung với chiều cao; coi bài một nhân tố là bài xếp hạng | Rà lại cả 314 ô với bài gốc (NK-024) | Số bài có xếp hạng từ 80 còn 58; bỏ một câu trong báo cáo | Đóng |
