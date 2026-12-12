"""Pure-Python Family & Personal Event Engine (Module 02 & Module 03, 0 AI)."""

from __future__ import annotations

import copy
import datetime as dt
import re
from typing import Any
import uuid

from ..const import (
    CATEGORY_ALIASES,
    DEFAULT_FEB_29_POLICY,
    DEFAULT_LEAP_MONTH_POLICY,
    DEFAULT_LUNAR_30_POLICY,
    DEFAULT_NOTIFY_TIME,
    DEFAULT_REMINDER_OFFSETS_DAYS,
    DEFAULT_TTS_TIME,
    EVENT_CATEGORIES,
)
from ..lunar import (
    MAX_YEAR,
    MIN_YEAR,
    is_solar_leap_year,
    lunar_month_days,
    lunar_to_solar,
    solar_to_lunar,
)

VALID_CALENDAR_TYPES = {"solar", "lunar"}
VALID_FREQUENCIES = {"none", "daily", "weekly", "monthly", "yearly", "custom"}
VALID_LUNAR_30_POLICIES = {"move_to_29", "skip"}
VALID_LEAP_MONTH_POLICIES = {"regular_month_only", "leap_only", "both"}
VALID_FEB_29_POLICIES = {"move_to_mar_01", "move_to_feb_28", "skip"}

_HEX_COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
_TIME_HHMM_RE = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")


def normalize_category(raw: str | None) -> str:
    """Normalize event category name into canonical Vietnamese slug."""
    val = str(raw or "nhac_viec").strip().lower()
    val = CATEGORY_ALIASES.get(val, val)
    if val not in EVENT_CATEGORIES:
        raise ValueError(f"Loại sự kiện không hợp lệ: {raw}.")
    return val


def _validate_time_hhmm(raw: Any, field_name: str) -> str | None:
    if raw in (None, ""):
        return None
    text = str(raw).strip()
    if not _TIME_HHMM_RE.match(text):
        raise ValueError(f"{field_name} phải có định dạng HH:MM (00:00-23:59).")
    return text


def _parse_iso_date(raw: Any, field_name: str) -> dt.date:
    try:
        return dt.date.fromisoformat(str(raw).strip())
    except ValueError as err:
        raise ValueError(f"{field_name} phải đúng chuẩn YYYY-MM-DD.") from err


def _clamp_solar_day_in_month(year: int, month: int, desired_day: int, feb29_policy: str) -> dt.date | None:
    """Resolve solar day in target year/month handling Feb 29 and 31-day months."""
    if month == 2 and desired_day == 29 and not is_solar_leap_year(year):
        if feb29_policy == "skip":
            return None
        if feb29_policy == "move_to_feb_28":
            return dt.date(year, 2, 28)
        return dt.date(year, 3, 1)  # default move_to_mar_01
    # Regular month clamping for monthly day=31 etc.
    if month == 12:
        max_d = 31
    else:
        max_d = (dt.date(year, month + 1, 1) - dt.date(year, month, 1)).days
    return dt.date(year, month, min(desired_day, max_d))


def _resolve_lunar_for_year(
    lunar_day: int,
    lunar_month: int,
    lunar_year: int,
    *,
    is_leap_source: bool,
    day_30_policy: str,
    leap_policy: str,
) -> list[tuple[dt.date, bool]]:
    """Resolve solar date(s) for a lunar event inside a given lunar year."""
    if lunar_year < MIN_YEAR or lunar_year > MAX_YEAR:
        return []
    candidates: list[bool] = []
    if leap_policy == "regular_month_only":
        candidates = [False]
    elif leap_policy == "leap_only":
        candidates = [True]
    elif leap_policy == "both":
        candidates = [False, True]
    else:
        candidates = [is_leap_source]

    resolved: list[tuple[dt.date, bool]] = []
    for leap_flag in candidates:
        try:
            mlen = lunar_month_days(lunar_month, lunar_year, is_leap_month=leap_flag)
        except ValueError:
            # Year has no such leap month: if source was leap_only/leap_source fallback?
            # Policy 'leap_only' strictly skips years without that leap month.
            continue
        day_to_use = lunar_day
        if lunar_day > mlen:
            if day_30_policy == "skip":
                continue
            day_to_use = mlen  # move_to_29
        try:
            res = lunar_to_solar(day_to_use, lunar_month, lunar_year, is_leap_month=leap_flag)
            resolved.append((dt.date(res.solar_year, res.solar_month, res.solar_day), leap_flag))
        except ValueError:
            continue
    return resolved


def normalize_event_payload(
    raw: dict[str, Any],
    *,
    existing_id: str | None = None,
    default_policies: dict[str, str] | None = None,
    now_iso: str | None = None,
) -> dict[str, Any]:
    """Validate and normalize raw event dict into canonical Schema V2 EventItem."""
    if not isinstance(raw, dict):
        raise ValueError("Dữ liệu sự kiện phải là object.")

    defaults = default_policies or {}
    title = str(raw.get("title", "")).strip()
    if not title or len(title) > 120:
        raise ValueError("Tiêu đề sự kiện không được để trống và tối đa 120 ký tự.")
    description = str(raw.get("description", "")).strip()[:1000]
    category = normalize_category(raw.get("category"))
    cat_meta = EVENT_CATEGORIES[category]

    calendar_type = str(raw.get("calendar_type", "solar")).strip().lower()
    if calendar_type not in VALID_CALENDAR_TYPES:
        raise ValueError("calendar_type phải là 'solar' hoặc 'lunar'.")

    date_in = raw.get("date") if isinstance(raw.get("date"), dict) else raw
    all_day = bool(date_in.get("all_day", True))
    start_time = None if all_day else _validate_time_hhmm(date_in.get("start_time"), "start_time")
    end_time = None if all_day else _validate_time_hhmm(date_in.get("end_time"), "end_time")

    edge_in = raw.get("edge_policies") if isinstance(raw.get("edge_policies"), dict) else {}
    lunar_30_policy = str(
        edge_in.get("lunar_day_30_policy") or defaults.get("lunar_day_30_policy") or DEFAULT_LUNAR_30_POLICY
    )
    if lunar_30_policy not in VALID_LUNAR_30_POLICIES:
        raise ValueError(f"lunar_day_30_policy không hợp lệ: {lunar_30_policy}")

    leap_policy = str(
        edge_in.get("lunar_leap_month_policy")
        or defaults.get("lunar_leap_month_policy")
        or DEFAULT_LEAP_MONTH_POLICY
    )
    if leap_policy not in VALID_LEAP_MONTH_POLICIES:
        raise ValueError(f"lunar_leap_month_policy không hợp lệ: {leap_policy}")

    feb29_policy = str(
        edge_in.get("feb_29_policy") or defaults.get("feb_29_policy") or DEFAULT_FEB_29_POLICY
    )
    if feb29_policy not in VALID_FEB_29_POLICIES:
        raise ValueError(f"feb_29_policy không hợp lệ: {feb29_policy}")

    lunar_block: dict[str, Any] | None = None
    if calendar_type == "lunar":
        l_in = date_in.get("lunar") if isinstance(date_in.get("lunar"), dict) else date_in
        try:
            l_day = int(l_in.get("day", 0))
            l_month = int(l_in.get("month", 0))
        except (TypeError, ValueError) as err:
            raise ValueError("Ngày/tháng âm lịch phải là số nguyên.") from err
        if l_day < 1 or l_day > 30 or l_month < 1 or l_month > 12:
            raise ValueError("Ngày âm (1-30) hoặc tháng âm (1-12) không hợp lệ.")
        raw_year = l_in.get("year")
        l_year: int | None
        if raw_year in (None, "", "null"):
            l_year = None
        else:
            try:
                l_year = int(raw_year)
            except (TypeError, ValueError) as err:
                raise ValueError("Năm âm lịch không hợp lệ.") from err
            if l_year < MIN_YEAR or l_year > MAX_YEAR:
                raise ValueError(f"Năm âm lịch phải trong phạm vi {MIN_YEAR}-{MAX_YEAR}.")
        is_leap = bool(l_in.get("is_leap_month", False))
        # Validate concrete year if provided
        if l_year is not None:
            mlen = lunar_month_days(l_month, l_year, is_leap_month=is_leap)
            if l_day > mlen:
                raise ValueError(f"Tháng {l_month} năm {l_year} âm chỉ có {mlen} ngày.")
            sol = lunar_to_solar(l_day, l_month, l_year, is_leap_month=is_leap)
            anchor_date = dt.date(sol.solar_year, sol.solar_month, sol.solar_day)
        else:
            # Missing origin year (allowed for ngày giỗ): resolve reference anchor for current solar year
            ref_y = dt.date.today().year
            hits = _resolve_lunar_for_year(
                l_day,
                l_month,
                ref_y,
                is_leap_source=is_leap,
                day_30_policy=lunar_30_policy,
                leap_policy=leap_policy,
            ) or _resolve_lunar_for_year(
                l_day,
                l_month,
                ref_y + 1,
                is_leap_source=is_leap,
                day_30_policy=lunar_30_policy,
                leap_policy=leap_policy,
            )
            if not hits:
                # fallback using move_to_29/regular just to have reference ISO string
                hits = _resolve_lunar_for_year(
                    l_day, l_month, ref_y, is_leap_source=False, day_30_policy="move_to_29", leap_policy="regular_month_only"
                )
            anchor_date = hits[0][0]
        start_date_iso = str(date_in.get("start_date") or anchor_date.isoformat())
        end_date_iso = str(date_in.get("end_date") or start_date_iso)
        s_dt = _parse_iso_date(start_date_iso, "start_date")
        e_dt = _parse_iso_date(end_date_iso, "end_date")
        if e_dt < s_dt:
            raise ValueError("Ngày kết thúc không được nhỏ hơn ngày bắt đầu.")
        lunar_block = {
            "day": l_day,
            "month": l_month,
            "year": l_year,
            "is_leap_month": is_leap,
        }
    else:
        s_dt = _parse_iso_date(date_in.get("start_date"), "start_date")
        e_dt = _parse_iso_date(date_in.get("end_date") or s_dt.isoformat(), "end_date")
        if e_dt < s_dt:
            raise ValueError("Ngày kết thúc không được nhỏ hơn ngày bắt đầu.")
        start_date_iso = s_dt.isoformat()
        end_date_iso = e_dt.isoformat()

    rec_in = raw.get("recurrence") if isinstance(raw.get("recurrence"), dict) else {}
    freq = str(rec_in.get("frequency", "none")).strip().lower()
    if freq not in VALID_FREQUENCIES:
        raise ValueError(f"Tần suất lặp không hợp lệ: {freq}")
    try:
        interval = max(1, min(366, int(rec_in.get("interval", 1))))
    except (TypeError, ValueError) as err:
        raise ValueError("interval lặp phải là số nguyên dương.") from err
    weekdays = sorted(
        {int(w) for w in (rec_in.get("weekdays") or []) if isinstance(w, int) and 0 <= w <= 6}
    )
    unit = str(rec_in.get("unit", "days")).strip().lower()
    if unit not in {"days", "weeks", "months", "years"}:
        unit = "days"
    count_val = rec_in.get("count")
    count = int(count_val) if count_val not in (None, "") else None
    if count is not None and count < 1:
        raise ValueError("count lặp phải >= 1.")
    until_raw = rec_in.get("until_date")
    until_date = _parse_iso_date(until_raw, "until_date").isoformat() if until_raw not in (None, "") else None

    app_in = raw.get("appearance") if isinstance(raw.get("appearance"), dict) else {}
    color = str(app_in.get("color") or cat_meta["color"]).strip()
    if not _HEX_COLOR_RE.match(color):
        color = cat_meta["color"]
    icon = str(app_in.get("icon") or cat_meta["icon"]).strip()[:64] or cat_meta["icon"]

    members = [
        str(m).strip()
        for m in (raw.get("family_members") or ["family_all"])
        if str(m).strip()
    ] or ["family_all"]

    rem_in = raw.get("reminders") if isinstance(raw.get("reminders"), dict) else {}
    rem_enabled = bool(rem_in.get("enabled", True))
    offsets_days = sorted(
        {
            int(o)
            for o in (rem_in.get("offsets_days") if rem_in.get("offsets_days") is not None else DEFAULT_REMINDER_OFFSETS_DAYS)
            if isinstance(o, int) and 0 <= o <= 365
        },
        reverse=True,
    )
    custom_offsets: list[dict[str, Any]] = []
    for co in rem_in.get("custom_offsets") or []:
        if not isinstance(co, dict):
            continue
        c_unit = str(co.get("unit", "minutes")).lower()
        try:
            c_val = int(co.get("value", 0))
        except (TypeError, ValueError):
            continue
        if c_unit in {"minutes", "hours", "days"} and 0 <= c_val <= 525600:
            custom_offsets.append({"value": c_val, "unit": c_unit})
    notify_time = _validate_time_hhmm(rem_in.get("notify_time") or DEFAULT_NOTIFY_TIME, "notify_time") or DEFAULT_NOTIFY_TIME
    tts_time = _validate_time_hhmm(rem_in.get("tts_time") or DEFAULT_TTS_TIME, "tts_time") or DEFAULT_TTS_TIME

    ch_in = rem_in.get("channels") if isinstance(rem_in.get("channels"), dict) else {}
    channels = {
        "ha_notify": [str(x).strip() for x in (ch_in.get("ha_notify") or []) if str(x).strip()],
        "tts": {
            "enabled": bool((ch_in.get("tts") or {}).get("enabled", False)),
            "tts_entity": str((ch_in.get("tts") or {}).get("tts_entity") or "tts.wyoming_vietnamese"),
            "media_players": [
                str(x).strip() for x in ((ch_in.get("tts") or {}).get("media_players") or []) if str(x).strip()
            ],
            "fallback_to_notify": bool((ch_in.get("tts") or {}).get("fallback_to_notify", True)),
        },
        "telegram": {
            "enabled": bool((ch_in.get("telegram") or {}).get("enabled", False)),
            "target_ids": [
                str(x).strip() for x in ((ch_in.get("telegram") or {}).get("target_ids") or []) if str(x).strip()
            ],
        },
        "zalo": {
            "enabled": bool((ch_in.get("zalo") or {}).get("enabled", False)),
            "target_ids": [
                str(x).strip() for x in ((ch_in.get("zalo") or {}).get("target_ids") or []) if str(x).strip()
            ],
        },
    }

    status_in = raw.get("status") if isinstance(raw.get("status"), dict) else {}
    exceptions_in = raw.get("exceptions") if isinstance(raw.get("exceptions"), dict) else {}
    source_in = raw.get("source") if isinstance(raw.get("source"), dict) else {}

    timestamp = now_iso or dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat(timespec="seconds")
    event_id = existing_id or str(raw.get("id") or f"evt_{uuid.uuid4().hex[:12]}")

    return {
        "id": event_id,
        "schema_version": 2,
        "title": title,
        "description": description,
        "category": category,
        "calendar_type": calendar_type,
        "date": {
            "start_date": start_date_iso,
            "end_date": end_date_iso,
            "start_time": start_time,
            "end_time": end_time,
            "all_day": all_day,
            "lunar": lunar_block,
        },
        "recurrence": {
            "frequency": freq,
            "interval": interval,
            "weekdays": weekdays,
            "unit": unit,
            "count": count,
            "until_date": until_date,
        },
        "edge_policies": {
            "lunar_day_30_policy": lunar_30_policy,
            "lunar_leap_month_policy": leap_policy,
            "feb_29_policy": feb29_policy,
        },
        "appearance": {
            "color": color,
            "icon": icon,
        },
        "family_members": members,
        "reminders": {
            "enabled": rem_enabled,
            "offsets_days": offsets_days,
            "custom_offsets": custom_offsets,
            "notify_time": notify_time,
            "tts_time": tts_time,
            "channels": channels,
        },
        "status": {
            "enabled": bool(status_in.get("enabled", True)),
            "completed_occurrences": dict(status_in.get("completed_occurrences") or {}),
            "snoozed_until": status_in.get("snoozed_until"),
        },
        "exceptions": copy.deepcopy(exceptions_in),
        "source": {
            "origin": str(source_in.get("origin") or "manual"),
            "legacy_entry_id": source_in.get("legacy_entry_id"),
            "legacy_entity_id": source_in.get("legacy_entity_id"),
            "legacy_fingerprint": source_in.get("legacy_fingerprint"),
            "imported_at": source_in.get("imported_at"),
        },
        "created_at": str(raw.get("created_at") or timestamp),
        "updated_at": timestamp,
    }


def generate_occurrences(
    event: dict[str, Any],
    range_start: dt.date,
    range_end: dt.date,
    *,
    include_disabled: bool = False,
) -> list[dict[str, Any]]:
    """Expand an EventItem into concrete occurrence dicts overlapping [range_start, range_end]."""
    if not include_disabled and not event.get("status", {}).get("enabled", True):
        return []
    if range_end < range_start:
        return []

    date_cfg = event["date"]
    rec = event["recurrence"]
    policies = event["edge_policies"]
    freq = rec["frequency"]
    interval = max(1, int(rec.get("interval", 1)))
    count_limit = rec.get("count")
    until_dt = dt.date.fromisoformat(rec["until_date"]) if rec.get("until_date") else None
    exceptions = event.get("exceptions") or {}
    completed_map = event.get("status", {}).get("completed_occurrences") or {}

    base_start = dt.date.fromisoformat(date_cfg["start_date"])
    base_end = dt.date.fromisoformat(date_cfg["end_date"])
    span_days = max(0, (base_end - base_start).days)

    raw_starts: list[tuple[dt.date, bool]] = []

    if event["calendar_type"] == "lunar" and freq == "yearly":
        lunar = date_cfg["lunar"]
        origin_lunar_year = lunar.get("year")
        start_lunar_year = max(
            origin_lunar_year or (range_start.year - 1),
            range_start.year - 1,
        )
        end_lunar_year = min(MAX_YEAR, range_end.year + 1)
        seen_count = 0
        # For count_limit with origin year, advance from origin_lunar_year
        scan_begin = origin_lunar_year if (count_limit and origin_lunar_year) else start_lunar_year
        for l_yr in range(scan_begin, end_lunar_year + 1, interval):
            if origin_lunar_year is not None and l_yr < origin_lunar_year:
                continue
            hits = _resolve_lunar_for_year(
                lunar["day"],
                lunar["month"],
                l_yr,
                is_leap_source=bool(lunar.get("is_leap_month", False)),
                day_30_policy=policies["lunar_day_30_policy"],
                leap_policy=policies["lunar_leap_month_policy"],
            )
            for occ_dt, leap_used in hits:
                if until_dt and occ_dt > until_dt:
                    break
                seen_count += 1
                if count_limit and seen_count > count_limit:
                    break
                raw_starts.append((occ_dt, leap_used))
            if count_limit and seen_count >= count_limit:
                break
    elif freq == "none":
        if event["calendar_type"] == "lunar":
            lunar = date_cfg["lunar"]
            if lunar.get("year") is not None:
                raw_starts = _resolve_lunar_for_year(
                    lunar["day"],
                    lunar["month"],
                    lunar["year"],
                    is_leap_source=bool(lunar.get("is_leap_month", False)),
                    day_30_policy=policies["lunar_day_30_policy"],
                    leap_policy="leap_only" if lunar.get("is_leap_month") else "regular_month_only",
                )
            else:
                raw_starts = [(base_start, bool(lunar.get("is_leap_month", False)))]
        else:
            raw_starts = [(base_start, False)]
    else:
        # Solar / periodic recurrence
        effective_freq = freq
        if freq == "custom":
            unit = rec.get("unit", "days")
            effective_freq = {"days": "daily", "weeks": "weekly", "months": "monthly", "years": "yearly"}.get(unit, "daily")

        seen_count = 0
        if effective_freq == "daily":
            step = dt.timedelta(days=interval)
            cur = base_start
            if cur < range_start - dt.timedelta(days=span_days + 31) and not count_limit:
                diff = (range_start - dt.timedelta(days=span_days + 31) - cur).days
                cur += dt.timedelta(days=(diff // interval) * interval)
            while cur <= range_end + dt.timedelta(days=31):
                if until_dt and cur > until_dt:
                    break
                seen_count += 1
                if count_limit and seen_count > count_limit:
                    break
                raw_starts.append((cur, False))
                cur += step
        elif effective_freq == "weekly":
            weekdays = rec.get("weekdays") or [base_start.weekday()]
            week_monday = base_start - dt.timedelta(days=base_start.weekday())
            if week_monday < range_start - dt.timedelta(days=span_days + 38) and not count_limit:
                weeks_diff = (range_start - dt.timedelta(days=span_days + 38) - week_monday).days // (7 * interval)
                week_monday += dt.timedelta(days=max(0, weeks_diff) * 7 * interval)
            while week_monday <= range_end + dt.timedelta(days=31):
                for wd in weekdays:
                    cand = week_monday + dt.timedelta(days=wd)
                    if cand < base_start:
                        continue
                    if until_dt and cand > until_dt:
                        break
                    seen_count += 1
                    if count_limit and seen_count > count_limit:
                        break
                    raw_starts.append((cand, False))
                if (until_dt and week_monday > until_dt) or (count_limit and seen_count >= count_limit):
                    break
                week_monday += dt.timedelta(days=7 * interval)
        elif effective_freq == "monthly":
            cur_y, cur_m = base_start.year, base_start.month
            while dt.date(cur_y, cur_m, 1) <= range_end + dt.timedelta(days=31):
                cand = _clamp_solar_day_in_month(cur_y, cur_m, base_start.day, policies["feb_29_policy"])
                if cand is not None and cand >= base_start:
                    if until_dt and cand > until_dt:
                        break
                    seen_count += 1
                    if count_limit and seen_count > count_limit:
                        break
                    raw_starts.append((cand, False))
                total_m = cur_y * 12 + (cur_m - 1) + interval
                cur_y, cur_m = divmod(total_m, 12)
                cur_m += 1
                if cur_y > MAX_YEAR:
                    break
        elif effective_freq == "yearly":
            start_yr = base_start.year if count_limit else max(base_start.year, range_start.year - 1)
            if not count_limit and interval > 1 and start_yr > base_start.year:
                rem = (start_yr - base_start.year) % interval
                if rem:
                    start_yr += interval - rem
            for yr in range(start_yr, min(MAX_YEAR, range_end.year + 1) + 1, interval):
                cand = _clamp_solar_day_in_month(yr, base_start.month, base_start.day, policies["feb_29_policy"])
                if cand is not None:
                    if until_dt and cand > until_dt:
                        break
                    seen_count += 1
                    if count_limit and seen_count > count_limit:
                        break
                    raw_starts.append((cand, False))

    results: list[dict[str, Any]] = []
    origin_year = (
        event["date"]["lunar"]["year"]
        if event["calendar_type"] == "lunar" and event["date"].get("lunar")
        else base_start.year
    )
    is_year_known = origin_year is not None
    origin_year_label = str(origin_year) if is_year_known else "Chưa rõ năm gốc"

    for occ_start, leap_used in raw_starts:
        occ_key = occ_start.isoformat()
        exc = exceptions.get(occ_key)
        if exc and exc.get("action") == "cancelled":
            continue

        override = exc.get("override", {}) if (exc and exc.get("action") == "modified") else {}
        eff_start = dt.date.fromisoformat(override["start_date"]) if override.get("start_date") else occ_start
        eff_end = (
            dt.date.fromisoformat(override["end_date"])
            if override.get("end_date")
            else eff_start + dt.timedelta(days=span_days)
        )
        if eff_end < range_start or eff_start > range_end:
            continue

        eff_lunar = solar_to_lunar(eff_start.day, eff_start.month, eff_start.year)
        years_elapsed = (
            (eff_lunar.lunar_year - origin_year)
            if (is_year_known and event["calendar_type"] == "lunar")
            else ((eff_start.year - origin_year) if is_year_known else None)
        )

        results.append(
            {
                "event_id": event["id"],
                "occurrence_date": occ_key,
                "start_date": eff_start.isoformat(),
                "end_date": eff_end.isoformat(),
                "all_day": bool(override.get("all_day", date_cfg["all_day"])),
                "start_time": override.get("start_time", date_cfg["start_time"]),
                "end_time": override.get("end_time", date_cfg["end_time"]),
                "title": override.get("title", event["title"]),
                "description": override.get("description", event["description"]),
                "type": event["category"],
                "category": event["category"],
                "calendar_type": event["calendar_type"],
                "lunar_date": f"{eff_lunar.lunar_day:02d}/{eff_lunar.lunar_month:02d}/{eff_lunar.lunar_year}",
                "lunar_display": (
                    f"{event['date']['lunar']['day']:02d}/{event['date']['lunar']['month']:02d}"
                    + (" (Nhuận)" if leap_used else "")
                    if event["calendar_type"] == "lunar"
                    else f"{eff_lunar.lunar_day:02d}/{eff_lunar.lunar_month:02d}"
                ),
                "origin_year_known": is_year_known,
                "origin_year_label": origin_year_label,
                "years_elapsed": years_elapsed,
                "color": override.get("color", event["appearance"]["color"]),
                "icon": override.get("icon", event["appearance"]["icon"]),
                "family_members": list(event["family_members"]),
                "reminders_enabled": bool(event["reminders"]["enabled"]),
                "notify_time": override.get("notify_time", event["reminders"]["notify_time"]),
                "tts_time": override.get("tts_time", event["reminders"]["tts_time"]),
                "completed": occ_key in completed_map,
                "is_modified_occurrence": bool(exc and exc.get("action") == "modified"),
                "is_demo": False,
                "source_origin": event.get("source", {}).get("origin", "manual"),
            }
        )

    results.sort(key=lambda item: (item["start_date"], item["start_time"] or "", item["title"]))
    return results


def compute_next_occurrence(event: dict[str, Any], from_date: dt.date) -> dict[str, Any] | None:
    """Compute next non-cancelled occurrence >= from_date and countdown days."""
    horizon_end = dt.date(min(MAX_YEAR, from_date.year + 8), 12, 31)
    occurrences = generate_occurrences(event, from_date, horizon_end)
    for occ in occurrences:
        occ_end = dt.date.fromisoformat(occ["end_date"])
        occ_start = dt.date.fromisoformat(occ["start_date"])
        if occ_end >= from_date:
            days_left = max(0, (occ_start - from_date).days)
            occ["days_left"] = days_left
            return occ
    return None


class EventEngine:
    """In-memory query & mutation facade over store.data.events."""

    def __init__(self, store_data: Any) -> None:
        self._data = store_data

    def default_policies(self) -> dict[str, str]:
        prefs = self._data.preferences or {}
        return {
            "lunar_day_30_policy": str(prefs.get("lunar_day_30_policy") or DEFAULT_LUNAR_30_POLICY),
            "lunar_leap_month_policy": str(prefs.get("lunar_leap_month_policy") or DEFAULT_LEAP_MONTH_POLICY),
            "feb_29_policy": str(prefs.get("feb_29_policy") or DEFAULT_FEB_29_POLICY),
        }

    def list_events(
        self,
        *,
        today: dt.date,
        category: str | None = None,
        search: str | None = None,
        member_id: str | None = None,
    ) -> list[dict[str, Any]]:
        """Return events enriched with next occurrence and countdown."""
        q = (search or "").strip().lower()
        cat_filter = normalize_category(category) if category else None
        out: list[dict[str, Any]] = []
        for ev in self._data.events:
            if cat_filter and ev["category"] != cat_filter:
                continue
            if member_id and member_id not in ev.get("family_members", []):
                continue
            if q and q not in ev["title"].lower() and q not in ev.get("description", "").lower():
                continue
            enriched = copy.deepcopy(ev)
            nxt = compute_next_occurrence(ev, today)
            enriched["next_occurrence"] = nxt
            enriched["days_left"] = nxt["days_left"] if nxt else None
            enriched["origin_year_known"] = (
                ev["date"]["lunar"]["year"] is not None
                if ev["calendar_type"] == "lunar" and ev["date"].get("lunar")
                else True
            )
            enriched["origin_year_label"] = (
                str(ev["date"]["lunar"]["year"])
                if (ev["calendar_type"] == "lunar" and ev["date"].get("lunar") and ev["date"]["lunar"]["year"] is not None)
                else ("Chưa rõ năm gốc" if ev["calendar_type"] == "lunar" else ev["date"]["start_date"][:4])
            )
            out.append(enriched)
        out.sort(key=lambda item: (item["days_left"] is None, item["days_left"] if item["days_left"] is not None else 999999, item["title"]))
        return out

    def get_event(self, event_id: str) -> dict[str, Any] | None:
        for ev in self._data.events:
            if ev["id"] == event_id:
                return ev
        return None

    def create_event(self, payload: dict[str, Any]) -> dict[str, Any]:
        normalized = normalize_event_payload(payload, default_policies=self.default_policies())
        self._data.events.append(normalized)
        return copy.deepcopy(normalized)

    def update_event(
        self,
        event_id: str,
        payload: dict[str, Any],
        *,
        scope: str = "series",
        occurrence_date: str | None = None,
    ) -> dict[str, Any]:
        for idx, existing in enumerate(self._data.events):
            if existing["id"] != event_id:
                continue
            if scope == "single":
                if not occurrence_date:
                    raise ValueError("Sửa 1 lần yêu cầu truyền occurrence_date (YYYY-MM-DD).")
                _parse_iso_date(occurrence_date, "occurrence_date")
                exc = existing.setdefault("exceptions", {})
                override: dict[str, Any] = {}
                for field in ("title", "description", "start_time", "end_time", "notify_time", "tts_time", "color", "icon"):
                    if field in payload:
                        override[field] = payload[field]
                if isinstance(payload.get("date"), dict):
                    d_in = payload["date"]
                    if d_in.get("start_date"):
                        override["start_date"] = _parse_iso_date(d_in["start_date"], "start_date").isoformat()
                    if d_in.get("end_date"):
                        override["end_date"] = _parse_iso_date(d_in["end_date"], "end_date").isoformat()
                    if "all_day" in d_in:
                        override["all_day"] = bool(d_in["all_day"])
                    if "start_time" in d_in:
                        override["start_time"] = _validate_time_hhmm(d_in["start_time"], "start_time")
                    if "end_time" in d_in:
                        override["end_time"] = _validate_time_hhmm(d_in["end_time"], "end_time")
                exc[occurrence_date] = {"action": "modified", "override": override}
                existing["updated_at"] = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat(timespec="seconds")
                return copy.deepcopy(existing)

            merged = copy.deepcopy(existing)
            merged.update(payload)
            updated = normalize_event_payload(
                merged,
                existing_id=event_id,
                default_policies=self.default_policies(),
            )
            updated["created_at"] = existing["created_at"]
            self._data.events[idx] = updated
            return copy.deepcopy(updated)
        raise ValueError(f"Không tìm thấy sự kiện id={event_id}.")

    def delete_event(
        self,
        event_id: str,
        *,
        scope: str = "series",
        occurrence_date: str | None = None,
    ) -> dict[str, Any]:
        for idx, existing in enumerate(self._data.events):
            if existing["id"] != event_id:
                continue
            if scope == "single":
                if not occurrence_date:
                    raise ValueError("Hủy 1 lần yêu cầu truyền occurrence_date (YYYY-MM-DD).")
                _parse_iso_date(occurrence_date, "occurrence_date")
                existing.setdefault("exceptions", {})[occurrence_date] = {"action": "cancelled"}
                existing["updated_at"] = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat(timespec="seconds")
                return {"deleted": False, "cancelled_occurrence": occurrence_date, "event_id": event_id}
            removed = self._data.events.pop(idx)
            # Remove future pending jobs linked to deleted event
            self._data.notification_jobs = [
                job for job in self._data.notification_jobs if job.get("event_id") != event_id
            ]
            return {"deleted": True, "event_id": removed["id"]}
        raise ValueError(f"Không tìm thấy sự kiện id={event_id}.")

    def toggle_event(self, event_id: str, enabled: bool) -> dict[str, Any]:
        ev = self.get_event(event_id)
        if ev is None:
            raise ValueError(f"Không tìm thấy sự kiện id={event_id}.")
        ev.setdefault("status", {})["enabled"] = bool(enabled)
        ev["updated_at"] = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat(timespec="seconds")
        if not enabled:
            self._data.notification_jobs = [
                job for job in self._data.notification_jobs
                if not (job.get("event_id") == event_id and job.get("state") == "pending")
            ]
        return copy.deepcopy(ev)

    def get_occurrences_in_range(
        self,
        range_start: dt.date,
        range_end: dt.date,
    ) -> dict[str, list[dict[str, Any]]]:
        """Return mapping solar_date_iso -> list of occurrences for calendar rendering."""
        by_date: dict[str, list[dict[str, Any]]] = {}
        for ev in self._data.events:
            for occ in generate_occurrences(ev, range_start, range_end):
                s_dt = dt.date.fromisoformat(occ["start_date"])
                e_dt = dt.date.fromisoformat(occ["end_date"])
                cur = max(range_start, s_dt)
                end = min(range_end, e_dt)
                while cur <= end:
                    by_date.setdefault(cur.isoformat(), []).append(occ)
                    cur += dt.timedelta(days=1)
        return by_date
