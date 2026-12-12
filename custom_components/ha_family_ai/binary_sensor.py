"""Binary sensor platform for HA Family AI."""

from __future__ import annotations

import re
import unicodedata
from typing import Any

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, NAME, VERSION


def _student_slug(stu: dict[str, Any]) -> str:
    raw = str(stu.get("name") or stu.get("id") or "student")
    norm = unicodedata.normalize("NFKD", raw).encode("ascii", "ignore").decode("ascii").lower()
    slug = re.sub(r"[^a-z0-9]+", "_", norm).strip("_")
    return slug or str(stu.get("id") or "student")


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up HA Family AI binary sensor entities from a config entry."""
    runtime = getattr(entry, "runtime_data", None)
    if runtime is None:
        return
    entities = [
        HaFamilyAIStudentHasExtraClassTodayBinarySensor(hass, entry, stu)
        for stu in runtime.school_engine.list_students(include_disabled=False)
    ]
    async_add_entities(entities, update_before_add=True)


class HaFamilyAIStudentHasExtraClassTodayBinarySensor(BinarySensorEntity):
    """Indicates whether a student has any active extra class today."""

    _attr_has_entity_name = True
    _attr_icon = "mdi:book-clock-outline"
    _attr_should_poll = False

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, student: dict[str, Any]) -> None:
        self.hass = hass
        self._entry = entry
        self._student_id = str(student["id"])
        self._student_name = str(student.get("name") or self._student_id)
        slug = _student_slug(student)
        self._attr_unique_id = f"{entry.entry_id}_student_{self._student_id}_has_extra_class_today"
        self._attr_name = f"{self._student_name} có lịch học thêm hôm nay"
        self._attr_suggested_object_id = f"{slug}_has_extra_class_today"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": NAME,
            "sw_version": VERSION,
        }
        self._attr_is_on = False
        self._attr_extra_state_attributes: dict[str, Any] = {}
        self._refresh_state()

    def _refresh_state(self) -> None:
        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is None:
            return
        today = runtime.lunar_service.today()
        occ = runtime.school_engine.get_extra_occurrences_in_range(
            today, today, student_id=self._student_id, include_cancelled=False
        )
        items = occ.get(today.isoformat(), [])
        self._attr_is_on = len(items) > 0
        self._attr_extra_state_attributes = {
            "student_id": self._student_id,
            "student_name": self._student_name,
            "date": today.isoformat(),
            "count": len(items),
            "classes": [
                {
                    "subject": x.get("subject"),
                    "start_time": x.get("start_time"),
                    "end_time": x.get("end_time"),
                    "teacher": x.get("teacher"),
                }
                for x in items
            ],
        }

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is None:
            return

        @callback
        def _on_change() -> None:
            self._refresh_state()
            self.async_write_ha_state()

        runtime.event_listeners.append(_on_change)
        self.async_on_remove(
            lambda: runtime.event_listeners.remove(_on_change)
            if _on_change in runtime.event_listeners
            else None
        )

    async def async_update(self) -> None:
        self._refresh_state()
