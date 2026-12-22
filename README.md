# Nhân tố đô thị và nhiệt độ bề mặt tại Hà Nội

Đề tài: Khám phá mối liên hệ giữa các đặc trưng không gian đô thị và nhiệt độ bề mặt (LST) tại Hà Nội.

**Câu hỏi chính:** nhân tố nào liên quan mạnh nhất tới LST, và câu trả lời đó có đứng vững khi đổi cách phân tích không?

## Đọc gì trước

| Bạn cần | Mở |
|---|---|
| Kết quả đầy đủ | [bao-cao-tong-ket.docx](reports/final/bao-cao-tong-ket.docx) |
| Bản trình bày | [slide-bao-ve.pptx](reports/final/slide-bao-ve.pptx), [poster-A1.pdf](reports/final/poster-A1.pdf) |
| Vì sao đi đến từng quyết định | [dòng thời gian](docs/nhat-ky/00-DONG-THOI-GIAN.md) |
| Chuẩn bị bảo vệ | [câu hỏi phản biện](docs/nhat-ky/PHAN-BIEN.md) |
| Thiết kế khóa trước khi chạy | [KE-HOACH-PHAN-TICH.md](docs/KE-HOACH-PHAN-TICH.md) |
| Tổng quan 237 bài | [TONG-QUAN.md](docs/tong-quan/TONG-QUAN.md), [bảng mã hóa](docs/tong-quan/ma-hoa.csv) |
| Khoảng trống nghiên cứu | [GAP-ANALYSIS.md](docs/GAP-ANALYSIS.md) |
| Đặc tả và quyết định | [SPEC.md](docs/SPEC.md), [DECISIONS.md](docs/DECISIONS.md) |

## Chạy lại từ đầu

Cần Python 3.13 và tài khoản Google Earth Engine miễn phí (`python src/download.py --login`). Cài gói: `pip install -r requirements.txt`. Chạy lần lượt:

| Bước | Lệnh | Việc |
|---|---|---|
| 1 | `python src/kiem_thu.py` | Kiểm thử mã bằng dữ liệu giả có đáp án |
| 2 | `python src/download.py` | Tải ảnh và lớp phủ từ Earth Engine |
| 3 | `python src/prepare.py footprints` | Cắt dấu chân nhà theo ranh giới |
| 4 | `python src/quality.py` | Kiểm mây và độ lệch của từng ngày ảnh |
| 5 | `python src/build_main.py` | Gộp mọi biến vào lưới 90, 120, 150, 300 m |
| 6 | `python src/isa_check.py` | So các nguồn bề mặt không thấm |
| 7 | `python src/spatial.py`, `models.py`, `gwr.py`, `substitution.py` | Phân tích chính |
| 8 | `python src/simulate.py` | Mô phỏng có đáp án |
| 9 | `python src/multiverse.py`, rồi `mv_summary.py` | Đa vũ trụ: 49.920 xếp hạng, khoảng 80 phút với 18 tiến trình |
| 10 | `python src/cities.py tai`, `cities.py`, `cities.py ngay` | Đà Nẵng, Huế, TP.HCM; cần bao nhiêu ngày ảnh |
| 11 | `python src/planning.py`, `long_term.py` | Phường ưu tiên; phần phụ 2000–2025 |
| 12 | `python src/report_figures.py`, `report_docx.py`, `slides.py`, `poster.py` | Dựng hình và sản phẩm cuối |

Xuất PDF (cần Word và PowerPoint): `powershell -File src/export_pdf.ps1 <file vào> <file pdf>`.

Bộ mốc 2000–2025 cũ dùng `build_grid.py`, `figures.py`, `analysis.py`. Tổng quan tài liệu dùng `literature.py`, `lit_select.py`, `lit_batch.py`, `lit_merge.py`, `references.py`.

Ảnh thô, bài báo và tài liệu có thông tin cá nhân nằm ngoài repo.
