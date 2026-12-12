"""Bounded-cache service facade for Lịch Vạn Niên APIs (event-loop safe)."""

from __future__ import annotations

from collections import OrderedDict
import datetime as dt
from functools import lru_cache
from typing import Any
from zoneinfo import ZoneInfo

from .const import DEFAULT_CACHE_MAX_DAYS, DEFAULT_TIMEZONE
from .lunar import (
    SUPPORTED_PURPOSES,
    get_almanac_day,
    lunar_to_solar,
    search_good_days,
)


@lru_cache(maxsize=8)
def _resolve_tzinfo(timezone_name: str) -> dt.tzinfo:
    """Resolve and cache tzinfo once (with fixed UTC+7 fallback if tzdata is absent)."""
    for candidate in (timezone_name, DEFAULT_TIMEZONE):
        try:
            return ZoneInfo(candidate)
        except Exception:  # noqa: BLE001 - fallback cleanly if tzdata is missing
            continue
    return dt.timezone(dt.timedelta(hours=7))


def _today_in_tz(timezone_name: str) -> dt.date:
    """Return current civil date in configured timezone."""
    return dt.datetime.now(_resolve_tzinfo(timezone_name)).date()


class LunarCalendarService:
    """Provides cached day/week/month/year/conversion/search views."""

    def __init__(
        self,
        *,
        timezone_name: str = DEFAULT_TIMEZONE,
        max_cache_days: int = DEFAULT_CACHE_MAX_DAYS,
        show_almanac_details: bool = True,
        event_engine: Any = None,
        school_engine: Any = None,
    ) -> None:
        """Initialize service with bounded LRU cache and optional EventEngine/SchoolEngine."""
        self.timezone_name = timezone_name
        self.max_cache_days = max(30, min(730, int(max_cache_days)))
        self.show_almanac_details = show_almanac_details
        self._event_engine = event_engine
        self._school_engine = school_engine
        self._day_cache: OrderedDict[tuple[int, int, int], dict[str, Any]] = OrderedDict()
        self._month_cache: OrderedDict[tuple[int, int, str], dict[str, Any]] = OrderedDict()
        self._year_cache: OrderedDict[tuple[int, str], dict[str, Any]] = OrderedDict()

    def clear_cache(self) -> None:
        """Clear cached day, month, and year entries."""
        self._day_cache.clear()
        self._month_cache.clear()
        self._year_cache.clear()

    @property
    def cache_size(self) -> int:
        """Return number of cached days."""
        return len(self._day_cache)

    def today(self) -> dt.date:
        """Return today's date in the configured timezone."""
        return _today_in_tz(self.timezone_name)

    def _attach_events_to_day(self, payload: dict[str, Any], target_date: dt.date) -> dict[str, Any]:
        """Attach events and school classes without mutating cached almanac dicts."""
        if self._event_engine is None and self._school_engine is None:
            return payload
        copy_payload = dict(payload)
        if self._event_engine is not None:
            occ_map = self._event_engine.get_occurrences_in_range(target_date, target_date)
            copy_payload["events"] = occ_map.get(target_date.isoformat(), [])
        if self._school_engine is not None:
            sch_map = self._school_engine.get_occurrences_in_range(target_date, target_date)
            ext_map = self._school_engine.get_extra_occurrences_in_range(target_date, target_date)
            copy_payload["school_classes"] = sch_map.get(target_date.isoformat(), [])
            copy_payload["extra_classes"] = ext_map.get(target_date.isoformat(), [])
        else:
            copy_payload["school_classes"] = []
            copy_payload["extra_classes"] = []
        return copy_payload

    def get_day(self, day: int, month: int, year: int) -> dict[str, Any]:
        """Return full almanac payload for one solar date (LRU cached + dynamic events)."""
        key = (year, month, day)
        cached = self._day_cache.get(key)
        if cached is not None:
            self._day_cache.move_to_end(key)
            return self._attach_events_to_day(cached, dt.date(year, month, day))

        payload = get_almanac_day(day, month, year).to_dict()
        self._day_cache[key] = payload
        while len(self._day_cache) > self.max_cache_days:
            self._day_cache.popitem(last=False)
        return self._attach_events_to_day(payload, dt.date(year, month, day))

    def _to_cell(self, day_data: dict[str, Any], today_iso: str) -> dict[str, Any]:
        """Build compact calendar cell representation."""
        holidays = day_data["holidays"]
        return {
            "solar_date": day_data["solar_date"],
            "solar_day": int(day_data["solar_date"][8:10]),
            "solar_month": int(day_data["solar_date"][5:7]),
            "solar_year": int(day_data["solar_date"][0:4]),
            "lunar_day": day_data["lunar_day"],
            "lunar_month": day_data["lunar_month"],
            "lunar_year": day_data["lunar_year"],
            "is_leap_month": day_data["is_leap_month"],
            "weekday": day_data["weekday"],
            "can_chi_day": day_data["can_chi"]["day"],
            "is_today": day_data["solar_date"] == today_iso,
            "is_ram": day_data["is_ram"],
            "is_mung_1": day_data["is_mung_1"],
            "is_hoang_dao": day_data["hoang_dao"]["is_hoang_dao"],
            "holidays": [
                {
                    "name": h["name"],
                    "category": h["category"],
                    "is_public_holiday": h["is_public_holiday"],
                }
                for h in holidays
                if h["category"] != "lunar_phase"
            ],
            "events": [],  # Populated in Phase 2 (Module 02/03)
        }

    def get_week(self, day: int, month: int, year: int) -> dict[str, Any]:
        """Return Monday-to-Sunday week data containing the specified solar date."""
        if year < 1800 or year > 2199:
            raise ValueError(f"Năm dương lịch {year} nằm ngoài phạm vi hỗ trợ (1800-2199).")
        anchor = dt.date(year, month, day)
        week_start = anchor - dt.timedelta(days=anchor.weekday())
        today_iso = self.today().isoformat()
        days: list[dict[str, Any]] = []
        for offset in range(7):
            cur = week_start + dt.timedelta(days=offset)
            if cur.year < 1800 or cur.year > 2199:
                days.append({"out_of_range": True, "solar_date": cur.isoformat()})
                continue
            full = self.get_day(cur.day, cur.month, cur.year)
            cell = self._to_cell(full, today_iso)
            cell["events"] = list(full.get("events", []))
            cell["tiet_khi"] = full["tiet_khi"]
            cell["hoang_dao_star"] = full["hoang_dao"]["star"]
            cell["rating"] = full["hoang_dao"]["rating"]
            days.append(cell)
        return {
            "week_start": week_start.isoformat(),
            "week_end": (week_start + dt.timedelta(days=6)).isoformat(),
            "days": days,
        }

    def get_month(self, month: int, year: int) -> dict[str, Any]:
        """Return complete solar month data including leading/trailing grid padding."""
        if month < 1 or month > 12:
            raise ValueError(f"Tháng không hợp lệ: {month}.")
        today_iso = self.today().isoformat()
        mkey = (year, month, today_iso)
        cached_month = self._month_cache.get(mkey)
        if cached_month is not None:
            self._month_cache.move_to_end(mkey)
            return self._attach_events_to_month(cached_month)

        first_day = dt.date(year, month, 1)
        if month == 12:
            next_month = dt.date(year + 1, 1, 1)
        else:
            next_month = dt.date(year, month + 1, 1)
        num_days = (next_month - first_day).days
        leading_days = first_day.weekday()  # Monday=0 .. Sunday=6

        days: list[dict[str, Any]] = []
        for offset in range(-leading_days, num_days):
            cur = first_day + dt.timedelta(days=offset)
            # Stay safe at MIN_YEAR/MAX_YEAR boundaries
            if cur.year < 1800 or cur.year > 2199:
                days.append({"out_of_range": True, "solar_date": cur.isoformat()})
                continue
            cell = self._to_cell(self.get_day(cur.day, cur.month, cur.year), today_iso)
            cell["in_current_month"] = (cur.month == month and cur.year == year)
            days.append(cell)

        trailing = (7 - (len(days) % 7)) % 7
        for offset in range(num_days, num_days + trailing):
            cur = first_day + dt.timedelta(days=offset)
            if cur.year < 1800 or cur.year > 2199:
                days.append({"out_of_range": True, "solar_date": cur.isoformat()})
                continue
            cell = self._to_cell(self.get_day(cur.day, cur.month, cur.year), today_iso)
            cell["in_current_month"] = False
            days.append(cell)

        result = {
            "year": year,
            "month": month,
            "days_in_month": num_days,
            "first_weekday": leading_days,
            "cells": days,
        }
        self._month_cache[mkey] = result
        while len(self._month_cache) > 24:
            self._month_cache.popitem(last=False)
        return self._attach_events_to_month(result)

    def _attach_events_to_month(self, month_payload: dict[str, Any]) -> dict[str, Any]:
        """Attach real events and school classes onto month cells without mutating cache."""
        if self._event_engine is None and self._school_engine is None:
            return month_payload
        cells = month_payload.get("cells") or []
        dates = [dt.date.fromisoformat(c["solar_date"]) for c in cells if isinstance(c, dict) and not c.get("out_of_range") and c.get("solar_date")]
        if not dates:
            return month_payload
        min_d, max_d = min(dates), max(dates)
        occ_map = self._event_engine.get_occurrences_in_range(min_d, max_d) if self._event_engine is not None else {}
        sch_map = self._school_engine.get_occurrences_in_range(min_d, max_d) if self._school_engine is not None else {}
        ext_map = self._school_engine.get_extra_occurrences_in_range(min_d, max_d) if self._school_engine is not None else {}
        out_cells = []
        for c in cells:
            if not isinstance(c, dict) or c.get("out_of_range"):
                out_cells.append(c)
                continue
            cc = dict(c)
            cc["events"] = occ_map.get(c["solar_date"], [])
            cc["school_classes"] = sch_map.get(c["solar_date"], [])
            cc["extra_classes"] = ext_map.get(c["solar_date"], [])
            out_cells.append(cc)
        return {**month_payload, "cells": out_cells}

    def get_year(self, year: int) -> dict[str, Any]:
        """Return 12-month overview for a solar year (bounded cache up to 4 years)."""
        if year < 1800 or year > 2199:
            raise ValueError(f"Năm dương lịch {year} nằm ngoài phạm vi hỗ trợ (1800-2199).")
        today_iso = self.today().isoformat()
        ykey = (year, today_iso)
        cached_year = self._year_cache.get(ykey)
        if cached_year is not None:
            self._year_cache.move_to_end(ykey)
            return cached_year
        months: list[dict[str, Any]] = []
        for m in range(1, 13):
            first = dt.date(year, m, 1)
            nxt = dt.date(year + 1, 1, 1) if m == 12 else dt.date(year, m + 1, 1)
            total_days = (nxt - first).days
            mini_days: list[dict[str, Any]] = []
            for d in range(1, total_days + 1):
                day_data = get_almanac_day(d, m, year).to_dict()
                holidays = [
                    h["name"] for h in day_data["holidays"] if h["category"] != "lunar_phase"
                ]
                mini_days.append(
                    {
                        "solar_day": d,
                        "solar_date": day_data["solar_date"],
                        "lunar_day": day_data["lunar_day"],
                        "lunar_month": day_data["lunar_month"],
                        "is_leap_month": day_data["is_leap_month"],
                        "is_today": day_data["solar_date"] == today_iso,
                        "is_ram": day_data["is_ram"],
                        "is_mung_1": day_data["is_mung_1"],
                        "has_holiday": bool(holidays),
                        "holiday_names": holidays,
                    }
                )
            months.append(
                {
                    "month": m,
                    "first_weekday": first.weekday(),
                    "days_in_month": total_days,
                    "days": mini_days,
                }
            )
        result = {
            "year": year,
            "today": today_iso,
            "months": months,
        }
        self._year_cache[ykey] = result
        while len(self._year_cache) > 4:
            self._year_cache.popitem(last=False)
        return result

    def convert_date(
        self,
        *,
        conversion_type: str,
        day: int,
        month: int,
        year: int,
        is_leap_month: bool = False,
    ) -> dict[str, Any]:
        """Convert between Solar and Vietnamese Lunar dates and attach almanac info."""
        if conversion_type == "solar_to_lunar":
            almanac = self.get_day(day, month, year)
        elif conversion_type == "lunar_to_solar":
            converted = lunar_to_solar(day, month, year, is_leap_month=is_leap_month)
            almanac = self.get_day(
                converted.solar_day, converted.solar_month, converted.solar_year
            )
        else:
            raise ValueError(f"Kiểu quy đổi không hợp lệ: {conversion_type}.")

        return {
            "conversion_type": conversion_type,
            "solar_date": almanac["solar_date"],
            "solar_display": almanac["solar_display"],
            "lunar_date": almanac["lunar_date"],
            "lunar_day": almanac["lunar_day"],
            "lunar_month": almanac["lunar_month"],
            "lunar_year": almanac["lunar_year"],
            "is_leap_month": almanac["is_leap_month"],
            "is_leap_year": almanac["is_leap_year"],
            "lunar_month_days": almanac["lunar_month_days"],
            "lunar_month_type": almanac["lunar_month_type"],
            "is_solar_leap_year": almanac["is_solar_leap_year"],
            "almanac": almanac if self.show_almanac_details else None,
        }

    def search_good_days(
        self,
        *,
        start_date: str,
        end_date: str,
        purpose: str = "tong_quat",
        limit: int = 20,
    ) -> dict[str, Any]:
        """Search good days within ISO date bounds for a purpose."""
        try:
            start = dt.date.fromisoformat(start_date)
            end = dt.date.fromisoformat(end_date)
        except ValueError as err:
            raise ValueError("Định dạng ngày phải theo chuẩn YYYY-MM-DD.") from err
        clamped_limit = max(1, min(60, int(limit)))
        hits = search_good_days(start, end, purpose=purpose, limit=clamped_limit, max_span_days=180)
        return {
            "purpose": purpose,
            "purpose_label": SUPPORTED_PURPOSES.get(purpose, purpose),
            "start_date": start.isoformat(),
            "end_date": end.isoformat(),
            "count": len(hits),
            "results": hits,
        }
