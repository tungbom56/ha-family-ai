"""Pure-Python Vietnamese Lunar Calendar converter (UTC+7).

Algorithm attribution:
    Clean-room Python implementation of astronomical New Moon and Solar
    Longitude equations from Jean Meeus (*Astronomical Algorithms*) adapted to
    the Vietnamese lunisolar calendar (UTC+7 / Hanoi meridian) following the
    published mathematical specification by Dr. Ho Ngoc Duc.

Supported solar range: 1800-01-01 .. 2199-12-31.
Supported lunar year input range for lunar_to_solar: 1800 .. 2199.
"""

from __future__ import annotations

from dataclasses import dataclass
import datetime as dt
from functools import lru_cache
import math

MIN_YEAR = 1800
MAX_YEAR = 2199
VN_TIMEZONE_HOURS = 7.0


@dataclass(frozen=True, slots=True)
class LunarDateResult:
    """Result of solar/lunar calendar conversion."""

    solar_day: int
    solar_month: int
    solar_year: int
    lunar_day: int
    lunar_month: int
    lunar_year: int
    is_leap_month: bool
    is_leap_year: bool
    lunar_month_days: int
    is_solar_leap_year: bool
    julian_day: int

    @property
    def lunar_month_type(self) -> str:
        """Return Vietnamese description of month length (Tháng Đủ / Tháng Thiếu)."""
        return f"Tháng Đủ ({self.lunar_month_days} ngày)" if self.lunar_month_days == 30 else f"Tháng Thiếu ({self.lunar_month_days} ngày)"


def is_solar_leap_year(year: int) -> bool:
    """Return True if Gregorian year is a leap year."""
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def validate_solar_date(day: int, month: int, year: int) -> None:
    """Validate Gregorian date within supported range 1800-2199."""
    if not (isinstance(day, int) and isinstance(month, int) and isinstance(year, int)):
        raise ValueError("Ngày, tháng, năm phải là số nguyên.")
    if year < MIN_YEAR or year > MAX_YEAR:
        raise ValueError(f"Năm dương lịch {year} nằm ngoài phạm vi hỗ trợ ({MIN_YEAR}-{MAX_YEAR}).")
    try:
        dt.date(year, month, day)
    except ValueError as err:
        raise ValueError(f"Ngày dương lịch không hợp lệ: {day:02d}/{month:02d}/{year}.") from err


def jd_from_date(day: int, month: int, year: int) -> int:
    """Compute integer Julian Day Number (at 12:00 UT) for a Gregorian date."""
    validate_solar_date(day, month, year)
    a = (14 - month) // 12
    y = year + 4800 - a
    m = month + 12 * a - 3
    return day + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045


def _jd_from_date_unchecked(day: int, month: int, year: int) -> int:
    """Internal JDN helper allowing boundary years (e.g., 1798-1799 for Jan 1800)."""
    a = (14 - month) // 12
    y = year + 4800 - a
    m = month + 12 * a - 3
    return day + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045


def jd_to_date(jd: int) -> tuple[int, int, int]:
    """Convert integer Julian Day Number back to Gregorian (day, month, year)."""
    a = jd + 32044
    b = (4 * a + 3) // 146097
    c = a - (146097 * b) // 4
    d = (4 * c + 3) // 1461
    e = c - (1461 * d) // 4
    m = (5 * e + 2) // 153
    day = e - (153 * m + 2) // 5 + 1
    month = m + 3 - 12 * (m // 10)
    year = 100 * b + d - 4800 + (m // 10)
    return day, month, year


def new_moon_jd(k: int) -> float:
    """Compute Julian Ephemeris Day of the k-th New Moon (Meeus Ch. 49)."""
    t = k / 1236.85
    t2 = t * t
    t3 = t2 * t
    dr = math.pi / 180.0
    jd1 = 2415020.75933 + 29.53058868 * k + 0.0001178 * t2 - 0.000000155 * t3
    jd1 += 0.00033 * math.sin((166.56 + 132.87 * t - 0.009173 * t2) * dr)
    m = 359.2242 + 29.10535608 * k - 0.0000333 * t2 - 0.00000347 * t3
    mpr = 306.0253 + 385.81691806 * k + 0.0107306 * t2 + 0.00001236 * t3
    f = 21.2964 + 390.67050646 * k - 0.0016528 * t2 - 0.00000239 * t3
    c1 = (
        (0.1734 - 0.000393 * t) * math.sin(m * dr)
        + 0.0021 * math.sin(2.0 * dr * m)
        - 0.4068 * math.sin(mpr * dr)
        + 0.0161 * math.sin(2.0 * dr * mpr)
        - 0.0004 * math.sin(3.0 * dr * mpr)
        + 0.0104 * math.sin(2.0 * dr * f)
        - 0.0051 * math.sin((m + mpr) * dr)
        - 0.0074 * math.sin((m - mpr) * dr)
        + 0.0004 * math.sin((2.0 * f + m) * dr)
        - 0.0004 * math.sin((2.0 * f - m) * dr)
        - 0.0006 * math.sin((2.0 * f + mpr) * dr)
        + 0.0010 * math.sin((2.0 * f - mpr) * dr)
        + 0.0005 * math.sin((2.0 * mpr + m) * dr)
    )
    if t < -11:
        delta_t = 0.001 + 0.000839 * t + 0.0002261 * t2 - 0.00000845 * t3 - 0.000000081 * t * t3
    else:
        delta_t = -0.000278 + 0.000265 * t + 0.000262 * t2
    return jd1 + c1 - delta_t


@lru_cache(maxsize=8192)
def get_new_moon_day(k: int, time_zone: float = VN_TIMEZONE_HOURS) -> int:
    """Return local civil JDN on which the k-th New Moon falls."""
    return math.floor(new_moon_jd(k) + 0.5 + time_zone / 24.0)


def sun_longitude_radians(jdn: float) -> float:
    """Compute true ecliptic longitude of the Sun in radians [0, 2*pi) (Meeus Ch. 25)."""
    t = (jdn - 2451545.0) / 36525.0
    t2 = t * t
    dr = math.pi / 180.0
    m = 357.52910 + 35999.05030 * t - 0.0001559 * t2 - 0.00000048 * t * t2
    l0 = 280.46645 + 36000.76983 * t + 0.0003032 * t2
    dl = (1.914600 - 0.004817 * t - 0.000014 * t2) * math.sin(dr * m)
    dl += (0.019993 - 0.000101 * t) * math.sin(2 * dr * m) + 0.000290 * math.sin(3 * dr * m)
    theta = (l0 + dl) * dr
    omega = (125.04 - 1934.136 * t) * dr
    theta = theta - 0.00569 * dr - 0.00478 * dr * math.sin(omega)
    return theta % (2.0 * math.pi)


def sun_longitude_degrees(jdn: float) -> float:
    """Return solar ecliptic longitude in degrees [0, 360)."""
    return math.degrees(sun_longitude_radians(jdn))


@lru_cache(maxsize=8192)
def get_sun_longitude_segment(day_number: int, time_zone: float = VN_TIMEZONE_HOURS) -> int:
    """Return major solar term segment index (0..11) at 00:00 local time."""
    return math.floor(sun_longitude_radians(day_number - 0.5 - time_zone / 24.0) / math.pi * 6.0)


@lru_cache(maxsize=1024)
def get_lunar_month_11(year: int, time_zone: float = VN_TIMEZONE_HOURS) -> int:
    """Return local New Moon JDN of Lunar Month 11 (the month containing Winter Solstice)."""
    off = _jd_from_date_unchecked(31, 12, year) - 2415021
    k = math.floor(off / 29.530588853)
    nm = get_new_moon_day(k, time_zone)
    if get_sun_longitude_segment(nm, time_zone) >= 9:
        nm = get_new_moon_day(k - 1, time_zone)
    return nm


@lru_cache(maxsize=1024)
def get_leap_month_offset(a11: int, time_zone: float = VN_TIMEZONE_HOURS) -> int:
    """Find index offset of the leap month after Month 11 starting at JDN a11."""
    k = math.floor((a11 - 2415021.076998695) / 29.530588853 + 0.5)
    last = 0
    i = 1
    arc = get_sun_longitude_segment(get_new_moon_day(k + i, time_zone), time_zone)
    while arc != last and i < 14:
        last = arc
        i += 1
        arc = get_sun_longitude_segment(get_new_moon_day(k + i, time_zone), time_zone)
    return i - 1


def _lunar_year_has_leap(lunar_year: int, time_zone: float = VN_TIMEZONE_HOURS) -> int | None:
    """Return the leap lunar month number (1..12) for a lunar year, or None."""
    a11 = get_lunar_month_11(lunar_year - 1, time_zone)
    b11 = get_lunar_month_11(lunar_year, time_zone)
    if b11 - a11 <= 365:
        return None
    leap_off = get_leap_month_offset(a11, time_zone)
    leap_month = leap_off - 2
    if leap_month < 1:
        leap_month += 12
    return leap_month


def _month_length_for_solar_day(
    day_number: int,
    month_start: int,
    time_zone: float = VN_TIMEZONE_HOURS,
) -> int:
    """Return 29 or 30 for the lunar month containing day_number starting at month_start."""
    k = math.floor((month_start - 2415021.076998695) / 29.530588853 + 0.5)
    next_start = get_new_moon_day(k + 1, time_zone)
    length = next_start - month_start
    if length not in (29, 30):
        if get_new_moon_day(k, time_zone) == month_start:
            length = get_new_moon_day(k + 1, time_zone) - month_start
        elif get_new_moon_day(k + 1, time_zone) == month_start:
            length = get_new_moon_day(k + 2, time_zone) - month_start
        else:
            length = month_start - get_new_moon_day(k - 1, time_zone)
    return int(length)


def solar_to_lunar(
    day: int,
    month: int,
    year: int,
    time_zone: float = VN_TIMEZONE_HOURS,
) -> LunarDateResult:
    """Convert a Gregorian date (1800-2199) to Vietnamese Lunar Date."""
    day_number = jd_from_date(day, month, year)
    k = math.floor((day_number - 2415021.076998695) / 29.530588853)
    while get_new_moon_day(k, time_zone) > day_number:
        k -= 1
    while get_new_moon_day(k + 1, time_zone) <= day_number:
        k += 1
    month_start = get_new_moon_day(k, time_zone)
    next_start = get_new_moon_day(k + 1, time_zone)

    a11 = get_lunar_month_11(year, time_zone)
    b11 = a11
    if a11 >= month_start:
        lunar_year = year
        a11 = get_lunar_month_11(year - 1, time_zone)
    else:
        lunar_year = year + 1
        b11 = get_lunar_month_11(year + 1, time_zone)

    lunar_day = day_number - month_start + 1
    diff = (month_start - a11) // 29
    lunar_leap = False
    lunar_month = diff + 11
    has_leap_in_cycle = (b11 - a11) > 365
    if has_leap_in_cycle:
        leap_month_diff = get_leap_month_offset(a11, time_zone)
        if diff >= leap_month_diff:
            lunar_month = diff + 10
            if diff == leap_month_diff:
                lunar_leap = True

    if lunar_month > 12:
        lunar_month -= 12
    if lunar_month >= 11 and diff < 4:
        lunar_year -= 1

    month_len = next_start - month_start
    if month_len not in (29, 30):
        month_len = _month_length_for_solar_day(day_number, month_start, time_zone)

    return LunarDateResult(
        solar_day=day,
        solar_month=month,
        solar_year=year,
        lunar_day=lunar_day,
        lunar_month=lunar_month,
        lunar_year=lunar_year,
        is_leap_month=lunar_leap,
        is_leap_year=_lunar_year_has_leap(lunar_year, time_zone) is not None,
        lunar_month_days=month_len,
        is_solar_leap_year=is_solar_leap_year(year),
        julian_day=day_number,
    )


def _lunar_month_start_jd(
    lunar_day: int,
    lunar_month: int,
    lunar_year: int,
    is_leap_month: bool = False,
    time_zone: float = VN_TIMEZONE_HOURS,
) -> tuple[int, int]:
    """Resolve (month_start_jd, month_length) for a lunar date, validating leap & day."""
    if not (
        isinstance(lunar_day, int)
        and isinstance(lunar_month, int)
        and isinstance(lunar_year, int)
        and isinstance(is_leap_month, bool)
    ):
        raise ValueError("Ngày, tháng, năm âm lịch phải là số nguyên.")
    if lunar_year < MIN_YEAR or lunar_year > MAX_YEAR:
        raise ValueError(f"Năm âm lịch {lunar_year} nằm ngoài phạm vi hỗ trợ ({MIN_YEAR}-{MAX_YEAR}).")
    if lunar_month < 1 or lunar_month > 12:
        raise ValueError(f"Tháng âm lịch không hợp lệ: {lunar_month}.")
    if lunar_day < 1 or lunar_day > 30:
        raise ValueError(f"Ngày âm lịch không hợp lệ: {lunar_day}.")

    if lunar_month < 11:
        a11 = get_lunar_month_11(lunar_year - 1, time_zone)
        b11 = get_lunar_month_11(lunar_year, time_zone)
    else:
        a11 = get_lunar_month_11(lunar_year, time_zone)
        b11 = get_lunar_month_11(lunar_year + 1, time_zone)

    k = math.floor(0.5 + (a11 - 2415021.076998695) / 29.530588853)
    off = lunar_month - 11
    if off < 0:
        off += 12

    has_leap_cycle = (b11 - a11) > 365
    leap_off = get_leap_month_offset(a11, time_zone) if has_leap_cycle else -1
    leap_month = -1
    if has_leap_cycle:
        leap_month = leap_off - 2
        if leap_month < 1:
            leap_month += 12

    if is_leap_month:
        if not has_leap_cycle or lunar_month != leap_month:
            raise ValueError(f"Năm âm lịch {lunar_year} không có tháng {lunar_month} nhuận.")
        off = leap_off
    elif has_leap_cycle and off >= leap_off:
        off += 1

    month_start = get_new_moon_day(k + off, time_zone)
    next_month_start = get_new_moon_day(k + off + 1, time_zone)
    month_len = next_month_start - month_start
    if lunar_day > month_len:
        leap_label = " nhuận" if is_leap_month else ""
        raise ValueError(
            f"Ngày {lunar_day}/{lunar_month}{leap_label}/{lunar_year} âm lịch không tồn tại "
            f"(tháng này chỉ có {month_len} ngày)."
        )
    return month_start, month_len


def lunar_month_days(
    lunar_month: int,
    lunar_year: int,
    is_leap_month: bool = False,
    time_zone: float = VN_TIMEZONE_HOURS,
) -> int:
    """Return number of days (29 or 30) in the specified Vietnamese lunar month."""
    _, month_len = _lunar_month_start_jd(1, lunar_month, lunar_year, is_leap_month, time_zone)
    return month_len


def lunar_to_solar(
    lunar_day: int,
    lunar_month: int,
    lunar_year: int,
    is_leap_month: bool = False,
    time_zone: float = VN_TIMEZONE_HOURS,
) -> LunarDateResult:
    """Convert a Vietnamese Lunar Date (1800-2199) to Gregorian Date."""
    month_start, month_len = _lunar_month_start_jd(
        lunar_day, lunar_month, lunar_year, is_leap_month, time_zone
    )
    jd = month_start + lunar_day - 1
    sd, sm, sy = jd_to_date(jd)
    validate_solar_date(sd, sm, sy)
    return LunarDateResult(
        solar_day=sd,
        solar_month=sm,
        solar_year=sy,
        lunar_day=lunar_day,
        lunar_month=lunar_month,
        lunar_year=lunar_year,
        is_leap_month=is_leap_month,
        is_leap_year=_lunar_year_has_leap(lunar_year, time_zone) is not None,
        lunar_month_days=month_len,
        is_solar_leap_year=is_solar_leap_year(sy),
        julian_day=jd,
    )
