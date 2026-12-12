"""Read-only migration engine from am_lich_viet_nam into HA Family AI Schema V2."""

from __future__ import annotations

import copy
import datetime as dt
import hashlib
from typing import Any

from .events import normalize_event_payload

LEGACY_ORIGIN = "migration:am_lich_viet_nam"


def _normalize_whitespace(text: str) -> tuple[str, bool]:
    """Collapse surrounding whitespace and report whether trimming occurred."""
    stripped = str(text or "").strip()
    collapsed = " ".join(stripped.split())
    changed = collapsed != str(text or "")
    return collapsed, changed


def _infer_category(title: str) -> str:
    lower = title.lower()
    if "giỗ" in lower:
        return "gio"
    if "sinh nhật" in lower or "sinh nhat" in lower:
        return "sinh_nhat"
    if "kỷ niệm" in lower or "cưới" in lower:
        return "ky_niem"
    if "lễ" in lower or "tết" in lower:
        return "le"
    return "nhac_viec"


def compute_event_fingerprint(title: str, calendar_type: str, day: int, month: int) -> str:
    """Build deterministic dedup fingerprint from normalized title, calendar type, and day/month."""
    norm_title, _ = _normalize_whitespace(title)
    key = f"{norm_title.lower()}|{calendar_type}|{int(day)}|{int(month)}"
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]


def _parse_int_or_none(val: Any) -> int | None:
    if val in (None, "", "none", "Không rõ"):
        return None
    try:
        parsed = int(val)
        return parsed if parsed > 0 else None
    except (TypeError, ValueError):
        return None


def parse_legacy_record(raw: dict[str, Any]) -> dict[str, Any]:
    """Parse one am_lich_viet_nam ConfigEntry/sensor record without guessing missing values."""
    entry_id = str(raw.get("entry_id") or "").strip()
    entity_id = raw.get("entity_id")
    raw_title = str(raw.get("event_name") or raw.get("title") or "Sự kiện").replace("\r", " ")
    clean_title, ws_trimmed = _normalize_whitespace(raw_title)

    cal_type = str(raw.get("event_type") or "lunar").strip().lower()
    if cal_type not in {"solar", "lunar"}:
        cal_type = "lunar"

    day = _parse_int_or_none(raw.get("event_day"))
    month = _parse_int_or_none(raw.get("event_month"))
    year = _parse_int_or_none(raw.get("event_year"))

    # Legacy string fallback "D/M"
    if (day is None or month is None) and raw.get("event_date"):
        parts = str(raw["event_date"]).replace("-", "/").split("/")
        if len(parts) >= 2:
            day = _parse_int_or_none(parts[0])
            month = _parse_int_or_none(parts[1])
        if len(parts) >= 3 and year is None:
            year = _parse_int_or_none(parts[2])

    warnings: list[str] = []
    if ws_trimmed:
        warnings.append("WHITESPACE_TRIMMED")
    if year is None:
        warnings.append("MISSING_EVENT_YEAR")
    if day is None or month is None:
        warnings.append("MISSING_DAY_OR_MONTH")

    desc = str(raw.get("event_description") or raw.get("chi_tiet") or "").strip()
    b_day = _parse_int_or_none(raw.get("birth_day"))
    b_month = _parse_int_or_none(raw.get("birth_month"))
    b_year = _parse_int_or_none(raw.get("birth_year"))
    if any(v is not None for v in (b_day, b_month, b_year)):
        birth_note = "Ngày sinh gốc: " + "/".join(str(v) for v in (b_day, b_month, b_year) if v is not None)
        desc = f"{desc}\n{birth_note}".strip() if desc else birth_note

    category = _infer_category(clean_title)
    fingerprint = (
        compute_event_fingerprint(clean_title, cal_type, day, month)
        if day is not None and month is not None
        else hashlib.sha256(clean_title.lower().encode("utf-8")).hexdigest()[:16]
    )

    date_display = (
        f"{day:02d}/{month:02d}/{year}"
        if (day and month and year)
        else (f"{day:02d}/{month:02d} (Chưa rõ năm gốc)" if (day and month) else "Thiếu ngày tháng")
    )

    return {
        "legacy_entry_id": entry_id,
        "legacy_entity_id": entity_id,
        "raw_title": raw_title,
        "title": clean_title,
        "category": category,
        "calendar_type": cal_type,
        "day": day,
        "month": month,
        "year": year,
        "is_leap_month": False,
        "description": desc,
        "date_display": date_display,
        "fingerprint": fingerprint,
        "warnings": warnings,
        "valid_for_import": bool(day and month and clean_title),
        "reminders_enabled": False,  # Forced disabled on import
    }


def _existing_indexes(store_data: Any) -> tuple[set[str], set[str]]:
    legacy_ids: set[str] = set()
    fingerprints: set[str] = set()
    for ev in store_data.events:
        src = ev.get("source") or {}
        if src.get("legacy_entry_id"):
            legacy_ids.add(str(src["legacy_entry_id"]))
        if src.get("legacy_fingerprint"):
            fingerprints.add(str(src["legacy_fingerprint"]))
        else:
            d_cfg = ev.get("date") or {}
            if ev.get("calendar_type") == "lunar" and d_cfg.get("lunar"):
                fp = compute_event_fingerprint(
                    ev.get("title", ""),
                    "lunar",
                    d_cfg["lunar"]["day"],
                    d_cfg["lunar"]["month"],
                )
                fingerprints.add(fp)
            elif d_cfg.get("start_date"):
                parts = str(d_cfg["start_date"]).split("-")
                if len(parts) == 3:
                    fp = compute_event_fingerprint(
                        ev.get("title", ""),
                        "solar",
                        int(parts[2]),
                        int(parts[1]),
                    )
                    fingerprints.add(fp)
    return legacy_ids, fingerprints


def preview_migration(
    legacy_records: list[dict[str, Any]],
    store_data: Any,
    *,
    legacy_automation_active: bool = False,
) -> dict[str, Any]:
    """Generate a dry-run migration preview without altering legacy or local data."""
    existing_ids, existing_fps = _existing_indexes(store_data)
    items: list[dict[str, Any]] = []
    ready_count = 0
    duplicate_count = 0
    warning_count = 0

    for raw in legacy_records:
        parsed = parse_legacy_record(raw)
        is_dup = (
            bool(parsed["legacy_entry_id"] and parsed["legacy_entry_id"] in existing_ids)
            or parsed["fingerprint"] in existing_fps
        )
        warnings = list(parsed["warnings"])
        if is_dup:
            warnings.append("POSSIBLE_DUPLICATE")
            duplicate_count += 1
        elif parsed["valid_for_import"]:
            ready_count += 1
        if warnings:
            warning_count += 1
        parsed["duplicate"] = is_dup
        parsed["selected_by_default"] = bool(parsed["valid_for_import"] and not is_dup)
        parsed["warnings"] = warnings
        items.append(parsed)

    global_warnings: list[str] = []
    if legacy_automation_active:
        global_warnings.append("LEGACY_AUTOMATION_ACTIVE")

    now_iso = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat(timespec="seconds")
    store_data.migration_state.setdefault("am_lich_viet_nam", {})["last_preview_at"] = now_iso

    return {
        "source_domain": "am_lich_viet_nam",
        "total_found": len(items),
        "ready_count": ready_count,
        "duplicate_count": duplicate_count,
        "warning_count": warning_count,
        "legacy_automation_active": legacy_automation_active,
        "global_warnings": global_warnings,
        "items": items,
    }


def apply_migration(
    legacy_records: list[dict[str, Any]],
    store_data: Any,
    *,
    selected_entry_ids: list[str] | None = None,
) -> dict[str, Any]:
    """Import selected am_lich_viet_nam events read-only with reminders disabled."""
    preview = preview_migration(legacy_records, store_data)
    selected_set = set(selected_entry_ids) if selected_entry_ids is not None else None
    now_iso = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat(timespec="seconds")

    imported: list[dict[str, Any]] = []
    skipped_duplicates: list[str] = []
    skipped_unselected: list[str] = []
    errors: list[str] = []

    prefs = store_data.preferences or {}
    mig_meta = store_data.migration_state.setdefault(
        "am_lich_viet_nam", {"last_preview_at": now_iso, "imported_entry_ids": []}
    )
    imported_ids_set = set(mig_meta.get("imported_entry_ids") or [])

    for item in preview["items"]:
        eid = item["legacy_entry_id"]
        if selected_set is not None and eid not in selected_set:
            skipped_unselected.append(eid or item["title"])
            continue
        if item["duplicate"]:
            skipped_duplicates.append(eid or item["title"])
            continue
        if not item["valid_for_import"]:
            errors.append(f"Thiếu ngày/tháng hợp lệ: {item['title']}")
            continue

        date_payload: dict[str, Any]
        if item["calendar_type"] == "lunar":
            date_payload = {
                "all_day": True,
                "lunar": {
                    "day": item["day"],
                    "month": item["month"],
                    "year": item["year"],  # None if missing - NEVER guessed
                    "is_leap_month": False,
                },
            }
        else:
            # For solar without year, keep reference year or error if invalid
            if item["year"] is None:
                errors.append(f"Sự kiện dương lịch thiếu năm: {item['title']}")
                continue
            start_iso = f"{int(item['year']):04d}-{int(item['month']):02d}-{int(item['day']):02d}"
            date_payload = {"all_day": True, "start_date": start_iso, "end_date": start_iso}

        event_payload = {
            "title": item["title"],
            "description": item["description"],
            "category": item["category"],
            "calendar_type": item["calendar_type"],
            "date": date_payload,
            "recurrence": {"frequency": "yearly", "interval": 1},
            "reminders": {
                "enabled": False,  # Mandatory anti-duplicate guard
                "offsets_days": [30, 15, 7, 3, 1, 0],
            },
            "status": {"enabled": True},
            "source": {
                "origin": LEGACY_ORIGIN,
                "legacy_entry_id": eid or None,
                "legacy_entity_id": item["legacy_entity_id"],
                "legacy_fingerprint": item["fingerprint"],
                "imported_at": now_iso,
            },
        }

        try:
            normalized = normalize_event_payload(
                event_payload,
                default_policies={
                    "lunar_day_30_policy": str(prefs.get("lunar_day_30_policy", "move_to_29")),
                    "lunar_leap_month_policy": str(prefs.get("lunar_leap_month_policy", "regular_month_only")),
                    "feb_29_policy": str(prefs.get("feb_29_policy", "move_to_mar_01")),
                },
                now_iso=now_iso,
            )
        except ValueError as err:
            errors.append(f"{item['title']}: {err}")
            continue

        store_data.events.append(normalized)
        if eid:
            imported_ids_set.add(eid)
        imported.append(copy.deepcopy(normalized))

    mig_meta["imported_entry_ids"] = sorted(imported_ids_set)
    store_data.add_activity(
        "migration_import",
        f"Imported {len(imported)} events from am_lich_viet_nam (duplicates skipped: {len(skipped_duplicates)})",
    )

    return {
        "imported_count": len(imported),
        "skipped_duplicate_count": len(skipped_duplicates),
        "skipped_unselected_count": len(skipped_unselected),
        "errors": errors,
        "imported_events": imported,
    }


def rollback_migration(store_data: Any) -> dict[str, Any]:
    """Remove only events imported from am_lich_viet_nam without altering manual or legacy data."""
    kept_events: list[dict[str, Any]] = []
    removed_ids: list[str] = []
    for ev in store_data.events:
        origin = (ev.get("source") or {}).get("origin")
        if origin == LEGACY_ORIGIN:
            removed_ids.append(ev["id"])
        else:
            kept_events.append(ev)

    store_data.events = kept_events
    removed_set = set(removed_ids)
    store_data.notification_jobs = [
        j for j in store_data.notification_jobs if j.get("event_id") not in removed_set
    ]
    store_data.migration_state["am_lich_viet_nam"] = {
        "last_preview_at": store_data.migration_state.get("am_lich_viet_nam", {}).get("last_preview_at"),
        "imported_entry_ids": [],
        "last_rollback_at": dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat(timespec="seconds"),
    }
    store_data.add_activity("migration_rollback", f"Removed {len(removed_ids)} imported legacy events.")
    return {"removed_count": len(removed_ids), "removed_event_ids": removed_ids}
