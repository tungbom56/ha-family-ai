"""Vietnamese Lunar Calendar & Lịch Vạn Niên engine (100% local, pure Python)."""

from __future__ import annotations

from .almanac import (
    SUPPORTED_PURPOSES,
    AlmanacDayInfo,
    HourSlot,
    get_almanac_day,
    search_good_days,
)
from .converter import (
    MAX_YEAR,
    MIN_YEAR,
    LunarDateResult,
    is_solar_leap_year,
    jd_from_date,
    jd_to_date,
    lunar_month_days,
    lunar_to_solar,
    solar_to_lunar,
)
from .holidays import HolidayInfo, get_day_holidays

__all__ = [
    "AlmanacDayInfo",
    "HolidayInfo",
    "HourSlot",
    "MAX_YEAR",
    "MIN_YEAR",
    "LunarDateResult",
    "SUPPORTED_PURPOSES",
    "get_almanac_day",
    "get_day_holidays",
    "is_solar_leap_year",
    "jd_from_date",
    "jd_to_date",
    "lunar_month_days",
    "lunar_to_solar",
    "search_good_days",
    "solar_to_lunar",
]
