"""School timetable and family member domain engine (V0.3.1, zero external deps)."""

from __future__ import annotations

import copy
import datetime as dt
import re
from typing import Any
import uuid

from ..store import FamilyAIStoreData

_TIME_RE = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")
_WEEK_RE = re.compile(r"^(\d{4})-W(0[1-9]|[1-4]\d|5[0-3])$")

WEEKDAY_NAMES_VI = (
    "Thứ Hai",
    "Thứ Ba",
    "Thứ Tư",
    "Thứ Năm",
    "Thứ Sáu",
    "Thứ Bảy",
    "Chủ Nhật",
)

SUBJECT_COLORS: tuple[str, ...] = (
    "#2563EB",
    "#EC4899",
    "#059669",
    "#D97706",
    "#7C3AED",
    "#0891B2",
    "#DC2626",
    "#4F46E5",
)


def iso_week_key(target: dt.date) -> str:
    """Return ISO week string 'YYYY-Www'."""
    iso = target.isocalendar()
    return f"{iso.year:04d}-W{iso.week:02d}"


def week_bounds(week_key: str) -> tuple[dt.date, dt.date]:
    """Return (Monday, Sunday) dates for an ISO week key."""
    m = _WEEK_RE.match(str(week_key or "").strip())
    if not m:
        raise ValueError(f"Mã tuần không hợp lệ: {week_key} (định dạng YYYY-Www).")
    year = int(m.group(1))
    week = int(m.group(2))
    monday = dt.date.fromisocalendar(year, week, 1)
    return monday, monday + dt.timedelta(days=6)


def previous_week_key(week_key: str) -> str:
    """Return the ISO week key immediately preceding week_key."""
    monday, _ = week_bounds(week_key)
    return iso_week_key(monday - dt.timedelta(days=7))


def _subject_color(subject: str) -> str:
    total = sum(ord(ch) for ch in subject)
    return SUBJECT_COLORS[total % len(SUBJECT_COLORS)]


def _parse_hhmm(val: Any, field_label: str) -> str:
    s = str(val or "").strip()
    if not _TIME_RE.match(s):
        raise ValueError(f"{field_label} phải theo định dạng HH:MM (ví dụ 07:30).")
    return s


def normalize_member_payload(raw: dict[str, Any], *, existing_id: str | None = None) -> dict[str, Any]:
    """Validate and normalize a family member record."""
    if not isinstance(raw, dict):
        raise ValueError("Dữ liệu thành viên không hợp lệ.")
    name = " ".join(str(raw.get("name") or "").split()).strip()
    if not name:
        raise ValueError("Tên thành viên không được để trống.")
    role = str(raw.get("role") or "student").strip()
    if role not in ("group", "parent", "student", "member"):
        raise ValueError(f"Vai trò thành viên không hợp lệ: {role}")
    mid = str(existing_id or raw.get("id") or f"mem_{uuid.uuid4().hex[:8]}").strip()
    if not mid:
        raise ValueError("ID thành viên không hợp lệ.")
    avatar = str(raw.get("avatar") or "").strip()[:4] or "".join(w[0] for w in name.split()[:2]).upper()
    color = str(raw.get("color") or "#2563EB").strip()
    if not re.match(r"^#[0-9a-fA-F]{6}$", color):
        color = "#2563EB"
    speaker = str(raw.get("speaker_entity") or "").strip() or None
    notify = str(raw.get("notify_target") or "").strip() or None
    raw_slots = raw.get("period_slots")
    period_slots: dict[str, str] = {}
    if isinstance(raw_slots, dict):
        for k, v in list(raw_slots.items())[:12]:
            if str(v or "").strip():
                period_slots[str(k).strip()[:4]] = str(v).strip()[:20]
    return {
        "id": mid,
        "name": name[:60],
        "role": role,
        "grade": str(raw.get("grade") or "").strip()[:40],
        "school": str(raw.get("school") or "").strip()[:80],
        "color": color,
        "avatar": avatar,
        "speaker_entity": speaker,
        "notify_target": notify,
        "telegram_chat_id": str(raw.get("telegram_chat_id") or "").strip()[:40] or None,
        "zalo_thread_id": str(raw.get("zalo_thread_id") or "").strip()[:60] or None,
        "pickup_dropoff_recipient": bool(raw.get("pickup_dropoff_recipient", role == "parent")),
        "evening_study_enabled": bool(raw.get("evening_study_enabled", True)),
        "bag_prep_enabled": bool(raw.get("bag_prep_enabled", True)),
        "period_slots": period_slots,
        "enabled": bool(raw.get("enabled", True)),
    }


def normalize_schedule_payload(
    raw: dict[str, Any],
    *,
    existing_id: str | None = None,
    valid_student_ids: set[str] | None = None,
) -> dict[str, Any]:
    """Validate and normalize a weekly school timetable entry (manual or future V0.4 AI OCR)."""
    if not isinstance(raw, dict):
        raise ValueError("Dữ liệu tiết học không hợp lệ.")
    student_id = str(raw.get("student_id") or "").strip()
    if not student_id:
        raise ValueError("Vui lòng chọn học sinh.")
    if valid_student_ids is not None and student_id not in valid_student_ids:
        raise ValueError(f"Không tìm thấy học sinh '{student_id}'.")

    subject = " ".join(str(raw.get("subject") or "").split()).strip()
    if not subject:
        raise ValueError("Tên môn học không được để trống.")

    try:
        weekday = int(raw.get("weekday", 0))
    except (TypeError, ValueError) as err:
        raise ValueError("Thứ trong tuần không hợp lệ.") from err
    if weekday < 0 or weekday > 6:
        raise ValueError("Thứ trong tuần phải từ 0 (Thứ Hai) đến 6 (Chủ Nhật).")

    try:
        period = int(raw.get("period", 1))
    except (TypeError, ValueError) as err:
        raise ValueError("Tiết học phải là số nguyên từ 1 đến 12.") from err
    if period < 1 or period > 12:
        raise ValueError("Tiết học phải nằm trong khoảng 1–12.")

    raw_st = str(raw.get("start_time") or "").strip()
    raw_et = str(raw.get("end_time") or "").strip()
    start_time = _parse_hhmm(raw_st, "Giờ bắt đầu") if raw_st else ""
    end_time = _parse_hhmm(raw_et, "Giờ kết thúc") if raw_et else ""
    if start_time and end_time and end_time <= start_time:
        raise ValueError("Giờ kết thúc phải sau giờ bắt đầu.")

    sess = str(raw.get("session") or "").strip().lower()
    if sess not in ("morning", "afternoon", "evening"):
        sess = "morning" if period <= 5 else "afternoon"
    if sess == "afternoon" and period <= 5:
        period += 5

    week_key = str(raw.get("week_key") or "").strip()
    mon, sun = week_bounds(week_key)
    eff_from = str(raw.get("effective_from") or mon.isoformat()).strip()
    eff_to = str(raw.get("effective_to") or sun.isoformat()).strip()
    try:
        d_from = dt.date.fromisoformat(eff_from)
        d_to = dt.date.fromisoformat(eff_to)
    except ValueError as err:
        raise ValueError("Ngày bắt đầu/kết thúc hiệu lực không hợp lệ.") from err
    if d_to < d_from:
        raise ValueError("Ngày kết thúc hiệu lực phải sau hoặc bằng ngày bắt đầu.")

    source = str(raw.get("source") or "manual").strip()
    if source not in ("manual", "ai_ocr"):
        source = "manual"

    return {
        "id": str(existing_id or raw.get("id") or f"sch_{uuid.uuid4().hex[:10]}"),
        "student_id": student_id,
        "subject": subject[:80],
        "weekday": weekday,
        "period": period,
        "session": sess,
        "start_time": start_time,
        "end_time": end_time,
        "week_key": week_key,
        "effective_from": d_from.isoformat(),
        "effective_to": d_to.isoformat(),
        "teacher": str(raw.get("teacher") or "").strip()[:60],
        "room": str(raw.get("room") or "").strip()[:40],
        "notes": str(raw.get("notes") or "").strip()[:200],
        "color": str(raw.get("color") or _subject_color(subject)).strip(),
        "enabled": bool(raw.get("enabled", True)),
        "source": source,
    }


def normalize_exception_payload(raw: dict[str, Any], *, existing_id: str | None = None) -> dict[str, Any]:
    """Validate and normalize a school holiday / session-off / period-off exception."""
    if not isinstance(raw, dict):
        raise ValueError("Dữ liệu ngày/tiết nghỉ không hợp lệ.")
    student_id = str(raw.get("student_id") or "all").strip() or "all"
    date_str = str(raw.get("date") or "").strip()
    try:
        dt.date.fromisoformat(date_str)
    except ValueError as err:
        raise ValueError("Ngày nghỉ phải theo định dạng YYYY-MM-DD.") from err
    scope = str(raw.get("scope") or "day").strip()
    if scope not in ("day", "morning", "afternoon", "period"):
        raise ValueError("Phạm vi nghỉ phải là day, morning, afternoon hoặc period.")
    period: int | None = None
    if scope == "period":
        try:
            period = int(raw.get("period", 0))
        except (TypeError, ValueError) as err:
            raise ValueError("Vui lòng nhập số tiết nghỉ hợp lệ (1–12).") from err
        if period < 1 or period > 12:
            raise ValueError("Số tiết nghỉ phải từ 1 đến 12.")
    reason = " ".join(str(raw.get("reason") or "Nghỉ học").split()).strip()[:100]
    return {
        "id": str(existing_id or raw.get("id") or f"exc_{uuid.uuid4().hex[:10]}"),
        "student_id": student_id,
        "date": date_str,
        "scope": scope,
        "period": period,
        "reason": reason or "Nghỉ học",
        "enabled": bool(raw.get("enabled", True)),
    }


def normalize_extra_class_payload(
    raw: dict[str, Any],
    *,
    existing_id: str | None = None,
    valid_student_ids: set[str] | None = None,
) -> dict[str, Any]:
    """Validate and normalize a recurring extra-class (học thêm) entry."""
    if not isinstance(raw, dict):
        raise ValueError("Dữ liệu lịch học thêm không hợp lệ.")
    student_id = str(raw.get("student_id") or "").strip()
    if not student_id:
        raise ValueError("Vui lòng chọn học sinh.")
    if valid_student_ids is not None and student_id not in valid_student_ids:
        raise ValueError(f"Không tìm thấy học sinh '{student_id}'.")

    subject = " ".join(str(raw.get("subject") or "").split()).strip()
    if not subject:
        raise ValueError("Tên môn học thêm không được để trống.")

    try:
        weekday = int(raw.get("weekday", 0))
    except (TypeError, ValueError) as err:
        raise ValueError("Thứ trong tuần không hợp lệ.") from err
    if weekday < 0 or weekday > 6:
        raise ValueError("Thứ trong tuần phải từ 0 (Thứ Hai) đến 6 (Chủ Nhật).")

    raw_st = str(raw.get("start_time") or "").strip()
    raw_et = str(raw.get("end_time") or "").strip()
    start_time = _parse_hhmm(raw_st, "Giờ bắt đầu") if raw_st else ""
    end_time = _parse_hhmm(raw_et, "Giờ kết thúc") if raw_et else ""
    if start_time and end_time and end_time <= start_time:
        raise ValueError("Giờ kết thúc phải sau giờ bắt đầu.")

    eff_from = str(raw.get("effective_from") or dt.date.today().isoformat()).strip()
    eff_to_raw = str(raw.get("effective_to") or "").strip()
    try:
        d_from = dt.date.fromisoformat(eff_from)
        d_to = dt.date.fromisoformat(eff_to_raw) if eff_to_raw else None
    except ValueError as err:
        raise ValueError("Ngày hiệu lực không hợp lệ (YYYY-MM-DD).") from err
    if d_to and d_to < d_from:
        raise ValueError("Ngày kết thúc hiệu lực phải sau hoặc bằng ngày bắt đầu.")

    rec = str(raw.get("recurrence") or "weekly").strip()
    if rec not in ("weekly", "biweekly", "custom"):
        rec = "weekly"
    try:
        interval_weeks = max(1, min(12, int(raw.get("interval_weeks") or (2 if rec == "biweekly" else 1))))
    except (TypeError, ValueError):
        interval_weeks = 2 if rec == "biweekly" else 1

    cancelled = sorted({str(x).strip() for x in (raw.get("cancelled_dates") or []) if str(x).strip()})
    overrides = dict(raw.get("overrides") or {})

    return {
        "id": str(existing_id or raw.get("id") or f"ext_{uuid.uuid4().hex[:10]}"),
        "student_id": student_id,
        "subject": subject[:80],
        "teacher": str(raw.get("teacher") or "").strip()[:60],
        "address": str(raw.get("address") or "").strip()[:120],
        "weekday": weekday,
        "start_time": start_time,
        "end_time": end_time,
        "needs_supplement": not (bool(start_time) and bool(end_time) and bool(str(raw.get("address") or "").strip())),
        "effective_from": d_from.isoformat(),
        "effective_to": d_to.isoformat() if d_to else None,
        "recurrence": rec,
        "interval_weeks": interval_weeks,
        "notes": str(raw.get("notes") or "").strip()[:200],
        "color": str(raw.get("color") or "#7E22CE").strip(),
        "enabled": bool(raw.get("enabled", True)),
        "cancelled_dates": cancelled,
        "overrides": overrides,
        "pickup_dropoff_override": dict(raw.get("pickup_dropoff_override") or {}),
    }


class SchoolEngine:
    """Manages family members, weekly school schedules, exceptions, and conflicts."""

    def __init__(self, data: FamilyAIStoreData) -> None:
        """Initialize engine backed by persistent FamilyAIStoreData."""
        self._data = data

    def list_members(self, *, include_disabled: bool = True) -> list[dict[str, Any]]:
        """Return configured family members."""
        out = [copy.deepcopy(m) for m in self._data.family_members]
        if not include_disabled:
            out = [m for m in out if m.get("enabled", True)]
        return out

    def list_students(self, *, include_disabled: bool = False) -> list[dict[str, Any]]:
        """Return student members only."""
        return [
            m
            for m in self.list_members(include_disabled=include_disabled)
            if m.get("role") == "student"
        ]

    def save_member(self, payload: dict[str, Any], *, member_id: str | None = None) -> dict[str, Any]:
        """Create or update a family member cleanly."""
        target_id = member_id or payload.get("id")
        idx = next(
            (i for i, m in enumerate(self._data.family_members) if m.get("id") == target_id),
            None,
        )
        normalized = normalize_member_payload(payload, existing_id=target_id if idx is not None else None)
        if idx is not None:
            self._data.family_members[idx] = normalized
            self._data.add_activity("member_update", f"Cập nhật thành viên {normalized['name']}")
        else:
            self._data.family_members.append(normalized)
            self._data.add_activity("member_create", f"Thêm thành viên {normalized['name']}")
        return copy.deepcopy(normalized)

    def _valid_student_ids(self) -> set[str]:
        return {str(m["id"]) for m in self._data.family_members if m.get("role") == "student"}

    def list_schedules(
        self,
        *,
        student_id: str | None = None,
        week_key: str | None = None,
    ) -> list[dict[str, Any]]:
        """List stored school schedule entries filtered by student and/or ISO week."""
        items = []
        for s in self._data.school_schedules:
            if student_id and student_id != "all" and s.get("student_id") != student_id:
                continue
            if week_key and s.get("week_key") != week_key:
                continue
            items.append(copy.deepcopy(s))
        items.sort(key=lambda x: (x.get("week_key", ""), x.get("weekday", 0), x.get("period", 0), x.get("start_time", "")))
        return items

    def find_conflicts(self, candidate: dict[str, Any], *, ignore_id: str | None = None) -> list[dict[str, Any]]:
        """Detect same-period or overlapping-time conflicts for the same student and week."""
        if not candidate.get("enabled", True):
            return []
        conflicts: list[dict[str, Any]] = []
        for existing in self._data.school_schedules:
            if ignore_id and existing.get("id") == ignore_id:
                continue
            if not existing.get("enabled", True):
                continue
            if existing.get("student_id") != candidate.get("student_id"):
                continue
            if existing.get("week_key") != candidate.get("week_key"):
                continue
            if existing.get("weekday") != candidate.get("weekday"):
                continue
            same_period = existing.get("period") == candidate.get("period")
            has_times = bool(candidate.get("start_time") and candidate.get("end_time") and existing.get("start_time") and existing.get("end_time"))
            time_overlap = bool(
                has_times
                and candidate["start_time"] < existing["end_time"]
                and existing["start_time"] < candidate["end_time"]
            )
            if same_period or time_overlap:
                conflicts.append(copy.deepcopy(existing))
        return conflicts

    def save_schedule(self, payload: dict[str, Any], *, schedule_id: str | None = None) -> dict[str, Any]:
        """Create or update a single school period after conflict validation."""
        valid_ids = self._valid_student_ids()
        idx = (
            next((i for i, s in enumerate(self._data.school_schedules) if s.get("id") == schedule_id), None)
            if schedule_id
            else None
        )
        if schedule_id and idx is None:
            raise ValueError(f"Không tìm thấy tiết học '{schedule_id}'.")
        normalized = normalize_schedule_payload(
            payload,
            existing_id=schedule_id if idx is not None else None,
            valid_student_ids=valid_ids,
        )
        conflicts = self.find_conflicts(normalized, ignore_id=normalized["id"] if idx is not None else None)
        if conflicts:
            c = conflicts[0]
            raise ValueError(
                f"Xung đột lịch học: {WEEKDAY_NAMES_VI[c['weekday']]} Tiết {c['period']} "
                f"({c['start_time']}–{c['end_time']}) đã có môn {c['subject']}."
            )
        if idx is not None:
            self._data.school_schedules[idx] = normalized
            self._data.add_activity("school_update", f"Sửa tiết {normalized['period']} {normalized['subject']} ({normalized['week_key']})")
        else:
            self._data.school_schedules.append(normalized)
            self._data.add_activity("school_create", f"Thêm tiết {normalized['period']} {normalized['subject']} ({normalized['week_key']})")
        return copy.deepcopy(normalized)

    def save_day_batch(
        self,
        *,
        student_id: str,
        week_key: str,
        weekday: int,
        items: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Validate and save multiple periods for one student/day atomically."""
        if not items:
            raise ValueError("Cần ít nhất 1 tiết học để lưu.")
        valid_ids = self._valid_student_ids()
        normalized_list: list[dict[str, Any]] = []
        for raw in items:
            merged = {**raw, "student_id": student_id, "week_key": week_key, "weekday": weekday}
            norm = normalize_schedule_payload(merged, valid_student_ids=valid_ids)
            conflicts = self.find_conflicts(norm)
            if conflicts:
                c = conflicts[0]
                raise ValueError(
                    f"Xung đột với lịch đã có: Tiết {c['period']} ({c['start_time']}–{c['end_time']}) - {c['subject']}."
                )
            for prev in normalized_list:
                if prev["period"] == norm["period"] or (
                    norm["start_time"] < prev["end_time"] and prev["start_time"] < norm["end_time"]
                ):
                    raise ValueError(
                        f"Hai tiết nhập cùng lúc bị trùng giờ hoặc trùng Tiết {norm['period']}."
                    )
            normalized_list.append(norm)
        self._data.school_schedules.extend(normalized_list)
        self._data.add_activity(
            "school_batch",
            f"Thêm {len(normalized_list)} tiết cho {student_id} ({week_key})",
        )
        return copy.deepcopy(normalized_list)

    def delete_schedule(self, schedule_id: str) -> dict[str, Any]:
        """Delete one schedule entry by ID."""
        before = len(self._data.school_schedules)
        self._data.school_schedules = [s for s in self._data.school_schedules if s.get("id") != schedule_id]
        if len(self._data.school_schedules) == before:
            raise ValueError(f"Không tìm thấy tiết học '{schedule_id}'.")
        self._data.add_activity("school_delete", f"Xóa tiết học {schedule_id}")
        return {"deleted": True, "schedule_id": schedule_id}

    def copy_week(
        self,
        *,
        student_id: str,
        from_week: str,
        to_week: str,
        replace_existing: bool = False,
    ) -> dict[str, Any]:
        """Copy one student's timetable from from_week to to_week without altering from_week."""
        if student_id not in self._valid_student_ids():
            raise ValueError(f"Học sinh '{student_id}' không hợp lệ.")
        if from_week == to_week:
            raise ValueError("Tuần nguồn và tuần đích không thể giống nhau.")
        mon, sun = week_bounds(to_week)
        source_items = self.list_schedules(student_id=student_id, week_key=from_week)
        if not source_items:
            raise ValueError(f"Tuần nguồn {from_week} chưa có tiết học nào để sao chép.")

        existing_target = self.list_schedules(student_id=student_id, week_key=to_week)
        if existing_target and not replace_existing:
            return {
                "copied_count": 0,
                "requires_confirm": True,
                "existing_count": len(existing_target),
                "from_week": from_week,
                "to_week": to_week,
            }

        if replace_existing and existing_target:
            self._data.school_schedules = [
                s
                for s in self._data.school_schedules
                if not (s.get("student_id") == student_id and s.get("week_key") == to_week)
            ]

        created: list[dict[str, Any]] = []
        for item in source_items:
            clone = copy.deepcopy(item)
            clone["id"] = f"sch_{uuid.uuid4().hex[:10]}"
            clone["week_key"] = to_week
            clone["effective_from"] = mon.isoformat()
            clone["effective_to"] = sun.isoformat()
            self._data.school_schedules.append(clone)
            created.append(clone)
        self._data.add_activity(
            "school_copy_week",
            f"Sao chép {len(created)} tiết từ {from_week} sang {to_week} cho {student_id}",
        )
        return {
            "copied_count": len(created),
            "requires_confirm": False,
            "existing_count": len(existing_target),
            "from_week": from_week,
            "to_week": to_week,
        }

    def list_exceptions(
        self,
        *,
        student_id: str | None = None,
        start_date: dt.date | None = None,
        end_date: dt.date | None = None,
    ) -> list[dict[str, Any]]:
        """List school holidays / session-off / period-off exceptions."""
        out: list[dict[str, Any]] = []
        for exc in self._data.school_exceptions:
            if not exc.get("enabled", True):
                continue
            if student_id and student_id != "all" and exc.get("student_id") not in ("all", student_id):
                continue
            if start_date and end_date:
                d = dt.date.fromisoformat(exc["date"])
                if d < start_date or d > end_date:
                    continue
            out.append(copy.deepcopy(exc))
        out.sort(key=lambda x: (x.get("date", ""), x.get("scope", "")))
        return out

    def save_exception(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Add a school day/session/period exception."""
        norm = normalize_exception_payload(payload)
        self._data.school_exceptions.append(norm)
        self._data.add_activity("school_exception", f"Thêm lịch nghỉ {norm['date']} ({norm['scope']})")
        return copy.deepcopy(norm)

    def delete_exception(self, exc_id: str) -> dict[str, Any]:
        """Delete an exception record."""
        before = len(self._data.school_exceptions)
        self._data.school_exceptions = [e for e in self._data.school_exceptions if e.get("id") != exc_id]
        if len(self._data.school_exceptions) == before:
            raise ValueError(f"Không tìm thấy ngày nghỉ '{exc_id}'.")
        return {"deleted": True, "exception_id": exc_id}

    def _is_period_cancelled(
        self,
        item: dict[str, Any],
        target_date: dt.date,
        exceptions: list[dict[str, Any]],
    ) -> dict[str, Any] | None:
        date_iso = target_date.isoformat()
        sid = item.get("student_id")
        period = int(item.get("period", 1))
        session = item.get("session") or ("morning" if period <= 5 else "afternoon")
        for exc in exceptions:
            if exc.get("date") != date_iso:
                continue
            if exc.get("student_id") not in ("all", sid):
                continue
            scope = exc.get("scope")
            if scope == "day":
                return exc
            if scope == session:
                return exc
            if scope == "period" and exc.get("period") == period:
                return exc
        return None

    def get_occurrences_in_range(
        self,
        start_date: dt.date,
        end_date: dt.date,
        *,
        student_id: str = "all",
        include_cancelled: bool = False,
    ) -> dict[str, list[dict[str, Any]]]:
        """Return school classes keyed by solar ISO date for [start_date, end_date]."""
        students_map = {str(m["id"]): m for m in self.list_students(include_disabled=True)}
        exceptions = self.list_exceptions(student_id=student_id, start_date=start_date, end_date=end_date)
        by_date: dict[str, list[dict[str, Any]]] = {}

        cur = start_date
        while cur <= end_date:
            wkey = iso_week_key(cur)
            wd = cur.weekday()
            cur_iso = cur.isoformat()
            day_items: list[dict[str, Any]] = []
            for s in self._data.school_schedules:
                if not s.get("enabled", True):
                    continue
                if student_id != "all" and s.get("student_id") != student_id:
                    continue
                if s.get("week_key") != wkey or int(s.get("weekday", -1)) != wd:
                    continue
                eff_from = s.get("effective_from")
                eff_to = s.get("effective_to")
                if eff_from and cur_iso < eff_from:
                    continue
                if eff_to and cur_iso > eff_to:
                    continue
                cancel_exc = self._is_period_cancelled(s, cur, exceptions)
                if cancel_exc and not include_cancelled:
                    continue
                stu = students_map.get(str(s["student_id"]), {})
                day_items.append(
                    {
                        **copy.deepcopy(s),
                        "date": cur_iso,
                        "student_name": stu.get("name", s["student_id"]),
                        "student_grade": stu.get("grade", ""),
                        "student_color": stu.get("color", "#2563EB"),
                        "cancelled": bool(cancel_exc),
                        "cancel_reason": cancel_exc.get("reason") if cancel_exc else None,
                    }
                )
            if day_items:
                day_items.sort(key=lambda x: (x.get("period", 0), x.get("start_time", ""), x.get("student_name", "")))
                by_date[cur_iso] = day_items
            cur += dt.timedelta(days=1)
        return by_date

    def get_view(
        self,
        *,
        mode: str,
        anchor_date: dt.date,
        today: dt.date,
        student_id: str = "all",
    ) -> dict[str, Any]:
        """Build complete day/week/month view + stats + Overview student summaries."""
        students = self.list_students(include_disabled=False)
        wkey = iso_week_key(anchor_date)
        mon, sun = week_bounds(wkey)
        tomorrow = today + dt.timedelta(days=1)

        # Stats anchored around `today` + selected `week_key` (both school + extra classes)
        today_occ = self.get_occurrences_in_range(today, tomorrow, student_id=student_id)
        today_extra = self.get_extra_occurrences_in_range(today, tomorrow, student_id=student_id)
        today_iso = today.isoformat()
        tomorrow_iso = tomorrow.isoformat()
        today_count = len(today_occ.get(today_iso, [])) + len(today_extra.get(today_iso, []))
        tomorrow_count = len(today_occ.get(tomorrow_iso, [])) + len(today_extra.get(tomorrow_iso, []))

        week_occ = self.get_occurrences_in_range(mon, sun, student_id=student_id, include_cancelled=True)
        week_extra_occ = self.get_extra_occurrences_in_range(mon, sun, student_id=student_id, include_cancelled=True)
        active_week_classes = [
            c
            for lst in week_occ.values()
            for c in lst
            if not c.get("cancelled")
        ]
        active_week_extra = [
            ex
            for lst in week_extra_occ.values()
            for ex in lst
            if not ex.get("cancelled")
        ]
        week_subjects = sorted({c["subject"] for c in active_week_classes} | {ex["subject"] for ex in active_week_extra})

        # Per-student today/tomorrow & next upcoming class for Overview cards
        next_by_student: dict[str, dict[str, Any] | None] = {}
        summary_by_student: dict[str, dict[str, int]] = {}
        upcoming_map = self.get_occurrences_in_range(today, today + dt.timedelta(days=7), student_id="all")
        upcoming_extra_map = self.get_extra_occurrences_in_range(today, today + dt.timedelta(days=7), student_id="all")
        for stu in students:
            sid = str(stu["id"])
            t_cnt = len([c for c in upcoming_map.get(today_iso, []) if c.get("student_id") == sid]) + len([c for c in upcoming_extra_map.get(today_iso, []) if c.get("student_id") == sid])
            tm_cnt = len([c for c in upcoming_map.get(tomorrow_iso, []) if c.get("student_id") == sid]) + len([c for c in upcoming_extra_map.get(tomorrow_iso, []) if c.get("student_id") == sid])
            summary_by_student[sid] = {"today": t_cnt, "tomorrow": tm_cnt}
            found: dict[str, Any] | None = None
            for off in range(8):
                d_iso = (today + dt.timedelta(days=off)).isoformat()
                matches = [c for c in upcoming_map.get(d_iso, []) if c.get("student_id") == sid] + [c for c in upcoming_extra_map.get(d_iso, []) if c.get("student_id") == sid]
                if matches:
                    found = matches[0]
                    break
            next_by_student[sid] = found

        payload: dict[str, Any] = {
            "mode": mode,
            "anchor_date": anchor_date.isoformat(),
            "week_key": wkey,
            "week_start": mon.isoformat(),
            "week_end": sun.isoformat(),
            "student_id": student_id,
            "students": students,
            "stats": {
                "today_count": today_count,
                "tomorrow_count": tomorrow_count,
                "week_total": len(active_week_classes),
                "week_extra_total": len(active_week_extra),
                "week_subjects": len(week_subjects),
            },
            "next_by_student": next_by_student,
            "summary_by_student": summary_by_student,
            "exceptions": self.list_exceptions(student_id=student_id, start_date=mon, end_date=sun),
        }

        if mode == "day":
            occ = self.get_occurrences_in_range(anchor_date, anchor_date, student_id=student_id, include_cancelled=True)
            payload["days"] = [
                {
                    "date": anchor_date.isoformat(),
                    "weekday": anchor_date.weekday(),
                    "weekday_name": WEEKDAY_NAMES_VI[anchor_date.weekday()],
                    "classes": occ.get(anchor_date.isoformat(), []),
                }
            ]
        elif mode == "month":
            first = anchor_date.replace(day=1)
            nxt = dt.date(first.year + 1, 1, 1) if first.month == 12 else dt.date(first.year, first.month + 1, 1)
            last = nxt - dt.timedelta(days=1)
            month_occ = self.get_occurrences_in_range(first, last, student_id=student_id, include_cancelled=True)
            days_list = []
            cur = first
            while cur <= last:
                c_iso = cur.isoformat()
                days_list.append(
                    {
                        "date": c_iso,
                        "day": cur.day,
                        "weekday": cur.weekday(),
                        "weekday_name": WEEKDAY_NAMES_VI[cur.weekday()],
                        "classes": month_occ.get(c_iso, []),
                    }
                )
                cur += dt.timedelta(days=1)
            payload["month"] = first.month
            payload["year"] = first.year
            payload["days"] = days_list
            payload["exceptions"] = self.list_exceptions(student_id=student_id, start_date=first, end_date=last)
        else:
            days_list = []
            for wd in range(7):
                cur = mon + dt.timedelta(days=wd)
                c_iso = cur.isoformat()
                days_list.append(
                    {
                        "date": c_iso,
                        "weekday": wd,
                        "weekday_name": WEEKDAY_NAMES_VI[wd],
                        "is_today": cur == today,
                        "classes": week_occ.get(c_iso, []),
                    }
                )
            payload["days"] = days_list

        # Attach V0.3.2 extra classes & merge into next_by_student
        extra_occ = self.get_extra_occurrences_in_range(
            mon if mode != "month" else anchor_date.replace(day=1),
            sun if mode != "month" else (
                (dt.date(anchor_date.year + 1, 1, 1) if anchor_date.month == 12 else dt.date(anchor_date.year, anchor_date.month + 1, 1)) - dt.timedelta(days=1)
            ),
            student_id=student_id,
            include_cancelled=True,
        )
        payload["extra_classes"] = self.list_extra_classes(student_id=student_id)
        payload["extra_occurrences"] = extra_occ

        # Update next_by_student considering extra classes too
        extra_upcoming = self.get_extra_occurrences_in_range(today, today + dt.timedelta(days=7), student_id="all")
        for stu in students:
            sid = str(stu["id"])
            cur_nxt = next_by_student.get(sid)
            for off in range(8):
                d_iso = (today + dt.timedelta(days=off)).isoformat()
                matches = [c for c in extra_upcoming.get(d_iso, []) if c.get("student_id") == sid]
                if matches:
                    cand = matches[0]
                    if cur_nxt is None or (cand["date"], cand["start_time"]) < (cur_nxt["date"], cur_nxt["start_time"]):
                        next_by_student[sid] = cand
                    break

        return payload

    def list_extra_classes(self, *, student_id: str | None = None) -> list[dict[str, Any]]:
        """List recurring extra classes filtered optionally by student_id."""
        out = []
        for item in self._data.extra_classes:
            if student_id and student_id != "all" and item.get("student_id") != student_id:
                continue
            out.append(copy.deepcopy(item))
        out.sort(key=lambda x: (x.get("weekday", 0), x.get("start_time", ""), x.get("subject", "")))
        return out

    def find_extra_conflicts(self, candidate: dict[str, Any], *, ignore_id: str | None = None) -> list[str]:
        """Check overlapping times against other extra classes and current school schedules."""
        if not candidate.get("enabled", True):
            return []
        warnings: list[str] = []
        sid = candidate["student_id"]
        wd = candidate["weekday"]
        st, et = candidate["start_time"], candidate["end_time"]

        for ex in self._data.extra_classes:
            if ignore_id and ex.get("id") == ignore_id:
                continue
            if not ex.get("enabled", True) or ex.get("student_id") != sid or ex.get("weekday") != wd:
                continue
            if st and et and ex.get("start_time") and ex.get("end_time") and st < ex["end_time"] and ex["start_time"] < et:
                warnings.append(f"Trùng lịch học thêm {ex['subject']} ({ex['start_time']}–{ex['end_time']}).")
            elif not st and not ex.get("start_time") and ex.get("subject", "").lower() == candidate.get("subject", "").lower():
                warnings.append(f"Trùng lịch học thêm {ex['subject']}.")

        # Check school schedules on same weekday within effective window
        eff_from = candidate["effective_from"]
        eff_to = candidate.get("effective_to")
        for sc in self._data.school_schedules:
            if not sc.get("enabled", True) or sc.get("student_id") != sid or sc.get("weekday") != wd:
                continue
            if eff_to and sc.get("effective_from", "") > eff_to:
                continue
            if sc.get("effective_to") and sc["effective_to"] < eff_from:
                continue
            if st and et and sc.get("start_time") and sc.get("end_time") and st < sc["end_time"] and sc["start_time"] < et:
                warnings.append(f"Trùng lịch học ở trường {sc['subject']} ({sc['start_time']}–{sc['end_time']}, tuần {sc['week_key']}).")
        return warnings

    def save_extra_class(
        self,
        payload: dict[str, Any],
        *,
        extra_id: str | None = None,
        scope: str = "series",
        occurrence_date: str | None = None,
    ) -> dict[str, Any]:
        """Create, update series, or override single occurrence of an extra class."""
        valid_ids = self._valid_student_ids()
        idx = (
            next((i for i, e in enumerate(self._data.extra_classes) if e.get("id") == extra_id), None)
            if extra_id
            else None
        )
        if extra_id and idx is None:
            raise ValueError(f"Không tìm thấy lịch học thêm '{extra_id}'.")

        if idx is not None and scope == "single" and occurrence_date:
            existing = copy.deepcopy(self._data.extra_classes[idx])
            ov = {
                "subject": str(payload.get("subject") or existing["subject"]).strip(),
                "teacher": str(payload.get("teacher") if "teacher" in payload else existing.get("teacher", "")).strip(),
                "address": str(payload.get("address") if "address" in payload else existing.get("address", "")).strip(),
                "start_time": _parse_hhmm(payload.get("start_time") or existing["start_time"], "Giờ bắt đầu"),
                "end_time": _parse_hhmm(payload.get("end_time") or existing["end_time"], "Giờ kết thúc"),
                "notes": str(payload.get("notes") if "notes" in payload else existing.get("notes", "")).strip(),
            }
            if ov["end_time"] <= ov["start_time"]:
                raise ValueError("Giờ kết thúc phải sau giờ bắt đầu.")
            existing.setdefault("overrides", {})[occurrence_date] = ov
            self._data.extra_classes[idx] = existing
            self._data.add_activity("extra_override", f"Sửa buổi {occurrence_date} môn {ov['subject']}")
            return copy.deepcopy(existing)

        merged_in = dict(payload)
        if idx is not None:
            cur = self._data.extra_classes[idx]
            merged_in.setdefault("cancelled_dates", cur.get("cancelled_dates", []))
            merged_in.setdefault("overrides", cur.get("overrides", {}))
        norm = normalize_extra_class_payload(
            merged_in,
            existing_id=extra_id if idx is not None else None,
            valid_student_ids=valid_ids,
        )
        conflicts = self.find_extra_conflicts(norm, ignore_id=norm["id"] if idx is not None else None)
        if conflicts:
            raise ValueError(f"Xung đột lịch học thêm: {conflicts[0]}")

        if idx is not None:
            self._data.extra_classes[idx] = norm
            self._data.add_activity("extra_update", f"Cập nhật lịch học thêm {norm['subject']}")
        else:
            self._data.extra_classes.append(norm)
            self._data.add_activity("extra_create", f"Thêm lịch học thêm {norm['subject']}")
        return copy.deepcopy(norm)

    def toggle_extra_class(self, extra_id: str, enabled: bool) -> dict[str, Any]:
        """Enable or disable a recurring extra class."""
        for item in self._data.extra_classes:
            if item.get("id") == extra_id:
                item["enabled"] = bool(enabled)
                self._data.add_activity("extra_toggle", f"{'Bật' if enabled else 'Tắt'} {item['subject']}")
                return copy.deepcopy(item)
        raise ValueError(f"Không tìm thấy lịch học thêm '{extra_id}'.")

    def delete_extra_class(
        self,
        extra_id: str,
        *,
        scope: str = "series",
        occurrence_date: str | None = None,
    ) -> dict[str, Any]:
        """Cancel a single occurrence or delete an extra class series."""
        for i, item in enumerate(self._data.extra_classes):
            if item.get("id") != extra_id:
                continue
            if scope == "single" and occurrence_date:
                cancelled = list(item.get("cancelled_dates") or [])
                if occurrence_date not in cancelled:
                    cancelled.append(occurrence_date)
                item["cancelled_dates"] = sorted(cancelled)
                self._data.add_activity("extra_cancel_one", f"Hủy buổi {occurrence_date} {item['subject']}")
                return {"deleted": True, "scope": "single", "extra_id": extra_id, "occurrence_date": occurrence_date}
            self._data.extra_classes.pop(i)
            self._data.add_activity("extra_delete", f"Xóa lịch học thêm {extra_id}")
            return {"deleted": True, "scope": "series", "extra_id": extra_id}
        raise ValueError(f"Không tìm thấy lịch học thêm '{extra_id}'.")

    def get_extra_occurrences_in_range(
        self,
        start_date: dt.date,
        end_date: dt.date,
        *,
        student_id: str = "all",
        include_cancelled: bool = False,
    ) -> dict[str, list[dict[str, Any]]]:
        """Expand recurring extra classes into concrete occurrences for [start_date, end_date]."""
        students_map = {str(m["id"]): m for m in self.list_students(include_disabled=True)}
        exceptions = self.list_exceptions(student_id=student_id, start_date=start_date, end_date=end_date)
        by_date: dict[str, list[dict[str, Any]]] = {}

        cur = start_date
        while cur <= end_date:
            cur_iso = cur.isoformat()
            wd = cur.weekday()
            day_items: list[dict[str, Any]] = []
            for ex in self._data.extra_classes:
                if not ex.get("enabled", True):
                    continue
                if student_id != "all" and ex.get("student_id") != student_id:
                    continue
                if int(ex.get("weekday", -1)) != wd:
                    continue
                d_from = dt.date.fromisoformat(ex["effective_from"])
                if cur < d_from:
                    continue
                if ex.get("effective_to") and cur > dt.date.fromisoformat(ex["effective_to"]):
                    continue
                interval_w = max(1, int(ex.get("interval_weeks", 1)))
                weeks_diff = ((cur - d_from).days // 7)
                if weeks_diff % interval_w != 0:
                    continue

                is_cancelled = cur_iso in (ex.get("cancelled_dates") or [])
                cancel_reason = "Đã hủy buổi này" if is_cancelled else None
                if not is_cancelled:
                    for exc in exceptions:
                        if exc.get("date") == cur_iso and exc.get("scope") == "day" and exc.get("student_id") in ("all", ex["student_id"]):
                            is_cancelled = True
                            cancel_reason = exc.get("reason")
                            break
                if is_cancelled and not include_cancelled:
                    continue

                ov = (ex.get("overrides") or {}).get(cur_iso) or {}
                stu = students_map.get(str(ex["student_id"]), {})
                day_items.append(
                    {
                        **copy.deepcopy(ex),
                        **ov,
                        "class_type": "extra",
                        "date": cur_iso,
                        "student_name": stu.get("name", ex["student_id"]),
                        "student_grade": stu.get("grade", ""),
                        "student_color": stu.get("color", "#7E22CE"),
                        "cancelled": is_cancelled,
                        "cancel_reason": cancel_reason,
                        "is_modified_occurrence": bool(ov),
                    }
                )
            if day_items:
                day_items.sort(key=lambda x: (x.get("start_time", ""), x.get("student_name", "")))
                by_date[cur_iso] = day_items
            cur += dt.timedelta(days=1)
        return by_date
