"""Diagnostics support for HA Family AI (redacts all PII, tokens, and secrets)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

TO_REDACT = {
    "api_key",
    "token",
    "cookie",
    "password",
    "secret",
    "default_telegram_chat_ids",
    "default_zalo_thread_ids",
    "default_notify_targets",
    "zalo_account",
    "notify_target",
    "source_chat_id",
    "address",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> dict[str, Any]:
    """Return non-sensitive diagnostics for a config entry."""
    runtime = getattr(entry, "runtime_data", None)
    if runtime is None:
        return {"loaded": False}
    data = runtime.store.data
    payload = {
        "entry": {
            "entry_id": entry.entry_id,
            "version": entry.version,
            "options": dict(entry.options),
        },
        "counts": {
            "events": len(data.events),
            "school_schedules": len(data.school_schedules),
            "extra_classes": len(data.extra_classes),
            "students": len(runtime.school_engine.list_students(include_disabled=True)),
            "notification_jobs": len(data.notification_jobs),
            "ocr_timetables": len(data.ocr_timetables),
        },
        "channel_status": runtime.notification_engine.get_channel_status(),
        "ai_settings": dict(data.ai_settings or {}),
    }
    return async_redact_data(payload, TO_REDACT)
