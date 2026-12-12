"""Home Assistant Calendar platform exposing HA Family AI events."""

from __future__ import annotations

import datetime as dt
from typing import Any

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .binary_sensor import _student_slug
from .const import DOMAIN, NAME, VERSION
from .domain.events import generate_occurrences


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Calendar entities from a config entry."""
    entities: list[CalendarEntity] = [
        HaFamilyAICalendarEntity(hass, entry),
        HaFamilyAIRemindersCalendarEntity(hass, entry),
    ]
    runtime = getattr(entry, "runtime_data", None)
    if runtime is not None:
        for stu in runtime.school_engine.list_students(include_disabled=False):
            entities.append(HaFamilyAIStudentSchoolCalendarEntity(hass, entry, stu))
            entities.append(HaFamilyAIStudentExtraCalendarEntity(hass, entry, stu))
    async_add_entities(entities, update_before_add=False)


class HaFamilyAICalendarEntity(CalendarEntity):
    """Home Assistant CalendarEntity backed by local EventEngine."""

    _attr_has_entity_name = True
    _attr_translation_key = "family_calendar"
    _attr_icon = "mdi:calendar-month"

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_family_calendar"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": NAME,
            "sw_version": VERSION,
        }

    def _get_occurrences(self, start_date: dt.datetime, end_date: dt.datetime) -> list[dict[str, Any]]:
        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is None:
            return []
        s_day = start_date.date()
        e_day = end_date.date()
        hits: list[dict[str, Any]] = []
        for ev in runtime.store.data.events:
            hits.extend(generate_occurrences(ev, s_day, e_day))
        hits.sort(key=lambda item: (item["start_date"], item.get("start_time") or ""))
        return hits

    @property
    def event(self) -> CalendarEvent | None:
        """Return next upcoming event."""
        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is None:
            return None
        now_dt = runtime.notification_engine.now()
        hits = self._get_occurrences(now_dt, now_dt + dt.timedelta(days=365))
        if not hits:
            return None
        return self._to_ha_event(hits[0], now_dt.tzinfo)

    async def async_get_events(
        self,
        hass: HomeAssistant,
        start_date: dt.datetime,
        end_date: dt.datetime,
    ) -> list[CalendarEvent]:
        """Return events within [start_date, end_date]."""
        hits = self._get_occurrences(start_date, end_date)
        return [self._to_ha_event(item, start_date.tzinfo) for item in hits]

    @staticmethod
    def _to_ha_event(occ: dict[str, Any], tz: Any) -> CalendarEvent:
        s_d = dt.date.fromisoformat(occ["start_date"])
        e_d = dt.date.fromisoformat(occ["end_date"])
        if occ.get("all_day", True) or not occ.get("start_time"):
            return CalendarEvent(
                summary=occ["title"],
                start=s_d,
                end=e_d + dt.timedelta(days=1),
                description=occ.get("description") or None,
            )
        st_parts = [int(x) for x in str(occ["start_time"]).split(":")]
        et_str = occ.get("end_time") or occ["start_time"]
        et_parts = [int(x) for x in str(et_str).split(":")]
        start_dt = dt.datetime.combine(s_d, dt.time(st_parts[0], st_parts[1]), tzinfo=tz)
        end_dt = dt.datetime.combine(e_d, dt.time(et_parts[0], et_parts[1]), tzinfo=tz)
        if end_dt <= start_dt:
            end_dt = start_dt + dt.timedelta(minutes=30)
        return CalendarEvent(
            summary=occ["title"],
            start=start_dt,
            end=end_dt,
            description=occ.get("description") or None,
        )


class HaFamilyAIRemindersCalendarEntity(HaFamilyAICalendarEntity):
    """Calendar entity for family reminders & tasks."""

    _attr_translation_key = "family_reminders"
    _attr_suggested_object_id = "family_reminders"
    _attr_icon = "mdi:calendar-clock"

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(hass, entry)
        self._attr_unique_id = f"{entry.entry_id}_family_reminders"

    def _get_occurrences(self, start_date: dt.datetime, end_date: dt.datetime) -> list[dict[str, Any]]:
        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is None:
            return []
        s_day = start_date.date()
        e_day = end_date.date()
        hits: list[dict[str, Any]] = []
        for ev in runtime.store.data.events:
            if str(ev.get("category") or "") in ("nhac_viec", "cong_viec") or (ev.get("reminders") or {}).get("enabled"):
                hits.extend(generate_occurrences(ev, s_day, e_day))
        hits.sort(key=lambda item: (item["start_date"], item.get("start_time") or ""))
        return hits


class HaFamilyAIStudentSchoolCalendarEntity(CalendarEntity):
    """Per-student school timetable calendar (preserves session/period when times are absent)."""

    _attr_has_entity_name = True
    _attr_icon = "mdi:school-outline"

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, student: dict[str, Any]) -> None:
        self.hass = hass
        self._entry = entry
        self._student_id = str(student["id"])
        self._student_name = str(student.get("name") or self._student_id)
        slug = _student_slug(student)
        self._attr_unique_id = f"{entry.entry_id}_student_{self._student_id}_school"
        self._attr_name = f"Lịch học trường {self._student_name}"
        self._attr_suggested_object_id = f"{slug}_school"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": NAME,
            "sw_version": VERSION,
        }

    def _to_school_event(self, item: dict[str, Any], tz: Any) -> CalendarEvent:
        d = dt.date.fromisoformat(item["date"])
        per = int(item.get("period", 1))
        per_disp = per - 5 if per > 5 else per
        sess = "Chiều" if (item.get("session") == "afternoon" or per > 5) else "Sáng"
        summary = f"[{sess} T{per_disp}] {item.get('subject', '')}"
        desc_parts = [p for p in [f"GV: {item['teacher']}" if item.get("teacher") else "", f"Phòng: {item['room']}" if item.get("room") else ""] if p]
        desc = " · ".join(desc_parts) or None
        st_raw = str(item.get("start_time") or "").strip()
        en_raw = str(item.get("end_time") or "").strip()
        if st_raw and en_raw and ":" in st_raw and ":" in en_raw:
            sh, sm = [int(x) for x in st_raw.split(":")[:2]]
            eh, em = [int(x) for x in en_raw.split(":")[:2]]
            start_dt = dt.datetime.combine(d, dt.time(sh, sm), tzinfo=tz)
            end_dt = dt.datetime.combine(d, dt.time(eh, em), tzinfo=tz)
            if end_dt <= start_dt:
                end_dt = start_dt + dt.timedelta(minutes=45)
            return CalendarEvent(summary=summary, start=start_dt, end=end_dt, description=desc)
        # No fabricated times: represent as session/period all-day event
        return CalendarEvent(summary=summary, start=d, end=d + dt.timedelta(days=1), description=desc)

    @property
    def event(self) -> CalendarEvent | None:
        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is None:
            return None
        now_dt = runtime.notification_engine.now()
        occ = runtime.school_engine.get_occurrences_in_range(
            now_dt.date(), now_dt.date() + dt.timedelta(days=14), student_id=self._student_id
        )
        for d_iso in sorted(occ):
            if occ[d_iso]:
                return self._to_school_event(occ[d_iso][0], now_dt.tzinfo)
        return None

    async def async_get_events(
        self, hass: HomeAssistant, start_date: dt.datetime, end_date: dt.datetime
    ) -> list[CalendarEvent]:
        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is None:
            return []
        occ = runtime.school_engine.get_occurrences_in_range(
            start_date.date(), end_date.date(), student_id=self._student_id
        )
        out: list[CalendarEvent] = []
        for d_iso in sorted(occ):
            for item in occ[d_iso]:
                out.append(self._to_school_event(item, start_date.tzinfo))
        return out


class HaFamilyAIStudentExtraCalendarEntity(CalendarEntity):
    """Per-student recurring extra classes calendar."""

    _attr_has_entity_name = True
    _attr_icon = "mdi:book-open-variant"

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, student: dict[str, Any]) -> None:
        self.hass = hass
        self._entry = entry
        self._student_id = str(student["id"])
        self._student_name = str(student.get("name") or self._student_id)
        slug = _student_slug(student)
        self._attr_unique_id = f"{entry.entry_id}_student_{self._student_id}_extra_classes"
        self._attr_name = f"Lịch học thêm {self._student_name}"
        self._attr_suggested_object_id = f"{slug}_extra_classes"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": NAME,
            "sw_version": VERSION,
        }

    def _to_extra_event(self, item: dict[str, Any], tz: Any) -> CalendarEvent:
        d = dt.date.fromisoformat(item["date"])
        summary = f"Học thêm: {item.get('subject', '')}"
        desc_parts = [p for p in [f"GV: {item['teacher']}" if item.get("teacher") else "", item.get("notes") or ""] if p]
        desc = " · ".join(desc_parts) or None
        loc = str(item.get("address") or "").strip() or None
        st_raw = str(item.get("start_time") or "").strip()
        en_raw = str(item.get("end_time") or "").strip()
        if st_raw and ":" in st_raw:
            sh, sm = [int(x) for x in st_raw.split(":")[:2]]
            start_dt = dt.datetime.combine(d, dt.time(sh, sm), tzinfo=tz)
            if en_raw and ":" in en_raw:
                eh, em = [int(x) for x in en_raw.split(":")[:2]]
                end_dt = dt.datetime.combine(d, dt.time(eh, em), tzinfo=tz)
            else:
                end_dt = start_dt + dt.timedelta(minutes=60)
            if end_dt <= start_dt:
                end_dt = start_dt + dt.timedelta(minutes=60)
            return CalendarEvent(summary=summary, start=start_dt, end=end_dt, description=desc, location=loc)
        return CalendarEvent(summary=summary, start=d, end=d + dt.timedelta(days=1), description=desc, location=loc)

    @property
    def event(self) -> CalendarEvent | None:
        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is None:
            return None
        now_dt = runtime.notification_engine.now()
        occ = runtime.school_engine.get_extra_occurrences_in_range(
            now_dt.date(), now_dt.date() + dt.timedelta(days=14), student_id=self._student_id
        )
        for d_iso in sorted(occ):
            if occ[d_iso]:
                return self._to_extra_event(occ[d_iso][0], now_dt.tzinfo)
        return None

    async def async_get_events(
        self, hass: HomeAssistant, start_date: dt.datetime, end_date: dt.datetime
    ) -> list[CalendarEvent]:
        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is None:
            return []
        occ = runtime.school_engine.get_extra_occurrences_in_range(
            start_date.date(), end_date.date(), student_id=self._student_id
        )
        out: list[CalendarEvent] = []
        for d_iso in sorted(occ):
            for item in occ[d_iso]:
                out.append(self._to_extra_event(item, start_date.tzinfo))
        return out
