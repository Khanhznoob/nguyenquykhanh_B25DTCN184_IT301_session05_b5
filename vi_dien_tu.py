"""Nghiệp vụ lịch sử giao dịch ví ZaloPay của một người dùng.

Mỗi giao dịch là một list: [mã giao dịch, loại "NAP" hoặc "CHI", số tiền (đồng)]. Lịch sử xếp theo thời gian.
Số dư = tổng NAP - tổng CHI. Có hai cách cài: ĐỆ QUY (theo chỉ số, không cắt list) và VÒNG LẶP.
"""
import timeit

RECURSION_SAFE = 500           # lịch sử dài hơn mức này thì không dùng bản đệ quy
SAMPLE_TXS = [
    ["ZP001", "NAP", 500000], ["ZP002", "CHI", 45000], ["ZP003", "CHI", 120000],
    ["ZP004", "NAP", 200000], ["ZP005", "CHI", 89000], ["ZP006", "CHI", 35000],
]


def make_txs():
    """Có sẵn. Trả về bản sao lịch sử mẫu."""
    return [t[:] for t in SAMPLE_TXS]


def make_big_txs(n):
    """Có sẵn. Lịch sử giả lập n giao dịch."""
    return [[f"ZP{k}", "NAP" if k % 3 == 0 else "CHI", 1000 + k % 9 * 1000] for k in range(n)]


def money(amount):
    """Có sẵn. 411000 -> "411.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def net_rec(txs, i=0):
    """Số dư của txs[i:]. Đệ quy theo chỉ số i (không cắt list), không vòng lặp."""
    if i >= len(txs):
        return 0
    _, kind, amount = txs[i]
    signed_amount = amount if kind == "NAP" else -amount
    return signed_amount + net_rec(txs, i + 1)


def net_loop(txs):
    """Số dư, viết bằng vòng lặp."""
    total = 0
    for _, kind, amount in txs:
        if kind == "NAP":
            total += amount
        elif kind == "CHI":
            total -= amount
    return total


def balance(txs):
    """Trả về bộ (số dư, "đệ quy" hoặc "vòng lặp"): dùng net_rec khi len(txs) <= RECURSION_SAFE, ngược lại dùng net_loop."""
    if len(txs) <= RECURSION_SAFE:
        return (net_rec(txs, 0), "đệ quy")
    return (net_loop(txs), "vòng lặp")


def largest_spend(txs, i=0):
    """Khoản CHI lớn nhất trong txs[i:] (giao dịch, list) hoặc None; bằng nhau lấy khoản đứng trước.
    Đệ quy theo chỉ số, không vòng lặp, không max()."""
    if i >= len(txs):
        return None
    current_tx = txs[i]
    best_rest = largest_spend(txs, i + 1)
    if current_tx[1] == "CHI":
        if best_rest is None or current_tx[2] >= best_rest[2]:
            return current_tx
    return best_rest


def _parse_positive_int(amount_text):
    """Chuyển chuỗi thành số nguyên dương; sai thì báo ValueError đúng thông báo yêu cầu."""
    if not isinstance(amount_text, str):
        raise ValueError("Số tiền phải là số nguyên dương")
    cleaned = amount_text.strip()
    if not cleaned:
        raise ValueError("Số tiền phải là số nguyên dương")
    try:
        value = int(cleaned)
    except ValueError as exc:
        raise ValueError("Số tiền phải là số nguyên dương") from exc
    if value <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")
    return value


def add_tx(txs, kind_text, amount_text):
    """Ghi giao dịch vào cuối lịch sử, mã "ZP" + số thứ tự 3 chữ số; trả về giao dịch. Lỗi (lịch sử giữ nguyên):
    "Loại phải là NAP hoặc CHI", "Số tiền phải là số nguyên dương", "Số dư không đủ: còn <tiền>"."""
    if not isinstance(kind_text, str):
        raise ValueError("Loại phải là NAP hoặc CHI")
    kind = kind_text.strip().upper()
    if kind not in ("NAP", "CHI"):
        raise ValueError("Loại phải là NAP hoặc CHI")

    amount = _parse_positive_int(amount_text)

    if kind == "CHI":
        current_balance = net_loop(txs)
        if amount > current_balance:
            raise ValueError(f"Số dư không đủ: còn {money(current_balance)}")

    tx_code = f"ZP{len(txs) + 1:03d}"
    new_tx = [tx_code, kind, amount]
    txs.append(new_tx)
    return new_tx


def benchmark(sizes, number=20):
    """Với từng n trong sizes, trên make_big_txs(n): đo bằng timeit một lần net_rec và net_loop (ms).
    Trả về list bộ (n, ms đệ quy, ms vòng lặp)."""
    results = []
    for n in sizes:
        sample_data = make_big_txs(n)
        rec_seconds = timeit.timeit(lambda data=sample_data: net_rec(data, 0), number=number)
        loop_seconds = timeit.timeit(lambda data=sample_data: net_loop(data), number=number)
        results.append((n, rec_seconds * 1000.0, loop_seconds * 1000.0))
    return results


def recursion_fails(n):
    """True nếu net_rec trên make_big_txs(n) gặp RecursionError, False nếu chạy được."""
    sample_data = make_big_txs(n)
    try:
        net_rec(sample_data, 0)
        return False
    except RecursionError:
        return True