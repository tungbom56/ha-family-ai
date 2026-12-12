"""Versioned local persistent storage for HA Family AI (Schema V1 -> V2)."""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
import datetime as dt
from typing import Any

from .const import (
    DEFAULT_FAMILY_MEMBERS,
    DEFAULT_FEB_29_POLICY,
    DEFAULT_GRACE_WINDOW_MINUTES,
    DEFAULT_LEAP_MONTH_POLICY,
    DEFAULT_LUNAR_30_POLICY,
    DEFAULT_MAX_RETRY_ATTEMPTS,
    DEFAULT_QUIET_HOURS,
    STORAGE_KEY,
    STORAGE_VERSION,
)

try:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.storage import Store
except ImportError:  # pragma: no cover - allows pure-Python unit testing without HA installed
    HomeAssistant = Any  # type: ignore[misc, assignment]
    Store = None  # type: ignore[assignment]


def _default_preferences() -> dict[str, Any]:
    return {
        "lunar_day_30_policy": DEFAULT_LUNAR_30_POLICY,
        "lunar_leap_month_policy": DEFAULT_LEAP_MONTH_POLICY,
        "feb_29_policy": DEFAULT_FEB_29_POLICY,
    }


def _default_notification_settings() -> dict[str, Any]:
    return {
        "quiet_hours": dict(DEFAULT_QUIET_HOURS),
        "default_notify_targets": [],
        "default_tts_entity": "tts.wyoming_vietnamese",
        "default_media_players": [],
        "default_telegram_chat_ids": [],
        "default_zalo_thread_ids": [],
        "zalo_account": "",
        "fallback_on_speaker_offline": True,
        "grace_window_minutes": DEFAULT_GRACE_WINDOW_MINUTES,
        "max_retry_attempts": DEFAULT_MAX_RETRY_ATTEMPTS,
    }


def _default_study_reminder_settings() -> dict[str, Any]:
    """Default V0.3.3–V0.3.5 study/pickup reminder settings (disabled by default on prod)."""
    return {
        "pickup_dropoff": {
            "enabled": False,
            "dropoff_enabled": True,
            "pickup_enabled": True,
            "minutes_before": 20,
            "notify_targets": [],
            "channels": {"ha_notify": True, "telegram": False, "zalo": False},
        },
        "evening_study": {
            "enabled": False,
            "slots": [
                {"id": "prep_1900", "time": "19:00", "label": "Chuẩn bị bài", "enabled": True},
                {"id": "review_1910", "time": "19:10", "label": "Ôn bài", "enabled": True},
                {"id": "homework_1920", "time": "19:20", "label": "Làm bài tập", "enabled": True},
                {"id": "extra_1930", "time": "19:30", "label": "Kiểm tra bài ngày mai", "enabled": True},
            ],
            "tts_entity": "tts.wyoming_vietnamese",
        },
        "bag_prep": {
            "enabled": False,
            "time": "21:00",
            "label": "Chuẩn bị sách vở theo lịch học ngày mai",
            "tts_entity": "tts.wyoming_vietnamese",
        },
    }


def _default_ai_settings() -> dict[str, Any]:
    return {
        "preferred_provider": "ha_ai_task",
        "gemini_web_url": "http://127.0.0.1:5002/v1",
        "gemini_model": "gemini-2.5-flash",
        "ollama_url": "http://127.0.0.1:11434",
        "ollama_model": "",
        "ha_ai_task_entity": "ai_task.ollama",
        "timeout_seconds": 45,
        "max_retries": 1,
        "max_concurrent": 1,
        "allow_paid_api": False,
        "retention_days": 90,
    }


def _default_printer_settings() -> dict[str, Any]:
    return {
        "printer_entity": "",
        "ipp_uri": "",
        "require_confirm": True,
        "default_copies": 1,
        "max_file_mb": 10,
    }


def migrate_store_dict(raw: dict[str, Any] | None) -> dict[str, Any]:
    """Migrate a V1 (or partial) store payload cleanly into Schema V2."""
    if not isinstance(raw, dict):
        return FamilyAIStoreData().to_dict()

    version = int(raw.get("schema_version", 1))
    prefs = _default_preferences()
    prefs.update(dict(raw.get("preferences") or {}))

    notif_cfg = _default_notification_settings()
    raw_notif = dict(raw.get("notification_settings") or {})
    if isinstance(raw_notif.get("quiet_hours"), dict):
        qh = dict(DEFAULT_QUIET_HOURS)
        qh.update(raw_notif.pop("quiet_hours"))
        notif_cfg["quiet_hours"] = qh
    notif_cfg.update(raw_notif)

    raw_members = list(raw.get("family_members") or [])
    if not raw_members:
        members = copy.deepcopy(DEFAULT_FAMILY_MEMBERS)
    else:
        defaults_by_id = {str(m["id"]): dict(m) for m in DEFAULT_FAMILY_MEMBERS}
        members = []
        for item in raw_members:
            if not isinstance(item, dict) or not item.get("id"):
                continue
            mid = str(item["id"])
            base = dict(defaults_by_id.get(mid, {
                "id": mid,
                "name": str(item.get("name", mid)),
                "role": str(item.get("role", "member")),
                "grade": "",
                "school": "",
                "color": "#2563EB",
                "avatar": str(item.get("name", mid))[:2].upper(),
                "speaker_entity": None,
                "notify_target": None,
                "enabled": True,
            }))
            merged_m = {**base, **item}
            members.append(merged_m)

    # Migrate any V1 event dictionaries safely into V2 if needed
    raw_events = list(raw.get("events") or [])
    migrated_events: list[dict[str, Any]] = []
    if raw_events:
        from .domain.events import normalize_event_payload

        for ev in raw_events:
            if isinstance(ev, dict) and int(ev.get("schema_version", 1)) >= 2:
                migrated_events.append(ev)
            elif isinstance(ev, dict) and ev.get("title"):
                try:
                    migrated_events.append(normalize_event_payload(ev, default_policies=prefs))
                except ValueError:
                    # Keep malformed legacy record untouched rather than crashing startup
                    migrated_events.append(ev)

    mig_state = dict(raw.get("migration_state") or {})
    mig_state.setdefault("am_lich_viet_nam", {"last_preview_at": None, "imported_entry_ids": []})

    study_cfg = _default_study_reminder_settings()
    raw_study = dict(raw.get("study_reminder_settings") or {})
    for k in ("pickup_dropoff", "evening_study", "bag_prep"):
        if isinstance(raw_study.get(k), dict):
            study_cfg[k] = {**study_cfg[k], **raw_study[k]}

    ai_cfg = _default_ai_settings()
    ai_cfg.update(dict(raw.get("ai_settings") or {}))
    ai_cfg["allow_paid_api"] = False

    pr_cfg = _default_printer_settings()
    pr_cfg.update(dict(raw.get("printer_settings") or {}))

    return {
        "schema_version": STORAGE_VERSION,
        "migrated_from_version": version if version < STORAGE_VERSION else None,
        "preferences": prefs,
        "family_members": members,
        "events": migrated_events,
        "reminders": list(raw.get("reminders") or []),
        "students": list(raw.get("students") or []),
        "school_schedules": list(raw.get("school_schedules") or []),
        "school_exceptions": list(raw.get("school_exceptions") or []),
        "extra_classes": list(raw.get("extra_classes") or []),
        "study_reminder_settings": study_cfg,
        "notification_settings": notif_cfg,
        "notification_jobs": list(raw.get("notification_jobs") or []),
        "notification_history": list(raw.get("notification_history") or [])[-500:],
        "fired_keys": dict(raw.get("fired_keys") or {}),
        "migration_state": mig_state,
        "activity_log": list(raw.get("activity_log") or [])[-300:],
        "ai_settings": ai_cfg,
        "ai_queue": list(raw.get("ai_queue") or [])[-100:],
        "ai_history": list(raw.get("ai_history") or [])[-100:],
        "ocr_timetables": list(raw.get("ocr_timetables") or [])[-50:],
        "study_submissions": list(raw.get("study_submissions") or [])[-200:],
        "printer_settings": pr_cfg,
        "print_jobs": list(raw.get("print_jobs") or [])[-100:],
    }


@dataclass(slots=True)
class FamilyAIStoreData:
    """In-memory representation of Schema V2 persistent store."""

    schema_version: int = STORAGE_VERSION
    migrated_from_version: int | None = None
    preferences: dict[str, Any] = field(default_factory=_default_preferences)
    family_members: list[dict[str, Any]] = field(default_factory=lambda: copy.deepcopy(DEFAULT_FAMILY_MEMBERS))
    events: list[dict[str, Any]] = field(default_factory=list)
    reminders: list[dict[str, Any]] = field(default_factory=list)
    students: list[dict[str, Any]] = field(default_factory=list)
    school_schedules: list[dict[str, Any]] = field(default_factory=list)
    school_exceptions: list[dict[str, Any]] = field(default_factory=list)
    extra_classes: list[dict[str, Any]] = field(default_factory=list)
    study_reminder_settings: dict[str, Any] = field(default_factory=_default_study_reminder_settings)
    notification_settings: dict[str, Any] = field(default_factory=_default_notification_settings)
    notification_jobs: list[dict[str, Any]] = field(default_factory=list)
    notification_history: list[dict[str, Any]] = field(default_factory=list)
    fired_keys: dict[str, str] = field(default_factory=dict)
    migration_state: dict[str, Any] = field(
        default_factory=lambda: {"am_lich_viet_nam": {"last_preview_at": None, "imported_entry_ids": []}}
    )
    activity_log: list[dict[str, Any]] = field(default_factory=list)
    ai_settings: dict[str, Any] = field(default_factory=_default_ai_settings)
    ai_queue: list[dict[str, Any]] = field(default_factory=list)
    ai_history: list[dict[str, Any]] = field(default_factory=list)
    ocr_timetables: list[dict[str, Any]] = field(default_factory=list)
    study_submissions: list[dict[str, Any]] = field(default_factory=list)
    printer_settings: dict[str, Any] = field(default_factory=_default_printer_settings)
    print_jobs: list[dict[str, Any]] = field(default_factory=list)

    def prune_retention(self, *, now: dt.datetime | None = None) -> None:
        """Keep fired_keys, notification_history, and activity_log strictly bounded."""
        ref = now or dt.datetime.now(dt.timezone(dt.timedelta(hours=7)))
        cutoff = ref - dt.timedelta(days=90)
        kept: dict[str, str] = {}
        for k, ts_str in self.fired_keys.items():
            try:
                parsed = dt.datetime.fromisoformat(str(ts_str))
                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=ref.tzinfo)
                if parsed >= cutoff:
                    kept[k] = str(ts_str)
            except ValueError:
                kept[k] = str(ts_str)
        if len(kept) > 2000:
            # Keep newest 2000 keys
            items = sorted(kept.items(), key=lambda kv: kv[1])[-2000:]
            kept = dict(items)
        self.fired_keys = kept
        if len(self.notification_history) > 500:
            self.notification_history = self.notification_history[-500:]
        if len(self.activity_log) > 300:
            self.activity_log = self.activity_log[-300:]
        if len(self.ai_queue) > 100:
            self.ai_queue = self.ai_queue[-100:]
        if len(self.ai_history) > 100:
            self.ai_history = self.ai_history[-100:]
        if len(self.ocr_timetables) > 50:
            self.ocr_timetables = self.ocr_timetables[-50:]
        if len(self.study_submissions) > 200:
            self.study_submissions = self.study_submissions[-200:]
        if len(self.print_jobs) > 100:
            self.print_jobs = self.print_jobs[-100:]

    def add_activity(self, action: str, detail: str) -> None:
        """Append bounded activity log entry."""
        ts = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat(timespec="seconds")
        self.activity_log.append({"timestamp": ts, "action": action, "detail": detail})
        if len(self.activity_log) > 300:
            self.activity_log = self.activity_log[-300:]
        if len(self.ai_queue) > 100:
            self.ai_queue = self.ai_queue[-100:]
        if len(self.ai_history) > 100:
            self.ai_history = self.ai_history[-100:]
        if len(self.ocr_timetables) > 50:
            self.ocr_timetables = self.ocr_timetables[-50:]
        if len(self.study_submissions) > 200:
            self.study_submissions = self.study_submissions[-200:]
        if len(self.print_jobs) > 100:
            self.print_jobs = self.print_jobs[-100:]

    def to_dict(self) -> dict[str, Any]:
        """Serialize store data to JSON-safe dictionary."""
        return {
            "schema_version": self.schema_version,
            "migrated_from_version": self.migrated_from_version,
            "preferences": copy.deepcopy(self.preferences),
            "family_members": copy.deepcopy(self.family_members),
            "events": copy.deepcopy(self.events),
            "reminders": copy.deepcopy(self.reminders),
            "students": copy.deepcopy(self.students),
            "school_schedules": copy.deepcopy(self.school_schedules),
            "school_exceptions": copy.deepcopy(self.school_exceptions),
            "extra_classes": copy.deepcopy(self.extra_classes),
            "study_reminder_settings": copy.deepcopy(self.study_reminder_settings),
            "notification_settings": copy.deepcopy(self.notification_settings),
            "notification_jobs": copy.deepcopy(self.notification_jobs),
            "notification_history": copy.deepcopy(self.notification_history[-500:]),
            "fired_keys": dict(self.fired_keys),
            "migration_state": copy.deepcopy(self.migration_state),
            "activity_log": copy.deepcopy(self.activity_log[-300:]),
            "ai_settings": copy.deepcopy(self.ai_settings),
            "ai_queue": copy.deepcopy(self.ai_queue[-100:]),
            "ai_history": copy.deepcopy(self.ai_history[-100:]),
            "ocr_timetables": copy.deepcopy(self.ocr_timetables[-50:]),
            "study_submissions": copy.deepcopy(self.study_submissions[-200:]),
            "printer_settings": copy.deepcopy(self.printer_settings),
            "print_jobs": copy.deepcopy(self.print_jobs[-100:]),
        }

    @classmethod
    def from_dict(cls, raw: dict[str, Any] | None) -> FamilyAIStoreData:
        """Deserialize and migrate raw stored data into Schema V2."""
        if not isinstance(raw, dict):
            return cls()
        migrated = migrate_store_dict(raw)
        return cls(
            schema_version=int(migrated.get("schema_version", STORAGE_VERSION)),
            migrated_from_version=migrated.get("migrated_from_version"),
            preferences=migrated["preferences"],
            family_members=migrated["family_members"],
            events=migrated["events"],
            reminders=migrated["reminders"],
            students=migrated["students"],
            school_schedules=migrated["school_schedules"],
            school_exceptions=migrated["school_exceptions"],
            extra_classes=migrated["extra_classes"],
            study_reminder_settings=migrated["study_reminder_settings"],
            notification_settings=migrated["notification_settings"],
            notification_jobs=migrated["notification_jobs"],
            notification_history=migrated["notification_history"],
            fired_keys=migrated["fired_keys"],
            migration_state=migrated["migration_state"],
            activity_log=migrated["activity_log"],
            ai_settings=migrated["ai_settings"],
            ai_queue=migrated["ai_queue"],
            ai_history=migrated["ai_history"],
            ocr_timetables=migrated["ocr_timetables"],
            study_submissions=migrated["study_submissions"],
            printer_settings=migrated["printer_settings"],
            print_jobs=migrated["print_jobs"],
        )


if Store is not None:

    class _VersionedStore(Store):  # type: ignore[misc, type-arg]
        """Home Assistant Store subclass handling automatic V1 -> V2 migration."""

        async def _async_migrate_func(
            self,
            old_major_version: int,
            old_minor_version: int,
            old_data: dict[str, Any],
        ) -> dict[str, Any]:
            return migrate_store_dict(old_data)

else:  # pragma: no cover
    _VersionedStore = None


class FamilyAIStore:
    """Wrapper around Home Assistant Store with V1->V2 migration and bounded pruning."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Initialize the persistent store manager."""
        if _VersionedStore is None:
            raise RuntimeError("Home Assistant storage helper is unavailable")
        self._store = _VersionedStore(
            hass,
            STORAGE_VERSION,
            STORAGE_KEY,
        )
        self._data = FamilyAIStoreData()

    @property
    def data(self) -> FamilyAIStoreData:
        """Return currently loaded data."""
        return self._data

    async def async_load(self) -> FamilyAIStoreData:
        """Load persisted JSON data or initialize defaults."""
        raw = await self._store.async_load()
        self._data = FamilyAIStoreData.from_dict(raw)
        if raw is None or self._data.migrated_from_version is not None:
            await self.async_save()
        return self._data

    async def async_save(self) -> None:
        """Persist current store state atomically via HA Store."""
        self._data.prune_retention()
        await self._store.async_save(self._data.to_dict())
