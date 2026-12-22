# Pha 7. Từ kết quả tới đề xuất quy hoạch

<a id="nk-021"></a>
## NK-021. Phường nào nên ưu tiên, và chắc đến đâu? (23/12/2026 02:59, ghi sau khi có kết quả)

- **Vấn đề.** Không có một cách xếp ưu tiên đúng duy nhất. Nóng lúc nào? Tính theo nhiệt độ hay theo số người?
- **Cách làm.** Tính 132 cách: 11 thời điểm, 2 cách đo nóng, 3 cách tính người, 2 cách xử lý nước. **Tỷ lệ đồng thuận** là phần các cách đưa phường vào nhóm 25% đứng đầu. Sáng, chiều, đêm được tính nặng bằng nhau.
- **Kết quả** (`results/phuong_uu_tien.csv`, 38 phường, xã có từ 20 ô):
  - Khá vững (75–90%): **Bạch Mai 85%, Ô Chợ Dừa 81%, Đống Đa 79%, Cửa Nam 76%**.
  - Không phường nào đạt mức "vững" (từ 90%).
  - 20% số ô nóng nhất là nơi ở của 57,5% dân số trong vùng.
- **Hướng can thiệp** theo bề mặt hiện có. Phường lõi: mái chiếm 30–46%, cây 4–21%, gần như không còn đất trống, nên nghĩ tới mái và cây đường phố. Đông Anh, Gia Lâm: giữ ruộng, cây, mặt nước đang có.
- **Điểm yếu.**
  1. Đây là nơi **bề mặt** nóng và đông người, chưa phải nơi rủi ro sức khỏe cao nhất. Chưa có dữ liệu tuổi, thu nhập, máy lạnh.
  2. Dân số là ước tính GHS-POP 2020, chia đều theo diện tích ô.
  3. Phường bị cắt ở Vành đai 3 chỉ được tính phần bên trong.
  4. Ngưỡng chọn hướng can thiệp (60% không thấm, 30% mái) do mình đặt để dễ phân nhóm, không lấy từ tài liệu.
  5. Hiệu quả của mái mát chưa được đo trong đề tài này.

## Tóm tắt để phản biện
Danh sách bốn phường đứng đầu khá ổn định qua nhiều cách tính, nhưng thứ tự giữa bốn phường thì không. Câu dễ bị hỏi: "Vì sao khuyên trồng cây khi mô hình xếp cây gần cuối?" Xem NK-014 và NK-016.

> **Cập nhật:** danh sách phường ở NK-021 đã được sửa sau khi rà mã. Dùng số ở [NK-022](pha-6.md#nk-022): ba phường, không phải bốn.

<a id="nk-025"></a>
## NK-025. Đối chiếu mọi con số trong sản phẩm (đang ở Pha 8, 23/12/2026 03:39)

Một agent phụ so khoảng 400 lượt số trong báo cáo, slide, poster với CSV. Mình kiểm lại từng lỗi trước khi sửa.

| Chỗ sai | Sửa |
|---|---|
| Trang bìa ghi ảnh “2020–2025” | 2020–2024: năm 2025 không có ngày mùa nóng nào đủ sạch |
| Trung bình các nguồn ISA “từ 17%” (cả NK-009 và mục 4 của kế hoạch) | Từ **22%** (GHSL). 17% là riêng dấu chân nhà, không tính đường, và không phải nguồn ISA đã dùng |
| R² của OLS “0,81” | 0,80 |
| Tỷ lệ đồng thuận của phường không nói có trọng số | Ghi rõ sáng, chiều, đêm nặng bằng nhau |

- **Điều đáng chú ý.** Cách đặt trọng số làm đổi danh sách. Đếm mọi cách như nhau thì Văn Miếu (90%) và Kim Liên (88%) vượt Đống Đa (86%), vì 9 trên 11 thời điểm là buổi sáng. Mình giữ cách cân ba thời điểm đã dùng từ NK-021, nhưng báo cả hai.
- **Câu để tự phản biện.** Phân tích này nói các bài khác nên công khai lựa chọn của mình. Chính danh sách phường cũng phụ thuộc một lựa chọn, và ban đầu mình đã không nói ra.
