# Pha 0. Nền tảng và định hướng

<a id="nk-001"></a>
## NK-001. Phân tích chính nên dùng bộ ảnh nào? (ghi bù 23/12/2026)

- **Đã biết.** Ảnh trung vị mùa nóng thiếu nhiều: 2010 thiếu 61,6% ô, 2025 thiếu 52,0% (`reports/data/processed/thong_ke_90m/mo_ta.csv`). Các pixel cạnh nhau có thể lấy từ những ngày khác nhau. `scene_log.csv` cho thấy 2020–2025 có 10 ngày mùa nóng quang mây từ 94% diện tích.
- **Phương án.**
  - Giữ mốc 2000–2025: có chiều thời gian, nhưng footprint và lớp phủ chỉ có khoảng 2019–2021, nên mô hình đầy đủ chỉ chạy được cho 2020 và 2025.
  - Hai bộ ngang nhau: báo cáo dài, khó giữ một thông điệp.
  - 10 ngày sạch 2020–2025: đúng phiếu đã ký, khớp mốc của footprint, và có nhiều ngày để kiểm tra độ ổn định.
- **Quyết định.** 10 ngày sạch. Người quyết: sinh viên. Độ chắc: cao.
- **Điều sẽ khiến đổi ý.** Nhìn từng ngày mà thấy còn sót mây diện rộng.
- **Tự phản biện.** Ngày quang mây có đại diện cho mùa hè Hà Nội không, khi những ngày này thường nắng và khô hơn bình thường? (Đây là thiên lệch trời quang, chưa khử được.)

<a id="nk-002"></a>
## NK-002. "GWR + SHAP cho Hà Nội" có phải điểm mới không? (ghi bù 23/12/2026)

- **Đã biết.** `docs/GAP-ANALYSIS.md` coi đây là khoảng trống, dựa trên 3 truy vấn web.
- **Kiểm tra lại.** OpenAlex, tìm trong tên và tóm tắt: LST + đô thị + SHAP có 382 bài; LST + MGWR có 61 bài; GeoShapley (gộp cả hai ý trong một phương pháp) có 158 bài ở mọi lĩnh vực.
- **Quyết định.** Bỏ. Đây chỉ là mới về địa điểm. Người quyết: Claude đề xuất, sinh viên yêu cầu đào sâu. Độ chắc: cao.
- **Bài học.** Kế hoạch bản 1 đã dựa vào khẳng định này mà chưa kiểm. Sinh viên không duyệt và yêu cầu đối chiếu 200+ bài; yêu cầu đó làm lộ ra lỗi.

<a id="nk-003"></a>
## NK-003. Vậy điểm mới là gì? (ghi bù 23/12/2026)

- **Đã biết.** Tổng quan 101 bài trên Ecological Indicators 2024 (10.1016/j.ecolind.2024.112056, mới đọc tóm tắt) nói các nhân tố trong tài liệu nhiều khi mâu thuẫn; trong khoảng 432 chỉ số chỉ 11% được xác nhận là vững.
- **Ý tưởng.** Mỗi bài chọn một ngày ảnh, một cỡ ô, một mô hình, rồi xếp hạng nhân tố. Nếu đổi lựa chọn thì thứ hạng còn giữ không? Phân tích đa vũ trụ chạy mọi tổ hợp hợp lý để trả lời.
- **Phương án khác.** Suy luận nhân quả: đang đông (18 bài, phần lớn 2025–2026) và cần giả định mạnh. Thêm mô hình học sâu: tăng độ khớp, không trả lời câu hỏi quy hoạch.
- **Quyết định.** Đa vũ trụ, kèm mô phỏng có đáp án và so ngày/đêm. Người quyết: sinh viên duyệt kế hoạch. Độ chắc: **vừa**.
- **Vì sao chỉ "vừa".** Truy vấn OpenAlex cho 0 bài, nhưng có thể người ta dùng tên khác (robustness, sensitivity, uncertainty of drivers). Pha 1 phải tìm riêng.
- **Điều sẽ khiến đổi ý.** Tìm thấy bài đã thay đổi đồng thời nhiều lựa chọn phân tích để xếp hạng nhân tố LST đô thị.

<a id="nk-004"></a>
## NK-004. Có đủ dữ liệu ban đêm không? (ghi bù 23/12/2026)

- **Đã biết.** Landsat chỉ chụp khoảng 10:30 sáng. Phiếu và SPEC không cho kết luận về ban đêm.
- **Kiểm tra.** ECOSTRESS trên GEE (`NASA/ECOSTRESS/L2T_LSTE/V2`): mùa nóng 2019–2026 có 11 lượt đêm và 12 lượt ngày phủ quang từ 70% khu vực.
- **Quyết định.** Thêm RQ5 về ngày và đêm. Độ chắc: vừa, vì chưa kiểm tra lệch vị trí ảnh.
- **Điều sẽ khiến đổi ý.** Ảnh lệch so với Landsat quá một pixel mà không chỉnh được.

<a id="nk-005"></a>
## NK-005. Đọc tài liệu thế nào để không trích sai? (ghi bù 23/12/2026)

- **Sự việc.** Công cụ tìm kiếm nói bài về Hà Nội (10.1134/s0001433822090067) dùng XGBoost với R² 0,85. Tóm tắt gốc trên OpenAlex chỉ nói về tương quan LST với NDVI, NDBI, MNDWI. Con số kia nhiều khả năng thuộc bài khác.
- **Quyết định.** Chỉ dùng thông tin từ bài gốc hoặc tóm tắt gốc; ghi mức đã đọc của từng bài. Độ chắc: cao.
