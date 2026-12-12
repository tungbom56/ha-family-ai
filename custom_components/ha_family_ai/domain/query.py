"""V2.0.3 Deterministic Family Query Engine for HA Assist, LLM Tools, Telegram & Zalo."""

from __future__ import annotations

import datetime as dt
import re
import unicodedata
from typing import Any

from .events import compute_next_occurrence, generate_occurrences
from .school import iso_week_key, week_bounds

_WEEKDAY_VI = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]


def _norm(text: str) -> str:
    cleaned = str(text or "").replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFKD", cleaned).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"\s+", " ", s).strip()


class FamilyQueryEngine:
    """Read-only Vietnamese & structured query engine backed by Single Source of Truth."""

    def __init__(
        self,
        *,
        event_engine: Any,
        school_engine: Any,
        lunar_service: Any,
        notification_engine: Any,
    ) -> None:
        self._events = event_engine
        self._school = school_engine
        self._lunar = lunar_service
        self._notif = notification_engine

    def _now(self) -> dt.datetime:
        return self._notif.now()

    def _students(self) -> list[dict[str, Any]]:
        return self._school.list_students(include_disabled=False)

    def resolve_students(self, query: str) -> list[dict[str, Any]]:
        """Resolve student(s) dynamically from configured family members (no hardcoding)."""
        students = self._students()
        q = _norm(query)
        if not q or any(k in q for k in ("hai chau", "hai con", "cac chau", "tat ca", "gia dinh")):
            return students
        matched: list[dict[str, Any]] = []
        for stu in students:
            full = _norm(stu.get("name") or "")
            parts = [p for p in full.split(" ") if len(p) >= 2]
            aliases = {full, _norm(stu.get("id") or "")} | set(parts)
            if any(re.search(rf"\b{re.escape(al)}\b", q) for al in aliases if al):
                matched.append(stu)
        return matched if matched else students

    def resolve_date_range(self, query: str) -> tuple[dt.date, dt.date, str]:
        """Resolve Vietnamese date expressions into (start_date, end_date, label)."""
        today = self._now().date()
        q = _norm(query)
        if "tuan sau" in q or "tuan toi" in q or "next week" in q:
            next_mon = week_bounds(iso_week_key(today + dt.timedelta(days=7)))[0]
            return next_mon, next_mon + dt.timedelta(days=6), f"tuần sau ({iso_week_key(next_mon)})"
        if "tuan nay" in q or "ca tuan" in q or "this week" in q:
            mon, sun = week_bounds(iso_week_key(today))
            return mon, sun, f"tuần này ({iso_week_key(today)})"
        if "ngay mai" in q or "chieu mai" in q or "sang mai" in q or re.search(r"\bmai\b", q):
            tmr = today + dt.timedelta(days=1)
            return tmr, tmr, f"ngày mai ({tmr.strftime('%d/%m/%Y')})"
        for wd_idx, pat in enumerate([r"thu\s*2|thu\s*hai", r"thu\s*3|thu\s*ba", r"thu\s*4|thu\s*tu", r"thu\s*5|thu\s*nam", r"thu\s*6|thu\s*sau", r"thu\s*7|thu\s*bay", r"chu\s*nhat|\bcn\b"]):
            if re.search(pat, q):
                diff = (wd_idx - today.weekday()) % 7
                target = today + dt.timedelta(days=diff)
                return target, target, f"{_WEEKDAY_VI[wd_idx]} ({target.strftime('%d/%m/%Y')})"
        m_iso = re.search(r"\b(\d{4}-\d{2}-\d{2})\b", q)
        if m_iso:
            d = dt.date.fromisoformat(m_iso.group(1))
            return d, d, d.strftime("%d/%m/%Y")
        return today, today, f"hôm nay ({today.strftime('%d/%m/%Y')})"

    def _has_any_school_data(self, student_id: str) -> bool:
        data = self._school._data  # noqa: SLF001 - single source of truth read
        return any(s.get("student_id") == student_id for s in data.school_schedules) or any(
            e.get("student_id") == student_id for e in data.extra_classes
        )

    def get_school_schedule(self, student_query: str = "all", when: str = "hôm nay") -> dict[str, Any]:
        s_d, e_d, lbl = self.resolve_date_range(when)
        stus = self.resolve_students(student_query)
        out: list[dict[str, Any]] = []
        for stu in stus:
            sid = str(stu["id"])
            occ = self._school.get_occurrences_in_range(s_d, e_d, student_id=sid)
            items = [x for d_iso in sorted(occ) for x in occ[d_iso]]
            out.append({"student_id": sid, "student_name": stu["name"], "has_data": self._has_any_school_data(sid), "classes": items})
        return {"range_label": lbl, "start_date": s_d.isoformat(), "end_date": e_d.isoformat(), "students": out}

    def get_extra_classes(self, student_query: str = "all", when: str = "hôm nay") -> dict[str, Any]:
        s_d, e_d, lbl = self.resolve_date_range(when)
        stus = self.resolve_students(student_query)
        out: list[dict[str, Any]] = []
        for stu in stus:
            sid = str(stu["id"])
            occ = self._school.get_extra_occurrences_in_range(s_d, e_d, student_id=sid)
            items = [x for d_iso in sorted(occ) for x in occ[d_iso]]
            out.append({"student_id": sid, "student_name": stu["name"], "has_data": self._has_any_school_data(sid), "extra_classes": items})
        return {"range_label": lbl, "start_date": s_d.isoformat(), "end_date": e_d.isoformat(), "students": out}

    def get_student_schedule(self, student_query: str = "all", when: str = "hôm nay") -> dict[str, Any]:
        sch = self.get_school_schedule(student_query, when)
        ext = self.get_extra_classes(student_query, when)
        return {"range_label": sch["range_label"], "school": sch["students"], "extra": ext["students"]}

    def get_next_class(self, student_query: str = "all") -> dict[str, Any]:
        now_dt = self._now()
        today = now_dt.date()
        today_iso = today.isoformat()
        now_hhmm = now_dt.strftime("%H:%M")
        res: list[dict[str, Any]] = []
        for stu in self.resolve_students(student_query):
            sid = str(stu["id"])
            sch_occ = self._school.get_occurrences_in_range(today, today + dt.timedelta(days=7), student_id=sid)
            ext_occ = self._school.get_extra_occurrences_in_range(today, today + dt.timedelta(days=7), student_id=sid)
            nxt = None
            for d_iso in sorted(set(sch_occ) | set(ext_occ)):
                cands = list(sch_occ.get(d_iso, [])) + list(ext_occ.get(d_iso, []))
                cands.sort(key=lambda x: (str(x.get("start_time") or "99:99"), int(x.get("period", 99))))
                for item in cands:
                    end_t = str(item.get("end_time") or item.get("start_time") or "").strip()
                    if d_iso == today_iso and end_t and end_t <= now_hhmm:
                        continue
                    nxt = item
                    break
                if nxt:
                    break
            res.append({"student_id": sid, "student_name": stu["name"], "has_data": self._has_any_school_data(sid), "next_class": nxt})
        return {"now": now_dt.isoformat(timespec="minutes"), "students": res}

    def get_pickup_dropoff(self, mode: str, student_query: str = "all", when: str = "hôm nay") -> dict[str, Any]:
        now_dt = self._now()
        today_iso = now_dt.date().isoformat()
        now_hhmm = now_dt.strftime("%H:%M")
        s_d, e_d, lbl = self.resolve_date_range(when)
        items_out: list[dict[str, Any]] = []
        for stu in self.resolve_students(student_query):
            sid = str(stu["id"])
            occ = self._school.get_extra_occurrences_in_range(s_d, e_d, student_id=sid)
            for d_iso in sorted(occ):
                for item in occ[d_iso]:
                    t_str = str((item.get("start_time") if mode == "pickup" else item.get("end_time")) or "").strip()
                    if not t_str:
                        continue
                    items_out.append({
                        "student_name": stu["name"],
                        "date": d_iso,
                        "time": t_str,
                        "is_past": d_iso == today_iso and t_str <= now_hhmm,
                        "subject": item.get("subject"),
                        "teacher": item.get("teacher"),
                        "address": item.get("address"),
                    })
        return {"mode": mode, "range_label": lbl, "items": items_out}

    def get_family_events(self, when: str = "hôm nay", *, category: str | None = None) -> dict[str, Any]:
        s_d, e_d, lbl = self.resolve_date_range(when)
        events = self._events._data.events  # noqa: SLF001
        hits: list[dict[str, Any]] = []
        for ev in events:
            if not (ev.get("status") or {}).get("enabled", True):
                continue
            if category and ev.get("category") != category:
                continue
            hits.extend(generate_occurrences(ev, s_d, e_d))
        hits.sort(key=lambda x: (x["start_date"], x.get("start_time") or ""))
        return {"range_label": lbl, "events": hits}

    def get_upcoming_birthdays(self, limit: int = 5) -> list[dict[str, Any]]:
        today = self._now().date()
        res: list[dict[str, Any]] = []
        for ev in self._events._data.events:  # noqa: SLF001
            if ev.get("category") != "sinh_nhat":
                continue
            nxt = compute_next_occurrence(ev, today)
            if nxt:
                res.append(nxt)
        res.sort(key=lambda x: (x["days_left"], x["start_date"]))
        return res[:limit]

    def get_reminders(self, when: str = "hôm nay", *, only_pending: bool = True) -> dict[str, Any]:
        s_d, e_d, lbl = self.resolve_date_range(when)
        tasks: list[dict[str, Any]] = []
        for ev in self._events._data.events:  # noqa: SLF001
            if str(ev.get("category") or "") not in ("nhac_viec", "cong_viec"):
                continue
            st = ev.get("status") or {}
            completed = bool(st.get("completed_at")) or st.get("enabled") is False
            if only_pending and completed:
                continue
            for occ in generate_occurrences(ev, s_d, e_d):
                tasks.append(occ)
        return {"range_label": lbl, "tasks": tasks}

    def get_family_agenda(self, when: str = "hôm nay") -> dict[str, Any]:
        return {
            "events": self.get_family_events(when),
            "reminders": self.get_reminders(when),
            "schedule": self.get_student_schedule("all", when),
        }

    def get_lunar_info(self, when: str = "hôm nay") -> dict[str, Any]:
        s_d, _, lbl = self.resolve_date_range(when)
        info = self._lunar.get_day(s_d.day, s_d.month, s_d.year)
        return {"range_label": lbl, "solar_date": s_d.isoformat(), **info}

    def answer_question(self, question: str) -> dict[str, Any]:
        """Answer Vietnamese family schedule/event/lunar questions deterministically."""
        q = _norm(question)
        if "am lich" in q or "ngay am" in q:
            info = self.get_lunar_info(question)
            leap = " (Nhuận)" if info.get("is_leap_month") else ""
            ans = f"{info['range_label'].capitalize()} là ngày {info['lunar_day']}/{info['lunar_month']}{leap} âm lịch năm {info['can_chi']['year']} (ngày {info['can_chi']['day']})."
            return {"answer": ans, "intent": "lunar", "data": info}

        if "sinh nhat" in q:
            bds = self.get_upcoming_birthdays(limit=3)
            if not bds:
                return {"answer": "Hiện chưa có sự kiện sinh nhật nào trong dữ liệu gia đình.", "intent": "birthdays", "data": []}
            lines = []
            for b in bds:
                dl = b["days_left"]
                dl_txt = "hôm nay" if dl == 0 else f"còn {dl} ngày"
                lines.append(f"- {b['title']}: ngày {b['start_date']} ({dl_txt})")
            return {"answer": "Sinh nhật sắp tới:\n" + "\n".join(lines), "intent": "birthdays", "data": bds}

        if "su kien" in q:
            evs = self.get_family_events(question)
            if not evs["events"]:
                return {"answer": f"Trong {evs['range_label']} gia đình không có sự kiện nào.", "intent": "events", "data": evs}
            lines = [f"- {e['title']} ({e['start_date']})" for e in evs["events"]]
            return {"answer": f"Sự kiện {evs['range_label']}:\n" + "\n".join(lines), "intent": "events", "data": evs}

        if any(k in q for k in ("viec gi", "nhac viec", "chua hoan thanh", "can lam")):
            rems = self.get_reminders(question, only_pending=True)
            if not rems["tasks"]:
                return {"answer": f"Trong {rems['range_label']} không có việc cần làm nào chưa hoàn thành.", "intent": "reminders", "data": rems}
            lines = [f"- {t['title']} ({t['start_date']})" for t in rems["tasks"]]
            return {"answer": f"Việc chưa hoàn thành {rems['range_label']}:\n" + "\n".join(lines), "intent": "reminders", "data": rems}

        if "giao vien" in q or "co giao" in q or "thay giao" in q or re.search(r"\bthay\b", q):
            # Look up teacher across school & extra classes for matched students
            stus = self.resolve_students(question)
            matches: list[str] = []
            for stu in stus:
                sid = str(stu["id"])
                for s in self._school._data.school_schedules:  # noqa: SLF001
                    if s.get("student_id") == sid and _norm(s.get("subject") or "") and _norm(s.get("subject") or "") in q and s.get("teacher"):
                        matches.append(f"{stu['name']} - {s['subject']} (ở trường): {s['teacher']}")
                for ex in self._school._data.extra_classes:  # noqa: SLF001
                    if ex.get("student_id") == sid and _norm(ex.get("subject") or "") and _norm(ex.get("subject") or "") in q and ex.get("teacher"):
                        matches.append(f"{stu['name']} - {ex['subject']} (học thêm): {ex['teacher']}")
            uniq = list(dict.fromkeys(matches))
            ans = "Giáo viên giảng dạy:\n" + "\n".join(f"- {m}" for m in uniq) if uniq else "Chưa tìm thấy thông tin giáo viên phù hợp trong dữ liệu."
            return {"answer": ans, "intent": "teacher", "data": uniq}

        if "don" in q or "dua" in q:
            mode = "dropoff" if "don" in q else "pickup"
            pd = self.get_pickup_dropoff(mode, question, question)
            lbl_m = "đón về" if mode == "dropoff" else "đưa đi học"
            if not pd["items"]:
                return {"answer": f"Trong {pd['range_label']} chưa có lịch {lbl_m}.", "intent": mode, "data": pd}
            lines = []
            for x in pd["items"]:
                past_txt = " (đã qua)" if x["is_past"] else ""
                gv_txt = f" · GV {x['teacher']}" if x.get("teacher") else ""
                lines.append(f"- {x['student_name']} ({x['subject']}): {x['time']}{past_txt}{gv_txt}")
            return {"answer": f"Lịch {lbl_m} {pd['range_label']}:\n" + "\n".join(lines), "intent": mode, "data": pd}

        if "tiep theo" in q:
            nxt = self.get_next_class(question)
            lines = []
            for s in nxt["students"]:
                if not s["has_data"]:
                    lines.append(f"- {s['student_name']}: chưa có dữ liệu lịch học.")
                elif not s["next_class"]:
                    lines.append(f"- {s['student_name']}: không có buổi học nào sắp tới trong 7 ngày.")
                else:
                    c = s["next_class"]
                    t_txt = f" ({c['start_time']}–{c['end_time']})" if c.get("start_time") else ""
                    lines.append(f"- {s['student_name']}: {c['subject']} ngày {c['date']}{t_txt}")
            return {"answer": "\n".join(lines), "intent": "next_class", "data": nxt}

        # Default: school + extra schedule query
        sched = self.get_student_schedule(question, question)
        only_extra = "hoc them" in q
        lines: list[str] = []
        for idx, sch_s in enumerate(sched["school"]):
            ext_s = sched["extra"][idx]
            if not sch_s["has_data"]:
                lines.append(f"- {sch_s['student_name']}: chưa nhập dữ liệu lịch học.")
                continue
            parts = []
            if not only_extra and sch_s["classes"]:
                parts.append("Ở trường: " + ", ".join(f"{c['subject']} ({'Chiều' if c.get('session') == 'afternoon' or int(c.get('period', 1)) > 5 else 'Sáng'} T{int(c.get('period', 1)) - 5 if int(c.get('period', 1)) > 5 else int(c.get('period', 1))})" for c in sch_s["classes"]))
            if ext_s["extra_classes"]:
                ex_parts = []
                for x in ext_s["extra_classes"]:
                    gv_txt = f", GV {x['teacher']}" if x.get("teacher") else ""
                    ex_parts.append(f"{x['subject']} ({x.get('start_time') or '??'}–{x.get('end_time') or '??'}{gv_txt})")
                parts.append("Học thêm: " + ", ".join(ex_parts))
            if not parts:
                lines.append(f"- {sch_s['student_name']}: không có lịch {'học thêm ' if only_extra else ''}{sched['range_label']}.")
            else:
                lines.append(f"- {sch_s['student_name']}: " + " | ".join(parts))
        return {"answer": f"Lịch {sched['range_label']}:\n" + "\n".join(lines), "intent": "schedule", "data": sched}
