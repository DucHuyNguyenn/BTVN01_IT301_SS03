"""Nghiep vu xu ly nhat ky quet the Viettel Tower."""

import re
import timeit
from typing import TypeAlias

AccessLog: TypeAlias = list[str | int]
AccessLogs: TypeAlias = list[AccessLog]

_SAMPLE_LOGS: AccessLogs = [
    ["VT1024", 470],
    ["VT3001", 480],
    ["VT1024", 495],
    ["VT2048", 520],
    ["VT4096", 630],
    ["VT1024", 720],
    ["VT3001", 725],
    ["VT4096", 810],
]
_CARD_PATTERN = re.compile(r"VT[0-9]{4}\Z")
_TIME_PATTERN = re.compile(r"([0-9]{2}):([0-9]{2})\Z")


def make_logs() -> AccessLogs:
    """Tra ve ban sao cac luot quet mau."""
    return [log.copy() for log in _SAMPLE_LOGS]


def make_big_logs(size: int) -> AccessLogs:
    """Tao nhat ky lon co thu tu thoi gian de do hieu nang."""
    if type(size) is not int or size < 0:
        raise ValueError("Kich thuoc nhat ky phai la so nguyen khong am")

    return [
        [f"VT{index % 10000:04d}", index % 1440]
        for index in range(size)
    ]


def validate_card_id(card_id: str) -> str:
    """Chuan hoa va kiem tra ma the."""
    normalized_id = card_id.strip().upper() if isinstance(card_id, str) else ""
    if not _CARD_PATTERN.fullmatch(normalized_id):
        raise ValueError("Lỗi: Mã thẻ phải gồm VT và 4 chữ số")
    return normalized_id


def parse_time(time_text: str) -> int:
    """Chuyen HH:MM hop le thanh so phut tinh tu 00:00."""
    match = _TIME_PATTERN.fullmatch(time_text) if isinstance(time_text, str) else None
    if match is None:
        raise ValueError(
            "Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59"
        )

    hour, minute = (int(part) for part in match.groups())
    if hour > 23 or minute > 59:
        raise ValueError(
            "Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59"
        )
    return hour * 60 + minute


def format_time(minutes: int) -> str:
    """Dinh dang so phut trong ngay thanh HH:MM."""
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def latest_logs(logs: AccessLogs, count: int) -> AccessLogs:
    """Tra ve toi da count luot moi nhat, theo thu tu moi den cu."""
    if type(count) is not int or count <= 0:
        raise ValueError("Lỗi: Số lượt phải là số nguyên dương")
    return [log.copy() for log in reversed(logs[-count:])]


def add_log(logs: AccessLogs, card_id: str, time_text: str) -> None:
    """Them mot luot moi neu ma the va thoi gian hop le."""
    normalized_id = validate_card_id(card_id)
    minutes = parse_time(time_text)
    if logs and minutes < logs[-1][1]:
        previous_time = format_time(logs[-1][1])
        raise ValueError(
            f"Lỗi: Giờ quẹt không được sớm hơn lượt trước ({previous_time})"
        )
    logs.append([normalized_id, minutes])


def count_card_logs(logs: AccessLogs, card_id: str) -> int:
    """Dem so luot cua mot the, chi su dung bo nho phu hang so."""
    normalized_id = validate_card_id(card_id)
    return sum(1 for log in logs if log[0] == normalized_id)


def busiest_hour(logs: AccessLogs) -> tuple[int, int]:
    """Tra ve (gio, so luot); khi hoa, chon gio som hon."""
    hour_counts = [0] * 24
    for _, minutes in logs:
        hour_counts[minutes // 60] += 1

    busiest = 0
    for hour in range(1, 24):
        if hour_counts[hour] > hour_counts[busiest]:
            busiest = hour
    return busiest, hour_counts[busiest]


def benchmark(
    sizes: tuple[int, ...] = (20_000, 40_000, 80_000),
    repeat: int = 5,
    number: int = 10,
) -> list[tuple[int, float, float, float | None, float | None]]:
    """Do thoi gian trung binh moi lan goi cua hai thao tac tra cuu."""
    results: list[tuple[int, float, float, float | None, float | None]] = []
    previous_count_ms: float | None = None
    previous_hour_ms: float | None = None

    for size in sizes:
        logs = make_big_logs(size)
        count_timer = timeit.Timer(lambda: count_card_logs(logs, "VT0000"))
        hour_timer = timeit.Timer(lambda: busiest_hour(logs))
        count_ms = min(count_timer.repeat(repeat=repeat, number=number)) * 1000 / number
        hour_ms = min(hour_timer.repeat(repeat=repeat, number=number)) * 1000 / number
        count_ratio = (
            count_ms / previous_count_ms
            if previous_count_ms is not None
            else None
        )
        hour_ratio = (
            hour_ms / previous_hour_ms
            if previous_hour_ms is not None
            else None
        )
        results.append((size, count_ms, hour_ms, count_ratio, hour_ratio))
        previous_count_ms = count_ms
        previous_hour_ms = hour_ms

    return results
