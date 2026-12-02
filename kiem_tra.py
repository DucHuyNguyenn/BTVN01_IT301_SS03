"""Kiem tra nhanh 7 nhom yeu cau cua bai tap."""

import subprocess
import sys
import time
from pathlib import Path

from quet_the import (
    add_log,
    benchmark,
    busiest_hour,
    count_card_logs,
    latest_logs,
    make_big_logs,
    make_logs,
    parse_time,
)


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    logs = make_logs()
    check(len(logs) == 8 and logs[0][1] == 470 and logs[-1][1] == 810,
          "Muc 1: du lieu mau")
    logs[0][0] = "VT9999"
    check(make_logs()[0][0] == "VT1024", "Muc 1: make_logs phai tao ban sao")

    sample = make_logs()
    recent = latest_logs(sample, 3)
    check([entry[0] for entry in recent] == ["VT4096", "VT3001", "VT1024"],
          "Muc 2: xem cac luot moi nhat")
    check(len(latest_logs(sample, 20)) == 8, "Muc 2: k lon hon nhat ky")

    for invalid_time in ("7:05", "24:00", "08:60", "08-30"):
        try:
            parse_time(invalid_time)
        except ValueError as error:
            check(str(error) ==
                  "Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59",
                  "Muc 3: thong bao gio sai")
        else:
            raise AssertionError("Muc 3: gio sai duoc chap nhan")
    try:
        add_log(sample, "VT5555", "07:49")
    except ValueError as error:
        check(str(error) ==
              "Lỗi: Giờ quẹt không được sớm hơn lượt trước (13:30)",
              "Muc 3: thong bao gio lui")
    else:
        raise AssertionError("Muc 3: gio lui duoc chap nhan")
    add_log(sample, "vt5555", "13:30")
    check(sample[-1] == ["VT5555", 810], "Muc 3: them luot dung gio")

    check(count_card_logs(make_logs(), "vt1024") == 3,
          "Muc 4: dem the khong phan biet hoa thuong")
    try:
        count_card_logs(sample, "V1234")
    except ValueError as error:
        check(str(error) == "Lỗi: Mã thẻ phải gồm VT và 4 chữ số",
              "Muc 4: thong bao ma the sai")
    else:
        raise AssertionError("Muc 4: ma the sai duoc chap nhan")

    check(busiest_hour(make_logs()) == (8, 3),
          "Muc 5: gio dong nhat cua du lieu mau")
    check(busiest_hour([["VT0001", 120], ["VT0002", 60]]) == (1, 1),
          "Muc 5: gio hoa chon gio som")
    check(busiest_hour([]) == (0, 0), "Muc 5: nhat ky rong")

    large_logs = make_big_logs(200_000)
    check(all(large_logs[index][1] <= large_logs[index + 1][1]
              for index in range(len(large_logs) - 1)),
          "Muc 6: nhat ky lon phai theo thu tu thoi gian")
    started = time.perf_counter()
    count_card_logs(large_logs, "VT0000")
    busiest_hour(large_logs)
    elapsed = time.perf_counter() - started
    check(elapsed < 3, f"Muc 6: tra cuu 200.000 luot mat {elapsed:.3f}s")
    measurements = benchmark(repeat=2, number=2)
    check([row[0] for row in measurements] == [20_000, 40_000, 80_000],
          "Muc 6: kich thuoc benchmark")

    menu_input = "\n".join(
        ["1", "3", "2", "VT5555", "7:05", "2", "VT5555", "13:31",
         "2", "BAD", "13:32", "3", "2", "3", "1", "vt1024",
         "3", "9", "1", "0", "1", "abc", "99", "5", ""]
    )
    script_path = Path(__file__).with_name("main.py")
    result = subprocess.run(
        [sys.executable, str(script_path)],
        input=menu_input,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=15,
        check=False,
    )
    check(result.returncode == 0,
          f"Muc 7: CLI ket thuc khong loi: {result.stderr}")
    for expected in (
        "1. 13:30 | VT4096",
        "Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59",
        "Lỗi: Mã thẻ phải gồm VT và 4 chữ số",
        "Giờ đông nhất: 08:00-08:59 với 3 lượt.",
        "Thẻ VT1024 quẹt 3 lượt.",
        "Lựa chọn không hợp lệ.",
        "Lỗi: Số lượt phải là số nguyên dương",
        "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.",
        "Đã lưu nhật ký. Tạm biệt!",
    ):
        check(expected in result.stdout, f"Muc 7: thieu thong bao {expected!r}")

    print("All 7 checks passed.")


if __name__ == "__main__":
    main()
