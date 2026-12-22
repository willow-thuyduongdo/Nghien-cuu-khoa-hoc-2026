# Pha 2. Dữ liệu

<a id="nk-007"></a>
## NK-007. "Ngày sạch" có thật sự sạch không? (23/12/2026 02:21)

- **Câu hỏi.** 10 ngày được chọn theo tỷ lệ mây của USGS. Có tin được không?
- **Kỳ vọng.** Cả 10 ngày cho hình ảnh giống nhau, chỉ khác mức nóng chung.
- **Kết quả thật.** Sai với 2 ngày. 2021-05-30 và 2022-09-30 có mảng lạnh lớn ở phía nam và tây nam, chỗ mà 8 ngày kia là nóng nhất.
- **Các phương án.**
  - Giữ cả 10 vì đã chốt: hai ngày này sẽ làm yếu hoặc đảo chiều quan hệ xây dựng–nhiệt.
  - Khoanh và cắt mảng mây bằng tay: chủ quan, khó lặp lại.
  - Loại cả ngày theo tiêu chí số: tương quan với trung vị các ngày còn lại từ 0,75.
- **Quyết định.** Loại hai ngày, còn **8 ngày**. Người quyết: Claude. Độ chắc: cao. Tương quan của 8 ngày giữ lại là 0,89–0,96; hai ngày bị loại là 0,30 và −0,11, nên chọn ngưỡng nào từ 0,35 đến 0,85 cũng ra cùng kết quả. Số liệu: `reports/data/processed/chat_luong_anh.csv`.
- **Công khai điểm yếu.** Mình nhìn bản đồ LST trước khi viết ngưỡng. Lúc đó chưa chạy xếp hạng nhân tố nào trên bộ ảnh này.
- **Giá trị thêm.** Hai ngày này được giữ làm nhánh "tin hoàn toàn vào mặt nạ mây" trong phân tích đa vũ trụ, để đo cái giá của việc không nhìn ảnh.
- **Tự phản biện.** Loại ngày "khác số đông" có làm RQ3 (độ ổn định giữa các ngày) đẹp giả tạo không? Có rủi ro này, nên RQ3 phải báo cả hai trường hợp.

<a id="nk-008"></a>
## NK-008. Lượt ECOSTRESS nào dùng được? (23/12/2026 02:21)

- **Kỳ vọng.** 11 lượt đêm.
- **Kết quả thật.** 95 lượt bay mùa nóng 2020–2025, 22 lượt đủ phủ, chỉ **7 lượt đạt**: 3 buổi chiều (2021-09-28, 2022-07-23, 2023-05-17) và 4 buổi tối/đêm (2020-07-14 05:38, 2020-07-16 19:00, 2023-05-23 00:59, 2023-08-31 23:31).
- **Tiêu chí.** Phủ từ 85%, không còn mảng lạnh do mây, và khớp vị trí với bản đồ lớp phủ sau khi dịch ảnh. Xem `src/quality.py`.
- **Điểm yếu phải nói rõ.** Tiêu chí thứ ba chọn những ảnh có liên hệ với lớp phủ từ R² 0,10. Vì vậy R² ban đêm có thể bị thổi lên. So sánh *thứ hạng* nhân tố ít bị ảnh hưởng hơn, nhưng không miễn nhiễm. Cần chạy lại với lượt 2021-08-31 (R² 0,09, bị loại sát ngưỡng).
- **Độ chắc.** Vừa. Lượt 19:00 gần lúc mặt trời lặn, không hẳn là đêm.

<a id="nk-009"></a>
## NK-009. Chọn nguồn ISA nào? (23/12/2026 02:25)

- **Đã biết.** Bốn nguồn cho trung bình từ 17% đến 57%. SPEC để ngỏ việc này.
- **Cách làm.** Không so các nguồn với nhau, mà so từng nguồn với dữ liệu vector: nhà (GBA) và đường (Overture) phải là "không thấm"; mặt nước, ruộng, công viên, rừng trong OSM phải là "thấm".
- **Kỳ vọng.** Dynamic World nhận nhầm nhiều vì trung bình cao nhất.
- **Kết quả.** Đúng kỳ vọng. `reports/data/processed/isa_so_sanh.csv`:

| Nguồn | Bỏ sót | Nhận nhầm |
|---|---|---|
| WorldCover | 7,6% | 1,9% |
| Dynamic World (tần suất từ 0,5) | 2,6% | 11,6% |
| GHS-BUILT-S (từ 0,2) | 15,7% | 5,7% |

- **Quyết định.** WorldCover cho phân tích chính, các nguồn khác thành nhánh đa vũ trụ. Người quyết: Claude, **chờ giảng viên xác nhận**. Độ chắc: vừa.
- **Điểm yếu.** Footprint, đường và WorldCover cùng dựa trên ảnh khoảng 2019–2021 và có thể dùng chung OSM ở một số bước, nên không hoàn toàn độc lập. GHS đo riêng công trình, không gồm đường, nên bị thiệt trong phép so này.
- **Việc cho sinh viên.** Mở `isa_diem_mau.gpkg` trong QGIS, điền 1 hoặc 0 cho 150 điểm. Nếu kết quả đảo thứ tự các nguồn thì phải xem lại.

## Tóm tắt để phản biện
Dữ liệu chính gồm 8 ngày Landsat và 7 lượt ECOSTRESS. Ba chỗ dễ bị hỏi: loại 2 ngày vì khác số đông (NK-007), chọn lượt ECOSTRESS theo mức khớp với lớp phủ (NK-008), và nguồn ISA chưa được người kiểm bằng mắt (NK-009).
