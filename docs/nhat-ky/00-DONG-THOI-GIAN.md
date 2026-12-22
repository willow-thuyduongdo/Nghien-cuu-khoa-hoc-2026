# Dòng thời gian nghiên cứu

Đọc file này trước. Mỗi dòng dẫn tới mục chi tiết (`NK-xxx`). Vấn đề kỹ thuật ở [VAN-DE.md](VAN-DE.md), câu hỏi phản biện ở [PHAN-BIEN.md](PHAN-BIEN.md).

**Quy ước.** Giờ là giờ máy (UTC+7). "Ghi bù" là viết sau khi việc đã xảy ra. Mục cũ không sửa; đổi ý thì viết mục mới và dẫn ngược lại. Độ chắc: cao / vừa / thấp.

| Thời điểm | Mã | Việc | Kết luận một câu |
|---|---|---|---|
| 23/12/2026, ghi bù | [NK-001](pha-0.md#nk-001) | Chọn dữ liệu chính | Dùng 10 ngày mùa nóng quang mây 2020–2025 thay cho ảnh trung vị 5 năm/mốc |
| 23/12/2026, ghi bù | [NK-002](pha-0.md#nk-002) | Điểm mới, lần 1 | Bỏ "GWR + SHAP cho Hà Nội" vì phương pháp này đã phổ biến |
| 23/12/2026, ghi bù | [NK-003](pha-0.md#nk-003) | Điểm mới, lần 2 | Chọn phân tích đa vũ trụ, chờ kiểm tra tính mới ở Pha 1 |
| 23/12/2026, ghi bù | [NK-004](pha-0.md#nk-004) | Thêm dữ liệu ban đêm | ECOSTRESS có đủ lượt đêm để thử |
| 23/12/2026, ghi bù | [NK-005](pha-0.md#nk-005) | Quy tắc trích dẫn | Không tin tóm tắt của công cụ tìm kiếm, phải đối chiếu bài gốc |
| ghi bù 23/12/2026 02:29 | [NK-006](pha-1.md#nk-006) | Đổi nguồn tìm tài liệu | Dùng Europe PMC, DOAJ, Crossref; chọn 290 bài để đọc |
| 23/12/2026 02:21 | [NK-007](pha-2.md#nk-007) | Kiểm 10 ngày "sạch" | Loại 2 ngày còn mây mỏng, giữ 8 ngày |
| 23/12/2026 02:21 | [NK-008](pha-2.md#nk-008) | Chọn lượt ECOSTRESS | 7 trong 95 lượt dùng được |
| 23/12/2026 02:25 | [NK-009](pha-2.md#nk-009) | Chọn nguồn ISA | WorldCover là chính, chờ sinh viên kiểm 150 điểm |
| 23/12/2026 02:29 | [NK-010](pha-3.md#nk-010) | Chọn bộ biến | 8 biến, 7 nhân tố, chọn theo VIF mà không nhìn LST |
| 23/12/2026 02:29 | [NK-011](pha-3.md#nk-011) | Khóa thiết kế | 49.920 xếp hạng, tiêu chí "vững" và dự đoán được ghi trước |
| 23/12/2026 02:46 | [NK-012](pha-4.md#nk-012) | Phân tích chính | Ban ngày ISA đứng đầu, ban đêm chiều cao nhà đứng đầu; 3 dự đoán sai |
| 23/12/2026 02:46 | [NK-013](pha-4.md#nk-013) | GWR quá khớp | Bỏ AICc, chọn cửa sổ bằng CV có vùng đệm |
| 23/12/2026 02:46 | [NK-014](pha-4.md#nk-014) | Vì sao cây "không quan trọng" | Do cách đặt mô hình; thêm phân tích thay thế lớp phủ |
| 23/12/2026 02:46 | [NK-015](pha-5.md#nk-015) | Kiểm thử mã | Bắt được lỗi ước lượng lambda, chuyển sang spreg |
| 23/12/2026 02:56 | [NK-016](pha-4.md#nk-016) | Kiểm nghi ngờ về chiều cao nhà và cây | Chiều cao ban đêm phần lớn đại diện cho "gần trung tâm"; đổi 10% bề mặt cứng thành cây đi kèm −0,4 đến −0,8 °C |
| 23/12/2026 02:56 | [NK-017](pha-1.md#nk-017) | Chốt tính mới | Chưa thấy bài trùng; tiền lệ gần nhất là TINCAY003 |
| 23/12/2026 02:56 | [NK-018](pha-5.md#nk-018) | Mô phỏng có đáp án | Permutation tốt nhất (92–98%), tương quan và GeoDetector kém nhất (52–61%) |
| 23/12/2026 02:56 | [NK-019](pha-6.md#nk-019) | Đà Nẵng, Huế, TP.HCM | Nhân tố đứng đầu khác nhau theo thành phố; cần ít nhất 3 ngày ảnh |
| 23/12/2026 02:59 | [NK-020](pha-6.md#nk-020) | Phần phụ 2000–2025 | Chỉ 3 trên 6 mốc đủ dữ liệu; lõi đô thị vẫn nóng nhất, chênh lệch với vùng ngoài hẹp lại |
| 23/12/2026 02:59 | [NK-021](pha-7.md#nk-021) | Phường ưu tiên theo 132 cách tính | Bạch Mai, Ô Chợ Dừa, Đống Đa, Cửa Nam khá vững (76–85%); không phường nào đạt 90% |
| 23/12/2026 03:15 | [NK-022](pha-6.md#nk-022) | Agent phụ rà mã | Sửa: ba phường ưu tiên thay vì bốn; cần 5–8 ngày ảnh thay vì 3; bỏ kết luận từ MGWR |
| 23/12/2026 03:27 | [NK-023](pha-1.md#nk-023) | Kiểm lại tính mới | Vẫn chưa thấy bài trùng; thêm một tiền lệ so hai cách hồi quy |
| 23/12/2026 03:34 | [NK-024](pha-1.md#nk-024) | Rà lại toàn bộ bảng mã hóa | 24% số ô phải sửa hoặc bỏ; bề mặt không thấm không còn là nhân tố đứng đầu nhiều nhất trong tài liệu |
| 23/12/2026 03:39 | [NK-025](pha-7.md#nk-025) | Đối chiếu số trong sản phẩm | Sửa 4 chỗ; nói rõ tỷ lệ đồng thuận của phường có trọng số |
| 23/12/2026 04:07 | [NK-026](pha-5.md#nk-026) | Đa vũ trụ đủ 4.992 bộ | Bề mặt không thấm đứng đầu 74,3% (mong manh), vào nhóm 3 đứng đầu 96% (vững); cách xếp hạng ảnh hưởng mạnh nhất |
| 23/12/2026 04:08 | [NK-027](pha-8.md#nk-027) | Dựng bản cuối báo cáo Word, slide, poster | Số đa vũ trụ là số cuối; còn 4 việc cần người thật |
