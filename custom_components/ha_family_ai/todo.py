"""Home Assistant To-do platform for HA Family AI tasks & reminders."""

from __future__ import annotations

import datetime as dt
from typing import Any

from homeassistant.components.todo import (
    TodoItem,
    TodoItemStatus,
    TodoListEntity,
    TodoListEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, NAME, VERSION


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up HA Family AI To-do list entity."""
    async_add_entities([HaFamilyAITodoListEntity(hass, entry)], update_before_add=True)


class HaFamilyAITodoListEntity(TodoListEntity):
    """Native TodoListEntity synchronized with family task/reminder events."""

    _attr_has_entity_name = True
    _attr_translation_key = "family_tasks"
    _attr_suggested_object_id = "family_tasks"
    _attr_should_poll = False
    _attr_supported_features = (
        TodoListEntityFeature.CREATE_TODO_ITEM
        | TodoListEntityFeature.UPDATE_TODO_ITEM
        | TodoListEntityFeature.DELETE_TODO_ITEM
    )

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_family_tasks"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": NAME,
            "sw_version": VERSION,
        }
        self._attr_todo_items: list[TodoItem] = []
        self._refresh_items()

    @staticmethod
    def _is_task_event(ev: dict[str, Any]) -> bool:
        return str(ev.get("category") or "") in ("nhac_viec", "cong_viec")

    def _refresh_items(self) -> None:
        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is None:
            return
        items: list[TodoItem] = []
        for ev in runtime.store.data.events:
            if not self._is_task_event(ev):
                continue
            status_obj = ev.get("status") or {}
            completed = bool(status_obj.get("completed_at")) or status_obj.get("enabled") is False
            due_val: dt.date | None = None
            raw_date = (ev.get("date") or {}).get("start_date")
            if raw_date:
                try:
                    due_val = dt.date.fromisoformat(str(raw_date))
                except ValueError:
                    due_val = None
            items.append(
                TodoItem(
                    uid=str(ev["id"]),
                    summary=str(ev.get("title") or "Nhắc việc"),
                    status=TodoItemStatus.COMPLETED if completed else TodoItemStatus.NEEDS_ACTION,
                    due=due_val,
                    description=str(ev.get("description") or "") or None,
                )
            )
        self._attr_todo_items = items

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is None:
            return

        @callback
        def _on_change() -> None:
            self._refresh_items()
            self.async_write_ha_state()

        runtime.event_listeners.append(_on_change)
        self.async_on_remove(
            lambda: runtime.event_listeners.remove(_on_change)
            if _on_change in runtime.event_listeners
            else None
        )

    async def async_create_todo_item(self, item: TodoItem) -> None:
        """Create a new task in EventEngine from HA To-do UI/action."""
        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is None:
            return
        today_iso = runtime.lunar_service.today().isoformat()
        due_iso = item.due.isoformat() if isinstance(item.due, dt.date) else today_iso
        runtime.event_engine.create_event(
            {
                "title": item.summary or "Nhắc việc mới",
                "description": item.description or "",
                "category": "nhac_viec",
                "calendar_type": "solar",
                "start_date": due_iso,
                "end_date": due_iso,
                "all_day": True,
                "recurrence": {"frequency": "none"},
                "reminders": {"enabled": False},
            }
        )
        runtime.notification_engine.sync_jobs()
        await runtime.store.async_save()
        runtime.lunar_service.clear_cache()
        runtime.notify_events_changed()

    async def async_update_todo_item(self, item: TodoItem) -> None:
        """Update task summary, due date, or completion status."""
        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is None or not item.uid:
            return
        ev = next((e for e in runtime.store.data.events if e.get("id") == item.uid), None)
        if ev is None:
            return
        patch: dict[str, Any] = {}
        if item.summary is not None:
            patch["title"] = item.summary
        if item.description is not None:
            patch["description"] = item.description
        if isinstance(item.due, dt.date):
            patch["start_date"] = item.due.isoformat()
            patch["end_date"] = item.due.isoformat()
        if item.status == TodoItemStatus.COMPLETED:
            ev.setdefault("status", {})["enabled"] = False
            ev["status"]["completed_at"] = runtime.notification_engine.now().isoformat()
        elif item.status == TodoItemStatus.NEEDS_ACTION:
            ev.setdefault("status", {})["enabled"] = True
            ev["status"]["completed_at"] = None
        if patch:
            runtime.event_engine.update_event(item.uid, patch, scope="series")
        runtime.notification_engine.sync_jobs()
        await runtime.store.async_save()
        runtime.lunar_service.clear_cache()
        runtime.notify_events_changed()

    async def async_delete_todo_items(self, uids: list[str]) -> None:
        """Delete tasks by UID."""
        runtime = getattr(self._entry, "runtime_data", None)
        if runtime is None:
            return
        for uid in uids:
            try:
                runtime.event_engine.delete_event(uid, scope="series")
            except ValueError:
                pass
        runtime.notification_engine.sync_jobs()
        await runtime.store.async_save()
        runtime.lunar_service.clear_cache()
        runtime.notify_events_changed()
