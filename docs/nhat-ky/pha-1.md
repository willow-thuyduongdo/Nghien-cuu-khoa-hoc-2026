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
