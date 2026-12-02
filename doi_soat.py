"""Nghiệp vụ đối soát giao dịch cuối ngày giữa hệ thống cổng thanh toán VNPAY và sao kê ngân hàng.

Mỗi giao dịch là một list: [mã giao dịch, số tiền (đồng)]. Trong mỗi sổ, mã không trùng nhau;
thứ tự trong sổ là thứ tự ghi nhận, không xếp theo mã.
"""
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]


def make_books():
    """Có sẵn. Trả về (bản sao sổ hệ thống, bản sao sao kê ngân hàng)."""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Hai sổ giả lập khoảng n giao dịch, có vài giao dịch thiếu và lệch tiền, thứ tự xáo trộn."""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Có sẵn. 2300000 -> "2.300.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(book, code_text, amount_text):
    """Thêm giao dịch vào cuối sổ, trả về giao dịch. Lỗi (sổ giữ nguyên):
    "Mã giao dịch phải gồm VP và 4 chữ số trở lên", "Mã <MÃ> đã có trong sổ", "Số tiền phải là số nguyên dương"."""
    code = code_text.strip().upper()
    if len(code) < 6 or not code.startswith("VP"):
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")
    for ch in code[2:]:
        if ch < "0" or ch > "9":
            raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")

    for tx in book:
        if tx[0] == code:
            raise ValueError(f"Mã {code} đã có trong sổ")

    try:
        amount = int(amount_text.strip())
    except ValueError:
        raise ValueError("Số tiền phải là số nguyên dương")
    if amount <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")

    tx = [code, amount]
    book.append(tx)
    return tx


def summary(book):
    """(số giao dịch, tổng tiền)."""
    total = 0
    for tx in book:
        total += tx[1]
    return len(book), total


def reconcile_v1(system, bank):
    """Giải pháp 1. Trả về bộ (mã chỉ có ở hệ thống, mã chỉ có ở ngân hàng, list bộ (mã, tiền hệ thống, tiền ngân hàng)
    của các giao dịch lệch tiền); ba list đều xếp tăng dần theo mã; không làm đổi system, bank."""
    only_system = []
    only_bank = []
    diff = []

    for sys_tx in system:
        code = sys_tx[0]
        sys_amount = sys_tx[1]
        found = False
        for bank_tx in bank:
            if bank_tx[0] == code:
                found = True
                if sys_amount != bank_tx[1]:
                    diff.append((code, sys_amount, bank_tx[1]))
                break
        if not found:
            only_system.append(code)

    for bank_tx in bank:
        code = bank_tx[0]
        found = False
        for sys_tx in system:
            if sys_tx[0] == code:
                found = True
                break
        if not found:
            only_bank.append(code)

    only_system.sort()
    only_bank.sort()
    diff.sort()
    return only_system, only_bank, diff


def reconcile_v2(system, bank):
    """Giải pháp 2: cùng đầu ra với reconcile_v1, cách làm khác và nhanh hơn rõ rệt khi sổ lớn."""
    bank_map = {}
    for bank_tx in bank:
        bank_map[bank_tx[0]] = bank_tx[1]

    system_map = {}
    for sys_tx in system:
        system_map[sys_tx[0]] = sys_tx[1]

    only_system = []
    only_bank = []
    diff = []

    for sys_tx in system:
        code = sys_tx[0]
        sys_amount = sys_tx[1]
        if code not in bank_map:
            only_system.append(code)
        elif sys_amount != bank_map[code]:
            diff.append((code, sys_amount, bank_map[code]))

    for bank_tx in bank:
        code = bank_tx[0]
        if code not in system_map:
            only_bank.append(code)

    only_system.sort()
    only_bank.sort()
    diff.sort()
    return only_system, only_bank, diff


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_books(n): đo bằng timeit thời gian một lần reconcile_v1 và reconcile_v2 (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    rows = []
    for n in sizes:
        system, bank = make_big_books(n)
        ms_v1 = timeit.timeit(lambda: reconcile_v1(system, bank), number=number) * 1000 / number
        ms_v2 = timeit.timeit(lambda: reconcile_v2(system, bank), number=number) * 1000 / number
        rows.append((n, ms_v1, ms_v2))
    return rows
