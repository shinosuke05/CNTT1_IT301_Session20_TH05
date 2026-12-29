# Phân tích và thiết kế: sao kê BIDV

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem sao kê | Không | Danh sách `ngày \| mã \| số tiền \| nội dung` | Sổ rỗng: không in dòng nào |
| 2. Thêm giao dịch | `ngày` (`str`), `số tiền` (`str` -> `int`), `nội dung` (`str`) | `Đã thêm <mã> ở vị trí <i>` (từ 0) | Ngày sai: `Lỗi: Ngày phải có dạng YYYY-MM-DD`; tiền sai: `Lỗi: Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000`; nội dung sai: `Lỗi: Nội dung phải có từ 1 đến 30 ký tự` |
| 3. Tra khoảng ngày | `từ ngày`, `đến ngày` (`str`) | Danh sách + `Có <k> giao dịch \| tiền vào <...> \| tiền ra <...>` | Khoảng ngược: `Lỗi: Khoảng ngày không hợp lệ: <từ> - <đến>`; không có giao dịch: `Có 0 giao dịch \| tiền vào 0đ \| tiền ra 0đ` |
| 4. Đo so sánh | Không | Bảng `n \| duyệt cả sổ (ms) \| bisect (ms)` | Không |
| 5. Thoát | `5` | `Sổ có <n> giao dịch. Tạm biệt!` | Menu sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình
1. Khởi tạo `stmt = Statement(make_rows())`.
2. Vòng lặp `main()` in menu chính và đọc lựa chọn `1-5`.
3. Chọn `1`: gọi `show_rows(stmt.rows)`.
4. Chọn `2`: gọi `stmt.add(...)` trong khối `try/except ValueError`.
5. Chọn `3`: gọi `stmt.period(...)` và `stmt.summary(...)` trong khối `try/except ValueError`.
6. Chọn `4`: gọi `benchmark()` và in bảng so sánh.
7. Chọn `5`: in tổng số giao dịch và thoát.

## 3. Chọn bisect_left / bisect_right; bảng hai mốc
- Ngày đầu của khoảng `[start, end]`: `bisect_left(self.dates, start)` để lấy vị trí đầu tiên `>= start`.
- Ngày cuối của khoảng `[start, end]`: `bisect_right(self.dates, end)` để lấy vị trí ngay sau phần tử cuối cùng `<= end`.
- Vị trí thêm giao dịch cùng ngày: `bisect_right(self.dates, date)` để đứng sau mọi giao dịch cùng ngày đã có.

| Khoảng ngày | `bisect_left(dates, start)` | `bisect_right(dates, end)` | Số giao dịch |
| :--- | :---: | :---: | :---: |
| `2026-12-01` đến `2026-12-05` (Bẫy 1) | 0 | 6 | 6 |
| `2026-12-06` đến `2026-12-07` (Bẫy 2) | 6 | 6 | 0 |
| `2026-11-01` đến `2026-11-30` (Bẫy 2) | 0 | 0 | 0 |

## 4. List dates song song
`rows` chứa tuple 4 phần tử nên tìm kiếm trực tiếp trên `rows` kém thuận tiện và tốn chi phí so sánh hơn khi tách `dates` thành list chuỗi ngày song song. Cái giá phải trả khi thêm giao dịch là phải duy trì đồng bộ cả `rows` và `dates` khi `insert`, và thao tác `list.insert` có chi phí dịch chuyển phần tử `O(n)`.

## 5. Số đo và Big-O
- Phiên bản Python, máy đo: ghi lại đầu ra thực tế từ `python main.py` (chức năng 4) trên máy của bạn trước khi nộp.
- `period_scan`: `O(n)` mỗi lần tra; khi `n` gấp đôi, thời gian tăng xấp xỉ gấp đôi.
- `bounds`: `O(log n)` mỗi lần tra; khi `n` gấp đôi, số bước tìm kiếm chỉ tăng thêm khoảng 1 phép so sánh.