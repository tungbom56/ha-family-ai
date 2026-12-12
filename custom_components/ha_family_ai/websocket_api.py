"""WebSocket API registration for HA Family AI."""

from __future__ import annotations

import datetime as dt
from typing import Any

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback

from .adapters.printer import PrinterManager
from .ai.providers import AIProviderManager
from .const import DOMAIN, EVENT_CATEGORIES, VERSION, VERSION_LABEL
from .domain.backup import export_store_backup, validate_and_extract_backup
from .domain.events import EventEngine
from .domain.migration import apply_migration, preview_migration, rollback_migration
from .domain.ocr import TimetableOCREngine
from .domain.school import SchoolEngine
from .domain.study_ai import StudyAIEngine
from .engine.notifications import HANotificationAdapter, NotificationEngine
from .lunar import SUPPORTED_PURPOSES
from .lunar_service import LunarCalendarService
from .migration_reader import read_am_lich_viet_nam_records
from .store import FamilyAIStoreData

_DATA_WS_REGISTERED = f"{DOMAIN}_ws_registered"


def _resolve_runtime(hass: HomeAssistant) -> Any | None:
    """Get active FamilyAIRuntimeData from loaded config entry."""
    for entry in hass.config_entries.async_entries(DOMAIN):
        runtime = getattr(entry, "runtime_data", None)
        if runtime is not None:
            return runtime
    return None


def _resolve_lunar_service(hass: HomeAssistant) -> LunarCalendarService:
    """Get active LunarCalendarService from loaded config entry."""
    runtime = _resolve_runtime(hass)
    if runtime is not None and getattr(runtime, "lunar_service", None) is not None:
        return runtime.lunar_service
    return LunarCalendarService(timezone_name=str(hass.config.time_zone or "Asia/Bangkok"))


def _require_authenticated_user(connection: websocket_api.ActiveConnection, msg_id: int) -> bool:
    """Ensure the WebSocket connection has an authenticated HA user."""
    if getattr(connection, "user", None) is None:
        connection.send_error(msg_id, "unauthorized", "Yêu cầu đăng nhập Home Assistant hợp lệ.")
        return False
    return True


def _is_ha_admin(user: Any) -> bool:
    """Return True if the HA user has administrator or owner privileges."""
    return bool(getattr(user, "is_admin", False) or getattr(user, "is_owner", False))


def _require_admin_user(connection: websocket_api.ActiveConnection, msg_id: int) -> bool:
    """Ensure the authenticated user has Home Assistant administrator privileges."""
    if not _require_authenticated_user(connection, msg_id):
        return False
    user = getattr(connection, "user", None)
    if not _is_ha_admin(user):
        connection.send_error(
            msg_id,
            "forbidden",
            "Thao tác quản trị (import/restore/cấu hình hệ thống) chỉ dành cho quản trị viên (Admin).",
        )
        return False
    return True


def _require_runtime_objects(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg_id: int,
) -> tuple[Any, EventEngine, NotificationEngine] | None:
    runtime = _resolve_runtime(hass)
    if runtime is None or getattr(runtime, "store", None) is None:
        connection.send_error(msg_id, "not_ready", "Tích hợp HA Family AI chưa sẵn sàng.")
        return None
    event_engine = getattr(runtime, "event_engine", None) or EventEngine(runtime.store.data)
    notif_engine = getattr(runtime, "notification_engine", None) or NotificationEngine(
        runtime.store.data, HANotificationAdapter(hass)
    )
    return runtime, event_engine, notif_engine


def _discover_ha_targets(hass: HomeAssistant) -> dict[str, list[str]]:
    """List available notify services, media_players, and tts entities read-only."""
    notify_services: list[str] = ["notify.persistent_notification"]
    svcs = getattr(hass, "services", None)
    if svcs is not None and hasattr(svcs, "async_services"):
        all_svcs = svcs.async_services() or {}
        for svc_name in sorted((all_svcs.get("notify") or {}).keys()):
            if svc_name != "send_message":
                full = f"notify.{svc_name}"
                if full not in notify_services:
                    notify_services.append(full)

    media_players: list[str] = []
    tts_entities: list[str] = []
    states = getattr(hass, "states", None)
    if states is not None and hasattr(states, "async_all"):
        for st in states.async_all("media_player"):
            eid = getattr(st, "entity_id", "")
            if eid:
                media_players.append(eid)
        for st in states.async_all("tts"):
            eid = getattr(st, "entity_id", "")
            if eid:
                tts_entities.append(eid)
    return {
        "notify_targets": notify_services,
        "media_players": sorted(media_players),
        "tts_entities": sorted(tts_entities),
    }


def _member_device_statuses(
    hass: HomeAssistant,
    members: list[dict[str, Any]],
    discovered: dict[str, list[str]],
) -> dict[str, dict[str, str]]:
    """Inspect real HA entity/service states for each member's speaker and notify target."""
    states = getattr(hass, "states", None)
    notify_set = set(discovered.get("notify_targets") or [])
    result: dict[str, dict[str, str]] = {}
    for m in members:
        mid = str(m.get("id") or "")
        spk = str(m.get("speaker_entity") or "").strip()
        ntf = str(m.get("notify_target") or "").strip()

        if not spk:
            spk_status = "unconfigured"
        elif states is not None and hasattr(states, "get"):
            st = states.get(spk)
            st_val = getattr(st, "state", None) if st is not None else None
            spk_status = "ready" if st_val and st_val not in ("unavailable", "unknown") else "unavailable"
        else:
            spk_status = "unavailable"

        if not ntf:
            ntf_status = "unconfigured"
        elif ntf in notify_set:
            ntf_status = "ready"
        else:
            ntf_status = "unavailable"

        tg_id = str(m.get("telegram_chat_id") or "").strip()
        zl_id = str(m.get("zalo_thread_id") or "").strip()
        tg_avail = bool(hass.services.has_service("telegram_bot", "send_message")) if hasattr(hass, "services") else False
        zl_st = states.get("sensor.zalo_login_status") if states is not None and hasattr(states, "get") else None
        zl_on = str(getattr(zl_st, "state", "") or "").lower() == "on"
        disabled = m.get("enabled", True) is False

        result[mid] = {
            "speaker_status": "disabled" if disabled else spk_status,
            "notify_status": "disabled" if disabled else ntf_status,
            "telegram_status": "disabled" if disabled else ("unconfigured" if not tg_id else ("ready" if tg_avail else "unavailable")),
            "zalo_status": "disabled" if disabled else ("unconfigured" if not zl_id else ("ready" if zl_on else "unavailable")),
        }
    return result


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/ping"})
@callback
def ws_ping(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return integration status for authenticated HA WebSocket clients."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    service = _resolve_lunar_service(hass)
    user = getattr(connection, "user", None)
    connection.send_result(
        msg["id"],
        {
            "domain": DOMAIN,
            "version": VERSION,
            "version_label": VERSION_LABEL,
            "status": "ok",
            "today": service.today().isoformat(),
            "cache_size": service.cache_size,
            "purposes": SUPPORTED_PURPOSES,
            "categories": EVENT_CATEGORIES,
            "is_admin": _is_ha_admin(user),
        },
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/get_day",
        vol.Required("day"): vol.All(vol.Coerce(int), vol.Range(min=1, max=31)),
        vol.Required("month"): vol.All(vol.Coerce(int), vol.Range(min=1, max=12)),
        vol.Required("year"): vol.All(vol.Coerce(int), vol.Range(min=1800, max=2199)),
    }
)
@callback
def ws_get_day(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return full Lịch Vạn Niên details + real events for a solar date."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    service = _resolve_lunar_service(hass)
    try:
        result = service.get_day(msg["day"], msg["month"], msg["year"])
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_date", str(err))
        return
    connection.send_result(msg["id"], result)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/get_week",
        vol.Required("day"): vol.All(vol.Coerce(int), vol.Range(min=1, max=31)),
        vol.Required("month"): vol.All(vol.Coerce(int), vol.Range(min=1, max=12)),
        vol.Required("year"): vol.All(vol.Coerce(int), vol.Range(min=1800, max=2199)),
    }
)
@callback
def ws_get_week(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return 7-day calendar data containing the requested date."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    service = _resolve_lunar_service(hass)
    try:
        result = service.get_week(msg["day"], msg["month"], msg["year"])
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_date", str(err))
        return
    connection.send_result(msg["id"], result)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/get_month",
        vol.Required("month"): vol.All(vol.Coerce(int), vol.Range(min=1, max=12)),
        vol.Required("year"): vol.All(vol.Coerce(int), vol.Range(min=1800, max=2199)),
    }
)
@websocket_api.async_response
async def ws_get_month(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return month grid data for frontend calendar off the event loop."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    service = _resolve_lunar_service(hass)
    try:
        result = await hass.async_add_executor_job(service.get_month, msg["month"], msg["year"])
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_date", str(err))
        return
    connection.send_result(msg["id"], result)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/get_year",
        vol.Required("year"): vol.All(vol.Coerce(int), vol.Range(min=1800, max=2199)),
    }
)
@websocket_api.async_response
async def ws_get_year(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return 12-month overview off the event loop."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    service = _resolve_lunar_service(hass)
    try:
        result = await hass.async_add_executor_job(service.get_year, msg["year"])
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_date", str(err))
        return
    connection.send_result(msg["id"], result)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/convert_date",
        vol.Required("conversion_type"): vol.In(["solar_to_lunar", "lunar_to_solar"]),
        vol.Required("day"): vol.All(vol.Coerce(int), vol.Range(min=1, max=31)),
        vol.Required("month"): vol.All(vol.Coerce(int), vol.Range(min=1, max=12)),
        vol.Required("year"): vol.All(vol.Coerce(int), vol.Range(min=1800, max=2199)),
        vol.Optional("is_leap_month", default=False): bool,
    }
)
@callback
def ws_convert_date(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Convert solar <-> lunar dates for UI converter tool."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    service = _resolve_lunar_service(hass)
    try:
        result = service.convert_date(
            conversion_type=msg["conversion_type"],
            day=msg["day"],
            month=msg["month"],
            year=msg["year"],
            is_leap_month=bool(msg.get("is_leap_month", False)),
        )
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_date", str(err))
        return
    connection.send_result(msg["id"], result)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/search_good_days",
        vol.Required("start_date"): str,
        vol.Required("end_date"): str,
        vol.Optional("purpose", default="tong_quat"): vol.In(list(SUPPORTED_PURPOSES.keys())),
        vol.Optional("limit", default=20): vol.All(vol.Coerce(int), vol.Range(min=1, max=60)),
    }
)
@websocket_api.async_response
async def ws_search_good_days(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Search auspicious days off the event loop."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    service = _resolve_lunar_service(hass)

    def _run() -> dict[str, Any]:
        return service.search_good_days(
            start_date=msg["start_date"],
            end_date=msg["end_date"],
            purpose=msg.get("purpose", "tong_quat"),
            limit=int(msg.get("limit", 20)),
        )

    try:
        result = await hass.async_add_executor_job(_run)
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_input", str(err))
        return
    connection.send_result(msg["id"], result)


# ---- Phase 2: Events, Reminders, Migration, Settings, Backup ----


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/list_events",
        vol.Optional("category"): str,
        vol.Optional("search"): str,
        vol.Optional("member_id"): str,
    }
)
@callback
def ws_list_events(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return events with countdown, category stats, and family members."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, event_engine, _ = objs
    today = runtime.lunar_service.today()
    try:
        events = event_engine.list_events(
            today=today,
            category=msg.get("category"),
            search=msg.get("search"),
            member_id=msg.get("member_id"),
        )
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_input", str(err))
        return

    all_events = event_engine.list_events(today=today)
    stats = {
        "total": len(all_events),
        "enabled": sum(1 for e in all_events if e.get("status", {}).get("enabled", True)),
        "upcoming_7_days": sum(
            1 for e in all_events if e.get("days_left") is not None and 0 <= e["days_left"] <= 7
        ),
        "today": sum(1 for e in all_events if e.get("days_left") == 0),
    }
    connection.send_result(
        msg["id"],
        {
            "events": events,
            "members": runtime.store.data.family_members,
            "stats": stats,
        },
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/save_event",
        vol.Required("event"): dict,
        vol.Optional("event_id"): str,
        vol.Optional("scope", default="series"): vol.In(["series", "single"]),
        vol.Optional("occurrence_date"): str,
    }
)
@websocket_api.async_response
async def ws_save_event(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Create or update a family/personal event (series or single occurrence)."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, event_engine, notif_engine = objs
    try:
        event_id = msg.get("event_id")
        if event_id:
            saved = event_engine.update_event(
                event_id,
                msg["event"],
                scope=msg.get("scope", "series"),
                occurrence_date=msg.get("occurrence_date"),
            )
            runtime.store.data.add_activity("event_update", f"Updated {saved['title']} ({msg.get('scope', 'series')})")
        else:
            saved = event_engine.create_event(msg["event"])
            runtime.store.data.add_activity("event_create", f"Created {saved['title']}")
        notif_engine.sync_jobs()
        await runtime.store.async_save()
        runtime.notify_events_changed()
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_input", str(err))
        return
    connection.send_result(msg["id"], {"event": saved})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/delete_event",
        vol.Required("event_id"): str,
        vol.Optional("scope", default="series"): vol.In(["series", "single"]),
        vol.Optional("occurrence_date"): str,
    }
)
@websocket_api.async_response
async def ws_delete_event(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Delete an entire event series or cancel one occurrence."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, event_engine, notif_engine = objs
    try:
        res = event_engine.delete_event(
            msg["event_id"],
            scope=msg.get("scope", "series"),
            occurrence_date=msg.get("occurrence_date"),
        )
        runtime.store.data.add_activity("event_delete", f"Deleted/cancelled {msg['event_id']} ({msg.get('scope', 'series')})")
        notif_engine.sync_jobs()
        await runtime.store.async_save()
        runtime.notify_events_changed()
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_input", str(err))
        return
    connection.send_result(msg["id"], res)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/toggle_event",
        vol.Required("event_id"): str,
        vol.Required("enabled"): bool,
    }
)
@websocket_api.async_response
async def ws_toggle_event(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Enable or disable an event (and cancel future pending reminders when disabled)."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, event_engine, notif_engine = objs
    try:
        updated = event_engine.toggle_event(msg["event_id"], bool(msg["enabled"]))
        notif_engine.sync_jobs()
        await runtime.store.async_save()
        runtime.notify_events_changed()
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_input", str(err))
        return
    connection.send_result(msg["id"], {"event": updated})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/list_reminders"})
@callback
def ws_list_reminders(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """List upcoming, today, failed alerts, and notification history."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    _, _, notif_engine = objs
    connection.send_result(msg["id"], notif_engine.get_reminders_overview())


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/snooze_reminder",
        vol.Required("event_id"): str,
        vol.Required("occurrence_date"): str,
        vol.Optional("minutes", default=15): vol.All(vol.Coerce(int), vol.Range(min=1, max=1440)),
    }
)
@websocket_api.async_response
async def ws_snooze_reminder(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Snooze a reminder occurrence by N minutes."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, notif_engine = objs
    try:
        job = notif_engine.snooze_reminder(
            msg["event_id"],
            msg["occurrence_date"],
            minutes=int(msg.get("minutes", 15)),
        )
        await runtime.store.async_save()
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_input", str(err))
        return
    connection.send_result(msg["id"], {"snoozed_job": job})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/complete_reminder",
        vol.Required("event_id"): str,
        vol.Required("occurrence_date"): str,
    }
)
@websocket_api.async_response
async def ws_complete_reminder(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Mark reminder occurrence completed and cancel future reminders for it."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, notif_engine = objs
    try:
        res = notif_engine.complete_reminder(msg["event_id"], msg["occurrence_date"])
        await runtime.store.async_save()
        runtime.notify_events_changed()
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_input", str(err))
        return
    connection.send_result(msg["id"], res)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/get_settings"})
@callback
def _collect_ai_home_and_entities(hass: HomeAssistant) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Collect read-only AI Home connection status and native ha_family_ai entities."""
    agents: list[dict[str, Any]] = []
    llm_connected_agents: list[str] = []
    try:
        for st in hass.states.async_all("conversation"):
            attrs = getattr(st, "attributes", {}) or {}
            agents.append(
                {
                    "entity_id": st.entity_id,
                    "name": str(attrs.get("friendly_name") or st.entity_id),
                    "state": str(st.state),
                }
            )
    except Exception:
        pass

    try:
        for entry in hass.config_entries.async_entries():
            subentries = getattr(entry, "subentries", None)
            if isinstance(subentries, dict):
                for sub in subentries.values():
                    data = getattr(sub, "data", {}) or {}
                    apis = data.get("llm_hass_api") or []
                    if isinstance(apis, str):
                        apis = [apis]
                    if "ha_family_ai_llm_api" in apis:
                        llm_connected_agents.append(str(getattr(sub, "title", None) or entry.title or entry.domain))
    except Exception:
        pass

    ai_home_status = {
        "llm_api_id": "ha_family_ai_llm_api",
        "llm_api_registered": True,
        "ask_service_ready": bool(hass.services.has_service(DOMAIN, "ask_family_ai")),
        "dry_run_service_ready": bool(hass.services.has_service(DOMAIN, "dry_run_notifications")),
        "connected_agents": llm_connected_agents,
        "conversation_agents": agents,
    }

    native_entities: list[dict[str, Any]] = []
    try:
        from homeassistant.helpers import entity_registry as er

        reg = er.async_get(hass)
        for ent in reg.entities.values():
            if getattr(ent, "platform", None) == DOMAIN:
                st = hass.states.get(ent.entity_id)
                native_entities.append(
                    {
                        "entity_id": ent.entity_id,
                        "domain": ent.domain,
                        "name": str((getattr(st, "attributes", {}) or {}).get("friendly_name") or ent.original_name or ent.entity_id),
                        "state": str(st.state) if st is not None else "unavailable",
                    }
                )
        native_entities.sort(key=lambda item: item["entity_id"])
    except Exception:
        pass

    return ai_home_status, native_entities


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/get_settings"})
def ws_get_settings(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return system preferences, notification settings, and HA channel diagnostics (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, notif_engine = objs
    data = runtime.store.data
    discovered = _discover_ha_targets(hass)
    ai_home_status, native_entities = _collect_ai_home_and_entities(hass)
    connection.send_result(
        msg["id"],
        {
            "preferences": data.preferences,
            "notification_settings": data.notification_settings,
            "family_members": data.family_members,
            "channel_status": notif_engine.get_channel_status(),
            "discovered_targets": discovered,
            "device_status_map": _member_device_statuses(hass, data.family_members, discovered),
            "school_stats": {
                "total_schedules": len(data.school_schedules),
                "total_exceptions": len(data.school_exceptions),
                "total_extra_classes": len(data.extra_classes),
                "students_count": sum(1 for m in data.family_members if m.get("role") == "student" and m.get("enabled", True)),
            },
            "study_reminder_settings": data.study_reminder_settings,
            "migration_state": data.migration_state,
            "ai_home_status": ai_home_status,
            "native_entities": native_entities,
        },
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/dry_run_notifications",
        vol.Optional("hours_ahead", default=48): vol.All(int, vol.Range(min=1, max=168)),
    }
)
def ws_dry_run_notifications(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Simulate due and upcoming notifications without sending real alerts (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    _, _, notif_engine = objs
    res = notif_engine.dry_run_notifications(hours_ahead=int(msg.get("hours_ahead", 48)))
    connection.send_result(msg["id"], res)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/update_settings",
        vol.Optional("preferences"): dict,
        vol.Optional("notification_settings"): dict,
        vol.Optional("family_members"): list,
    }
)
@websocket_api.async_response
async def ws_update_settings(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Update edge policies, quiet hours, notification channels, and family members (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, notif_engine = objs
    data = runtime.store.data

    if isinstance(msg.get("preferences"), dict):
        p = msg["preferences"]
        if p.get("lunar_day_30_policy") in ("move_to_29", "skip"):
            data.preferences["lunar_day_30_policy"] = p["lunar_day_30_policy"]
        if p.get("lunar_leap_month_policy") in ("regular_month_only", "leap_only", "both"):
            data.preferences["lunar_leap_month_policy"] = p["lunar_leap_month_policy"]
        if p.get("feb_29_policy") in ("move_to_mar_01", "move_to_feb_28", "skip"):
            data.preferences["feb_29_policy"] = p["feb_29_policy"]

    if isinstance(msg.get("notification_settings"), dict):
        ns_in = msg["notification_settings"]
        cur = data.notification_settings
        if isinstance(ns_in.get("quiet_hours"), dict):
            cur.setdefault("quiet_hours", {}).update(
                {
                    "enabled": bool(ns_in["quiet_hours"].get("enabled", True)),
                    "start": str(ns_in["quiet_hours"].get("start", "22:00"))[:5],
                    "end": str(ns_in["quiet_hours"].get("end", "07:00"))[:5],
                    "allow_text": bool(ns_in["quiet_hours"].get("allow_text", True)),
                }
            )
        for list_key in (
            "default_notify_targets",
            "default_media_players",
            "default_telegram_chat_ids",
            "default_zalo_thread_ids",
        ):
            if isinstance(ns_in.get(list_key), list):
                cur[list_key] = [str(x).strip() for x in ns_in[list_key] if str(x).strip()]
        if "default_tts_entity" in ns_in:
            cur["default_tts_entity"] = str(ns_in["default_tts_entity"] or "tts.wyoming_vietnamese").strip()
        if "zalo_account" in ns_in:
            cur["zalo_account"] = str(ns_in["zalo_account"] or "").strip()
        if "fallback_on_speaker_offline" in ns_in:
            cur["fallback_on_speaker_offline"] = bool(ns_in["fallback_on_speaker_offline"])
        if "grace_window_minutes" in ns_in:
            cur["grace_window_minutes"] = max(5, min(1440, int(ns_in["grace_window_minutes"])))

    if isinstance(msg.get("family_members"), list) and msg["family_members"]:
        cleaned_members = []
        for m in msg["family_members"]:
            if isinstance(m, dict) and str(m.get("id", "")).strip() and str(m.get("name", "")).strip():
                cleaned_members.append(
                    {
                        "id": str(m["id"]).strip()[:40],
                        "name": str(m["name"]).strip()[:60],
                        "role": str(m.get("role", "member")).strip()[:20],
                        "speaker_entity": str(m["speaker_entity"]).strip() if m.get("speaker_entity") else None,
                    }
                )
        if cleaned_members:
            data.family_members = cleaned_members

    data.add_activity("settings_update", "Updated policies & notification settings")
    notif_engine.sync_jobs()
    await runtime.store.async_save()
    runtime.notify_events_changed()
    connection.send_result(
        msg["id"],
        {
            "preferences": data.preferences,
            "notification_settings": data.notification_settings,
            "family_members": data.family_members,
        },
    )


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/preview_migration"})
@callback
def ws_preview_migration(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Preview read-only migration from am_lich_viet_nam (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    records, legacy_auto_active = read_am_lich_viet_nam_records(hass)
    preview = preview_migration(
        records,
        runtime.store.data,
        legacy_automation_active=legacy_auto_active,
    )
    connection.send_result(msg["id"], preview)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/apply_migration",
        vol.Optional("selected_entry_ids"): list,
    }
)
@websocket_api.async_response
async def ws_apply_migration(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Apply confirmed read-only migration import from am_lich_viet_nam (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, notif_engine = objs
    records, _ = read_am_lich_viet_nam_records(hass)
    selected = msg.get("selected_entry_ids")
    result = apply_migration(
        records,
        runtime.store.data,
        selected_entry_ids=[str(x) for x in selected] if isinstance(selected, list) else None,
    )
    notif_engine.sync_jobs()
    await runtime.store.async_save()
    runtime.notify_events_changed()
    connection.send_result(msg["id"], result)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/rollback_migration"})
@websocket_api.async_response
async def ws_rollback_migration(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Remove all events imported from am_lich_viet_nam (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, notif_engine = objs
    result = rollback_migration(runtime.store.data)
    notif_engine.sync_jobs()
    await runtime.store.async_save()
    runtime.notify_events_changed()
    connection.send_result(msg["id"], result)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/export_backup"})
@callback
def ws_export_backup(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Export checksum-verified JSON backup bundle (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    connection.send_result(msg["id"], export_store_backup(runtime.store.data))


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/restore_backup",
        vol.Required("bundle"): dict,
    }
)
@websocket_api.async_response
async def ws_restore_backup(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Verify SHA256 checksum and restore store data atomically (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    previous_snapshot = runtime.store.data.to_dict()
    try:
        extracted = validate_and_extract_backup(msg["bundle"])
        restored = FamilyAIStoreData.from_dict(extracted)
        restored.add_activity("backup_restore", f"Restored {len(restored.events)} events from verified JSON backup.")
        runtime.store._data = restored
        runtime.event_engine._data = restored
        if getattr(runtime, "school_engine", None) is not None:
            runtime.school_engine._data = restored
        runtime.notification_engine._data = restored
        runtime.notification_engine.sync_jobs()
        await runtime.store.async_save()
        runtime.lunar_service.clear_cache()
        runtime.notify_events_changed()
    except ValueError as err:
        # Roll back in-memory state if restore fails
        rollback_data = FamilyAIStoreData.from_dict(previous_snapshot)
        runtime.store._data = rollback_data
        runtime.event_engine._data = rollback_data
        if getattr(runtime, "school_engine", None) is not None:
            runtime.school_engine._data = rollback_data
        runtime.notification_engine._data = rollback_data
        connection.send_error(msg["id"], "invalid_backup", str(err))
        return
    connection.send_result(
        msg["id"],
        {"restored": True, "events_count": len(runtime.store.data.events)},
    )


def _resolve_school_engine(runtime: Any) -> SchoolEngine:
    eng = getattr(runtime, "school_engine", None)
    if eng is None:
        eng = SchoolEngine(runtime.store.data)
        runtime.school_engine = eng
    return eng


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/get_school_view",
        vol.Optional("mode", default="week"): vol.In(["day", "week", "month"]),
        vol.Optional("date"): str,
        vol.Optional("student_id", default="all"): str,
    }
)
@callback
def ws_get_school_view(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return day/week/month school timetable, stats, and student summaries."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    school_engine = _resolve_school_engine(runtime)
    today = _resolve_lunar_service(hass).today()
    anchor = today
    if msg.get("date"):
        try:
            anchor = dt.date.fromisoformat(str(msg["date"]))
        except ValueError:
            connection.send_error(msg["id"], "invalid_input", "Ngày không hợp lệ (YYYY-MM-DD).")
            return
    res = school_engine.get_view(
        mode=str(msg.get("mode", "week")),
        anchor_date=anchor,
        today=today,
        student_id=str(msg.get("student_id", "all")),
    )
    connection.send_result(msg["id"], res)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/save_school_schedule",
        vol.Optional("schedule_id"): str,
        vol.Optional("schedule"): dict,
        vol.Optional("batch"): dict,
    }
)
@websocket_api.async_response
async def ws_save_school_schedule(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Create or update single or batch school timetable periods (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    school_engine = _resolve_school_engine(runtime)
    try:
        if isinstance(msg.get("batch"), dict):
            b = msg["batch"]
            saved = school_engine.save_day_batch(
                student_id=str(b.get("student_id") or ""),
                week_key=str(b.get("week_key") or ""),
                weekday=int(b.get("weekday", 0)),
                items=list(b.get("items") or []),
            )
            res_payload: dict[str, Any] = {"schedules": saved}
        elif isinstance(msg.get("schedule"), dict):
            saved_one = school_engine.save_schedule(
                msg["schedule"],
                schedule_id=msg.get("schedule_id"),
            )
            res_payload = {"schedule": saved_one}
        else:
            raise ValueError("Thiếu dữ liệu tiết học (schedule hoặc batch).")
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_input", str(err))
        return
    await runtime.store.async_save()
    runtime.lunar_service.clear_cache()
    runtime.notify_events_changed("school_schedule")
    connection.send_result(msg["id"], res_payload)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/delete_school_schedule",
        vol.Required("schedule_id"): str,
    }
)
@websocket_api.async_response
async def ws_delete_school_schedule(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Delete a school schedule period (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    school_engine = _resolve_school_engine(runtime)
    try:
        res = school_engine.delete_schedule(str(msg["schedule_id"]))
    except ValueError as err:
        connection.send_error(msg["id"], "not_found", str(err))
        return
    await runtime.store.async_save()
    runtime.lunar_service.clear_cache()
    runtime.notify_events_changed("school_schedule")
    connection.send_result(msg["id"], res)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/copy_school_week",
        vol.Required("student_id"): str,
        vol.Required("from_week"): str,
        vol.Required("to_week"): str,
        vol.Optional("replace_existing", default=False): bool,
    }
)
@websocket_api.async_response
async def ws_copy_school_week(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Copy a student's timetable from from_week to to_week (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    school_engine = _resolve_school_engine(runtime)
    try:
        res = school_engine.copy_week(
            student_id=str(msg["student_id"]),
            from_week=str(msg["from_week"]),
            to_week=str(msg["to_week"]),
            replace_existing=bool(msg.get("replace_existing", False)),
        )
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_input", str(err))
        return
    if res.get("copied_count"):
        await runtime.store.async_save()
        runtime.lunar_service.clear_cache()
        runtime.notify_events_changed("school_schedule")
    connection.send_result(msg["id"], res)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/save_school_exception",
        vol.Required("exception"): dict,
    }
)
@websocket_api.async_response
async def ws_save_school_exception(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Add a holiday / session-off / period-off exception (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    school_engine = _resolve_school_engine(runtime)
    try:
        saved = school_engine.save_exception(msg["exception"])
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_input", str(err))
        return
    await runtime.store.async_save()
    runtime.lunar_service.clear_cache()
    connection.send_result(msg["id"], {"exception": saved})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/delete_school_exception",
        vol.Required("exception_id"): str,
    }
)
@websocket_api.async_response
async def ws_delete_school_exception(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Remove a school holiday / exception (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    school_engine = _resolve_school_engine(runtime)
    try:
        res = school_engine.delete_exception(str(msg["exception_id"]))
    except ValueError as err:
        connection.send_error(msg["id"], "not_found", str(err))
        return
    await runtime.store.async_save()
    runtime.lunar_service.clear_cache()
    connection.send_result(msg["id"], res)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/save_family_member",
        vol.Required("member"): dict,
        vol.Optional("member_id"): str,
    }
)
@websocket_api.async_response
async def ws_save_family_member(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Create or update a family member and device mappings (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    school_engine = _resolve_school_engine(runtime)
    try:
        saved = school_engine.save_member(msg["member"], member_id=msg.get("member_id"))
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_input", str(err))
        return
    await runtime.store.async_save()
    runtime.lunar_service.clear_cache()
    runtime.notify_events_changed("family_member")
    if msg.get("member_id") is None and getattr(runtime, "entry_id", None) and hasattr(hass, "config_entries"):
        hass.async_create_task(hass.config_entries.async_reload(runtime.entry_id))
    connection.send_result(msg["id"], {"member": saved, "family_members": runtime.store.data.family_members})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/save_extra_class",
        vol.Optional("extra_id"): str,
        vol.Optional("scope", default="series"): vol.In(["series", "single"]),
        vol.Optional("occurrence_date"): str,
        vol.Required("extra"): dict,
    }
)
@websocket_api.async_response
async def ws_save_extra_class(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Create or update a recurring extra class or single session override (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, notif_engine = objs
    school_engine = _resolve_school_engine(runtime)
    try:
        saved = school_engine.save_extra_class(
            msg["extra"],
            extra_id=msg.get("extra_id"),
            scope=str(msg.get("scope", "series")),
            occurrence_date=msg.get("occurrence_date"),
        )
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_input", str(err))
        return
    notif_engine.sync_jobs()
    await runtime.store.async_save()
    runtime.lunar_service.clear_cache()
    runtime.notify_events_changed("extra_class")
    connection.send_result(msg["id"], {"extra": saved})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/delete_extra_class",
        vol.Required("extra_id"): str,
        vol.Optional("scope", default="series"): vol.In(["series", "single"]),
        vol.Optional("occurrence_date"): str,
    }
)
@websocket_api.async_response
async def ws_delete_extra_class(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Cancel one session or delete an extra class series (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, notif_engine = objs
    school_engine = _resolve_school_engine(runtime)
    try:
        res = school_engine.delete_extra_class(
            str(msg["extra_id"]),
            scope=str(msg.get("scope", "series")),
            occurrence_date=msg.get("occurrence_date"),
        )
    except ValueError as err:
        connection.send_error(msg["id"], "not_found", str(err))
        return
    notif_engine.sync_jobs()
    await runtime.store.async_save()
    runtime.lunar_service.clear_cache()
    runtime.notify_events_changed("extra_class")
    connection.send_result(msg["id"], res)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/toggle_extra_class",
        vol.Required("extra_id"): str,
        vol.Required("enabled"): bool,
    }
)
@websocket_api.async_response
async def ws_toggle_extra_class(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Enable or disable a recurring extra class (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, notif_engine = objs
    school_engine = _resolve_school_engine(runtime)
    try:
        updated = school_engine.toggle_extra_class(str(msg["extra_id"]), bool(msg["enabled"]))
    except ValueError as err:
        connection.send_error(msg["id"], "not_found", str(err))
        return
    notif_engine.sync_jobs()
    await runtime.store.async_save()
    runtime.lunar_service.clear_cache()
    connection.send_result(msg["id"], {"extra": updated})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/update_study_reminder_settings",
        vol.Required("study_reminder_settings"): dict,
    }
)
@websocket_api.async_response
async def ws_update_study_reminder_settings(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Update V0.3.3 pickup/dropoff and V0.3.4/V0.3.5 evening study/bag-prep settings (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, notif_engine = objs
    data = runtime.store.data
    inp = msg["study_reminder_settings"]
    cur = data.study_reminder_settings
    for sec_key in ("pickup_dropoff", "evening_study", "bag_prep"):
        if isinstance(inp.get(sec_key), dict):
            cur[sec_key] = {**cur.get(sec_key, {}), **inp[sec_key]}
    notif_engine.sync_jobs()
    await runtime.store.async_save()
    connection.send_result(msg["id"], {"study_reminder_settings": cur})


def _get_ai_tools(hass: HomeAssistant, runtime: Any) -> tuple[AIProviderManager, TimetableOCREngine, StudyAIEngine, PrinterManager]:
    ai_mgr = getattr(runtime, "ai_manager", None) or AIProviderManager(runtime.store.data, hass)
    ocr_eng = getattr(runtime, "ocr_engine", None) or TimetableOCREngine(runtime.store.data, ai_mgr)
    study_eng = getattr(runtime, "study_ai", None) or StudyAIEngine(runtime.store.data, ai_mgr)
    prt_mgr = getattr(runtime, "printer_manager", None) or PrinterManager(runtime.store.data, hass)
    return ai_mgr, ocr_eng, study_eng, prt_mgr


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/get_ai_control", vol.Optional("check_health", default=False): bool})
@websocket_api.async_response
async def ws_get_ai_control(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Return AI Control Center state and optional live health check."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    ai_mgr, _, _, _ = _get_ai_tools(hass, runtime)
    health = await ai_mgr.check_health() if msg.get("check_health") else None
    connection.send_result(msg["id"], ai_mgr.get_control_view(health=health))


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/update_ai_settings", vol.Required("ai_settings"): dict})
@websocket_api.async_response
async def ws_update_ai_settings(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Update AI provider settings (Admin, zero-paid enforced)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    ai_mgr, _, _, _ = _get_ai_tools(hass, runtime)
    try:
        updated = ai_mgr.update_settings(dict(msg["ai_settings"]))
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_ai_settings", str(err))
        return
    await runtime.store.async_save()
    connection.send_result(msg["id"], {"ai_settings": updated})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/cancel_ai_task", vol.Required("task_id"): str})
@websocket_api.async_response
async def ws_cancel_ai_task(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Cancel a queued/running AI task (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    ai_mgr, _, _, _ = _get_ai_tools(hass, runtime)
    try:
        job = ai_mgr.cancel_task(str(msg["task_id"]))
    except ValueError as err:
        connection.send_error(msg["id"], "not_found", str(err))
        return
    await runtime.store.async_save()
    connection.send_result(msg["id"], {"job": job})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/submit_ocr_timetable",
        vol.Required("image_b64"): str,
        vol.Optional("filename", default="timetable.jpg"): str,
        vol.Optional("source", default="upload"): str,
        vol.Optional("student_id"): object,
        vol.Optional("week_key"): object,
        vol.Optional("rotation_deg", default=0): int,
        vol.Optional("reanalyze", default=False): bool,
    }
)
@websocket_api.async_response
async def ws_submit_ocr_timetable(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Run AI OCR on a timetable image and return preview draft (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    _, ocr_eng, _, _ = _get_ai_tools(hass, runtime)
    try:
        draft = await ocr_eng.process_image(
            image_b64=str(msg["image_b64"]),
            filename=str(msg.get("filename", "timetable.jpg")),
            source=str(msg.get("source", "upload")),
            student_id_hint=msg.get("student_id"),
            week_key_hint=msg.get("week_key"),
            rotation_deg=int(msg.get("rotation_deg", 0)),
            reanalyze=bool(msg.get("reanalyze", False)),
        )
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_image", str(err))
        return
    await runtime.store.async_save()
    connection.send_result(msg["id"], {"draft": draft})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/list_ocr_timetables"})
@callback
def ws_list_ocr_timetables(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """List OCR timetable drafts."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    _, ocr_eng, _, _ = _get_ai_tools(hass, runtime)
    connection.send_result(msg["id"], {"drafts": ocr_eng.list_drafts()})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/delete_ocr_timetable", vol.Required("ocr_id"): str})
@websocket_api.async_response
async def ws_delete_ocr_timetable(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Delete an OCR timetable draft (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    _, ocr_eng, _, _ = _get_ai_tools(hass, runtime)
    try:
        res = ocr_eng.delete_draft(str(msg["ocr_id"]))
    except ValueError as err:
        connection.send_error(msg["id"], "not_found", str(err))
        return
    await runtime.store.async_save()
    connection.send_result(msg["id"], res)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/confirm_ocr_timetable",
        vol.Required("ocr_id"): str,
        vol.Required("student_id"): str,
        vol.Required("week_key"): str,
        vol.Optional("mode", default="merge"): vol.In(["merge", "replace_week"]),
        vol.Optional("group", default="all"): vol.In(["all", "school", "extra"]),
        vol.Optional("school_items"): list,
        vol.Optional("extra_items"): list,
    }
)
@websocket_api.async_response
async def ws_confirm_ocr_timetable(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Confirm and import OCR timetable into SchoolEngine (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, notif_engine = objs
    _, ocr_eng, _, _ = _get_ai_tools(hass, runtime)
    try:
        res = ocr_eng.confirm_import(
            str(msg["ocr_id"]),
            student_id=str(msg["student_id"]),
            week_key=str(msg["week_key"]),
            mode=str(msg.get("mode", "merge")),
            group=str(msg.get("group", "all")),
            school_items=msg.get("school_items"),
            extra_items=msg.get("extra_items"),
        )
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_ocr", str(err))
        return
    notif_engine.sync_jobs()
    await runtime.store.async_save()
    runtime.lunar_service.clear_cache()
    runtime.notify_events_changed("ocr_import")
    connection.send_result(msg["id"], res)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/get_study_ai_view", vol.Optional("student_id", default="all"): str})
@callback
def ws_get_study_ai_view(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Return AI Study grading history and progress stats."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    _, _, study_eng, _ = _get_ai_tools(hass, runtime)
    connection.send_result(msg["id"], study_eng.get_view(student_id=str(msg.get("student_id", "all"))))


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/submit_study_work",
        vol.Required("student_id"): str,
        vol.Required("subject"): str,
        vol.Optional("problem_image_b64"): object,
        vol.Optional("work_image_b64"): object,
        vol.Optional("notes", default=""): str,
        vol.Optional("parent_submission_id"): object,
    }
)
@websocket_api.async_response
async def ws_submit_study_work(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Submit homework images/notes for AI grading and hints."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    _, _, study_eng, _ = _get_ai_tools(hass, runtime)
    try:
        rec = await study_eng.submit_work(
            student_id=str(msg["student_id"]),
            subject=str(msg["subject"]),
            problem_image_b64=msg.get("problem_image_b64"),
            work_image_b64=msg.get("work_image_b64"),
            notes=str(msg.get("notes", "")),
            parent_submission_id=msg.get("parent_submission_id"),
        )
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_submission", str(err))
        return
    await runtime.store.async_save()
    connection.send_result(msg["id"], {"submission": rec})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/delete_study_submission", vol.Optional("submission_id"): object, vol.Optional("clear_student_id"): object})
@websocket_api.async_response
async def ws_delete_study_submission(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Delete a study submission or clear student history (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    _, _, study_eng, _ = _get_ai_tools(hass, runtime)
    try:
        if msg.get("clear_student_id"):
            res = study_eng.clear_history(str(msg["clear_student_id"]))
        else:
            res = study_eng.delete_submission(str(msg.get("submission_id") or ""))
    except ValueError as err:
        connection.send_error(msg["id"], "not_found", str(err))
        return
    await runtime.store.async_save()
    connection.send_result(msg["id"], res)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/get_print_view"})
@callback
def ws_get_print_view(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Return real printer status and print queue."""
    if not _require_authenticated_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    _, _, _, prt_mgr = _get_ai_tools(hass, runtime)
    connection.send_result(msg["id"], prt_mgr.get_view())


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/submit_print_job",
        vol.Required("filename"): str,
        vol.Required("mime_type"): str,
        vol.Required("content_b64"): str,
        vol.Optional("copies", default=1): int,
        vol.Optional("page_range", default="all"): str,
        vol.Optional("allow_duplicate", default=False): bool,
    }
)
@websocket_api.async_response
async def ws_submit_print_job(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Queue a document print job (requires separate confirm_print_job before printing)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    _, _, _, prt_mgr = _get_ai_tools(hass, runtime)
    try:
        job = prt_mgr.submit_job(
            filename=str(msg["filename"]),
            mime_type=str(msg["mime_type"]),
            content_b64=str(msg["content_b64"]),
            copies=int(msg.get("copies", 1)),
            page_range=str(msg.get("page_range", "all")),
            allow_duplicate=bool(msg.get("allow_duplicate", False)),
        )
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_print_job", str(err))
        return
    await runtime.store.async_save()
    connection.send_result(msg["id"], {"job": job})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/confirm_print_job", vol.Required("job_id"): str})
@websocket_api.async_response
async def ws_confirm_print_job(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Confirm and send IPP print job (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    _, _, _, prt_mgr = _get_ai_tools(hass, runtime)
    try:
        job = await prt_mgr.confirm_job(str(msg["job_id"]))
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_print_job", str(err))
        return
    await runtime.store.async_save()
    connection.send_result(msg["id"], {"job": job})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/cancel_print_job", vol.Required("job_id"): str})
@websocket_api.async_response
async def ws_cancel_print_job(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Cancel a pending print job (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    _, _, _, prt_mgr = _get_ai_tools(hass, runtime)
    try:
        job = prt_mgr.cancel_job(str(msg["job_id"]))
    except ValueError as err:
        connection.send_error(msg["id"], "not_found", str(err))
        return
    await runtime.store.async_save()
    connection.send_result(msg["id"], {"job": job})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/update_printer_settings", vol.Required("printer_settings"): dict})
@websocket_api.async_response
async def ws_update_printer_settings(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Update printer entity / IPP URI settings (Admin)."""
    if not _require_admin_user(connection, msg["id"]):
        return
    objs = _require_runtime_objects(hass, connection, msg["id"])
    if objs is None:
        return
    runtime, _, _ = objs
    _, _, _, prt_mgr = _get_ai_tools(hass, runtime)
    updated = prt_mgr.update_settings(dict(msg["printer_settings"]))
    await runtime.store.async_save()
    connection.send_result(msg["id"], {"printer_settings": updated})


def async_register_websocket_commands(hass: HomeAssistant) -> None:
    """Register WebSocket commands once per Home Assistant instance."""
    if hass.data.get(_DATA_WS_REGISTERED):
        return
    for cmd in (
        ws_ping,
        ws_get_day,
        ws_get_week,
        ws_get_month,
        ws_get_year,
        ws_convert_date,
        ws_search_good_days,
        ws_list_events,
        ws_save_event,
        ws_delete_event,
        ws_toggle_event,
        ws_list_reminders,
        ws_snooze_reminder,
        ws_complete_reminder,
        ws_get_settings,
        ws_dry_run_notifications,
        ws_update_settings,
        ws_preview_migration,
        ws_apply_migration,
        ws_rollback_migration,
        ws_export_backup,
        ws_restore_backup,
        ws_get_school_view,
        ws_save_school_schedule,
        ws_delete_school_schedule,
        ws_copy_school_week,
        ws_save_school_exception,
        ws_delete_school_exception,
        ws_save_family_member,
        ws_save_extra_class,
        ws_delete_extra_class,
        ws_toggle_extra_class,
        ws_update_study_reminder_settings,
        ws_get_ai_control,
        ws_update_ai_settings,
        ws_cancel_ai_task,
        ws_submit_ocr_timetable,
        ws_list_ocr_timetables,
        ws_delete_ocr_timetable,
        ws_confirm_ocr_timetable,
        ws_get_study_ai_view,
        ws_submit_study_work,
        ws_delete_study_submission,
        ws_get_print_view,
        ws_submit_print_job,
        ws_confirm_print_job,
        ws_cancel_print_job,
        ws_update_printer_settings,
    ):
        websocket_api.async_register_command(hass, cmd)
    hass.data[_DATA_WS_REGISTERED] = True
