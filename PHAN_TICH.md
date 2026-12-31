# Phân tích và thiết kế Ahamove Batch Import CLI

Chương trình dùng hai loại vị trí, đều đếm từ 1. Khi **kiểm tra lô**, vị trí được tính trong lô đang dán. Khi **tra một mã**, vị trí được tính trong toàn bộ danh sách đã nhập. Ví dụ, AH000105 ở vị trí 3 trong hệ thống mẫu nhưng nếu chỉ dán một lần trong lô thì chức năng 2 vẫn báo lô không có mã lặp.

## 1. Input / Output

Các ví dụ dưới đây bắt đầu với năm mã do `make_stock()` tạo, trừ khi có ghi chú khác. Nhân viên nhập dữ liệu dạng chuỗi. Hàm `normalize` bỏ khoảng trắng ở hai đầu, chuyển chữ sang in hoa và kiểm tra tiền tố `AH` cùng sáu chữ số.

| Chức năng | Dữ liệu nhập | Kết quả bình thường | Trường hợp biên |
|---|---|---|---|
| 1. Xem các mã đã nhập | Chọn `1` | In theo thứ tự nhập, từ `1. AH000101` đến `5. AH000112`, cuối cùng là `Có 5 mã`. | Nếu hệ thống rỗng, chỉ in `Có 0 mã`. Mã bị bỏ không chiếm số thứ tự. |
| 2. Kiểm tra lô | Chọn `2`, nhập chuỗi mã cách nhau bằng dấu phẩy | Với `AH000301,AH000302`, in `Lô 2 mã: không có mã lặp`. | Với `AH000201, AH000202, ah000201`, in `Lô 3 mã: mã thứ 3 lặp lại mã thứ 1 (AH000201)`. Chỉ báo lần lặp gặp đầu tiên, giữ nguyên hệ thống. |
| 3. Nhập lô | Chọn `3`, nhập chuỗi mã cách nhau bằng dấu phẩy | Với `AH000201,AH000202`, in `Đã nhập 2 mã, bỏ 0 mã trùng`. | Nếu có mã trùng, in thêm danh sách từng lần bỏ theo thứ tự gặp. Nếu mọi mã đều đã có, số mã nhập bằng 0. Lô có lỗi không làm thay đổi dữ liệu. |
| 4. Tra một mã | Chọn `4`, nhập một chuỗi như ` ah000105 ` | In `Mã AH000105 ở vị trí 3`. | Với mã hợp lệ chưa nhập, in `Chưa có mã AH000999`. Mã sai dạng được báo lỗi. |
| 5. Thoát | Chọn `5` | In `Hệ thống có 5 mã. Tạm biệt!` nếu chưa thêm mã mới. | Sau khi nhập hai mã mới, in `Hệ thống có 7 mã. Tạm biệt!`. Các lần nhập trùng hoặc lỗi không làm tăng số lượng. |

### Khi một lô có cả hai loại mã trùng

Với lô `AH000201, ah000105, AH000202, AH000201`, hai mã mới AH000201 và AH000202 lần lượt nhận vị trí 6 và 7. AH000105 đã có từ trước, còn AH000201 xuất hiện lần thứ hai trong chính lô này. Chương trình in hai dòng sau.

```text
Đã nhập 2 mã, bỏ 2 mã trùng
Mã bị bỏ: AH000105, AH000201
```

Nếu dán lại `AH000201, ah000201` ngay sau đó, cả hai lần đều bị bỏ. Danh sách mã bị bỏ phải giữ cả hai lần xuất hiện.

```text
Đã nhập 0 mã, bỏ 2 mã trùng
Mã bị bỏ: AH000201, AH000201
```

### Khi dữ liệu nhập sai

| Thao tác | Kết quả |
|---|---|
| Kiểm tra hoặc nhập ` , , ` | `Lỗi: Lô không có mã nào` |
| Kiểm tra hoặc nhập `AH000201, AH12` | `Lỗi: Mã đơn không hợp lệ: AH12`. Nếu AH000201 chưa có thì mã này vẫn chưa được nhập. |
| Tra `202` | `Lỗi: Mã đơn không hợp lệ: 202` |
| Chọn `0` hoặc gõ chữ ở menu | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Gọi `make_stock()` một lần, tạo `known = set(stock)` và lập `positions` theo thứ tự trong `stock` từ 1.
2. In menu và đọc lựa chọn. Chọn 1 để liệt kê theo thứ tự nhập, chọn 5 để in tổng số mã rồi thoát.
3. Với lựa chọn 2 hoặc 3, gọi `parse_batch` để tách theo dấu phẩy, bỏ mục trống và chuẩn hóa từng mã. Ví dụ, `ah000201,, AH000201` tạo ra `["AH000201", "AH000201"]`. Vị trí tính trên danh sách đã bỏ mục trống, vẫn giữ các lần lặp.
4. Chỉ xử lý lô sau khi **tất cả mã đều hợp lệ**. Nếu một mã sai, `parse_batch` báo `ValueError` trước khi `import_batch` được gọi, kể cả khi mã sai nằm cuối lô.
   - **Kiểm tra lô** gọi `first_duplicate(codes)`. Nếu nhận `None`, in thông báo không lặp. Nếu nhận `(i, j)`, lấy mã ở `codes[i - 1]` và báo mã thứ `j` lặp mã thứ `i`.
   - **Nhập lô** gọi `import_batch(stock, known, codes)`. Nếu mã đã có trong `known`, thêm vào `skipped`. Nếu chưa có, nối vào `stock` và ghi ngay vào `known`. Hàm trả số mã mới và danh sách mã bị bỏ. Menu cập nhật vị trí cho các mã mới, in thống kê và chỉ in dòng `Mã bị bỏ` khi danh sách này có phần tử.
5. Với lựa chọn 4, `position_of` chuẩn hóa chuỗi và dùng `positions.get(...)` để trả vị trí hoặc `None`. Menu in kết quả tương ứng.
6. Sau mỗi thao tác, quay lại menu. Nếu gặp `ValueError`, in `Lỗi: <thông báo>` rồi cho phép nhập tiếp. Nếu chọn sai chức năng, in hướng dẫn chọn lại.

## 3. Thuật toán và lưu đồ của `first_duplicate`

### Các bước

- **B1.** Tạo từ điển rỗng `first_seen`, ánh xạ mỗi mã đã gặp tới vị trí đầu tiên của nó trong lô này.
- **B2.** Đọc mã kế tiếp từ trái sang phải cùng vị trí `j`, bắt đầu từ 1. Nếu hết lô, trả `None`.
- **B3.** Tra `first_seen.get(code)` trước khi ghi. Nếu đã có vị trí `i`, trả ngay `(i, j)`.
- **B4.** Nếu chưa có, ghi `first_seen[code] = j` rồi quay lại B2.

```mermaid
flowchart TD
    A["B1. Tạo từ điển rỗng"] --> B{"B2. Còn mã trong lô?"}
    B -->|Không| C["Trả về None"]
    B -->|Có| D["Đọc mã và vị trí j"]
    D --> E{"B3. Đã có vị trí i cho mã này?"}
    E -->|Có| F["Trả về (i, j)"]
    E -->|Không| G["B4. Lưu mã với vị trí j"]
    G --> B
```

Trước mỗi lần tra, từ điển chỉ chứa các mã ở vị trí nhỏ hơn `j`. Nếu ghi trước khi tra, mã hiện tại có thể tự khớp với chính nó. Vì duyệt theo thứ tự tăng dần của `j`, lần tra thành công đầu tiên chính là lần lặp sớm nhất.

### Chạy tay với lô 201, 202, 203, 202, 201

Trong bảng, `201` viết tắt cho `AH000201`, tương tự với `202` và `203`. Khi nhập trên CLI phải dùng mã đầy đủ.

| Vị trí | Mã | Đã gặp chưa? | Từ điển sau bước |
|---:|---|---|---|
| 1 | AH000201 | Chưa, ghi vị trí 1 | `{201: 1}` |
| 2 | AH000202 | Chưa, ghi vị trí 2 | `{201: 1, 202: 2}` |
| 3 | AH000203 | Chưa, ghi vị trí 3 | `{201: 1, 202: 2, 203: 3}` |
| 4 | AH000202 | Đã gặp ở vị trí 2, trả `(2, 4)` | `{201: 1, 202: 2, 203: 3}` |
| 5 | AH000201 | Không xét vì hàm đã trả kết quả ở vị trí 4 | Không đổi |

Chương trình biết lô có 5 mã từ `len(codes)`, dù hàm tìm lặp dừng ở mã thứ 4.

```text
Lô 5 mã: mã thứ 4 lặp lại mã thứ 2 (AH000202)
```

## 4. Ba cấu trúc dữ liệu song song

| Cấu trúc | Câu hỏi cần trả lời | Cách cập nhật |
|---|---|---|
| `stock` (list) | Các mã đã nhập theo thứ tự nào? Mã ở vị trí `i` là gì? | Khởi tạo bằng `make_stock()`. Nối mỗi mã mới vào cuối đúng một lần. Mã thứ `i` nằm tại `stock[i - 1]`. |
| `known` (set) | Mã này đã có trong hệ thống hoặc vừa được thêm trong lô chưa? | Khởi tạo từ `stock`. Gọi `known.add(code)` ngay khi thêm mã mới để lần lặp sau bị bỏ. |
| `positions` (dict) | Một mã cụ thể nằm ở vị trí thứ mấy? | Lập từ `stock` khi khởi động. Sau khi nhập, chỉ bổ sung vị trí của các mã vừa nối vào cuối. |

Hàm `import_batch` nhận `stock`, `known` và `codes`. Vì vậy, `main` dùng số mã mới `added` để cập nhật `positions`. Nếu độ dài sau khi nhập là `s`, các chỉ số mới trong list chạy từ `s - added` đến `s - 1`. Với mỗi chỉ số `index`, vị trí hiển thị là `index + 1`. Khi `added = 0`, vòng cập nhật không chạy.

Sau mỗi lượt, `known == set(stock) == set(positions)` và `positions[stock[i]] == i + 1` với mọi chỉ số hợp lệ. Riêng `first_seen` chỉ tồn tại trong một lần kiểm tra lô, nên dữ liệu từ hôm trước không gây báo lặp ở chức năng 2.

## 5. Số phép so sánh và Big-O

Gọi `n` là số mã trong lô, `m` là số mã đã có trước khi nhập. Với lô không lặp, cách cũ phải so mã thứ `j` với đủ `j - 1` mã trước đó. Tổng số phép so sánh là `n × (n − 1) / 2`.

Với 200.000 mã, bản cũ cần **200.000 × 199.999 / 2 = 19.999.900.000 phép so sánh**. Bản mới tra từ điển một lần cho từng mã và chỉ ghi khi chưa gặp.

| Thao tác | Cách cũ | Cách mới, thời gian trung bình |
|---|---|---|
| Kiểm tra lô | `O(n²)` khi so mỗi mã với các mã trước | `O(n)` với từ điển `first_seen` |
| Nhập lô | `O(nm + n²)` khi tra tuần tự trong list đang tăng dần | `O(n)` nhờ tra tập `known` và chỉ cập nhật vị trí cho tối đa `n` mã mới |
| Tra một mã | `O(m)` khi duyệt danh sách có `m` mã | `O(1)` bằng `positions.get` |

Mã hợp lệ có độ dài cố định. Phép tra và ghi trong bảng băm mất trung bình `O(1)`. Tách và chuẩn hóa chuỗi tốn thời gian tuyến tính theo số ký tự đầu vào. Sau bước này, mỗi hàm kiểm tra hoặc nhập chỉ duyệt lô đã chuẩn hóa một lượt.

Hai cấu trúc `known` và `positions` cần thêm `O(m)` bộ nhớ khi khởi động. Từ điển kiểm tra lô, danh sách mã đã chuẩn hóa và danh sách mã bị bỏ đều có kích thước tối đa `O(n)`. Một lần tra vị trí cần `O(1)` bộ nhớ phụ.

### Kiểm chứng

Lệnh `python kiem_tra.py` đạt **4/4 mục**. Trong phép thử lớn, 200.000 mã khác nhau cho kết quả `None`. Khi nối thêm `AH000007` vào cuối, kết quả là `(8, 200001)`. Nhập 250.000 mã vào hệ thống rỗng, trong đó 50.000 mã cuối lặp lại phần đầu, cho đúng 200.000 mã mới và 50.000 mã bị bỏ theo thứ tự gặp. Cả ba lượt đều hoàn thành trong giới hạn 2 giây mỗi lượt.
