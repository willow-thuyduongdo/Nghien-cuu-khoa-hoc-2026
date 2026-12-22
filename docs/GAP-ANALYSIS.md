# Khoảng trống nghiên cứu và tính mới

Cập nhật 23/12/2026, dựa trên [tổng quan 237 bài](tong-quan/TONG-QUAN.md). Thay cho bản khảo sát nhanh ngày 16/12/2026.

## 1. Điều không còn mới
| Ý tưởng | Vì sao |
|---|---|
| Dùng XGBoost + SHAP cho LST | Hàng trăm bài; đã có ở Đà Nẵng và Huế |
| Kết hợp GWR/MGWR với học máy | Đã có, ví dụ HINHTHAI004, GWR001 |
| Hình thái 2D và 3D | Rất nhiều bài Trung Quốc |
| So ngày và đêm | Có, ví dụ DEM009, DEM022, GWR015 |

Làm những việc này cho Hà Nội chỉ mới về địa điểm.

## 2. Điều chưa tìm thấy
| Điểm mới | Đã tìm thế nào | Tiền lệ gần nhất | Độ chắc |
|---|---|---|---|
| Phân tích đa vũ trụ cho nhân tố LST | OpenAlex, Crossref, web; các từ multiverse, specification curve, many analysts, robustness, sensitivity, uncertainty | TINCAY003: dạy hồi quy không gian, 2 quyết định. *Ecological Indicators* 2024 (10.1016/j.ecolind.2024.112056): tổng hợp tài liệu về nhân tố vững, không chạy lại. Qiao và cs. (10.1080/01431161.2018.1484962): so hai cách hồi quy, NDVI không ổn định (NK-023) | Vừa |
| Đo xác suất đổi nhân tố đứng đầu khi thay đúng một lựa chọn | Như trên | Chưa thấy | Vừa |
| Mô phỏng có đáp án trên biến thật của một thành phố để chấm điểm 10 cách xếp hạng | Như trên | TINCAY008 làm cho dữ liệu hóa học | Vừa |
| Hà Nội: hình thái, ban đêm độ phân giải cao, CV không gian | 34 bài Hà Nội trên OpenAlex; 12 bài đã đọc | VN004, VN014, VN020 | Vừa đến cao |

**Cách viết trong báo cáo:** "theo hiểu biết của nhóm, chưa tìm thấy", không viết "lần đầu tiên". Một lần tìm trong một ngày không chứng minh được là chưa ai làm. 22 bài thu phí chưa đọc được vẫn có thể chứa ý tưởng gần.

## 3. Giá trị khoa học dự kiến
1. Cho biết kết luận nào về nhân tố LST là vững và kết luận nào chỉ do cách làm.
2. Chỉ ra lựa chọn nào phải báo cáo bắt buộc, thành một danh sách kiểm tra dùng lại được.
3. Mã và dữ liệu mở, chạy lại được cho thành phố khác.

## 4. Rủi ro
| Rủi ro | Cách xử lý |
|---|---|
| Hội đồng cho rằng nặng về phương pháp, ít về Hà Nội | RQ1, RQ2 và bản đồ phường ưu tiên vẫn là phần chính của báo cáo |
| LST không phải nhiệt độ người dân cảm thấy | Nêu rõ, dẫn GIAIPHAP001 |
| Quan hệ không phải nhân quả | Chỉ dùng "liên hệ", "gắn với" |
| Các nhánh không hợp lý như nhau | Công khai danh sách và lý do từng nhánh |
