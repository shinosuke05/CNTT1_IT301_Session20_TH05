"""Sao kê tài khoản BIDV theo ngày: sổ giao dịch luôn xếp theo ngày; tra khoảng ngày bằng bisect; đo so với cách duyệt cả sổ."""
from bisect import bisect_left, bisect_right
import random
import timeit


def make_rows():
    """Có sẵn. Dữ liệu mẫu: list (ngày, mã, số tiền, nội dung) xếp theo ngày; cùng ngày theo thứ tự phát sinh."""
    return [("2026-12-01", "GD0001", 15000000, "Nhận lương"), ("2026-12-01", "GD0002", -350000, "Thanh toán điện"),
            ("2026-12-03", "GD0003", -1200000, "Chuyển khoản"), ("2026-12-05", "GD0004", -89000, "Mua sắm online"),
            ("2026-12-05", "GD0005", 2000000, "Nhận chuyển khoản"), ("2026-12-05", "GD0006", -45000, "Cà phê"),
            ("2026-12-08", "GD0007", -5000000, "Gửi tiết kiệm"), ("2026-12-10", "GD0008", -150000, "Nạp điện thoại")]


def money(value):
    """Có sẵn. -350000 -> "-350.000đ"."""
    return "{:,}".format(value).replace(",", ".") + "đ"


def check_date(text):
    """Có sẵn. Ngày dạng YYYY-MM-DD (tháng 01-12, ngày 01-31); trả chuỗi đã bỏ khoảng trắng."""
    t = text.strip()
    p = t.split("-")
    if len(t) != 10 or len(p) != 3 or not all(x.isdigit() for x in p) or len(p[0]) != 4 \
            or not 1 <= int(p[1]) <= 12 or not 1 <= int(p[2]) <= 31:
        raise ValueError("Ngày phải có dạng YYYY-MM-DD")
    return t


def period_scan(rows, start, end):
    """Có sẵn. Bản cũ: duyệt cả sổ, trả các giao dịch có start <= ngày <= end."""
    return [r for r in rows if start <= r[0] <= end]


def check_amount(text):
    """Kiểm tra số tiền nguyên khác 0, trong [-500000000, 500000000]."""
    t = text.strip()
    if not t:
        raise ValueError("Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000")
    sign = 1
    body = t
    if t[0] in "+-":
        if t[0] == "-":
            sign = -1
        body = t[1:]
    if not body.isdigit():
        raise ValueError("Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000")
    val = sign * int(body)
    if val == 0 or not (-500000000 <= val <= 500000000):
        raise ValueError("Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000")
    return val


class Statement:
    """Sổ giao dịch luôn xếp theo ngày; dates là list ngày song song với rows (dates[i] == rows[i][0])."""

    def __init__(self, rows=()):
        self.rows = list(rows)
        self.dates = [r[0] for r in self.rows]
        self.next_no = len(self.rows) + 1

    def add(self, date_text, amount_text, note):
        """Thêm giao dịch; cùng ngày thì đứng sau các giao dịch đã có của ngày đó. Trả (mã mới, vị trí đã chèn)."""
        tx_date = check_date(date_text)
        amount = check_amount(amount_text)
        cleaned_note = note.strip()
        if not (1 <= len(cleaned_note) <= 30):
            raise ValueError("Nội dung phải có từ 1 đến 30 ký tự")
        code = f"GD{self.next_no:04d}"
        pos = bisect_right(self.dates, tx_date)
        row = (tx_date, code, amount, cleaned_note)
        self.rows.insert(pos, row)
        self.dates.insert(pos, tx_date)
        self.next_no += 1
        return (code, pos)

    def bounds(self, start_text, end_text):
        """Trả (vị trí đầu, vị trí sau cuối) của khoảng ngày [start, end] (gồm cả hai đầu). Dùng bisect, không vòng lặp."""
        start = check_date(start_text)
        end = check_date(end_text)
        if start > end:
            raise ValueError(f"Khoảng ngày không hợp lệ: {start} - {end}")
        left = bisect_left(self.dates, start)
        right = bisect_right(self.dates, end)
        return (left, right)

    def period(self, start_text, end_text):
        """Các giao dịch trong khoảng ngày (list MỚI)."""
        left, right = self.bounds(start_text, end_text)
        return self.rows[left:right]

    def summary(self, start_text, end_text):
        """Trả (số giao dịch, tổng tiền vào, tổng tiền ra) trong khoảng ngày; tiền ra là số âm."""
        rows = self.period(start_text, end_text)
        count = len(rows)
        total_in = sum(r[2] for r in rows if r[2] > 0)
        total_out = sum(r[2] for r in rows if r[2] < 0)
        return (count, total_in, total_out)


def fake_rows(rng, count):
    """Có sẵn. Sổ giả: count giao dịch trong năm 2026, xếp theo ngày."""
    days = sorted("2026-%02d-%02d" % (rng.randint(1, 12), rng.randint(1, 28)) for _ in range(count))
    return [(d, "GD%06d" % k, rng.choice((-1, 1)) * rng.randint(1, 500) * 1000, "x") for k, d in enumerate(days)]


def benchmark(sizes=(20000, 40000, 80000), queries=200):
    """Mỗi n một dòng (n, ms duyệt cả sổ, ms bisect) cho cùng queries khoảng ngày ngẫu nhiên; hạt giống 20."""
    results = []
    for n in sizes:
        rng = random.Random(20)
        rows = fake_rows(rng, n)
        stmt = Statement(rows)
        pairs = []
        for _ in range(queries):
            d1 = "2026-%02d-%02d" % (rng.randint(1, 12), rng.randint(1, 28))
            d2 = "2026-%02d-%02d" % (rng.randint(1, 12), rng.randint(1, 28))
            pairs.append((min(d1, d2), max(d1, d2)))
        scan_sec = timeit.timeit(lambda: [period_scan(rows, s, e) for s, e in pairs], number=1)
        bisect_sec = timeit.timeit(lambda: [stmt.bounds(s, e) for s, e in pairs], number=1)
        results.append((n, round(scan_sec * 1000, 2), round(bisect_sec * 1000, 2)))
    return results