"""Service registration for HA Family AI."""

from __future__ import annotations

import voluptuous as vol
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv

from .const import (
    ATTR_CONVERSION_TYPE,
    ATTR_DAY,
    ATTR_IS_LEAP_MONTH,
    ATTR_MONTH,
    ATTR_YEAR,
    DOMAIN,
    SERVICE_COMPLETE_REMINDER,
    SERVICE_CONVERT_DATE,
    SERVICE_CREATE_EVENT,
    SERVICE_EXPORT_BACKUP,
    SERVICE_SNOOZE_REMINDER,
)
from .domain.backup import export_store_backup
from .lunar_service import LunarCalendarService

CONVERT_DATE_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_CONVERSION_TYPE): vol.In(["solar_to_lunar", "lunar_to_solar"]),
        vol.Required(ATTR_DAY): vol.All(vol.Coerce(int), vol.Range(min=1, max=31)),
        vol.Required(ATTR_MONTH): vol.All(vol.Coerce(int), vol.Range(min=1, max=12)),
        vol.Required(ATTR_YEAR): vol.All(vol.Coerce(int), vol.Range(min=1800, max=2199)),
        vol.Optional(ATTR_IS_LEAP_MONTH, default=False): cv.boolean,
    }
)

CREATE_EVENT_SCHEMA = vol.Schema(
    {
        vol.Required("title"): str,
        vol.Required("category"): str,
        vol.Optional("calendar_type", default="solar"): vol.In(["solar", "lunar"]),
        vol.Optional("start_date"): str,
        vol.Optional("day"): vol.All(vol.Coerce(int), vol.Range(min=1, max=31)),
        vol.Optional("month"): vol.All(vol.Coerce(int), vol.Range(min=1, max=12)),
        vol.Optional("year"): vol.All(vol.Coerce(int), vol.Range(min=1800, max=2199)),
        vol.Optional("is_leap_month", default=False): cv.boolean,
        vol.Optional("frequency", default="yearly"): vol.In(["none", "daily", "weekly", "monthly", "yearly", "custom"]),
        vol.Optional("description", default=""): str,
    }
)

REMINDER_ACTION_SCHEMA = vol.Schema(
    {
        vol.Required("event_id"): str,
        vol.Required("occurrence_date"): str,
    }
)

SNOOZE_ACTION_SCHEMA = vol.Schema(
    {
        vol.Required("event_id"): str,
        vol.Required("occurrence_date"): str,
        vol.Optional("minutes", default=15): vol.All(vol.Coerce(int), vol.Range(min=1, max=1440)),
    }
)


def _get_active_runtime(hass: HomeAssistant):
    for entry in hass.config_entries.async_entries(DOMAIN):
        runtime = getattr(entry, "runtime_data", None)
        if runtime is not None:
            return runtime
    return None


def _get_active_lunar_service(hass: HomeAssistant) -> LunarCalendarService:
    """Resolve active LunarCalendarService from loaded config entry or fallback default."""
    runtime = _get_active_runtime(hass)
    if runtime is not None and getattr(runtime, "lunar_service", None) is not None:
        return runtime.lunar_service
    return LunarCalendarService(timezone_name=str(hass.config.time_zone or "Asia/Bangkok"))


def async_register_services(hass: HomeAssistant) -> None:
    """Register domain services."""
    if not hass.services.has_service(DOMAIN, SERVICE_CONVERT_DATE):

        async def handle_convert_date(call: ServiceCall) -> ServiceResponse:
            """Handle convert_date service call using local Vietnamese lunar engine."""
            service = _get_active_lunar_service(hass)
            try:
                return service.convert_date(
                    conversion_type=call.data[ATTR_CONVERSION_TYPE],
                    day=call.data[ATTR_DAY],
                    month=call.data[ATTR_MONTH],
                    year=call.data[ATTR_YEAR],
                    is_leap_month=bool(call.data.get(ATTR_IS_LEAP_MONTH, False)),
                )
            except ValueError as err:
                raise ServiceValidationError(str(err)) from err

        hass.services.async_register(
            DOMAIN,
            SERVICE_CONVERT_DATE,
            handle_convert_date,
            schema=CONVERT_DATE_SCHEMA,
            supports_response=SupportsResponse.ONLY,
        )

    if not hass.services.has_service(DOMAIN, SERVICE_CREATE_EVENT):

        async def handle_create_event(call: ServiceCall) -> ServiceResponse:
            runtime = _get_active_runtime(hass)
            if runtime is None:
                raise ServiceValidationError("Integration HA Family AI chưa được tải.")
            cal_type = call.data.get("calendar_type", "solar")
            if cal_type == "lunar":
                date_block = {
                    "all_day": True,
                    "lunar": {
                        "day": call.data.get("day", 1),
                        "month": call.data.get("month", 1),
                        "year": call.data.get("year"),
                        "is_leap_month": bool(call.data.get("is_leap_month", False)),
                    },
                }
            else:
                date_block = {
                    "all_day": True,
                    "start_date": call.data.get("start_date") or runtime.lunar_service.today().isoformat(),
                }
            try:
                created = runtime.event_engine.create_event(
                    {
                        "title": call.data["title"],
                        "category": call.data["category"],
                        "calendar_type": cal_type,
                        "date": date_block,
                        "recurrence": {"frequency": call.data.get("frequency", "yearly")},
                        "description": call.data.get("description", ""),
                    }
                )
                runtime.notification_engine.sync_jobs()
                await runtime.store.async_save()
                runtime.notify_events_changed()
                return {"event": created}
            except ValueError as err:
                raise ServiceValidationError(str(err)) from err

        hass.services.async_register(
            DOMAIN,
            SERVICE_CREATE_EVENT,
            handle_create_event,
            schema=CREATE_EVENT_SCHEMA,
            supports_response=SupportsResponse.OPTIONAL,
        )

    if not hass.services.has_service(DOMAIN, SERVICE_COMPLETE_REMINDER):

        async def handle_complete_reminder(call: ServiceCall) -> None:
            runtime = _get_active_runtime(hass)
            if runtime is None:
                raise ServiceValidationError("Integration HA Family AI chưa được tải.")
            try:
                runtime.notification_engine.complete_reminder(call.data["event_id"], call.data["occurrence_date"])
                await runtime.store.async_save()
                runtime.notify_events_changed()
            except ValueError as err:
                raise ServiceValidationError(str(err)) from err

        hass.services.async_register(
            DOMAIN,
            SERVICE_COMPLETE_REMINDER,
            handle_complete_reminder,
            schema=REMINDER_ACTION_SCHEMA,
        )

    if not hass.services.has_service(DOMAIN, SERVICE_SNOOZE_REMINDER):

        async def handle_snooze_reminder(call: ServiceCall) -> None:
            runtime = _get_active_runtime(hass)
            if runtime is None:
                raise ServiceValidationError("Integration HA Family AI chưa được tải.")
            try:
                runtime.notification_engine.snooze_reminder(
                    call.data["event_id"],
                    call.data["occurrence_date"],
                    minutes=int(call.data.get("minutes", 15)),
                )
                await runtime.store.async_save()
            except ValueError as err:
                raise ServiceValidationError(str(err)) from err

        hass.services.async_register(
            DOMAIN,
            SERVICE_SNOOZE_REMINDER,
            handle_snooze_reminder,
            schema=SNOOZE_ACTION_SCHEMA,
        )

    if not hass.services.has_service(DOMAIN, SERVICE_EXPORT_BACKUP):

        async def handle_export_backup(call: ServiceCall) -> ServiceResponse:
            runtime = _get_active_runtime(hass)
            if runtime is None:
                raise ServiceValidationError("Integration HA Family AI chưa được tải.")
            return export_store_backup(runtime.store.data)

        hass.services.async_register(
            DOMAIN,
            SERVICE_EXPORT_BACKUP,
            handle_export_backup,
            supports_response=SupportsResponse.ONLY,
        )

    if not hass.services.has_service(DOMAIN, "ask_family_ai"):

        async def handle_ask_family_ai(call: ServiceCall) -> ServiceResponse:
            runtime = _get_active_runtime(hass)
            if runtime is None or getattr(runtime, "query_engine", None) is None:
                raise ServiceValidationError("Query Engine chưa sẵn sàng.")
            return runtime.query_engine.answer_question(str(call.data["question"]))

        hass.services.async_register(
            DOMAIN,
            "ask_family_ai",
            handle_ask_family_ai,
            schema=vol.Schema({vol.Required("question"): str}),
            supports_response=SupportsResponse.ONLY,
        )

    if not hass.services.has_service(DOMAIN, "query_schedule"):

        async def handle_query_schedule(call: ServiceCall) -> ServiceResponse:
            runtime = _get_active_runtime(hass)
            if runtime is None or getattr(runtime, "query_engine", None) is None:
                raise ServiceValidationError("Query Engine chưa sẵn sàng.")
            qe = runtime.query_engine
            kind = str(call.data.get("kind", "agenda"))
            stu = str(call.data.get("student", "all"))
            when = str(call.data.get("when", "hôm nay"))
            if kind == "school":
                return qe.get_school_schedule(stu, when)
            if kind == "extra":
                return qe.get_extra_classes(stu, when)
            if kind == "pickup":
                return qe.get_pickup_dropoff("pickup", stu, when)
            if kind == "dropoff":
                return qe.get_pickup_dropoff("dropoff", stu, when)
            if kind == "next_class":
                return qe.get_next_class(stu)
            if kind == "events":
                return qe.get_family_events(when)
            if kind == "reminders":
                return qe.get_reminders(when)
            if kind == "lunar":
                return qe.get_lunar_info(when)
            return qe.get_family_agenda(when)

        hass.services.async_register(
            DOMAIN,
            "query_schedule",
            handle_query_schedule,
            schema=vol.Schema(
                {
                    vol.Optional("kind", default="agenda"): vol.In(
                        ["agenda", "school", "extra", "pickup", "dropoff", "next_class", "events", "reminders", "lunar"]
                    ),
                    vol.Optional("student", default="all"): str,
                    vol.Optional("when", default="hôm nay"): str,
                }
            ),
            supports_response=SupportsResponse.ONLY,
        )


    if not hass.services.has_service(DOMAIN, "dry_run_notifications"):

        async def handle_dry_run_notifications(call: ServiceCall) -> ServiceResponse:
            runtime = _get_active_runtime(hass)
            if runtime is None:
                raise ServiceValidationError("Integration HA Family AI chưa được tải.")
            hours = int(call.data.get("hours_ahead", 24))
            return runtime.notification_engine.dry_run_notifications(hours_ahead=hours)

        hass.services.async_register(
            DOMAIN,
            "dry_run_notifications",
            handle_dry_run_notifications,
            schema=vol.Schema({vol.Optional("hours_ahead", default=24): vol.All(vol.Coerce(int), vol.Range(min=1, max=168))}),
            supports_response=SupportsResponse.ONLY,
        )


def async_unregister_services(hass: HomeAssistant) -> None:
    """Unregister domain services when no config entries remain."""
    for svc in (
        SERVICE_CONVERT_DATE,
        SERVICE_CREATE_EVENT,
        SERVICE_COMPLETE_REMINDER,
        SERVICE_SNOOZE_REMINDER,
        SERVICE_EXPORT_BACKUP,
        "ask_family_ai",
        "query_schedule",
        "dry_run_notifications",
    ):
        if hass.services.has_service(DOMAIN, svc):
            hass.services.async_remove(DOMAIN, svc)
