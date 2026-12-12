"""The Trợ lý gia đình AI (HA Family AI) integration."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Callable

from .adapters.inbound import MultiChannelInboundRouter
from .adapters.printer import PrinterManager
from .ai.providers import AIProviderManager
from .const import (
    CONF_CACHE_MAX_DAYS,
    CONF_ENABLE_PANEL,
    CONF_SHOW_ALMANAC_DETAILS,
    CONF_SIDEBAR_TITLE,
    CONF_TIMEZONE,
    DEFAULT_CACHE_MAX_DAYS,
    DEFAULT_ENABLE_PANEL,
    DEFAULT_SIDEBAR_TITLE,
    DEFAULT_TIMEZONE,
    PLATFORMS,
)
from .domain.events import EventEngine
from .domain.ocr import TimetableOCREngine
from .domain.query import FamilyQueryEngine
from .domain.school import SchoolEngine
from .domain.study_ai import StudyAIEngine
from .engine.notifications import HANotificationAdapter, NotificationEngine
from .llm_api import async_register_llm_api, async_unregister_llm_api
from .lunar_service import LunarCalendarService

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant


@dataclass(slots=True)
class FamilyAIRuntimeData:
    """Runtime objects attached to a loaded config entry."""

    store: Any
    event_engine: EventEngine
    school_engine: SchoolEngine
    lunar_service: LunarCalendarService
    notification_engine: NotificationEngine
    ai_manager: AIProviderManager | None = None
    ocr_engine: TimetableOCREngine | None = None
    study_ai: StudyAIEngine | None = None
    printer_manager: PrinterManager | None = None
    inbound_router: MultiChannelInboundRouter | None = None
    query_engine: FamilyQueryEngine | None = None
    unsub_scheduler: Callable[[], None] | None = None
    event_listeners: list[Callable[[], None]] = field(default_factory=list)
    hass: Any = None
    entry_id: str | None = None

    def notify_events_changed(self, reason: str = "data_updated") -> None:
        """Notify subscribed entities and HA event bus immediately when data changes."""
        for listener in list(self.event_listeners):
            listener()
        if self.hass is not None and hasattr(self.hass, "bus") and hasattr(self.hass.bus, "async_fire"):
            try:
                self.hass.bus.async_fire("ha_family_ai_data_updated", {"reason": reason})
            except Exception:  # noqa: BLE001
                pass


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Trợ lý gia đình AI from a config entry."""
    from homeassistant.helpers.event import async_track_time_change

    from .panel import async_register_panel
    from .services import async_register_services
    from .store import FamilyAIStore
    from .websocket_api import async_register_websocket_commands

    store = FamilyAIStore(hass)
    await store.async_load()

    merged = {**entry.data, **entry.options}
    timezone_name = str(
        merged.get(CONF_TIMEZONE) or getattr(hass.config, "time_zone", None) or DEFAULT_TIMEZONE
    )
    max_cache_days = int(merged.get(CONF_CACHE_MAX_DAYS, DEFAULT_CACHE_MAX_DAYS))
    show_details = bool(merged.get(CONF_SHOW_ALMANAC_DETAILS, True))

    event_engine = EventEngine(store.data)
    school_engine = SchoolEngine(store.data)
    lunar_service = LunarCalendarService(
        timezone_name=timezone_name,
        max_cache_days=max_cache_days,
        show_almanac_details=show_details,
        event_engine=event_engine,
        school_engine=school_engine,
    )
    adapter = HANotificationAdapter(hass)
    notification_engine = NotificationEngine(
        store.data,
        adapter,
        timezone_name=timezone_name,
    )
    notification_engine.sync_jobs()
    ai_manager = AIProviderManager(store.data, hass)
    ocr_engine = TimetableOCREngine(store.data, ai_manager)
    study_ai = StudyAIEngine(store.data, ai_manager)
    printer_manager = PrinterManager(store.data, hass)
    query_engine = FamilyQueryEngine(
        event_engine=event_engine,
        school_engine=school_engine,
        lunar_service=lunar_service,
        notification_engine=notification_engine,
    )
    inbound_router = MultiChannelInboundRouter(
        hass,
        store,
        ocr_engine=ocr_engine,
        study_ai=study_ai,
        printer_manager=printer_manager,
        notification_engine=notification_engine,
        lunar_service=lunar_service,
        query_engine=query_engine,
        on_data_changed=lambda reason="ocr_import": entry.runtime_data.notify_events_changed(reason),
    )
    inbound_router.async_register()

    async def _async_scheduler_tick(_now: Any) -> None:
        stats = await notification_engine.process_due_jobs()
        if stats["sent"] or stats["failed"] or stats["skipped"]:
            await store.async_save()

    # Check due reminders once per minute locally (0 AI)
    unsub_scheduler = async_track_time_change(hass, _async_scheduler_tick, second=5)

    entry.runtime_data = FamilyAIRuntimeData(
        store=store,
        event_engine=event_engine,
        school_engine=school_engine,
        lunar_service=lunar_service,
        notification_engine=notification_engine,
        ai_manager=ai_manager,
        ocr_engine=ocr_engine,
        study_ai=study_ai,
        printer_manager=printer_manager,
        inbound_router=inbound_router,
        query_engine=query_engine,
        unsub_scheduler=unsub_scheduler,
        hass=hass,
        entry_id=entry.entry_id,
    )

    async_register_websocket_commands(hass)
    async_register_services(hass)
    await async_register_llm_api(hass)

    options = entry.options
    if options.get(CONF_ENABLE_PANEL, DEFAULT_ENABLE_PANEL):
        await async_register_panel(
            hass,
            sidebar_title=str(options.get(CONF_SIDEBAR_TITLE, DEFAULT_SIDEBAR_TITLE)),
        )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    from .panel import async_unregister_panel
    from .services import async_unregister_services

    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        runtime = getattr(entry, "runtime_data", None)
        if runtime is not None:
            if getattr(runtime, "unsub_scheduler", None) is not None:
                runtime.unsub_scheduler()
                runtime.unsub_scheduler = None
            if getattr(runtime, "inbound_router", None) is not None:
                runtime.inbound_router.async_unload()
                runtime.inbound_router = None
            if getattr(runtime, "lunar_service", None) is not None:
                runtime.lunar_service.clear_cache()
            if getattr(runtime, "event_listeners", None) is not None:
                runtime.event_listeners.clear()

        loaded_entries = [
            item
            for item in hass.config_entries.async_entries(entry.domain)
            if item.entry_id != entry.entry_id
        ]
        if not loaded_entries:
            async_unregister_services(hass)
            async_unregister_panel(hass)
            async_unregister_llm_api(hass)
    return unload_ok


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Handle options update by reloading config entry."""
    await hass.config_entries.async_reload(entry.entry_id)
