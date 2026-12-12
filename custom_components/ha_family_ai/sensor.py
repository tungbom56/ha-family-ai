"""Sensor platform for HA Family AI."""

from __future__ import annotations

import datetime as dt
from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_time_change

from .binary_sensor import _student_slug
from .const import DOMAIN, NAME, VERSION
from .domain.events import compute_next_occurrence, generate_occurrences


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up HA Family AI sensor entities from a config entry."""
    entities: list[SensorEntity] = [
        HaFamilyAILunarTodaySensor(hass, entry),
        HaFamilyAIUpcomingEventSensor(hass, entry),
        HaFamilyAIFamilySensor(hass, entry, "family_next_event", "mdi:calendar-star"),
        HaFamilyAIFamilySensor(hass, entry, "family_events_today", "mdi:calendar-today"),
        HaFamilyAIFamilySensor(hass, entry, "family_reminders_today", "mdi:bell-ring-outline"),
        HaFamilyAIFamilySensor(hass, entry, "family_school_today", "mdi:school-outline"),
        HaFamilyAIFamilySensor(hass, entry, "family_next_reminder", "mdi:bell-clock-outline"),
    ]
    runtime = getattr(entry, "runtime_data", None)
    if runtime is not None:
        for stu in runtime.school_engine.list_students(include_disabled=False):
            for metric, icon in (
                ("school_today", "mdi:school"),
                ("school_tomorrow", "mdi:calendar-arrow-right"),
                ("extra_classes_today", "mdi:book-open-variant"),
                ("next_class", "mdi:clock-outline"),
                ("next_pickup", "mdi:car-arrow-right"),
                ("next_dropoff", "mdi:car-arrow-left"),
            ):
                entities.append(HaFamilyAIStudentSensor(hass, entry, stu, metric, icon))
    async_add_entities(entities, update_before_add=True)


class HaFamilyAILunarTodaySensor(SensorEntity):
    """Sensor exposing today's Vietnamese lunar date and almanac summary."""

    _attr_has_entity_name = True
    _attr_translation_key = "lunar_today"
    _attr_icon = "mdi:calendar-today"
    _attr_should_poll = False

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialize sensor metadata."""
        self.hass = hass
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_lunar_today"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": NAME,
            "sw_version": VERSION,
        }
        self._attr_native_value: str | None = None
        self._attr_extra_state_attributes: dict[str, Any] = {}
        self._refresh_state()

    def _refresh_state(self) -> None:
        """Recompute today's lunar state from runtime LunarCalendarService."""
        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is None:
            return
        today = runtime.lunar_service.today()
        info = runtime.lunar_service.get_day(today.day, today.month, today.year)
        leap_suffix = " (Nhuận)" if info["is_leap_month"] else ""
        self._attr_native_value = (
            f"{info['weekday']}, {info['lunar_day']}/{info['lunar_month']}{leap_suffix} "
            f"năm {info['can_chi']['year']}"
        )
        self._attr_extra_state_attributes = {
            "solar_date": info["solar_date"],
            "solar_display": info["solar_display"],
            "lunar_date": info["lunar_date"],
            "lunar_day": info["lunar_day"],
            "lunar_month": info["lunar_month"],
            "lunar_year": info["lunar_year"],
            "is_leap_month": info["is_leap_month"],
            "lunar_month_days": info["lunar_month_days"],
            "lunar_month_type": info["lunar_month_type"],
            "can_chi_year": info["can_chi"]["year"],
            "can_chi_month": info["can_chi"]["month"],
            "can_chi_day": info["can_chi"]["day"],
            "nap_am": info["ngu_hanh"]["nap_am"],
            "tiet_khi": info["tiet_khi"],
            "is_hoang_dao": info["hoang_dao"]["is_hoang_dao"],
            "hoang_dao_star": info["hoang_dao"]["star"],
            "thap_nhi_truc": info["thap_nhi_truc"]["name"],
            "nhi_thap_bat_tu": info["nhi_thap_bat_tu"]["name"],
            "huong_xuat_hanh": info["huong_xuat_hanh"],
            "tuoi_xung_khac": info["tuoi_xung_khac"],
            "is_ram": info["is_ram"],
            "is_mung_1": info["is_mung_1"],
            "holidays": [h["name"] for h in info["holidays"] if h["category"] != "lunar_phase"],
        }

    async def async_added_to_hass(self) -> None:
        """Register midnight listener in HA timezone to update automatically on new day."""
        await super().async_added_to_hass()

        @callback
        def _handle_midnight(_now: Any) -> None:
            self._refresh_state()
            self.async_write_ha_state()

        self.async_on_remove(
            async_track_time_change(
                self.hass,
                _handle_midnight,
                hour=0,
                minute=0,
                second=5,
            )
        )

    async def async_update(self) -> None:
        """Refresh state synchronously from pure-Python lunar service."""
        self._refresh_state()


class HaFamilyAIUpcomingEventSensor(SensorEntity):
    """Sensor exposing countdown in days to the next family/personal event."""

    _attr_has_entity_name = True
    _attr_translation_key = "upcoming_event"
    _attr_icon = "mdi:calendar-clock"
    _attr_native_unit_of_measurement = "ngày"
    _attr_should_poll = False

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialize upcoming-event countdown sensor."""
        self.hass = hass
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_upcoming_event"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": NAME,
            "sw_version": VERSION,
        }
        self._attr_native_value: int | None = None
        self._attr_extra_state_attributes: dict[str, Any] = {}
        self._refresh_state()

    def _refresh_state(self) -> None:
        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is None:
            return
        today = runtime.lunar_service.today()
        upcoming: list[dict[str, Any]] = []
        for ev in runtime.store.data.events:
            nxt = compute_next_occurrence(ev, today)
            if nxt is not None:
                upcoming.append(nxt)
        upcoming.sort(key=lambda item: (item["days_left"], item["start_date"], item["title"]))
        if not upcoming:
            self._attr_native_value = None
            self._attr_extra_state_attributes = {"total_events": len(runtime.store.data.events), "upcoming": []}
            return

        nearest = upcoming[0]
        self._attr_native_value = int(nearest["days_left"])
        self._attr_extra_state_attributes = {
            "total_events": len(runtime.store.data.events),
            "next_event_id": nearest["event_id"],
            "next_event_title": nearest["title"],
            "next_event_category": nearest["category"],
            "next_solar_date": nearest["start_date"],
            "next_lunar_display": nearest["lunar_display"],
            "origin_year_label": nearest["origin_year_label"],
            "upcoming_count": len(upcoming),
            "upcoming": [
                {
                    "title": item["title"],
                    "days_left": item["days_left"],
                    "start_date": item["start_date"],
                    "category": item["category"],
                }
                for item in upcoming[:5]
            ],
        }

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()

        @callback
        def _handle_refresh(_now: Any = None) -> None:
            self._refresh_state()
            self.async_write_ha_state()

        self.async_on_remove(
            async_track_time_change(self.hass, _handle_refresh, minute=list(range(0, 60, 5)), second=10)
        )

        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is not None and hasattr(runtime, "event_listeners"):
            runtime.event_listeners.append(_handle_refresh)

            def _remove_listener() -> None:
                if _handle_refresh in runtime.event_listeners:
                    runtime.event_listeners.remove(_handle_refresh)

            self.async_on_remove(_remove_listener)

    async def async_update(self) -> None:
        self._refresh_state()


class _HaFamilyAIPushSensor(SensorEntity):
    """Base push-updated sensor subscribed to runtime.event_listeners and midnight."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self._entry = entry
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": NAME,
            "sw_version": VERSION,
        }
        self._attr_native_value: Any = None
        self._attr_extra_state_attributes: dict[str, Any] = {}

    def _refresh_state(self) -> None:
        raise NotImplementedError

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()

        @callback
        def _handle_refresh(_now: Any = None) -> None:
            self._refresh_state()
            self.async_write_ha_state()

        self.async_on_remove(
            async_track_time_change(self.hass, _handle_refresh, minute=list(range(0, 60, 5)), second=10)
        )
        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is not None and hasattr(runtime, "event_listeners"):
            runtime.event_listeners.append(_handle_refresh)
            self.async_on_remove(
                lambda: runtime.event_listeners.remove(_handle_refresh)
                if _handle_refresh in runtime.event_listeners
                else None
            )

    async def async_update(self) -> None:
        self._refresh_state()


class HaFamilyAIFamilySensor(_HaFamilyAIPushSensor):
    """Family-level native sensors (next event, today counts, next reminder)."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, metric: str, icon: str) -> None:
        super().__init__(hass, entry)
        self._metric = metric
        self._attr_translation_key = metric
        self._attr_suggested_object_id = metric
        self._attr_unique_id = f"{entry.entry_id}_{metric}"
        self._attr_icon = icon
        self._refresh_state()

    def _refresh_state(self) -> None:
        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is None:
            return
        today = runtime.lunar_service.today()
        today_iso = today.isoformat()
        events = runtime.store.data.events

        if self._metric == "family_next_event":
            upcoming_ev: list[dict[str, Any]] = []
            for ev in events:
                nxt = compute_next_occurrence(ev, today)
                if nxt is not None:
                    upcoming_ev.append(nxt)
            upcoming_ev.sort(key=lambda item: (item["days_left"], item["start_date"], item["title"]))
            if upcoming_ev:
                nearest = upcoming_ev[0]
                self._attr_native_value = nearest.get("title")
                self._attr_extra_state_attributes = {
                    "event_id": nearest.get("event_id"),
                    "category": nearest.get("category"),
                    "start_date": nearest.get("start_date"),
                    "days_left": nearest.get("days_left"),
                }
            else:
                self._attr_native_value = "Không có"
                self._attr_extra_state_attributes = {}
        elif self._metric == "family_events_today":
            today_evs = [
                occ
                for ev in events
                if (ev.get("status") or {}).get("enabled", True)
                for occ in generate_occurrences(ev, today, today)
            ]
            self._attr_native_value = len(today_evs)
            self._attr_extra_state_attributes = {
                "date": today_iso,
                "titles": [x.get("title") for x in today_evs],
            }
        elif self._metric == "family_reminders_today":
            rem_ov = runtime.notification_engine.get_reminders_overview()
            t_jobs = rem_ov.get("today") or []
            self._attr_native_value = len(t_jobs)
            self._attr_extra_state_attributes = {
                "date": today_iso,
                "items": [{"title": j.get("event_title"), "scheduled_at": j.get("scheduled_at")} for j in t_jobs[:10]],
            }
        elif self._metric == "family_school_today":
            view = runtime.school_engine.get_view(mode="week", anchor_date=today, today=today, student_id="all")
            self._attr_native_value = view["stats"]["today_count"]
            self._attr_extra_state_attributes = {
                "date": today_iso,
                "week_total": view["stats"]["week_total"],
                "week_extra_total": view["stats"].get("week_extra_total", 0),
                "summary_by_student": view.get("summary_by_student", {}),
            }
        elif self._metric == "family_next_reminder":
            rem_ov = runtime.notification_engine.get_reminders_overview()
            up = rem_ov.get("upcoming") or []
            if up:
                j = up[0]
                self._attr_native_value = j.get("event_title") or "Nhắc việc"
                self._attr_extra_state_attributes = {
                    "scheduled_at": j.get("scheduled_at"),
                    "channel": j.get("channel"),
                    "job_id": j.get("job_id"),
                }
            else:
                self._attr_native_value = "Không có"
                self._attr_extra_state_attributes = {}


class HaFamilyAIStudentSensor(_HaFamilyAIPushSensor):
    """Per-student native sensors (today/tomorrow/extra/next class/pickup/dropoff)."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        student: dict[str, Any],
        metric: str,
        icon: str,
    ) -> None:
        super().__init__(hass, entry)
        self._student_id = str(student["id"])
        self._student_name = str(student.get("name") or self._student_id)
        self._metric = metric
        slug = _student_slug(student)
        labels = {
            "school_today": f"Lịch trường hôm nay {self._student_name}",
            "school_tomorrow": f"Lịch trường ngày mai {self._student_name}",
            "extra_classes_today": f"Học thêm hôm nay {self._student_name}",
            "next_class": f"Tiết học tiếp theo {self._student_name}",
            "next_pickup": f"Giờ đưa đi học {self._student_name}",
            "next_dropoff": f"Giờ đón về {self._student_name}",
        }
        self._attr_unique_id = f"{entry.entry_id}_student_{self._student_id}_{metric}"
        self._attr_name = labels.get(metric, f"{self._student_name} {metric}")
        self._attr_suggested_object_id = f"{slug}_{metric}"
        self._attr_icon = icon
        self._refresh_state()

    def _refresh_state(self) -> None:
        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is None:
            return
        now_dt = runtime.notification_engine.now()
        today = now_dt.date()
        today_iso = today.isoformat()
        now_hhmm = now_dt.strftime("%H:%M")
        tomorrow = today + dt.timedelta(days=1)

        if self._metric == "school_today":
            occ = runtime.school_engine.get_occurrences_in_range(today, today, student_id=self._student_id)
            items = occ.get(today.isoformat(), [])
            self._attr_native_value = len(items)
            self._attr_extra_state_attributes = {"subjects": [x.get("subject") for x in items], "date": today.isoformat()}
        elif self._metric == "school_tomorrow":
            occ = runtime.school_engine.get_occurrences_in_range(tomorrow, tomorrow, student_id=self._student_id)
            items = occ.get(tomorrow.isoformat(), [])
            self._attr_native_value = len(items)
            self._attr_extra_state_attributes = {"subjects": [x.get("subject") for x in items], "date": tomorrow.isoformat()}
        elif self._metric == "extra_classes_today":
            occ = runtime.school_engine.get_extra_occurrences_in_range(today, today, student_id=self._student_id)
            items = occ.get(today.isoformat(), [])
            self._attr_native_value = len(items)
            self._attr_extra_state_attributes = {
                "classes": [{"subject": x.get("subject"), "start_time": x.get("start_time"), "end_time": x.get("end_time"), "teacher": x.get("teacher")} for x in items]
            }
        elif self._metric == "next_class":
            sch_occ = runtime.school_engine.get_occurrences_in_range(today, today + dt.timedelta(days=7), student_id=self._student_id)
            ext_occ = runtime.school_engine.get_extra_occurrences_in_range(today, today + dt.timedelta(days=7), student_id=self._student_id)
            nxt = None
            for d_iso in sorted(set(sch_occ) | set(ext_occ)):
                candidates = list(sch_occ.get(d_iso, [])) + list(ext_occ.get(d_iso, []))
                candidates.sort(key=lambda x: (str(x.get("start_time") or "99:99"), int(x.get("period", 99))))
                for item in candidates:
                    end_t = str(item.get("end_time") or item.get("start_time") or "").strip()
                    if d_iso == today_iso and end_t and end_t <= now_hhmm:
                        continue
                    nxt = item
                    break
                if nxt:
                    break
            if nxt:
                self._attr_native_value = nxt.get("subject")
                self._attr_extra_state_attributes = {
                    "date": nxt.get("date"),
                    "start_time": nxt.get("start_time"),
                    "end_time": nxt.get("end_time"),
                    "teacher": nxt.get("teacher"),
                }
            else:
                self._attr_native_value = "Không có"
                self._attr_extra_state_attributes = {}
        elif self._metric in ("next_pickup", "next_dropoff"):
            occ = runtime.school_engine.get_extra_occurrences_in_range(
                today, today + dt.timedelta(days=7), student_id=self._student_id
            )
            found = None
            for d_iso in sorted(occ):
                for item in occ[d_iso]:
                    t_str = str((item.get("start_time") if self._metric == "next_pickup" else item.get("end_time")) or "").strip()
                    if not t_str:
                        continue
                    if d_iso == today_iso and t_str <= now_hhmm:
                        continue
                    found = (d_iso, t_str, item)
                    break
                if found:
                    break
            if found:
                d_iso, t_str, item = found
                self._attr_native_value = f"{d_iso} {t_str}"
                self._attr_extra_state_attributes = {
                    "subject": item.get("subject"),
                    "teacher": item.get("teacher"),
                    "address": item.get("address"),
                    "time": t_str,
                    "date": d_iso,
                }
            else:
                self._attr_native_value = "Chưa có"
                self._attr_extra_state_attributes = {}
