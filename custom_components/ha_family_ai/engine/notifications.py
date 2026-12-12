"""Local Reminder Scheduler & Multi-Channel Notification Engine (0 AI).

Note on external idempotency:
    External services (Telegram Bot API, Zalo Bot, HA Push Notify) do not support
    client-supplied idempotency keys. Duplicate suppression is enforced locally via
    persistent `fired_keys` in Schema V2 Store across HA restarts and reloads; in the
    rare edge case of a network timeout occurring *after* a remote gateway accepted a
    request, a bounded retry cannot be deduplicated by the remote gateway itself.
"""

from __future__ import annotations

import copy
import datetime as dt
import re
from typing import Any, Awaitable, Callable
import uuid

from ..const import (
    DEFAULT_GRACE_WINDOW_MINUTES,
    DEFAULT_MAX_RETRY_ATTEMPTS,
    DEFAULT_QUIET_HOURS,
    DEFAULT_TIMEZONE,
)
from ..domain.events import generate_occurrences
from ..domain.school import SchoolEngine
from ..lunar_service import _resolve_tzinfo

VALID_STATES = {"pending", "sending", "sent", "failed", "skipped"}
_HHMM_RE = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")

IDEMPOTENCY_LIMITATION_NOTE = (
    "Chống trùng cục bộ qua fired_keys bền vững khi restart/reload. "
    "Lưu ý giới hạn: Telegram/Zalo/Mobile Push ngoài HA không hỗ trợ idempotency key phía server nếu timeout sau khi gửi."
)


def _parse_hhmm(value: str, fallback: tuple[int, int]) -> dt.time:
    m = _HHMM_RE.match(str(value or "").strip())
    if not m:
        return dt.time(fallback[0], fallback[1])
    return dt.time(int(m.group(1)), int(m.group(2)))


def is_in_quiet_hours(now: dt.datetime, quiet_hours: dict[str, Any] | None) -> bool:
    """Return True if local wall-clock time falls within configured quiet hours."""
    cfg = quiet_hours or DEFAULT_QUIET_HOURS
    if not bool(cfg.get("enabled", True)):
        return False
    start_t = _parse_hhmm(str(cfg.get("start", "22:00")), (22, 0))
    end_t = _parse_hhmm(str(cfg.get("end", "07:00")), (7, 0))
    cur_t = now.timetz().replace(tzinfo=None)
    if start_t == end_t:
        return False
    if start_t < end_t:
        return start_t <= cur_t < end_t
    # Wraps midnight (e.g., 22:00 .. 07:00)
    return cur_t >= start_t or cur_t < end_t


def format_reminder_text(occ: dict[str, Any], offset_days: int, *, late_recovery: bool = False) -> str:
    """Format Vietnamese notification message deterministically using stored event data (0 AI)."""
    if offset_days == 0:
        when_label = "Hôm nay"
    elif offset_days == 1:
        when_label = "Ngày mai"
    elif offset_days > 1:
        when_label = f"Còn {offset_days} ngày"
    else:
        when_label = "Nhắc lại"

    date_part = f"Dương {occ['start_date'][8:10]}/{occ['start_date'][5:7]}/{occ['start_date'][:4]}"
    if occ.get("calendar_type") == "lunar":
        date_part += f" (Âm {occ['lunar_display']} - {occ['origin_year_label']})"
    else:
        date_part += f" (Âm {occ['lunar_display']})"

    prefix = "[Nhắc bù sau khởi động lại] " if late_recovery else ""
    time_part = f" lúc {occ['start_time']}" if occ.get("start_time") else ""
    desc = f"\nGhi chú: {occ['description']}" if occ.get("description") else ""
    return f"{prefix}🔔 {when_label}: {occ['title']}{time_part}\n📅 {date_part}{desc}"


def format_tts_speech(occ: dict[str, Any], offset_days: int) -> str:
    """Format clean Vietnamese speech sentence for Wyoming TTS (no emoji/markdown)."""
    if offset_days == 0:
        lead = "Hôm nay là"
    elif offset_days == 1:
        lead = "Ngày mai là"
    elif offset_days > 1:
        lead = f"Còn {offset_days} ngày nữa là"
    else:
        lead = "Nhắc lại sự kiện"
    return f"Thông báo gia đình. {lead} {occ['title']}."


class HANotificationAdapter:
    """Live or mockable HA service adapter for Notify, Wyoming TTS, Telegram, and Zalo."""

    def __init__(self, hass: Any) -> None:
        self._hass = hass

    def get_entity_state(self, entity_id: str) -> str | None:
        states = getattr(self._hass, "states", None)
        if states is None or not hasattr(states, "get"):
            return None
        st = states.get(entity_id)
        return getattr(st, "state", None) if st is not None else None

    def has_service(self, domain: str, service: str) -> bool:
        svcs = getattr(self._hass, "services", None)
        if svcs is None or not hasattr(svcs, "has_service"):
            return False
        return bool(svcs.has_service(domain, service))

    def list_mobile_notify_services(self) -> list[str]:
        svcs = getattr(self._hass, "services", None)
        if svcs is None or not hasattr(svcs, "async_services"):
            return []
        try:
            notify_map = svcs.async_services().get("notify") or {}
            return sorted(f"notify.{name}" for name in notify_map if str(name).startswith("mobile_app_"))
        except Exception:  # noqa: BLE001
            return []

    def list_media_players(self) -> list[dict[str, Any]]:
        states = getattr(self._hass, "states", None)
        if states is None or not hasattr(states, "async_all"):
            return []
        out: list[dict[str, Any]] = []
        try:
            for st in states.async_all():
                eid = str(getattr(st, "entity_id", "") or "")
                if eid.startswith("media_player."):
                    val = str(getattr(st, "state", "unknown") or "unknown")
                    out.append({"entity_id": eid, "state": val, "online": val not in ("unavailable", "unknown")})
        except Exception:  # noqa: BLE001
            pass
        return out

    def fire_trigger(self, payload: dict[str, Any]) -> None:
        bus = getattr(self._hass, "bus", None)
        if bus is not None and hasattr(bus, "async_fire"):
            try:
                bus.async_fire("ha_family_ai_trigger", payload)
            except Exception:  # noqa: BLE001
                pass

    async def call_service(self, domain: str, service: str, data: dict[str, Any]) -> None:
        svcs = getattr(self._hass, "services", None)
        if svcs is None or not hasattr(svcs, "async_call"):
            raise RuntimeError("Home Assistant services runtime unavailable.")
        await svcs.async_call(domain, service, data, blocking=True)

    async def send_ha_notify(self, target: str, title: str, message: str) -> tuple[bool, str, str | None]:
        if target == "notify.persistent_notification":
            await self.call_service("notify", "persistent_notification", {"title": title, "message": message})
            return True, "sent", None
        svc_name = target.split(".", 1)[1] if target.startswith("notify.") else target
        if not svc_name:
            return False, "skipped", "Thiếu tên service notify hợp lệ."
        if hasattr(self._hass, "services") and self.has_service("notify", svc_name):
            await self.call_service("notify", svc_name, {"title": title, "message": message})
            return True, "sent", None
        if target.startswith("notify.") and not self.has_service("notify", svc_name):
            return False, "failed", f"Service notify.{svc_name} chưa sẵn sàng."
        return False, "failed", f"Không tìm thấy target notify {target}."

    async def send_tts(
        self,
        tts_entity: str,
        media_player: str,
        speech: str,
    ) -> tuple[bool, str, str | None]:
        player_state = self.get_entity_state(media_player)
        if player_state in ("unavailable", "unknown", None):
            return False, "skipped", f"Loa {media_player} đang {player_state or 'không tồn tại'}."
        if not self.has_service("tts", "speak"):
            return False, "failed", "Service tts.speak không tồn tại."
        await self.call_service(
            "tts",
            "speak",
            {
                "entity_id": tts_entity or "tts.wyoming_vietnamese",
                "media_player_entity_id": media_player,
                "message": speech,
            },
        )
        return True, "sent", None

    async def send_telegram(self, chat_id: str, message: str) -> tuple[bool, str, str | None]:
        if not chat_id:
            return False, "skipped", "Chưa cấu hình Telegram chat_id."
        if not self.has_service("telegram_bot", "send_message"):
            return False, "failed", "Service telegram_bot.send_message không sẵn sàng."
        await self.call_service(
            "telegram_bot",
            "send_message",
            {"chat_id": chat_id, "message": message, "parse_mode": "plain_text"},
        )
        return True, "sent", None

    async def send_zalo(
        self,
        thread_id: str,
        message: str,
        *,
        account_selection: str = "",
        thread_type: str = "1",
    ) -> tuple[bool, str, str | None]:
        login_state = self.get_entity_state("binary_sensor.zalo_bot_zalo_login")
        if login_state != "on":
            return False, "skipped", f"Zalo Bot chưa đăng nhập (binary_sensor.zalo_bot_zalo_login={login_state})."
        if not thread_id:
            return False, "skipped", "Chưa cấu hình Zalo thread_id."
        if not self.has_service("zalo_bot", "send_message"):
            return False, "failed", "Service zalo_bot.send_message không sẵn sàng."
        payload: dict[str, Any] = {
            "type": thread_type,
            "thread_id": thread_id,
            "message": message,
        }
        if account_selection:
            payload["account_selection"] = account_selection
        await self.call_service("zalo_bot", "send_message", payload)
        return True, "sent", None


class NotificationEngine:
    """Manages local reminder jobs, dedup, quiet hours, restart recovery, snooze & complete."""

    def __init__(
        self,
        store_data: Any,
        adapter: HANotificationAdapter,
        *,
        timezone_name: str = DEFAULT_TIMEZONE,
        now_provider: Callable[[], dt.datetime] | None = None,
    ) -> None:
        self._data = store_data
        self._adapter = adapter
        self._timezone_name = timezone_name
        self._tz = _resolve_tzinfo(timezone_name)
        self._now_provider = now_provider or (lambda: dt.datetime.now(self._tz))

    def now(self) -> dt.datetime:
        cur = self._now_provider()
        if cur.tzinfo is None:
            return cur.replace(tzinfo=self._tz)
        return cur

    def _settings(self) -> dict[str, Any]:
        return self._data.notification_settings or {}

    def sync_jobs(self, *, horizon_days: int = 35) -> list[dict[str, Any]]:
        """Rebuild future pending jobs while preserving snoozed/failed retry jobs and dedup."""
        cur_dt = self.now()
        today = cur_dt.date()
        end_day = today + dt.timedelta(days=horizon_days)
        settings = self._settings()
        fired_keys = self._data.fired_keys

        # Keep existing pending retry or snooze jobs that still belong to active events/classes
        active_event_ids = {
            ev["id"] for ev in self._data.events if ev.get("status", {}).get("enabled", True)
        }
        active_extra_ids = {
            ex["id"] for ex in getattr(self._data, "extra_classes", []) if ex.get("enabled", True)
        }
        preserved: dict[str, dict[str, Any]] = {}
        for job in self._data.notification_jobs:
            eid = str(job.get("event_id") or "")
            if eid not in active_event_ids and eid not in active_extra_ids and not eid.startswith("study_"):
                continue
            if job.get("state") in ("pending", "failed") and (
                job.get("is_snooze") or int(job.get("retry_count", 0)) > 0
            ):
                preserved[job["dedup_key"]] = job

        built: dict[str, dict[str, Any]] = dict(preserved)

        for ev in self._data.events:
            if not ev.get("status", {}).get("enabled", True):
                continue
            rem = ev.get("reminders") or {}
            if not rem.get("enabled", True):
                continue
            completed_map = (ev.get("status") or {}).get("completed_occurrences") or {}
            ch_cfg = rem.get("channels") or {}
            notify_targets = list(ch_cfg.get("ha_notify") or settings.get("default_notify_targets") or [])
            tts_cfg = ch_cfg.get("tts") or {}
            tts_enabled = bool(tts_cfg.get("enabled", False))
            tts_players = list(tts_cfg.get("media_players") or settings.get("default_media_players") or [])
            tts_entity = str(tts_cfg.get("tts_entity") or settings.get("default_tts_entity") or "tts.wyoming_vietnamese")
            tts_fallback = bool(tts_cfg.get("fallback_to_notify", settings.get("fallback_on_speaker_offline", True)))

            tg_cfg = ch_cfg.get("telegram") or {}
            tg_enabled = bool(tg_cfg.get("enabled", False))
            tg_targets = list(tg_cfg.get("target_ids") or settings.get("default_telegram_chat_ids") or [])

            zl_cfg = ch_cfg.get("zalo") or {}
            zl_enabled = bool(zl_cfg.get("enabled", False))
            zl_targets = list(zl_cfg.get("target_ids") or settings.get("default_zalo_thread_ids") or [])

            notify_t = _parse_hhmm(rem.get("notify_time", "09:00"), (9, 0))
            tts_t = _parse_hhmm(rem.get("tts_time", "19:00"), (19, 0))
            offsets_days = list(rem.get("offsets_days") or [])
            custom_offsets = list(rem.get("custom_offsets") or [])

            occurrences = generate_occurrences(ev, today, end_day)
            for occ in occurrences:
                occ_date_str = occ["occurrence_date"]
                if occ_date_str in completed_map:
                    continue
                occ_start_d = dt.date.fromisoformat(occ["start_date"])

                # Build schedule points: (offset_tag, offset_days_for_msg, notify_dt, tts_dt)
                points: list[tuple[str, int, dt.datetime, dt.datetime]] = []
                for od in offsets_days:
                    trigger_d = occ_start_d - dt.timedelta(days=int(od))
                    points.append(
                        (
                            f"d{int(od)}",
                            int(od),
                            dt.datetime.combine(trigger_d, notify_t, tzinfo=self._tz),
                            dt.datetime.combine(trigger_d, tts_t, tzinfo=self._tz),
                        )
                    )
                for co in custom_offsets:
                    val = int(co.get("value", 0))
                    unit = str(co.get("unit", "minutes"))
                    base_time = _parse_hhmm(occ.get("start_time") or rem.get("notify_time", "09:00"), (9, 0))
                    base_dt = dt.datetime.combine(occ_start_d, base_time, tzinfo=self._tz)
                    if unit == "days":
                        delta = dt.timedelta(days=val)
                        eff_days = val
                    elif unit == "hours":
                        delta = dt.timedelta(hours=val)
                        eff_days = 0
                    else:
                        delta = dt.timedelta(minutes=val)
                        eff_days = 0
                    fire_dt = base_dt - delta
                    points.append((f"c_{val}{unit[0]}", eff_days, fire_dt, fire_dt))

                for off_tag, off_days, text_dt, speech_dt in points:
                    channel_specs: list[tuple[str, str, dt.datetime, dict[str, Any]]] = []
                    for tgt in notify_targets:
                        channel_specs.append(("ha_notify", tgt, text_dt, {}))
                    if tg_enabled:
                        for cid in tg_targets:
                            channel_specs.append(("telegram", cid, text_dt, {}))
                    if zl_enabled:
                        for tid in zl_targets:
                            channel_specs.append(("zalo", tid, text_dt, {}))
                    if tts_enabled:
                        for pid in tts_players:
                            channel_specs.append(
                                (
                                    "tts",
                                    pid,
                                    speech_dt,
                                    {
                                        "tts_entity": tts_entity,
                                        "fallback_to_notify": tts_fallback,
                                        "fallback_targets": notify_targets or ["notify.persistent_notification"],
                                        "fallback_telegram": tg_targets if tg_enabled else [],
                                    },
                                )
                            )

                    for channel, target, fire_dt, extra in channel_specs:
                        if fire_dt.date() > end_day:
                            continue
                        dedup_key = f"{ev['id']}:{occ_date_str}:{off_tag}:{channel}:{target}"
                        if dedup_key in fired_keys:
                            continue
                        if dedup_key in built:
                            continue
                        built[dedup_key] = {
                            "job_id": f"job_{uuid.uuid4().hex[:10]}",
                            "dedup_key": dedup_key,
                            "event_id": ev["id"],
                            "event_title": occ["title"],
                            "occurrence_date": occ_date_str,
                            "offset_tag": off_tag,
                            "offset_days": off_days,
                            "channel": channel,
                            "target": target,
                            "scheduled_at": fire_dt.isoformat(timespec="seconds"),
                            "state": "pending",
                            "retry_count": 0,
                            "is_snooze": False,
                            "occurrence_snapshot": occ,
                            "extra": extra,
                        }

        self._sync_study_and_pickup_jobs(built, today=today, settings=settings, fired_keys=fired_keys)
        self._data.notification_jobs = sorted(built.values(), key=lambda j: (j["scheduled_at"], j["dedup_key"]))
        return self._data.notification_jobs

    def _sync_study_and_pickup_jobs(
        self,
        built: dict[str, dict[str, Any]],
        *,
        today: dt.date,
        settings: dict[str, Any],
        fired_keys: dict[str, str],
    ) -> None:
        """Build V0.3.3 pickup/dropoff and V0.3.4/V0.3.5 per-room study/bag-prep jobs (0 AI)."""
        study_cfg = getattr(self._data, "study_reminder_settings", None) or {}
        school_eng = SchoolEngine(self._data)
        students = school_eng.list_students(include_disabled=False)

        # V0.3.3 — Extra-class pickup & dropoff (default 20 min before start/end)
        pd_cfg = study_cfg.get("pickup_dropoff") or {}
        if pd_cfg.get("enabled", False):
            end_pd = today + dt.timedelta(days=14)
            extra_occ = school_eng.get_extra_occurrences_in_range(today, end_pd, student_id="all")
            parent_targets = [
                str(m["notify_target"]).strip()
                for m in getattr(self._data, "family_members", [])
                if m.get("enabled", True)
                and m.get("notify_target")
                and (
                    m.get("pickup_dropoff_recipient") is True
                    or (m.get("role") == "parent" and m.get("pickup_dropoff_recipient") is not False)
                )
            ]
            member_tg_targets = [
                str(m["telegram_chat_id"]).strip()
                for m in getattr(self._data, "family_members", [])
                if m.get("enabled", True)
                and m.get("telegram_chat_id")
                and (
                    m.get("pickup_dropoff_recipient") is True
                    or (m.get("role") == "parent" and m.get("pickup_dropoff_recipient") is not False)
                )
            ]
            member_zl_targets = [
                str(m["zalo_thread_id"]).strip()
                for m in getattr(self._data, "family_members", [])
                if m.get("enabled", True)
                and m.get("zalo_thread_id")
                and (
                    m.get("pickup_dropoff_recipient") is True
                    or (m.get("role") == "parent" and m.get("pickup_dropoff_recipient") is not False)
                )
            ]
            pd_notify = list(pd_cfg.get("notify_targets") or parent_targets or settings.get("default_notify_targets") or [])
            pd_channels = pd_cfg.get("channels") or {}
            use_ha = bool(pd_channels.get("ha_notify", True))
            use_tg = bool(pd_channels.get("telegram", False))
            use_zl = bool(pd_channels.get("zalo", False))
            tg_targets = list(dict.fromkeys(list(settings.get("default_telegram_chat_ids") or []) + member_tg_targets))
            zl_targets = list(dict.fromkeys(list(settings.get("default_zalo_thread_ids") or []) + member_zl_targets))

            for d_iso, items in extra_occ.items():
                occ_date = dt.date.fromisoformat(d_iso)
                for item in items:
                    ov = item.get("pickup_dropoff_override") or {}
                    mins_before = max(5, min(120, int(ov.get("minutes_before", pd_cfg.get("minutes_before", 20)))))
                    do_drop = bool(ov.get("dropoff_enabled", pd_cfg.get("dropoff_enabled", True))) and bool(item.get("start_time"))
                    do_pick = bool(ov.get("pickup_enabled", pd_cfg.get("pickup_enabled", True))) and bool(item.get("end_time"))
                    if not do_drop and not do_pick:
                        continue
                    st_t = _parse_hhmm(item.get("start_time") or "07:00", (7, 0))
                    et_t = _parse_hhmm(item.get("end_time") or "09:00", (9, 0))
                    teacher_note = f" · GV: {item['teacher']}" if item.get("teacher") else ""
                    addr_note = f" · Đ/c: {item['address']}" if item.get("address") else ""

                    specs: list[tuple[str, dt.datetime, str, str]] = []
                    if do_drop:
                        fire_drop = dt.datetime.combine(occ_date, st_t, tzinfo=self._tz) - dt.timedelta(minutes=mins_before)
                        msg_drop = (
                            f"Nhắc đưa {item['student_name']} đi học thêm {item['subject']} "
                            f"lúc {item['start_time']}–{item['end_time']}{teacher_note}{addr_note}."
                        )
                        specs.append(("dropoff", fire_drop, f"Đưa {item['student_name']} đi {item['subject']}", msg_drop))
                    if do_pick:
                        fire_pick = dt.datetime.combine(occ_date, et_t, tzinfo=self._tz) - dt.timedelta(minutes=mins_before)
                        msg_pick = (
                            f"Nhắc đón {item['student_name']} tan học thêm {item['subject']} "
                            f"lúc {item['end_time']}{teacher_note}{addr_note}."
                        )
                        specs.append(("pickup", fire_pick, f"Đón {item['student_name']} ({item['subject']})", msg_pick))

                    for tag, fire_dt, title_lbl, text_msg in specs:
                        chan_list: list[tuple[str, str]] = []
                        if use_ha:
                            for tgt in pd_notify:
                                chan_list.append(("ha_notify", tgt))
                        if use_tg:
                            for cid in tg_targets:
                                chan_list.append(("telegram", cid))
                        if use_zl:
                            for tid in zl_targets:
                                chan_list.append(("zalo", tid))
                        for channel, target in chan_list:
                            dkey = f"extra:{item['id']}:{d_iso}:{tag}:{channel}:{target}"
                            if dkey in fired_keys or dkey in built:
                                continue
                            built[dkey] = {
                                "job_id": f"job_{uuid.uuid4().hex[:10]}",
                                "dedup_key": dkey,
                                "event_id": item["id"],
                                "event_title": title_lbl,
                                "occurrence_date": d_iso,
                                "offset_tag": tag,
                                "offset_days": 0,
                                "channel": channel,
                                "target": target,
                                "scheduled_at": fire_dt.isoformat(timespec="seconds"),
                                "state": "pending",
                                "retry_count": 0,
                                "is_snooze": False,
                                "occurrence_snapshot": {
                                    "title": title_lbl,
                                    "start_date": d_iso,
                                    "custom_message": text_msg,
                                    "custom_speech": text_msg,
                                },
                                "extra": {"student_id": item["student_id"]},
                            }

        # V0.3.4 & V0.3.5 — Evening study (19:00..19:30) & bag prep (21:00) on each student's own room speaker
        ev_cfg = study_cfg.get("evening_study") or {}
        bag_cfg = study_cfg.get("bag_prep") or {}
        if not ev_cfg.get("enabled", False) and not bag_cfg.get("enabled", False):
            return

        for offset_d in (0, 1):
            cur_d = today + dt.timedelta(days=offset_d)
            tomorrow_d = cur_d + dt.timedelta(days=1)
            cur_iso = cur_d.isoformat()
            tmr_iso = tomorrow_d.isoformat()

            for stu in students:
                sid = str(stu["id"])
                speaker = str(stu.get("speaker_entity") or "").strip()
                if not speaker:
                    # V0.3.5: never guess entity ID or broadcast to common speakers
                    continue

                tmr_school = school_eng.get_occurrences_in_range(tomorrow_d, tomorrow_d, student_id=sid).get(tmr_iso, [])
                tmr_extra = school_eng.get_extra_occurrences_in_range(tomorrow_d, tomorrow_d, student_id=sid).get(tmr_iso, [])
                if not tmr_school and not tmr_extra:
                    # Do not announce if tomorrow has no classes
                    continue

                school_txt = ", ".join(c["subject"] for c in tmr_school)
                extra_parts = [
                    f"{c['subject']} với {c['teacher']}" if c.get("teacher") else c["subject"]
                    for c in tmr_extra
                ]
                extra_txt = ", ".join(extra_parts)
                combined_parts = []
                if school_txt:
                    combined_parts.append(f"ở trường gồm {school_txt}")
                if extra_txt:
                    combined_parts.append(f"học thêm gồm {extra_txt}")
                schedule_phrase = "; ".join(combined_parts)

                if ev_cfg.get("enabled", False) and stu.get("evening_study_enabled", True) is not False:
                    tts_ent = str(ev_cfg.get("tts_entity") or settings.get("default_tts_entity") or "tts.wyoming_vietnamese")
                    for slot in ev_cfg.get("slots") or []:
                        if not slot.get("enabled", True):
                            continue
                        slot_id = str(slot.get("id") or slot.get("time") or "study")
                        slot_t = _parse_hhmm(slot.get("time", "19:00"), (19, 0))
                        fire_dt = dt.datetime.combine(cur_d, slot_t, tzinfo=self._tz)
                        lbl = str(slot.get("label") or "Chuẩn bị bài")
                        speech = f"{stu['name']} ơi, đến giờ {lbl.lower()}. Lịch học ngày mai: {schedule_phrase}."
                        dkey = f"study:{sid}:{cur_iso}:{slot_id}:tts:{speaker}"
                        if dkey in fired_keys or dkey in built:
                            continue
                        built[dkey] = {
                            "job_id": f"job_{uuid.uuid4().hex[:10]}",
                            "dedup_key": dkey,
                            "event_id": f"study_{sid}",
                            "event_title": f"{stu['name']}: {lbl}",
                            "occurrence_date": cur_iso,
                            "offset_tag": slot_id,
                            "offset_days": 0,
                            "channel": "tts",
                            "target": speaker,
                            "scheduled_at": fire_dt.isoformat(timespec="seconds"),
                            "state": "pending",
                            "retry_count": 0,
                            "is_snooze": False,
                            "occurrence_snapshot": {
                                "title": f"{stu['name']}: {lbl}",
                                "start_date": cur_iso,
                                "custom_message": speech,
                                "custom_speech": speech,
                            },
                            "extra": {
                                "tts_entity": tts_ent,
                                "fallback_to_notify": False,
                                "strict_room_speaker": True,
                                "student_id": sid,
                            },
                        }

                if bag_cfg.get("enabled", False) and stu.get("bag_prep_enabled", True) is not False:
                    tts_ent = str(bag_cfg.get("tts_entity") or settings.get("default_tts_entity") or "tts.wyoming_vietnamese")
                    bag_t = _parse_hhmm(bag_cfg.get("time", "21:00"), (21, 0))
                    fire_dt = dt.datetime.combine(cur_d, bag_t, tzinfo=self._tz)
                    speech = f"{stu['name']} nhớ chuẩn bị sách vở theo lịch học ngày mai: {schedule_phrase}."
                    dkey = f"study:{sid}:{cur_iso}:bag_prep:tts:{speaker}"
                    if dkey in fired_keys or dkey in built:
                        continue
                    built[dkey] = {
                        "job_id": f"job_{uuid.uuid4().hex[:10]}",
                        "dedup_key": dkey,
                        "event_id": f"study_{sid}",
                        "event_title": f"{stu['name']}: Chuẩn bị sách vở",
                        "occurrence_date": cur_iso,
                        "offset_tag": "bag_prep",
                        "offset_days": 0,
                        "channel": "tts",
                        "target": speaker,
                        "scheduled_at": fire_dt.isoformat(timespec="seconds"),
                        "state": "pending",
                        "retry_count": 0,
                        "is_snooze": False,
                        "occurrence_snapshot": {
                            "title": f"{stu['name']}: Chuẩn bị sách vở",
                            "start_date": cur_iso,
                            "custom_message": speech,
                            "custom_speech": speech,
                        },
                        "extra": {
                            "tts_entity": tts_ent,
                            "fallback_to_notify": False,
                            "strict_room_speaker": True,
                            "student_id": sid,
                        },
                    }

    async def process_due_jobs(self) -> dict[str, int]:
        """Dispatch due pending/retry jobs respecting quiet hours, dedup, and grace window."""
        self.sync_jobs()
        cur_dt = self.now()
        settings = self._settings()
        grace_mins = int(settings.get("grace_window_minutes", DEFAULT_GRACE_WINDOW_MINUTES))
        max_retries = int(settings.get("max_retry_attempts", DEFAULT_MAX_RETRY_ATTEMPTS))
        quiet_cfg = settings.get("quiet_hours") or DEFAULT_QUIET_HOURS
        in_quiet = is_in_quiet_hours(cur_dt, quiet_cfg)

        stats = {"sent": 0, "failed": 0, "skipped": 0}
        remaining_jobs: list[dict[str, Any]] = []

        for job in self._data.notification_jobs:
            dedup_key = job["dedup_key"]
            if dedup_key in self._data.fired_keys:
                continue

            sched_dt = dt.datetime.fromisoformat(job["scheduled_at"])
            if sched_dt.tzinfo is None:
                sched_dt = sched_dt.replace(tzinfo=self._tz)

            if sched_dt > cur_dt:
                remaining_jobs.append(job)
                continue

            # Check stale grace window
            overdue_mins = (cur_dt - sched_dt).total_seconds() / 60.0
            if overdue_mins > grace_mins and int(job.get("retry_count", 0)) == 0:
                self._record_history(
                    job,
                    status="skipped",
                    error=f"Quá cửa sổ phục hồi ({int(overdue_mins)} phút > {grace_mins} phút).",
                    now_dt=cur_dt,
                )
                self._data.fired_keys[dedup_key] = cur_dt.isoformat(timespec="seconds")
                stats["skipped"] += 1
                continue

            # Quiet hours handling
            channel = job["channel"]
            if in_quiet and channel == "tts":
                self._record_history(
                    job,
                    status="skipped",
                    error="Quiet Hours: không phát loa ban đêm.",
                    now_dt=cur_dt,
                )
                extra = job.get("extra") or {}
                if bool(quiet_cfg.get("allow_text", True)) and extra.get("fallback_to_notify", True):
                    await self._dispatch_fallback_text(job, cur_dt, reason="Quiet Hours (chuyển sang tin nhắn chữ)")
                self._data.fired_keys[dedup_key] = cur_dt.isoformat(timespec="seconds")
                stats["skipped"] += 1
                continue

            if in_quiet and channel in ("ha_notify", "telegram", "zalo") and not bool(quiet_cfg.get("allow_text", True)):
                self._record_history(
                    job,
                    status="skipped",
                    error="Quiet Hours: tạm tắt thông báo chữ.",
                    now_dt=cur_dt,
                )
                self._data.fired_keys[dedup_key] = cur_dt.isoformat(timespec="seconds")
                stats["skipped"] += 1
                continue

            late_recovery = overdue_mins > 5.0 and int(job.get("retry_count", 0)) == 0
            job["state"] = "sending"
            ok, final_status, err_msg = await self._execute_channel(job, late_recovery=late_recovery)

            if ok and final_status == "sent":
                job["state"] = "sent"
                self._data.fired_keys[dedup_key] = cur_dt.isoformat(timespec="seconds")
                self._record_history(job, status="sent", error=None, now_dt=cur_dt)
                self._adapter.fire_trigger(self._build_trigger_payload(job))
                stats["sent"] += 1
                continue

            if final_status == "skipped":
                job["state"] = "skipped"
                self._record_history(job, status="skipped", error=err_msg, now_dt=cur_dt)
                # Offline speaker fallback
                if channel == "tts" and (job.get("extra") or {}).get("fallback_to_notify", True):
                    await self._dispatch_fallback_text(job, cur_dt, reason=err_msg or "Loa offline")
                self._data.fired_keys[dedup_key] = cur_dt.isoformat(timespec="seconds")
                stats["skipped"] += 1
                continue

            # Failure -> bounded retry
            retries = int(job.get("retry_count", 0)) + 1
            job["retry_count"] = retries
            job["state"] = "failed"
            self._record_history(job, status="failed", error=err_msg, now_dt=cur_dt)
            stats["failed"] += 1
            if retries < max_retries:
                next_try = cur_dt + dt.timedelta(minutes=5)
                job["scheduled_at"] = next_try.isoformat(timespec="seconds")
                job["last_error"] = err_msg
                remaining_jobs.append(job)

        self._data.notification_jobs = remaining_jobs
        return stats

    async def _execute_channel(self, job: dict[str, Any], *, late_recovery: bool = False) -> tuple[bool, str, str | None]:
        occ = job["occurrence_snapshot"]
        off_days = int(job.get("offset_days", 0))
        channel = job["channel"]
        target = job["target"]
        msg_text = occ.get("custom_message") or format_reminder_text(occ, off_days, late_recovery=late_recovery)
        title = f"Trợ lý gia đình AI: {occ['title']}"
        settings = self._settings()

        try:
            if channel == "ha_notify":
                return await self._adapter.send_ha_notify(target, title, msg_text)
            if channel == "tts":
                speech = occ.get("custom_speech") or format_tts_speech(occ, off_days)
                tts_ent = (job.get("extra") or {}).get("tts_entity") or settings.get("default_tts_entity") or "tts.wyoming_vietnamese"
                return await self._adapter.send_tts(tts_ent, target, speech)
            if channel == "telegram":
                return await self._adapter.send_telegram(target, msg_text)
            if channel == "zalo":
                return await self._adapter.send_zalo(
                    target,
                    msg_text,
                    account_selection=str(settings.get("zalo_account") or ""),
                )
            return False, "skipped", f"Kênh không hỗ trợ: {channel}"
        except Exception as exc:  # noqa: BLE001 - capture service error without crashing loop
            return False, "failed", str(exc)

    async def _dispatch_fallback_text(self, source_job: dict[str, Any], now_dt: dt.datetime, *, reason: str) -> None:
        extra = source_job.get("extra") or {}
        occ = source_job["occurrence_snapshot"]
        fallback_msg = format_reminder_text(occ, int(source_job.get("offset_days", 0))) + f"\n[Fallback loa: {reason}]"
        title = f"Nhắc dự phòng: {occ['title']}"

        targets = list(extra.get("fallback_targets") or [])
        event_notify_channels = (
            next((e for e in self._data.events if e["id"] == source_job["event_id"]), {})
            .get("reminders", {})
            .get("channels", {})
            .get("ha_notify", [])
        )
        for tgt in targets[:1]:
            # Avoid double-notifying the exact same target if ha_notify already handles this offset
            primary_key = f"{source_job['event_id']}:{source_job['occurrence_date']}:{source_job['offset_tag']}:ha_notify:{tgt}"
            if tgt in event_notify_channels or primary_key in self._data.fired_keys:
                continue
            fb_key = f"{source_job['dedup_key']}:fallback:{tgt}"
            if fb_key in self._data.fired_keys:
                continue
            try:
                ok, st, err = await self._adapter.send_ha_notify(tgt, title, fallback_msg)
            except Exception as exc:  # noqa: BLE001
                ok, st, err = False, "failed", str(exc)
            self._record_history(
                {**source_job, "dedup_key": fb_key, "channel": "ha_notify_fallback", "target": tgt},
                status=st if ok or st == "skipped" else "failed",
                error=err,
                now_dt=now_dt,
            )
            if ok:
                self._data.fired_keys[fb_key] = now_dt.isoformat(timespec="seconds")

    def _record_history(self, job: dict[str, Any], *, status: str, error: str | None, now_dt: dt.datetime) -> None:
        self._data.notification_history.append(
            {
                "history_id": f"hist_{uuid.uuid4().hex[:10]}",
                "dedup_key": job["dedup_key"],
                "event_id": job["event_id"],
                "event_title": job.get("event_title", ""),
                "occurrence_date": job["occurrence_date"],
                "channel": job["channel"],
                "target": job["target"],
                "status": status,
                "sent_at": now_dt.isoformat(timespec="seconds"),
                "error": error,
            }
        )
        if len(self._data.notification_history) > 500:
            self._data.notification_history = self._data.notification_history[-500:]

    def snooze_reminder(
        self,
        event_id: str,
        occurrence_date: str,
        *,
        minutes: int = 15,
    ) -> dict[str, Any]:
        """Snooze an active occurrence reminder by N minutes using unique snooze dedup key."""
        mins = max(1, min(1440, int(minutes)))
        cur_dt = self.now()
        wake_dt = cur_dt + dt.timedelta(minutes=mins)
        target_ev = next((e for e in self._data.events if e["id"] == event_id), None)
        if target_ev is None:
            raise ValueError(f"Không tìm thấy sự kiện id={event_id}.")

        target_ev.setdefault("status", {})["snoozed_until"] = wake_dt.isoformat(timespec="seconds")
        occ_dt = dt.date.fromisoformat(occurrence_date)
        occs = generate_occurrences(target_ev, occ_dt - dt.timedelta(days=1), occ_dt + dt.timedelta(days=1))
        occ_snap = next((o for o in occs if o["occurrence_date"] == occurrence_date), None)
        if occ_snap is None:
            raise ValueError(f"Không tìm thấy lần diễn ra {occurrence_date} cho sự kiện {event_id}.")

        # Determine text channel fallback target for snooze
        settings = self._settings()
        ch_cfg = (target_ev.get("reminders") or {}).get("channels") or {}
        notify_targets = list(ch_cfg.get("ha_notify") or settings.get("default_notify_targets") or ["notify.persistent_notification"])
        snooze_seq = sum(1 for h in self._data.notification_history if h.get("event_id") == event_id) + 1
        job = {
            "job_id": f"job_{uuid.uuid4().hex[:10]}",
            "dedup_key": f"{event_id}:{occurrence_date}:snooze_{snooze_seq}:ha_notify:{notify_targets[0]}",
            "event_id": event_id,
            "event_title": occ_snap["title"],
            "occurrence_date": occurrence_date,
            "offset_tag": f"snooze_{snooze_seq}",
            "offset_days": -1,
            "channel": "ha_notify",
            "target": notify_targets[0],
            "scheduled_at": wake_dt.isoformat(timespec="seconds"),
            "state": "pending",
            "retry_count": 0,
            "is_snooze": True,
            "occurrence_snapshot": occ_snap,
            "extra": {},
        }
        self._data.notification_jobs.append(job)
        self._data.add_activity("reminder_snooze", f"Snoozed {occ_snap['title']} ({occurrence_date}) +{mins}m")
        return copy.deepcopy(job)

    def complete_reminder(self, event_id: str, occurrence_date: str) -> dict[str, Any]:
        """Mark occurrence completed and cancel all future pending reminders for that occurrence."""
        cur_dt = self.now()
        target_ev = next((e for e in self._data.events if e["id"] == event_id), None)
        if target_ev is None:
            raise ValueError(f"Không tìm thấy sự kiện id={event_id}.")
        st = target_ev.setdefault("status", {})
        st.setdefault("completed_occurrences", {})[occurrence_date] = cur_dt.isoformat(timespec="seconds")
        st["snoozed_until"] = None
        if target_ev.get("recurrence", {}).get("frequency") == "none":
            target_ev.setdefault("reminders", {})["enabled"] = False
        self._data.notification_jobs = [
            j
            for j in self._data.notification_jobs
            if not (j.get("event_id") == event_id and j.get("occurrence_date") == occurrence_date and j.get("state") == "pending")
        ]
        self._data.add_activity("reminder_complete", f"Completed {target_ev['title']} ({occurrence_date})")
        return {"completed": True, "event_id": event_id, "occurrence_date": occurrence_date}

    def get_channel_status(self) -> dict[str, Any]:
        """Inspect HA notification channels & speaker availability read-only."""
        settings = self._settings()
        tts_entity = str(settings.get("default_tts_entity") or "tts.wyoming_vietnamese")
        tts_state = self._adapter.get_entity_state(tts_entity)
        zalo_login = self._adapter.get_entity_state("binary_sensor.zalo_bot_zalo_login")
        zalo_server = self._adapter.get_entity_state("binary_sensor.zalo_bot_zalo_server")

        speakers = []
        for pid in settings.get("default_media_players") or []:
            st = self._adapter.get_entity_state(pid)
            speakers.append({"entity_id": pid, "state": st or "unknown", "online": st not in (None, "unavailable", "unknown")})

        tg_service_ok = self._adapter.has_service("telegram_bot", "send_message")
        tg_ids = {str(x).strip() for x in (settings.get("default_telegram_chat_ids") or []) if str(x).strip()}
        hass_obj = getattr(self._adapter, "_hass", None)
        ce = getattr(hass_obj, "config_entries", None)
        if ce is not None and hasattr(ce, "async_entries"):
            try:
                for entry in ce.async_entries("telegram_bot"):
                    for sub in (getattr(entry, "subentries", None) or {}).values():
                        cid = str((getattr(sub, "data", None) or {}).get("chat_id") or "").strip()
                        if cid:
                            tg_ids.add(cid)
            except Exception:  # noqa: BLE001
                pass
        tg_status = "ready" if (tg_service_ok and tg_ids) else ("no_recipients" if tg_service_ok else "disconnected")

        zalo_service_ok = self._adapter.has_service("zalo_bot", "send_message")
        zalo_ids = {str(x).strip() for x in (settings.get("default_zalo_thread_ids") or []) if str(x).strip()}
        zalo_online = (zalo_server == "on" and zalo_login == "on")
        zalo_status = (
            "ready" if (zalo_online and zalo_service_ok and zalo_ids)
            else ("connected_no_recipients" if (zalo_online and zalo_service_ok) else "disconnected")
        )

        mobile_apps = self._adapter.list_mobile_notify_services()
        discovered_players = self._adapter.list_media_players()

        return {
            "ha_notify_available": self._adapter.has_service("notify", "persistent_notification"),
            "mobile_app_services": mobile_apps,
            "mobile_app_status": "ready" if mobile_apps else "no_recipients",
            "tts_service_available": self._adapter.has_service("tts", "speak"),
            "tts_entity": tts_entity,
            "tts_entity_state": tts_state or "unknown",
            "telegram_available": tg_service_ok,
            "telegram_recipients_count": len(tg_ids),
            "telegram_status": tg_status,
            "zalo_service_available": zalo_service_ok,
            "zalo_server_state": zalo_server or "unknown",
            "zalo_login_state": zalo_login or "unknown",
            "zalo_recipients_count": len(zalo_ids),
            "zalo_status": zalo_status,
            "speakers": speakers,
            "discovered_media_players": discovered_players,
            "quiet_hours": copy.deepcopy(settings.get("quiet_hours") or DEFAULT_QUIET_HOURS),
            "fallback_on_speaker_offline": bool(settings.get("fallback_on_speaker_offline", True)),
            "idempotency_note": IDEMPOTENCY_LIMITATION_NOTE,
        }

    @staticmethod
    def _build_trigger_payload(job: dict[str, Any]) -> dict[str, Any]:
        tag = str(job.get("offset_tag") or "")
        if tag == "pickup":
            t_type = "pickup_due"
        elif tag == "dropoff":
            t_type = "dropoff_due"
        elif tag == "bag_prep":
            t_type = "bag_prep"
        elif str(job.get("event_id") or "").startswith("study_") or tag.startswith("evening_study") or tag.startswith("study_"):
            t_type = "evening_study"
        else:
            t_type = "reminder_due"
        snap = job.get("occurrence_snapshot") or {}
        extra = job.get("extra") or {}
        return {
            "trigger_type": t_type,
            "member_id": str(extra.get("student_id") or "family"),
            "occurrence_id": f"{job.get('event_id')}:{job.get('occurrence_date')}",
            "scheduled_at": job.get("scheduled_at"),
            "channel": job.get("channel"),
            "target": job.get("target"),
            "title": job.get("event_title"),
            "message": snap.get("custom_message") or snap.get("title") or job.get("event_title"),
        }

    def dry_run_notifications(self, hours_ahead: int = 24) -> dict[str, Any]:
        """Simulate pending triggers/notifications and explain planned vs disabled vs missing targets/times."""
        self.sync_jobs()
        cur_dt = self.now()
        hours = max(1, min(168, int(hours_ahead)))
        end_dt = cur_dt + dt.timedelta(hours=hours)
        items: list[dict[str, Any]] = []
        diagnostics: list[dict[str, Any]] = []

        for job in self._data.notification_jobs:
            if job.get("dedup_key") in self._data.fired_keys:
                continue
            sched_dt = dt.datetime.fromisoformat(job["scheduled_at"])
            if sched_dt.tzinfo is None:
                sched_dt = sched_dt.replace(tzinfo=self._tz)
            if sched_dt > end_dt:
                continue
            payload = self._build_trigger_payload(job)
            speaker_online = True
            if job.get("channel") == "tts" and job.get("target"):
                st = self._adapter.get_entity_state(str(job["target"]))
                speaker_online = st not in ("unavailable", "unknown")
            if sched_dt < cur_dt:
                diagnostics.append(
                    {
                        "category": payload.get("event_type"),
                        "title": job.get("event_title"),
                        "scheduled_at": payload.get("scheduled_at"),
                        "status": "past_window",
                        "reason": "Đã qua mốc giờ nhắc so với thời điểm hiện tại",
                    }
                )
                continue
            items.append({**payload, "speaker_online": speaker_online, "dry_run": True})
            diagnostics.append(
                {
                    "category": payload.get("event_type"),
                    "title": job.get("event_title"),
                    "scheduled_at": payload.get("scheduled_at"),
                    "channel": payload.get("channel"),
                    "target": payload.get("target"),
                    "speaker_online": speaker_online,
                    "status": "eligible",
                    "reason": "Đủ điều kiện gửi" if speaker_online else "Loa phòng đang offline",
                }
            )

        # Evaluate planned school/extra/study reminders that were skipped or blocked
        study_cfg = getattr(self._data, "study_reminder_settings", None) or {}
        settings = getattr(self._data, "notification_settings", None) or {}
        school_eng = SchoolEngine(self._data)
        pd_cfg = study_cfg.get("pickup_dropoff") or {}
        pd_enabled = bool(pd_cfg.get("enabled", False))
        parent_targets = [
            str(m["notify_target"]).strip()
            for m in getattr(self._data, "family_members", [])
            if m.get("enabled", True)
            and m.get("notify_target")
            and (
                m.get("pickup_dropoff_recipient") is True
                or (m.get("role") == "parent" and m.get("pickup_dropoff_recipient") is not False)
            )
        ]
        pd_notify = list(pd_cfg.get("notify_targets") or parent_targets or settings.get("default_notify_targets") or [])
        pd_channels = pd_cfg.get("channels") or {}
        has_pd_target = bool(
            (pd_channels.get("ha_notify", True) and pd_notify)
            or (pd_channels.get("telegram", False) and (settings.get("default_telegram_chat_ids") or []))
            or (pd_channels.get("zalo", False) and (settings.get("default_zalo_thread_ids") or []))
        )

        today_d = cur_dt.date()
        end_d = end_dt.date()
        extra_occ = school_eng.get_extra_occurrences_in_range(today_d, end_d, student_id="all")
        for d_iso, occs in extra_occ.items():
            occ_date = dt.date.fromisoformat(d_iso)
            for item in occs:
                ov = item.get("pickup_dropoff_override") or {}
                mins_before = max(5, min(120, int(ov.get("minutes_before", pd_cfg.get("minutes_before", 20)))))
                for kind, time_key, flag_key, verb in (
                    ("dropoff", "start_time", "dropoff_enabled", "Đưa"),
                    ("pickup", "end_time", "pickup_enabled", "Đón"),
                ):
                    t_val = str(item.get(time_key) or "").strip()
                    title_lbl = f"{verb} {item['student_name']} ({item['subject']})"
                    if not t_val:
                        diagnostics.append(
                            {
                                "category": f"{kind}_due",
                                "title": title_lbl,
                                "scheduled_at": f"{d_iso}T--:--",
                                "status": "missing_time",
                                "reason": "Thiếu giờ kết thúc (không tạo nhắc đón)" if kind == "pickup" else "Thiếu giờ bắt đầu",
                            }
                        )
                        continue
                    fire_dt = dt.datetime.combine(occ_date, _parse_hhmm(t_val, (7, 0)), tzinfo=self._tz) - dt.timedelta(minutes=mins_before)
                    if fire_dt < cur_dt or fire_dt > end_dt:
                        if fire_dt < cur_dt and occ_date == today_d:
                            diagnostics.append(
                                {
                                    "category": f"{kind}_due",
                                    "title": title_lbl,
                                    "scheduled_at": fire_dt.isoformat(timespec="seconds"),
                                    "status": "past_window",
                                    "reason": "Đã qua mốc giờ nhắc so với hiện tại",
                                }
                            )
                        continue
                    if not pd_enabled or not bool(ov.get(flag_key, pd_cfg.get(flag_key, True))):
                        diagnostics.append(
                            {
                                "category": f"{kind}_due",
                                "title": title_lbl,
                                "scheduled_at": fire_dt.isoformat(timespec="seconds"),
                                "status": "disabled",
                                "reason": "Nhắc đưa đón đang tắt trong Quản trị",
                            }
                        )
                    elif not has_pd_target:
                        diagnostics.append(
                            {
                                "category": f"{kind}_due",
                                "title": title_lbl,
                                "scheduled_at": fire_dt.isoformat(timespec="seconds"),
                                "status": "missing_target",
                                "reason": "Chưa cấu hình thiết bị/người nhận thông báo đưa đón",
                            }
                        )

        ev_cfg = study_cfg.get("evening_study") or {}
        bag_cfg = study_cfg.get("bag_prep") or {}
        students = school_eng.list_students(include_disabled=False)
        for offset_d in range(0, max(1, (end_d - today_d).days + 1)):
            cur_d = today_d + dt.timedelta(days=offset_d)
            tmr_d = cur_d + dt.timedelta(days=1)
            cur_iso = cur_d.isoformat()
            tmr_iso = tmr_d.isoformat()
            for stu in students:
                sid = str(stu["id"])
                tmr_school = school_eng.get_occurrences_in_range(tmr_d, tmr_d, student_id=sid).get(tmr_iso, [])
                tmr_extra = school_eng.get_extra_occurrences_in_range(tmr_d, tmr_d, student_id=sid).get(tmr_iso, [])
                if not tmr_school and not tmr_extra:
                    continue
                speaker = str(stu.get("speaker_entity") or "").strip()
                for slot in ev_cfg.get("slots") or [
                    {"id": "prep_1900", "time": "19:00", "label": "Chuẩn bị bài", "enabled": True},
                    {"id": "review_1910", "time": "19:10", "label": "Ôn bài", "enabled": True},
                    {"id": "homework_1920", "time": "19:20", "label": "Làm bài tập", "enabled": True},
                    {"id": "extra_1930", "time": "19:30", "label": "Kiểm tra bài ngày mai", "enabled": True},
                ]:
                    if not slot.get("enabled", True):
                        continue
                    fire_dt = dt.datetime.combine(cur_d, _parse_hhmm(slot.get("time", "19:00"), (19, 0)), tzinfo=self._tz)
                    if fire_dt < cur_dt or fire_dt > end_dt:
                        continue
                    lbl = f"{stu['name']}: {slot.get('label', 'Học buổi tối')}"
                    if not ev_cfg.get("enabled", False) or stu.get("evening_study_enabled", True) is False:
                        diagnostics.append({"category": "evening_study", "title": lbl, "scheduled_at": fire_dt.isoformat(timespec="seconds"), "status": "disabled", "reason": "Nhắc học buổi tối đang tắt"})
                    elif not speaker:
                        diagnostics.append({"category": "evening_study", "title": lbl, "scheduled_at": fire_dt.isoformat(timespec="seconds"), "status": "missing_target", "reason": "Chưa gán loa riêng từng phòng"})

                bag_dt = dt.datetime.combine(cur_d, _parse_hhmm(bag_cfg.get("time", "21:00"), (21, 0)), tzinfo=self._tz)
                if cur_dt <= bag_dt <= end_dt:
                    lbl_bag = f"{stu['name']}: Chuẩn bị sách vở"
                    if not bag_cfg.get("enabled", False) or stu.get("bag_prep_enabled", True) is False:
                        diagnostics.append({"category": "bag_prep", "title": lbl_bag, "scheduled_at": bag_dt.isoformat(timespec="seconds"), "status": "disabled", "reason": "Nhắc chuẩn bị sách vở đang tắt"})
                    elif not speaker:
                        diagnostics.append({"category": "bag_prep", "title": lbl_bag, "scheduled_at": bag_dt.isoformat(timespec="seconds"), "status": "missing_target", "reason": "Chưa gán loa riêng từng phòng"})

        disabled_count = sum(1 for d in diagnostics if d["status"] == "disabled")
        missing_target_count = sum(1 for d in diagnostics if d["status"] == "missing_target")
        missing_time_count = sum(1 for d in diagnostics if d["status"] == "missing_time")
        past_count = sum(1 for d in diagnostics if d["status"] == "past_window")
        eligible_count = len(items)
        planned_count = len(diagnostics)

        reasons: list[str] = []
        if disabled_count:
            reasons.append(f"{disabled_count} mục đang tắt trong cấu hình")
        if missing_target_count:
            reasons.append(f"{missing_target_count} mục chưa cấu hình thiết bị/loa nhận")
        if missing_time_count:
            reasons.append(f"{missing_time_count} mục thiếu giờ kết thúc")
        if past_count:
            reasons.append(f"{past_count} mục đã qua giờ nhắc")
        summary_reason = (
            f"Có {eligible_count} lịch nhắc đủ điều kiện gửi trong {hours}h tới."
            if eligible_count
            else ("Chưa có lịch nhắc nào đủ điều kiện gửi: " + "; ".join(reasons) + "." if reasons else f"Không có lịch nhắc nào trong {hours}h tới.")
        )

        return {
            "dry_run": True,
            "now": cur_dt.isoformat(timespec="seconds"),
            "count": eligible_count,
            "eligible_count": eligible_count,
            "planned_count": planned_count,
            "disabled_count": disabled_count,
            "missing_target_count": missing_target_count,
            "missing_time_count": missing_time_count,
            "past_count": past_count,
            "summary_reason": summary_reason,
            "items": items,
            "diagnostics": diagnostics[:50],
        }

    def get_reminders_overview(self) -> dict[str, Any]:
        """Return today's, upcoming, failed alerts, and recent history for Tab Nhắc việc."""
        self.sync_jobs()
        cur_dt = self.now()
        today_iso = cur_dt.date().isoformat()
        pending = [j for j in self._data.notification_jobs if j.get("state") in ("pending", "failed")]
        today_jobs = [j for j in pending if str(j.get("scheduled_at", ""))[:10] == today_iso]
        upcoming_jobs = [j for j in pending if str(j.get("scheduled_at", ""))[:10] >= today_iso][:50]
        history = list(reversed(self._data.notification_history[-100:]))
        failed_alerts = [h for h in history if h.get("status") == "failed"][:20]
        return {
            "today": today_jobs,
            "upcoming": upcoming_jobs,
            "history": history,
            "failed_alerts": failed_alerts,
            "idempotency_note": IDEMPOTENCY_LIMITATION_NOTE,
        }
