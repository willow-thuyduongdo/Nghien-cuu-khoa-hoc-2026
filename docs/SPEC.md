# Đặc tả nghiên cứu (Giai đoạn 0)

Trạng thái: **BẢN NHÁP**. Các mục đánh dấu `[CẦN CHỐT]` phải được bạn và giảng viên hướng dẫn quyết định trước khi sang Giai đoạn 2.

## 1. Câu hỏi và giả thuyết

| Mã | Câu hỏi nghiên cứu | Giả thuyết kiểm định |
|----|--------------------|----------------------|
| RQ1 | Yếu tố đô thị nào có tương quan và đóng góp lớn nhất với LST ở nội đô Hà Nội? | H1: NDVI tương quan nghịch, NDBI/ISA/mật độ xây dựng tương quan thuận với LST |
| RQ2 | Mức ảnh hưởng của từng yếu tố có thay đổi theo không gian không? | H2: hệ số GWR thay đổi có ý nghĩa giữa các khu vực (khu phố cổ, khu mới, khu công nghiệp...) |
| RQ3 | Thứ hạng các yếu tố có ổn định giữa các ngày ảnh và kích thước ô lưới không? | H3: thứ hạng top-3 yếu tố không đổi giữa các cảnh ảnh |

## 2. Phạm vi
| Mục | Quyết định | Trạng thái |
|-----|-----------|-----------|
| Không gian | Nội đô Hà Nội = khu vực trong Vành đai 3 (cần file ranh giới GeoJSON) | **Đã chốt** 2026-12-16 |
| Thời gian | 2020–2025. Hai mùa: nóng (tháng 5–9) và lạnh (tháng 11–2). LST trung vị theo mùa, xem DECISIONS.md | Đề xuất, chờ giảng viên; số cảnh chờ đếm trên GEE |
| Cảm biến | Chỉ Landsat 8 và 9. Không dùng Landsat 7 | **Đã chốt** (lý do trong DECISIONS.md) |
| Đơn vị phân tích | Ô lưới vuông 90 m; thử thêm 120 m và 150 m (độ nhạy) | **Đã chốt** 2026-12-16 |
| Hệ tọa độ | VN-2000 / UTM 48N (EPSG:3405) cho lưu trữ và tính toán | **Đã chốt** 2026-12-16 |
| LST | Chỉ ban ngày (Landsat chụp khoảng 10:30 sáng giờ địa phương). Không kết luận về đảo nhiệt ban đêm | Cố định |

## 3. Đặc tả biến

| Mã biến | Nhóm | Định nghĩa | Nguồn | Ghi chú |
|---------|------|-----------|-------|---------|
| `LST` | Phụ thuộc | Nhiệt độ bề mặt (°C), trung bình theo ô | Landsat 8/9 Collection 2 Level 2, band ST_B10 | Kênh nhiệt gốc 100 m, được tái lấy mẫu về 30 m. Đổi sang °C theo hệ số trong metadata |
| `NDVI` | Thực vật | (NIR − Red) / (NIR + Red) | Landsat SR | Trung bình theo ô |
| `NDBI` | Xây dựng | (SWIR1 − NIR) / (SWIR1 + NIR) | Landsat SR | Tương quan cao với ISA, kiểm tra VIF |
| `MNDWI` | Nước | (Green − SWIR1) / (Green + SWIR1) | Landsat SR | |
| `ISA` | Bề mặt không thấm | Tỷ lệ diện tích không thấm trong ô | Ứng viên đã tải: Dynamic World (built), ESA WorldCover 2021 (lớp 50), GHS-BUILT-S 2020. Xem mục 4 | `[CẦN CHỐT]` nguồn |
| `BLD_DEN` | Mật độ xây dựng | Diện tích footprint công trình / diện tích ô | GBA LoD1 2025 trong kho USS (`reports/data/raw/footprints/gba_vanh_dai3.parquet`) | Có thêm độ cao (`height_m`) để tính thể tích. Xem mục 4 |
| `WATER_PCT` | Mặt nước | Tỷ lệ diện tích nước trong ô | Từ MNDWI hoặc lớp phủ | |
| `LSI_*` | Cấu trúc | Phân mảnh, mật độ biên, kích thước mảng xây dựng/thực vật | Tính từ bản đồ phân loại | Cần bản đồ phân loại lớp phủ ở bước 2 |

Quy tắc: mỗi biến có một mã duy nhất dùng xuyên suốt mã nguồn, bảng và báo cáo.

## 4. Đặc tả dữ liệu đầu vào

**Kết quả đếm ngày chụp (`src/scene_download.py`, 2020–2025, Landsat 8/9, ranh giới trong Vành đai 3):**
188 ngày có ảnh phủ khu vực, nhưng chỉ **23 ngày** có ≥ 90% diện tích khu vực không mây (28 ngày nếu ngưỡng 80%).

| Năm | Th1–4 | Nóng Th5–9 | Khô mát Th10–12 |
|-----|-------|-----------|-----------------|
| 2020 | 0 | 1 | 0 |
| 2021 | 0 | 4 | 1 |
| 2022 | 0 | 2 | 3 |
| 2023 | 1 | 2 | 2 |
| 2024 | 1 | 1 | 2 |
| 2025 | 3 | 0 | 0 |

Hệ quả: mùa nóng chỉ có 10 ngày cho cả 6 năm và 2025 không có ngày nào. Cần cân nhắc nới ngưỡng mây, mở rộng sang mùa khô mát, hoặc chấp nhận số ngày ít. Mỗi ngày vẫn có hàng nghìn ô lưới, nên mô hình không thiếu mẫu, nhưng phần RQ3 (ổn định giữa các ngày) sẽ chỉ dựa trên vài ngày.


- **Ảnh:** Landsat 8/9 Collection 2 Level 2 qua Google Earth Engine. Hà Nội nằm khoảng path/row 127/045 (kiểm tra lại trên GEE).
- **Tiêu chí chọn cảnh:** mây trên khu vực nghiên cứu dưới 10% (ngưỡng đề xuất, `[CẦN CHỐT]`), áp mặt nạ mây bằng band QA_PIXEL, loại cảnh sau mưa lớn nếu biết.
- **Nhật ký cảnh:** ghi từng cảnh vào `reports/data/processed/scene_log.csv` với cột `scene_id, date, cloud_pct, used (Y/N), reason`.
- **Footprint công trình:** đo độ phủ so với ảnh nền trên 3–5 khu mẫu trước khi dùng.

**Dữ liệu đã tải (2026-12-16), các script `src/*_download.py` và `src/footprints_process.py`:**

| Lớp | Nguồn | Độ phân giải | Vị trí (không lên git) |
|-----|-------|--------------|------------------------|
| LST trung vị, N_obs | Landsat 8/9 | 30 m | `reports/data/raw/lst/` |
| NDVI, NDBI, MNDWI trung vị, N_obs | Landsat 8/9, cùng các ngày với LST | 30 m | `reports/data/raw/indices/` |
| Xác suất và tần suất 'built' 2020–2025 | Dynamic World | 10 m | `reports/data/raw/isa_candidates/` |
| Diện tích xây dựng 2020 | GHS-BUILT-S (JRC GHSL P2023A) | 100 m | `reports/data/raw/isa_candidates/` |
| Lớp phủ 2021 | ESA WorldCover v200 | 10 m | `reports/data/raw/landcover/` |
| Footprint + độ cao | GBA LoD1 2025 (TUM, CC BY-NC 4.0), 530.208 tòa | vector | `reports/data/raw/footprints/` |
| Footprint đã làm sạch (đối chiếu) | `toa_chuan_dung` của dự án USS, 641.367 tòa | vector | `reports/data/raw/footprints/` |

Lưu ý quan trọng: bộ `toa_chuan_dung` không phủ 47,9 km² (16,9%) khu vực nên GBA thô được chọn làm nguồn chính.

Ba chỉ báo diện tích xây dựng/không thấm cho kết quả rất khác nhau trên cùng khu vực (trung bình toàn khu vực): footprint GBA 17,3%; GHS-BUILT-S 21,6%; WorldCover lớp 'built' 43,5%; Dynamic World tần suất 'built' 57%. Footprint và GHS chỉ đo công trình, còn WorldCover/Dynamic World gồm cả đường và sân bãi, nhưng Dynamic World có thể phóng đại. Cần hiệu chỉnh hoặc kiểm tra mẫu trước khi chọn ISA.

**Bảng phân tích:** `reports/data/processed/grid_90m.parquet` (GeoParquet, EPSG:3405, 34.879 ô), tạo bằng `src/build_grid.py`, kiểm tra bằng `src/grid_check.py`. Quy tắc gộp ghi ở đầu `build_grid.py` và từng file `src/*_process.py`. `BLD_H` là NaN ở 33,7% ô không có công trình: khi mô hình hóa phải chọn cách xử lý (ví dụ dùng `BLD_VOL`).

## 5. Đặc tả phương pháp (theo thứ tự ưu tiên)

| Mức | Phương pháp | Mục đích | Có thể cắt nếu thiếu thời gian |
|-----|-------------|----------|-------------------------------|
| 1 | Thống kê mô tả, bản đồ, Pearson/Spearman, VIF, OLS | Nền tảng bắt buộc | Không |
| 1 | Moran's I, Getis-Ord Gi* | Tự tương quan và cụm nóng | Không |
| 2 | Random Forest hoặc XGBoost + SHAP | Xếp hạng đóng góp | Không (cốt lõi của RQ1) |
| 2 | Spatial block CV | Kiểm định tin cậy | Không |
| 3 | GWR/MGWR | Tính không đồng nhất không gian (RQ2) | Có thể giản lược |
| 3 | Độ nhạy theo ngày ảnh và kích thước ô (RQ3) | Độ ổn định | Có thể giản lược |

Công cụ: GEE (thu ảnh, tính chỉ số), Python (geopandas, rasterio, scikit-learn, xgboost, shap, mgwr, esda/libpysal), QGIS (kiểm tra bản đồ).

## 6. Tiêu chí chấp nhận (khi nào coi là xong từng đầu ra)
- Bảng dữ liệu cuối: mỗi dòng một ô và một ngày ảnh, không thiếu giá trị ngoài nước/biên, có nhật ký cảnh.
- Mô hình ML báo cáo R² và RMSE trên tập kiểm tra theo khối không gian, so với OLS làm mô hình nền.
- Mỗi kết luận có kèm hạn chế (nhất là SHAP không chứng minh nhân quả).
- Toàn bộ kết quả chạy lại được từ dữ liệu thô bằng mã trong repo.

## 7. Cấu trúc thư mục

```
docs/                      Tài liệu quản lý nghiên cứu
  SPEC.md                  Tài liệu này
  ROADMAP.md               Lộ trình giai đoạn
  GAP-ANALYSIS.md          Khả thi và khoảng trống
  DECISIONS.md             Nhật ký quyết định
reports/                   Dữ liệu và báo cáo cuối
  data/raw/                Dữ liệu thô (không đưa lên git)
  data/processed/          Bảng đã xử lý, nhật ký cảnh
  figures/                 Bản đồ, biểu đồ
  final/                   Báo cáo cuối, poster, slide
```

## 8. Việc cần chốt (danh sách hỏi giảng viên)
1. Ranh giới nội đô cụ thể.
2. Số cảnh ảnh tối thiểu mỗi năm và ngưỡng mây.
3. Có yêu cầu công bố hay chỉ nghiệm thu cấp khoa.
4. Định dạng báo cáo và các mốc nộp.
5. Nguồn ISA và footprint được chấp nhận.
