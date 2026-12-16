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
Mỗi loại dữ liệu có file tải và file xử lý riêng. Chạy theo thứ tự:

| Bước | File | Việc |
|---|---|---|
| 1 | `boundary_process.py` | Tạo ranh giới trong Vành đai 3 |
| 2 | `lst_download.py`, `ndvi_download.py`, `ndbi_download.py`, `mndwi_download.py` | Tải LST và từng chỉ số Landsat theo mùa, mốc 2000–2025 cách 5 năm, vào `reports/data/raw/seasonal/` |
| 2 | `dynamic_world_download.py`, `ghs_built_download.py`, `worldcover_download.py` | Tải các lớp ISA ứng viên và lớp phủ |
| 2 | `footprints_process.py` | Cắt footprint công trình theo ranh giới |
| 3 | `build_grid.py` | Gộp vào lưới; gọi `lst_process.py`, `ndvi_process.py`, `ndbi_process.py`, `mndwi_process.py`, `worldcover_process.py`, `dynamic_world_process.py`, `ghs_built_process.py`, `buildings_process.py` |
| 4 | `lst_summary.py`, `grid_check.py` | Kiểm tra nhanh, vẽ bản đồ |

Dùng chung: `gee_init.py`, `gee_common.py`, `gee_yearly.py`, `grid_common.py`.

Tài liệu gốc (phiếu đề xuất, bài tham khảo) được giữ ngoài repo, tại `C:\.work-directory\02-research-data`.
