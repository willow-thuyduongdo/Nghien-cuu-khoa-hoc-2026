# Pha 3. Khóa thiết kế

<a id="nk-010"></a>
## NK-010. Chọn bộ biến mà không nhìn LST (23/12/2026 02:29)

- **Câu hỏi.** Có 16 biến hình thái ứng viên. Đưa hết vào thì sao?
- **Đã biết.** Đưa hết vào, VIF lên tới 379, vì tổng các lớp phủ luôn bằng 1.
- **Phương án.** (a) Chọn biến tương quan mạnh nhất với LST: loại, vì đó là chọn biến để có kết quả đẹp. (b) PCA: loại, vì không diễn giải thành khuyến nghị được. (c) Mỗi khái niệm giữ một biến đại diện, kiểm bằng VIF.
- **Quyết định.** Phương án (c): 8 biến, 7 nhân tố. Người quyết: Claude. Độ chắc: vừa.
- **Điểm yếu.** ISA và mật độ xây dựng vẫn tương quan 0,86. Đây là đặc điểm thật của thành phố, không xử lý hết được bằng cách chọn biến. Pha 5 đo hậu quả của nó.
- **Tự phản biện.** "Cây" ở đây là tỷ lệ tán cây từ WorldCover 10 m; cây đường phố nhỏ có thể bị bỏ sót.

<a id="nk-011"></a>
## NK-011. Khóa thiết kế trước khi chạy (23/12/2026 02:29)

- **Vì sao.** Phân tích đa vũ trụ có 49.920 xếp hạng. Nếu chọn nhánh sau khi thấy kết quả thì có thể "chứng minh" bất cứ điều gì.
- **Quyết định.** Ghi nhánh, tiêu chí "vững" và dự đoán vào [KE-HOACH-PHAN-TICH.md](../KE-HOACH-PHAN-TICH.md), commit rồi mới chạy.
- **Căn cứ.** 37 bài thực nghiệm đã mã hóa tới lúc này: chỉ 1 bài nêu CV không gian, 4 bài nêu cách xử lý nước, 7 bài thử nhiều cỡ ô.
- **Điểm yếu.** Không phải đăng ký trước thuần túy: OLS cũ và bản đồ LST đã được xem.
- **Điều gì khiến đổi ý.** Lỗi dữ liệu hoặc thời gian chạy quá dài. Khi đó ghi vào mục 9 của kế hoạch.

## Tóm tắt để phản biện
Mọi lựa chọn được khóa trước khi thấy xếp hạng. Phần dễ bị hỏi nhất: vì sao các nhánh có trọng số bằng nhau (không phải lựa chọn nào cũng hợp lý như nhau), và vì sao giữ cả ISA lẫn mật độ xây dựng dù trùng thông tin.
