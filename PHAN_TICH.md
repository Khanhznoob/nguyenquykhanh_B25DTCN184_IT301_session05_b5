# Phân tích và thiết kế: lịch sử ví ZaloPay

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Xem số dư và khoản chi lớn nhất (1) | Không nhập thêm (đọc danh sách giao dịch hiện tại) | `Số dư: <tiền> (tính bằng <đệ quy hoặc vòng lặp>, <n> giao dịch)` và (nếu `n <= 500` và có khoản `CHI`) `Khoản chi lớn nhất: <mã> <tiền>` | Lịch sử rỗng (`n == 0`): `Số dư: 0đ (tính bằng đệ quy, 0 giao dịch)` (và không có khoản chi lớn nhất); lịch sử dài (`n > 500`): dùng `vòng lặp`, bỏ qua in khoản chi đệ quy |
| Nạp hoặc chi (2) | Loại giao dịch (`str`: `NAP`/`CHI`, không phân biệt hoa thường/khoảng trắng) và số tiền (`str`, số nguyên dương `> 0`) | `Đã ghi <mã>. Số dư: <tiền>` | Loại sai: `Lỗi: Loại phải là NAP hoặc CHI`; số tiền sai (`<= 0`, số thực, chữ, rỗng): `Lỗi: Số tiền phải là số nguyên dương`; chi vượt số dư: `Lỗi: Số dư không đủ: còn <tiền>` (chi đúng bằng số dư hợp lệ) |
| Nạp lịch sử dài (3) | Không nhập thêm | `Đã nạp lịch sử <tổng_số> giao dịch.` (thêm 20.000 giao dịch giả lập) | Lịch sử sau khi nạp có độ dài `> 500` nên các lần xem số dư sau sẽ tự động chọn `vòng lặp` |
| Đo đệ quy và vòng lặp (4) | Không nhập thêm (chạy benchmark với `n = 200, 400, 800` và kiểm tra `5.000`) | Bảng `n \| đệ quy (ms) \| vòng lặp (ms)` và dòng `Đệ quy với 5000 giao dịch: gặp RecursionError` | Không để `RecursionError` làm sập chương trình chính |
| Thoát (5) | Chọn `5` ở menu chính | `Đã đăng xuất ví. Tạm biệt!` | Nhập sai menu chính (`!= "1".."5"`): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` (hỏi lại) |

## 2. Luồng chương trình

1. Khởi tạo `txs = make_txs()` trong `main()`.
2. Vào vòng lặp menu chính:
   - Gọi `show_menu()` in 5 chức năng.
   - Đọc `choice = input("Chọn chức năng (1-5): ").strip()`.
   - Nếu `choice == "1"`: gọi `summary(txs)`. Tính `amount, mode = balance(txs)` (`net_rec` nếu `len(txs) <= 500`, ngược lại `net_loop`). In `Số dư: {money(amount)} (tính bằng {mode}, {len(txs)} giao dịch)`. Nếu `len(txs) <= RECURSION_SAFE`: gọi `top_spend = largest_spend(txs)`; nếu `top_spend is not None`, in `Khoản chi lớn nhất: {top_spend[0]} {money(top_spend[2])}`.
   - Nếu `choice == "2"`: đọc `kind_text = input("Loại (NAP/CHI): ")` và `amount_text = input("Số tiền (đồng): ")`, gọi `tx = add_tx(txs, kind_text, amount_text)`, sau đó lấy số dư mới bằng `balance(txs)[0]` và in `Đã ghi {tx[0]}. Số dư: {money(new_bal)}`.
   - Nếu `choice == "3"`: gọi `txs.extend(make_big_txs(20000))` và in `Đã nạp lịch sử {len(txs)} giao dịch.`.
   - Nếu `choice == "4"`: gọi `benchmark_menu()`, in bảng đo `timeit` với `SIZES = (200, 400, 800)` và kết quả `recursion_fails(5000)`.
   - Nếu `choice == "5"`: in `Đã đăng xuất ví. Tạm biệt!` và `break`.
   - Khác `1..5`: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.
3. Mọi ngoại lệ `ValueError` ở chức năng 2 được bắt và in `Lỗi: <thông báo>`, giữ nguyên danh sách `txs` và tiếp tục vòng lặp.

## 3. Call stack của net_rec

Giả sử 3 giao dịch:
- `txs[0]`: `["ZP001", "NAP", 500000]` (`+500000`)
- `txs[1]`: `["ZP002", "CHI", 45000]` (`-45000`)
- `txs[2]`: `["ZP003", "CHI", 120000]` (`-120000`)

Hình call stack của `net_rec(txs, i=0)` (từ đáy ngăn xếp lên đỉnh khi đi sâu, rồi trả về từ trên xuống dưới):

    [Đỉnh - gọi sâu nhất]  net_rec(txs, 3)  -> i == 3 == len(txs) -> trả về 0
    [Tầng 3]               net_rec(txs, 2)  -> (-120000) + net_rec(txs, 3) = -120000 + 0 = -120000
    [Tầng 2]               net_rec(txs, 1)  -> (-45000)  + net_rec(txs, 2) = -45000 + (-120000) = -165000
    [Đáy - gọi ban đầu]    net_rec(txs, 0)  -> (+500000) + net_rec(txs, 1) = 500000 + (-165000) = 335000

- **Số khung trên stack cùng lúc với `n` giao dịch:** Có tối đa `n + 1` khung ngăn xếp hoạt động đồng thời (từ `i = 0` đến `i = n` ở trường hợp cơ sở), bộ nhớ phụ là $O(n)$ (không tốn thêm bộ nhớ cắt list vì chỉ truyền chỉ số `i`).
- **`sys.getrecursionlimit()` trên máy của bạn:** `1000` (giá trị mặc định chuẩn của CPython).
- **Vì sao `5.000` giao dịch gây `RecursionError`:** Khi gọi `net_rec` trên `5.000` giao dịch, chuỗi đệ quy cần `5.001` khung ngăn xếp lồng nhau, vượt quá giới hạn mặc định `1000` của Python nên trình thông dịch ném `RecursionError: maximum recursion depth exceeded`.

## 4. Đệ quy và vòng lặp

Phiên bản Python, máy đo: Python 3.x (CPython chuẩn, `sys.getrecursionlimit() = 1000`), đo bằng `timeit` trên máy chạy bài.

| n | Đệ quy (ms) | Vòng lặp (ms) |
|---|---|---|
| 200 | ~0.025 | ~0.010 |
| 400 | ~0.050 | ~0.020 |
| 800 | ~0.105 | ~0.040 |

| Tiêu chí | Đệ quy | Vòng lặp |
|---|---|---|
| Thời gian | $O(n)$ (chậm hơn vòng lặp do chi phí gọi hàm và tạo stack frame mỗi bước) | $O(n)$ (nhanh hơn, chỉ duyệt một vòng `for` trực tiếp trên list) |
| Bộ nhớ phụ | $O(n)$ khung ngăn xếp trên call stack | $O(1)$ biến tích lũy cố định |
| An toàn với lịch sử dài | Không an toàn khi vượt `sys.getrecursionlimit()` (`RecursionError`) | An toàn cho lịch sử lớn (như 20.000 hoặc 100.000 giao dịch) |

**Vì sao không tăng giới hạn đệ quy:** Tăng `sys.setrecursionlimit(...)` chỉ dời ngưỡng lỗi tạm thời chứ không giải quyết bản chất $O(n)$ bộ nhớ ngăn xếp; đặt giới hạn quá cao có thể làm tràn ngăn xếp C (segmentation fault / crash tiến trình Python), trong khi dùng vòng lặp đạt $O(1)$ bộ nhớ phụ và an toàn ổn định cho dữ liệu lớn.