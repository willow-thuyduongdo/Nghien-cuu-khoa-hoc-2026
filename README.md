# Nghiên cứu khoa học 2026

Đề tài: Khám phá mối liên hệ giữa các đặc trưng không gian đô thị và nhiệt độ bề mặt (LST) tại Hà Nội.

## docs/: tài liệu quản lý nghiên cứu
- [SPEC.md](docs/SPEC.md): đặc tả nghiên cứu (câu hỏi, phạm vi, biến, dữ liệu, phương pháp)
- [ROADMAP.md](docs/ROADMAP.md): lộ trình 6 giai đoạn
- [GAP-ANALYSIS.md](docs/GAP-ANALYSIS.md): đánh giá khả thi và khoảng trống
- [DECISIONS.md](docs/DECISIONS.md): nhật ký quyết định

## reports/: dữ liệu và báo cáo cuối
Xem [reports/README.md](reports/README.md).

## src/: code
Mỗi bước một file, chạy theo thứ tự:

| Bước | Lệnh | Việc |
|---|---|---|
| 1 | `python src/download.py` | Tải từ GEE: LST, NDVI, NDBI, MNDWI theo mùa và các lớp phủ. Tải riêng: `python src/download.py lst ndvi` |
| 2 | `python src/prepare.py footprints` | Cắt footprint công trình theo ranh giới (`boundary` để tạo lại ranh giới) |
| 3 | `python src/build_grid.py` | Gộp mọi biến vào lưới 90 m |
| 4 | `python src/figures.py` | Vẽ bản đồ kiểm tra |
| 5 | `python src/analysis.py` | Thống kê mô tả, tương quan, VIF, OLS |

Đăng nhập GEE lần đầu: `python src/download.py --login`. Kiểm tra kết nối: `python src/download.py check`.

Tài liệu gốc (phiếu đề xuất, bài tham khảo) được giữ ngoài repo, tại `C:\.work-directory\02-research-data`.
