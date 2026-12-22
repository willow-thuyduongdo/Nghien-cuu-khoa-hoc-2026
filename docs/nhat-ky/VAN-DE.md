# Vấn đề gặp phải

| Mã | Phát hiện | Triệu chứng | Nguyên nhân | Xử lý | Ảnh hưởng tới kết quả | Trạng thái |
|---|---|---|---|---|---|---|
| VD-01 | 23/12/2026 | Ảnh trung vị mùa nóng thiếu 52–62% ô (2025, 2010) | Mây nhiều, cần ≥ 3 lần quan sát | Chuyển sang 10 ngày sạch (NK-001) | Lớn nếu giữ bộ cũ | Đóng |
| VD-02 | 23/12/2026 | Có ô LST mùa nóng chỉ 10–18 °C | Nghi còn sót mây | Siết lọc bằng ST_QA và khoảng cách tới mây ở Pha 2 | Kéo thấp LST, làm méo tương quan | Mở |
| VD-03 | 23/12/2026 | NDVI gần như không tương quan với LST (r từ −0,05 đến 0,11 mùa nóng) | Nghi do mặt nước: NDVI thấp nhưng mát | Tách ô nước và so sánh | Có thể dẫn tới kết luận sai về cây xanh | Mở |
| VD-04 | 23/12/2026 | Khoảng 40% khu vực thuộc Đông Anh (90 km²) và Gia Lâm (24 km²) | Vành đai 3 vòng qua tả ngạn sông Hồng | Thêm nhánh "lõi đô thị" | "Nội đô" gồm nhiều đất nông nghiệp | Mở |
| VD-05 | 23/12/2026 | `src/prepare.py` không tìm thấy file vành đai | Kho USS đổi cấu trúc thư mục | Trỏ lại đường dẫn; ranh giới dựng lại lệch 0 m² | Không | Đóng |
| VD-06 | 23/12/2026 | NDVI, NDBI, MNDWI trùng thông tin (VIF tới 76) | Tính từ chung vài kênh phổ | Hai bộ biến: hình thái, và hình thái + phổ | Hệ số có thể đổi dấu | Mở |
| VD-07 | 23/12/2026 | Repo GitHub đang công khai | Thiết lập của repo | Không đưa CCCD, điện thoại, ngày sinh; rà trước mỗi lần push | Riêng tư | Theo dõi |
