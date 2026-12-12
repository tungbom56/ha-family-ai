"""Vietnamese traditional holidays, Ram, and Mung 1 recognizer."""

from __future__ import annotations

from dataclasses import dataclass

from .converter import LunarDateResult


@dataclass(frozen=True, slots=True)
class HolidayInfo:
    """Represents a Vietnamese solar or lunar holiday/observance."""

    name: str
    calendar_type: str  # "solar" | "lunar" | "lunar_phase"
    is_public_holiday: bool = False
    category: str = "observance"  # "tet" | "public" | "traditional" | "lunar_phase"


SOLAR_HOLIDAYS: dict[tuple[int, int], tuple[str, bool, str]] = {
    (1, 1): ("Tết Dương lịch", True, "public"),
    (3, 8): ("Ngày Quốc tế Phụ nữ", False, "observance"),
    (4, 30): ("Ngày Giải phóng miền Nam, Thống nhất đất nước", True, "public"),
    (5, 1): ("Ngày Quốc tế Lao động", True, "public"),
    (6, 1): ("Ngày Quốc tế Thiếu nhi", False, "observance"),
    (7, 27): ("Ngày Thương binh - Liệt sĩ", False, "observance"),
    (8, 19): ("Ngày Cách mạng Tháng Tám thành công", False, "observance"),
    (9, 2): ("Ngày Quốc khánh Việt Nam", True, "public"),
    (10, 20): ("Ngày Phụ nữ Việt Nam", False, "observance"),
    (11, 20): ("Ngày Nhà giáo Việt Nam", False, "observance"),
    (12, 22): ("Ngày thành lập Quân đội Nhân dân Việt Nam", False, "observance"),
}

LUNAR_HOLIDAYS: dict[tuple[int, int], tuple[str, bool, str]] = {
    (1, 1): ("Mùng 1 Tết Nguyên Đán", True, "tet"),
    (1, 2): ("Mùng 2 Tết Nguyên Đán", True, "tet"),
    (1, 3): ("Mùng 3 Tết Nguyên Đán", True, "tet"),
    (1, 10): ("Ngày Vía Thần Tài", False, "traditional"),
    (1, 15): ("Tết Nguyên Tiêu (Rằm tháng Giêng)", False, "traditional"),
    (3, 3): ("Tết Hàn Thực", False, "traditional"),
    (3, 10): ("Giỗ Tổ Hùng Vương", True, "public"),
    (4, 15): ("Lễ Phật Đản", False, "traditional"),
    (5, 5): ("Tết Đoan Ngọ", False, "traditional"),
    (7, 15): ("Lễ Vu Lan (Rằm tháng Bảy)", False, "traditional"),
    (8, 15): ("Tết Trung Thu", False, "traditional"),
    (9, 9): ("Tết Trùng Cửu", False, "traditional"),
    (10, 15): ("Tết Hạ Nguyên", False, "traditional"),
    (12, 23): ("Tiễn Ông Công Ông Táo chầu Trời", False, "traditional"),
}


def get_day_holidays(lunar: LunarDateResult) -> list[HolidayInfo]:
    """Return all Vietnamese holidays and lunar phases (Mùng 1 / Rằm) for a date."""
    items: list[HolidayInfo] = []

    solar_hit = SOLAR_HOLIDAYS.get((lunar.solar_month, lunar.solar_day))
    if solar_hit is not None:
        items.append(
            HolidayInfo(
                name=solar_hit[0],
                calendar_type="solar",
                is_public_holiday=solar_hit[1],
                category=solar_hit[2],
            )
        )

    if not lunar.is_leap_month:
        lunar_hit = LUNAR_HOLIDAYS.get((lunar.lunar_month, lunar.lunar_day))
        if lunar_hit is not None:
            items.append(
                HolidayInfo(
                    name=lunar_hit[0],
                    calendar_type="lunar",
                    is_public_holiday=lunar_hit[1],
                    category=lunar_hit[2],
                )
            )
        if lunar.lunar_month == 12 and lunar.lunar_day == lunar.lunar_month_days:
            items.append(
                HolidayInfo(
                    name="Giao thừa (Tất niên)",
                    calendar_type="lunar",
                    is_public_holiday=False,
                    category="tet",
                )
            )

    if lunar.lunar_day == 1:
        items.append(
            HolidayInfo(
                name="Ngày Mùng 1 Âm lịch",
                calendar_type="lunar_phase",
                is_public_holiday=False,
                category="lunar_phase",
            )
        )
    elif lunar.lunar_day == 15:
        items.append(
            HolidayInfo(
                name="Ngày Rằm Âm lịch",
                calendar_type="lunar_phase",
                is_public_holiday=False,
                category="lunar_phase",
            )
        )

    return items
