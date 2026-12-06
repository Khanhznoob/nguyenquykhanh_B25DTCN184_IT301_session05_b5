"""Chương trình menu dòng lệnh lịch sử ví ZaloPay. Chạy: python main.py"""
from vi_dien_tu import (
    RECURSION_SAFE,
    make_txs,
    make_big_txs,
    money,
    balance,
    largest_spend,
    add_tx,
    benchmark,
    recursion_fails,
)

SIZES = (200, 400, 800)
BIG_BATCH_SIZE = 20000
INVALID_MENU_MSG = "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== ZALOPAY - LỊCH SỬ VÍ =====")
    print("1. Xem số dư và khoản chi lớn nhất")
    print("2. Nạp hoặc chi")
    print("3. Nạp lịch sử dài (giả lập)")
    print("4. Đo đệ quy và vòng lặp")
    print("5. Thoát")


def summary(txs):
    """Chức năng 1: in "Số dư: <tiền> (tính bằng <cách>, <n> giao dịch)" và khoản chi lớn nhất."""
    amount, method = balance(txs)
    print(f"Số dư: {money(amount)} (tính bằng {method}, {len(txs)} giao dịch)")
    if len(txs) <= RECURSION_SAFE:
        top_spend = largest_spend(txs, 0)
        if top_spend is not None:
            print(f"Khoản chi lớn nhất: {top_spend[0]} {money(top_spend[2])}")


def _handle_add_tx(txs):
    """Chức năng 2: đọc loại và số tiền, ghi giao dịch và in kết quả."""
    kind_text = input("Loại (NAP/CHI): ")
    amount_text = input("Số tiền (đồng): ")
    created_tx = add_tx(txs, kind_text, amount_text)
    current_bal, _ = balance(txs)
    print(f"Đã ghi {created_tx[0]}. Số dư: {money(current_bal)}")


def _handle_load_big(txs):
    """Chức năng 3: thêm 20.000 giao dịch giả lập vào lịch sử."""
    txs.extend(make_big_txs(BIG_BATCH_SIZE))
    print(f"Đã nạp lịch sử {len(txs)} giao dịch.")


def benchmark_menu():
    """Chức năng 4: bảng thời gian với n = 200, 400, 800 và kết quả thử đệ quy với 5.000 giao dịch."""
    print("n | đệ quy (ms) | vòng lặp (ms)")
    rows = benchmark(SIZES)
    for n, rec_ms, loop_ms in rows:
        print(f"{n} | {rec_ms:.3f} | {loop_ms:.3f}")
    if recursion_fails(5000):
        print("Đệ quy với 5000 giao dịch: gặp RecursionError")
    else:
        print("Đệ quy với 5000 giao dịch: không gặp RecursionError")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    txs = make_txs()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        try:
            if choice == "1":
                summary(txs)
            elif choice == "2":
                _handle_add_tx(txs)
            elif choice == "3":
                _handle_load_big(txs)
            elif choice == "4":
                benchmark_menu()
            elif choice == "5":
                print("Đã đăng xuất ví. Tạm biệt!")
                break
            else:
                print(INVALID_MENU_MSG)
        except ValueError as error:
            print(f"Lỗi: {error}")


if __name__ == "__main__":
    main()