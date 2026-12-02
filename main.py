"""Giao dien dong lenh cho nhat ky quet the Viettel Tower."""

import sys

from quet_the import (
    add_log,
    benchmark,
    busiest_hour,
    count_card_logs,
    format_time,
    latest_logs,
    make_logs,
    validate_card_id,
)


def print_menu() -> None:
    print("===== VIETTEL TOWER - NHẬT KÝ QUẸT THẺ =====")
    print("1. Xem các lượt quẹt gần nhất")
    print("2. Ghi lượt quẹt mới")
    print("3. Tra cứu")
    print("4. Đo hiệu năng")
    print("5. Thoát")


def print_benchmark() -> None:
    print("n | đếm lượt một thẻ (ms) | giờ đông nhất (ms)")
    for size, count_ms, hour_ms, count_ratio, hour_ratio in benchmark():
        count_text = f"{count_ms:.2f}"
        hour_text = f"{hour_ms:.2f}"
        if count_ratio is not None:
            count_text += f" (x{count_ratio:.1f})"
        if hour_ratio is not None:
            hour_text += f" (x{hour_ratio:.1f})"
        print(f"{size} | {count_text} | {hour_text}")


def run_lookup(logs: list[list[str | int]]) -> None:
    print("1. Số lượt của một thẻ  2. Giờ đông nhất")
    choice = input("Chọn tra cứu: ").strip()
    if choice == "1":
        card_id = input("Mã thẻ: ")
        try:
            normalized_id = validate_card_id(card_id)
        except ValueError as error:
            print(error)
            return
        total = count_card_logs(logs, normalized_id)
        print(f"Thẻ {normalized_id} quẹt {total} lượt.")
    elif choice == "2":
        hour, total = busiest_hour(logs)
        print(f"Giờ đông nhất: {hour:02d}:00-{hour:02d}:59 với {total} lượt.")
    else:
        print("Lựa chọn không hợp lệ.")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    logs = make_logs()
    print_menu()

    while True:
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            raw_count = input("Số lượt cần xem: ").strip()
            try:
                count = int(raw_count)
                selected_logs = latest_logs(logs, count)
            except ValueError as error:
                if raw_count.lstrip("+-").isdigit():
                    print(error)
                else:
                    print("Lỗi: Số lượt phải là số nguyên dương")
            else:
                for index, (card_id, minutes) in enumerate(selected_logs, 1):
                    print(f"{index}. {format_time(minutes)} | {card_id}")
        elif choice == "2":
            card_id = input("Mã thẻ: ")
            time_text = input("Giờ quẹt (HH:MM): ")
            try:
                add_log(logs, card_id, time_text)
            except ValueError as error:
                print(error)
        elif choice == "3":
            run_lookup(logs)
        elif choice == "4":
            print_benchmark()
        elif choice == "5":
            print("Đã lưu nhật ký. Tạm biệt!")
            return
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")

        print()
        print_menu()


if __name__ == "__main__":
    main()
