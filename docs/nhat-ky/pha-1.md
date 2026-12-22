# Pha 1. Tổng quan tài liệu

<a id="nk-006"></a>
## NK-006. Đổi nguồn tìm bài và luật chọn bài (ghi bù 23/12/2026 02:29)

- **Vấn đề.** OpenAlex hết hạn mức miễn phí trong ngày. Lấy khóa thì phải gửi email của sinh viên.
- **Quyết định.** Không gửi. Đổi sang Europe PMC, DOAJ, Crossref; bài lõi thêm bằng tay theo DOI. Độ chắc: vừa.
- **Kết quả.** 3.248 bản ghi, 2.303 sau khi bỏ trùng, 1.560 qua sàng lọc, 290 được chọn theo hạn ngạch từng nhóm. Trong đó 147 bài có toàn văn, 121 bài có tóm tắt, 22 bài chưa lấy được nội dung.
- **Điểm yếu.** Thiên về bài truy cập mở và tiếng Anh. Chọn theo hạn ngạch nhóm nên **không** được dùng tỷ lệ giữa các nhóm để nói về toàn ngành.
- **Bài chưa có nội dung** không được dùng làm bằng chứng.

<a id="nk-017"></a>
## NK-017. Chốt kiểm tra tính mới (23/12/2026 02:56)

- **Câu hỏi.** Đã có ai làm đa vũ trụ cho nhân tố LST chưa?
- **Cách tìm.** 12 chuỗi trên Crossref và 4 lượt tìm web, dùng cả các tên khác: specification curve, many analysts, robustness, sensitivity, uncertainty.
- **Kết quả.** Chưa thấy. Gần nhất là TINCAY003 (2021), dùng "specification curve" để dạy hồi quy không gian với hai quyết định.
- **Quyết định.** Giữ trọng tâm. Trong báo cáo viết "chưa tìm thấy", không viết "lần đầu". Độ chắc: vừa.
- **Đoán sai.** Mình nghĩ bảng 237 bài sẽ cho thấy cách làm giải thích được mâu thuẫn giữa các bài. Không phải: p = 0,22 cho cách đo, 0,27 cho cỡ ô. So giữa các bài không trả lời được, nên phải thử trên cùng một dữ liệu.
- **Lỗi của mình.** Vòng hoán vị viết bằng pandas chạy quá 2 phút; đổi sang numpy còn vài giây, kết quả không đổi.

## Tóm tắt để phản biện
Đọc 268 bài, dùng được 237. Ba điểm yếu: thiên về bài mở, đọc bản rút gọn với bài dài, và 22 bài thu phí sát đề tài chưa đọc. Độ tin cậy mã hóa cao, trừ cột xử lý nước.

<a id="nk-023"></a>
## NK-023. Kiểm lại tính mới (đang ở Pha 8, 23/12/2026 03:27)

- **Vì sao.** Ở NK-017 vài truy vấn Crossref bị từ chối do gọi quá nhanh, nên lần tìm đó chưa đủ.
- **Cách làm.** `src/novelty.py`: 10 tên gọi của “đổi cách phân tích” ghép với 2 tên của nhiệt đô thị, trên Crossref và Europe PMC. 40 truy vấn, không lỗi, 536 bài khác nhau. Danh sách 35 bài sát nhất ở `docs/tong-quan/kiem-tinh-moi.csv`.
- **Kết quả.** Vẫn chưa thấy bài đa vũ trụ cho nhân tố LST. Nhưng tìm ra một tiền lệ mình đã bỏ sót: Qiao và cs. (10.1080/01431161.2018.1484962) so hai cách hồi quy cho LST đô thị và thấy vai trò của NDVI không ổn định.
- **Quyết định.** Dẫn bài này trong báo cáo, vì nó cho thấy ý “kết luận phụ thuộc cách phân tích” đã có người nêu ở quy mô nhỏ. Điểm mới của đề tài là phạm vi: 7 lựa chọn dữ liệu và 10 cách xếp hạng, chạy đủ tổ hợp.
- **Độ chắc.** Vừa. Mới đọc tóm tắt của bài này; toàn văn thu phí.

<a id="nk-024"></a>
## NK-024. Bảng mã hóa có lỗi hệ thống, rà lại toàn bộ (đang ở Pha 8, 23/12/2026 03:34)

- **Phát hiện.** Agent phụ kiểm ngẫu nhiên 20 cặp bài – chiều tác động: 3 sai. Sửa riêng ba chỗ đó là không đủ, nên mình cho rà lại **cả 314 ô** về chiều tác động và nhân tố đứng đầu, hai agent, mỗi ô phải có câu trích nguyên văn. Mã kiểm tra xác nhận mọi câu trích đều có thật trong bài.
- **Kết quả.** 240 đúng, 66 sai, 8 không kiểm được (`docs/tong-quan/dinh-chinh.csv`). Tức là 24% số ô bị sửa hoặc bỏ.
- **Nguyên nhân, phần lớn do mình:**
  1. Hướng dẫn mã hóa của mình xếp SVF (độ thoáng bầu trời) chung nhóm với chiều cao nhà. Hai biến này ngược chiều nhau.
  2. Bài chỉ xét một nhân tố bị ghi là “nhân tố đó đứng đầu”.
  3. Bài chỉ so các lớp LCZ bị ghi là có đo mật độ hoặc tỷ lệ cây.
- **Vì sao kiểm lần đầu không bắt được.** Hai lượt mã hóa khớp nhau với kappa 0,91–0,93, vì cả hai cùng theo một hướng dẫn sai. **Khớp nhau không có nghĩa là đúng.**
- **Kết luận nào đổi?**
  - Số bài có xếp hạng: 80 còn 58.
  - “Bề mặt không thấm đứng đầu nhiều nhất trong tài liệu (13 bài)” **không còn đúng**: chỉ 7 bài, ngang NDBI và dưới NDVI (8). Câu còn đúng là cả nhóm xây dựng cộng lại (20 trên 58) nhiều hơn các nhóm khác.
  - Chiều tác động vẫn thống nhất: không thấm 31 trên 31 bài đi cùng nóng, nước 23 trên 23 đi cùng mát.
  - Chiều cao nhà kém thống nhất hơn trước: 13 bài mát, 4 bài nóng.
- **Không ảnh hưởng** tới phân tích ở Hà Nội: các nhánh đa vũ trụ đã khóa trước và không dùng cột này.
- **Còn yếu.** Agent đọc theo đoạn quanh từ khóa, không đọc trọn bài. Sinh viên nên tự kiểm vài ô trong `dinh-chinh.csv`.
