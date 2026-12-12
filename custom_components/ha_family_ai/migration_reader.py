"""Safe read-only adapter to inspect am_lich_viet_nam entries inside Home Assistant."""

from __future__ import annotations

from typing import Any


def read_am_lich_viet_nam_records(hass: Any) -> tuple[list[dict[str, Any]], bool]:
    """Read legacy am_lich_viet_nam event ConfigEntries & automation status read-only.

    Never writes to config entries, entities, or raw `.storage` files.
    """
    records: list[dict[str, Any]] = []
    config_entries = getattr(hass, "config_entries", None)
    states_mgr = getattr(hass, "states", None)

    legacy_auto_active = False
    if states_mgr is not None and hasattr(states_mgr, "get"):
        st = states_mgr.get("automation.thong_bao_su_kien_am_va_duong_lich_truoc_30_ngay")
        if st is not None and getattr(st, "state", None) == "on":
            legacy_auto_active = True

    if config_entries is None or not hasattr(config_entries, "async_entries"):
        return records, legacy_auto_active

    # Index matching sensor entity IDs by unique_id pattern if available
    sensor_by_entry: dict[str, str] = {}
    if states_mgr is not None and hasattr(states_mgr, "async_all"):
        for state_obj in states_mgr.async_all("sensor"):
            eid = getattr(state_obj, "entity_id", "")
            attrs = getattr(state_obj, "attributes", {}) or {}
            fname = str(attrs.get("friendly_name") or "").strip()
            if fname and ("ngay_duong_lich_su_kien" in attrs or "ngay_am_lich_su_kien" in attrs):
                sensor_by_entry[fname.lower()] = eid

    for entry in config_entries.async_entries("am_lich_viet_nam"):
        data = dict(getattr(entry, "data", {}) or {})
        options = dict(getattr(entry, "options", {}) or {})
        merged = {**data, **options}
        is_main = merged.get("is_main", merged.get("event_name") is None)
        if is_main:
            continue

        title = str(merged.get("event_name") or getattr(entry, "title", "") or "Sự kiện")
        matched_entity = sensor_by_entry.get(title.strip().lower())
        records.append(
            {
                "entry_id": getattr(entry, "entry_id", ""),
                "entity_id": matched_entity,
                "event_type": merged.get("event_type", "lunar"),
                "event_name": title,
                "event_day": merged.get("event_day"),
                "event_month": merged.get("event_month"),
                "event_year": merged.get("event_year"),
                "event_date": merged.get("event_date"),
                "birth_day": merged.get("birth_day"),
                "birth_month": merged.get("birth_month"),
                "birth_year": merged.get("birth_year"),
                "event_description": merged.get("event_description", ""),
            }
        )

    return records, legacy_auto_active
