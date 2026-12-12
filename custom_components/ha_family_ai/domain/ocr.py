"""V1.0.1 AI OCR Timetable extraction (EXIF/rotate, dual school+extra groups, zero fabrication, multi-channel dedup)."""

from __future__ import annotations

import base64
import datetime as dt
import hashlib
import io
import json
import re
from typing import Any
import uuid

from ..ai.providers import AIProviderManager, MAX_IMAGE_BYTES
from ..const import DEFAULT_TIMEZONE
from ..lunar_service import _resolve_tzinfo
from .school import SchoolEngine, iso_week_key

try:  # Optional Pillow for server-side EXIF transpose & rotation
    from PIL import Image, ImageOps  # type: ignore[import-not-found]
except Exception:  # pragma: no cover
    Image = None
    ImageOps = None


def _extract_json_block(raw_text: str) -> dict[str, Any]:
    txt = str(raw_text or "").strip()
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", txt, re.S)
    if m:
        txt = m.group(1)
    else:
        start = txt.find("{")
        end = txt.rfind("}")
        if start >= 0 and end > start:
            txt = txt[start : end + 1]
    parsed = json.loads(txt)
    if not isinstance(parsed, dict):
        raise ValueError("AI không trả về JSON object hợp lệ.")
    return parsed


def _normalize_image_bytes(decoded: bytes, *, rotation_deg: int = 0) -> tuple[bytes, bool]:
    """Apply EXIF orientation, optional manual rotation, and size optimization when Pillow is available."""
    rot = int(rotation_deg or 0) % 360
    if Image is None or ImageOps is None:
        return decoded, False
    try:
        with Image.open(io.BytesIO(decoded)) as im:
            im = ImageOps.exif_transpose(im)
            if rot in (90, 180, 270):
                im = im.rotate(-rot, expand=True)
            if max(im.size) > 1600:
                im.thumbnail((1600, 1600))
            if im.mode not in ("RGB", "L"):
                im = im.convert("RGB")
            out = io.BytesIO()
            im.save(out, format="JPEG", quality=88, optimize=True)
            return out.getvalue(), True
    except Exception:  # noqa: BLE001
        return decoded, False


def _clean_hhmm(val: Any) -> str:
    txt = str(val or "").strip()
    m = re.match(r"^(\d{1,2}):(\d{2})$", txt)
    if not m:
        return ""
    hh, mm = int(m.group(1)), int(m.group(2))
    if 0 <= hh <= 23 and 0 <= mm <= 59:
        return f"{hh:02d}:{mm:02d}"
    return ""


class TimetableOCREngine:
    """Manages timetable image OCR drafts across HA Upload, Telegram & Zalo with shared dedup."""

    def __init__(self, store_data: Any, ai_manager: AIProviderManager) -> None:
        self._data = store_data
        self._ai = ai_manager
        self._school = SchoolEngine(store_data)
        self._tz = _resolve_tzinfo(DEFAULT_TIMEZONE)

    def _now_iso(self) -> str:
        return dt.datetime.now(self._tz).isoformat(timespec="seconds")

    def list_drafts(self) -> list[dict[str, Any]]:
        return list(reversed(getattr(self._data, "ocr_timetables", []) or []))

    def _match_student(self, student_hint: str | None) -> tuple[str | None, bool]:
        hint = str(student_hint or "").strip().lower()
        if not hint:
            return None, True
        for st in self._school.list_students(include_disabled=False):
            name = str(st.get("name", "")).lower()
            if name and (name in hint or hint in name):
                return str(st["id"]), False
            if st["id"] == "student_1" and ("trân" in hint or "tran" in hint or "10" in hint):
                return "student_1", False
            if st["id"] == "student_2" and ("bách" in hint or "bach" in hint or "7" in hint):
                return "student_2", False
        return None, True

    async def process_image(
        self,
        *,
        image_b64: str,
        filename: str = "timetable.jpg",
        source: str = "upload",
        student_id_hint: str | None = None,
        week_key_hint: str | None = None,
        rotation_deg: int = 0,
        reanalyze: bool = False,
        provider: str | None = None,
    ) -> dict[str, Any]:
        """Extract school + extra classes from image via AI without modifying existing schedules."""
        raw_b64 = str(image_b64 or "").split(",")[-1].strip()
        if not raw_b64:
            raise ValueError("Chưa có dữ liệu ảnh thời khóa biểu.")
        try:
            decoded = base64.b64decode(raw_b64, validate=True)
        except Exception as exc:  # noqa: BLE001
            raise ValueError("Ảnh base64 không hợp lệ.") from exc
        if len(decoded) > MAX_IMAGE_BYTES * 2:
            raise ValueError(f"Ảnh vượt quá giới hạn tối đa {MAX_IMAGE_BYTES * 2 // (1024 * 1024)}MB.")

        # Hash raw uploaded image for cross-channel dedup before normalization
        raw_hash = hashlib.sha256(decoded).hexdigest()
        norm_bytes, exif_applied = _normalize_image_bytes(decoded, rotation_deg=rotation_deg)
        if len(norm_bytes) > MAX_IMAGE_BYTES:
            raise ValueError(f"Ảnh sau tối ưu vẫn vượt quá {MAX_IMAGE_BYTES // (1024 * 1024)}MB.")
        norm_b64 = base64.b64encode(norm_bytes).decode("ascii")
        img_hash = hashlib.sha256(norm_bytes).hexdigest()

        existing = None if reanalyze else next(
            (
                d for d in self._data.ocr_timetables
                if d.get("image_sha256") in (img_hash, raw_hash) and d.get("status") != "error"
            ),
            None,
        )
        if existing is not None:
            return {**existing, "duplicate_image": True}

        fallback_week = str(week_key_hint or "").strip() or iso_week_key(dt.datetime.now(self._tz).date())
        prompt = (
            "Bạn là hệ thống OCR thời khóa biểu học sinh Việt Nam (hỗ trợ ảnh dọc/ngang/nghiêng).\n"
            "Hãy đọc bảng THEO TỪNG HÀNG VÀ CỘT, trả về DUY NHẤT một JSON object:\n"
            '{"student_name": "tên học sinh nếu có trong ảnh, nếu không để rỗng", '
            '"class_name": "lớp nếu có", '
            '"week_key": "YYYY-Www nếu ảnh ghi rõ tuần/ngày, nếu không để rỗng", '
            '"school_classes": [{"weekday": 0, "session": "morning|afternoon", "period": 1, "start_time": "HH:MM hoặc rỗng", "end_time": "HH:MM hoặc rỗng", "subject": "Tên môn", "teacher": "Tên GV hoặc rỗng", "room": "Phòng hoặc rỗng"}], '
            '"extra_classes": [{"weekday": 0, "session": "afternoon|evening", "start_time": "HH:MM hoặc rỗng", "end_time": "HH:MM hoặc rỗng", "subject": "Tên môn học thêm", "teacher": "Tên GV hoặc rỗng", "address": "Địa chỉ hoặc rỗng"}]}\n'
            "QUY TẮC BẮT BUỘC:\n"
            "1. weekday 0=Thứ Hai .. 5=Thứ Bảy, 6=Chủ Nhật.\n"
            "2. KHÔNG bỏ sót hàng không đánh số (CC, SHL, GDĐP, HĐTN).\n"
            "3. KHÔNG gộp các tiết liên tiếp cùng môn (ví dụ 2 tiết Toán/Văn liên tiếp phải tách thành 2 phần tử riêng).\n"
            "4. Kế thừa khung giờ từ tiêu đề hàng nếu có; ưu tiên giờ ghi trực tiếp trong ô.\n"
            "5. KHÔNG tự bịa giờ học, KHÔNG tự bịa địa chỉ học thêm, KHÔNG tự đoán tuần nếu ảnh không ghi rõ."
        )

        res = await self._ai.execute_task(
            task_type="ocr_timetable",
            title=f"OCR TKB ({filename} · {source})",
            prompt=prompt,
            images_b64=[norm_b64],
            provider=provider,
            metadata={"filename": filename, "source": source, "image_sha256": img_hash[:12], "exif_applied": exif_applied},
        )

        ocr_id = f"ocr_{uuid.uuid4().hex[:10]}"
        if res.get("error") or not res.get("raw_text"):
            draft = {
                "ocr_id": ocr_id,
                "status": "error",
                "error": res.get("error") or "AI Vision không phản hồi.",
                "filename": filename,
                "source": source,
                "image_sha256": img_hash,
                "raw_sha256": raw_hash,
                "created_at": self._now_iso(),
                "student_id": student_id_hint,
                "needs_student_confirm": not bool(student_id_hint),
                "needs_week_confirm": True,
                "week_key": fallback_week,
                "school_classes": [],
                "extra_classes": [],
                "items": [],
                "warnings": [res.get("error") or "AI offline/lỗi, lịch và bản nháp hiện tại được giữ nguyên."],
                "conflicts": [],
                "provider": res["job"].get("provider"),
                "reanalyze_failed": bool(reanalyze),
            }
            if not (reanalyze and any(d.get("image_sha256") in (img_hash, raw_hash) and d.get("status") != "error" for d in self._data.ocr_timetables)):
                self._data.ocr_timetables.append(draft)
            return draft

        try:
            parsed = _extract_json_block(res["raw_text"])
        except Exception as exc:  # noqa: BLE001
            draft = {
                "ocr_id": ocr_id,
                "status": "error",
                "error": f"Không đọc được JSON từ AI: {exc}",
                "filename": filename,
                "source": source,
                "image_sha256": img_hash,
                "raw_sha256": raw_hash,
                "created_at": self._now_iso(),
                "student_id": student_id_hint,
                "needs_student_confirm": True,
                "needs_week_confirm": True,
                "week_key": fallback_week,
                "school_classes": [],
                "extra_classes": [],
                "items": [],
                "warnings": ["Dữ liệu OCR không đúng định dạng JSON; không thay đổi lịch và bản nháp hiện tại."],
                "conflicts": [],
                "provider": res["job"].get("provider"),
                "reanalyze_failed": bool(reanalyze),
            }
            if not (reanalyze and any(d.get("image_sha256") in (img_hash, raw_hash) and d.get("status") != "error" for d in self._data.ocr_timetables)):
                self._data.ocr_timetables.append(draft)
            return draft

        matched_stu, needs_stu_confirm = self._match_student(
            f"{parsed.get('student_name') or ''} {parsed.get('class_name') or ''}".strip()
        )
        if student_id_hint:
            matched_stu = student_id_hint
            needs_stu_confirm = False

        raw_week = str(parsed.get("week_key") or "").strip()
        needs_week_confirm = not bool(raw_week)
        parsed_week = raw_week or fallback_week

        raw_school = parsed.get("school_classes")
        if raw_school is None:
            raw_school = parsed.get("items")
        raw_school = raw_school if isinstance(raw_school, list) else []
        raw_extra = parsed.get("extra_classes") if isinstance(parsed.get("extra_classes"), list) else []

        school_classes: list[dict[str, Any]] = []
        extra_classes: list[dict[str, Any]] = []
        warnings: list[str] = []
        conflicts: list[str] = []

        if needs_stu_confirm:
            warnings.append("Chưa xác định chắc chắn học sinh — cần chọn trước khi lưu.")
        if needs_week_confirm:
            warnings.append(f"Ảnh không ghi rõ tuần áp dụng — đang gợi ý {parsed_week}, cần xác nhận.")

        for idx, it in enumerate(raw_school):
            if not isinstance(it, dict):
                continue
            subj = str(it.get("subject") or "").strip()
            if not subj:
                warnings.append(f"Dòng lịch trường {idx + 1} thiếu tên môn học.")
                continue
            wd = max(0, min(6, int(it.get("weekday", 0))))
            per = max(1, min(12, int(it.get("period", 1))))
            st_t = _clean_hhmm(it.get("start_time"))
            en_t = _clean_hhmm(it.get("end_time"))
            row = {
                "weekday": wd,
                "session": str(it.get("session") or ("afternoon" if per > 5 else "morning")),
                "period": per,
                "start_time": st_t,
                "end_time": en_t,
                "subject": subj,
                "teacher": str(it.get("teacher") or "").strip(),
                "room": str(it.get("room") or "").strip(),
            }
            if matched_stu:
                c_list = self._school.find_conflicts(
                    {"student_id": matched_stu, "week_key": parsed_week, "weekday": wd, "period": per, "start_time": st_t, "end_time": en_t}
                )
                if c_list:
                    conflicts.append(f"Trường Thứ {wd + 2} T{per} ({subj}): trùng tiết")
            school_classes.append(row)

        missing_extra_time = 0
        for idx, it in enumerate(raw_extra):
            if not isinstance(it, dict):
                continue
            subj = str(it.get("subject") or "").strip()
            if not subj:
                warnings.append(f"Dòng học thêm {idx + 1} thiếu tên môn học.")
                continue
            wd = max(0, min(6, int(it.get("weekday", 0))))
            st_t = _clean_hhmm(it.get("start_time"))
            en_t = _clean_hhmm(it.get("end_time"))
            if not st_t or not en_t:
                missing_extra_time += 1
            row = {
                "weekday": wd,
                "session": str(it.get("session") or "evening"),
                "start_time": st_t,
                "end_time": en_t,
                "subject": subj,
                "teacher": str(it.get("teacher") or "").strip(),
                "address": str(it.get("address") or "").strip(),
                "needs_supplement": not (bool(st_t) and bool(en_t) and bool(str(it.get("address") or "").strip())),
            }
            if matched_stu:
                c_list = self._school.find_extra_conflicts(
                    {"student_id": matched_stu, "subject": subj, "weekday": wd, "start_time": st_t, "end_time": en_t, "effective_from": dt.datetime.now(self._tz).date().isoformat()}
                )
                if c_list:
                    conflicts.append(f"Học thêm Thứ {wd + 2} ({subj}): {', '.join(c_list)}")
            extra_classes.append(row)
        if missing_extra_time:
            warnings.append(f"{missing_extra_time} buổi học thêm thiếu giờ hoặc địa chỉ — vẫn lưu được với trạng thái cần bổ sung.")

        if not school_classes and not extra_classes:
            warnings.append("Không bóc tách được tiết học hay buổi học thêm nào từ ảnh.")

        # Normalized content fingerprint (catches Telegram/Zalo re-compressed duplicates!)
        norm_fp_src = json.dumps(
            {
                "student_id": matched_stu,
                "school": sorted(
                    (int(x["weekday"]), x["session"], int(x["period"]), x["subject"].lower())
                    for x in school_classes
                ),
                "extra": sorted(
                    (int(x["weekday"]), x["subject"].lower(), x["teacher"].lower(), x["start_time"])
                    for x in extra_classes
                ),
            },
            sort_keys=True,
            ensure_ascii=False,
        )
        content_fp = hashlib.sha256(norm_fp_src.encode("utf-8")).hexdigest()
        dup_content = None if reanalyze else next(
            (
                d for d in self._data.ocr_timetables
                if d.get("content_fingerprint") == content_fp
                and d.get("week_key") == parsed_week
                and d.get("status") != "error"
            ),
            None,
        )
        if dup_content is not None:
            return {**dup_content, "duplicate_image": True, "duplicate_reason": "content"}

        draft = {
            "ocr_id": ocr_id,
            "status": "pending_confirmation",
            "error": None,
            "filename": filename,
            "source": source,
            "image_sha256": img_hash,
            "raw_sha256": raw_hash,
            "content_fingerprint": content_fp,
            "exif_applied": exif_applied,
            "created_at": self._now_iso(),
            "student_id": matched_stu,
            "needs_student_confirm": needs_stu_confirm,
            "needs_week_confirm": needs_week_confirm,
            "week_key": parsed_week,
            "school_classes": school_classes,
            "extra_classes": extra_classes,
            "items": school_classes,
            "warnings": warnings,
            "conflicts": conflicts,
            "provider": res["job"].get("provider"),
        }
        self._data.ocr_timetables.append(draft)
        self._data.ocr_timetables = self._data.ocr_timetables[-50:]
        return draft

    def confirm_import(
        self,
        ocr_id: str,
        *,
        student_id: str,
        week_key: str,
        mode: str = "merge",
        group: str = "all",
        school_items: list[dict[str, Any]] | None = None,
        extra_items: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Confirm and apply OCR school and/or extra classes to SchoolEngine without duplicates."""
        draft = next((d for d in self._data.ocr_timetables if d.get("ocr_id") == ocr_id), None)
        if draft is None:
            raise ValueError("Không tìm thấy bản nháp OCR.")
        if draft.get("status") == "imported":
            raise ValueError("Bản OCR này đã được nhập trước đó (chống nhập trùng).")
        if not student_id or not week_key:
            raise ValueError("Phải chọn học sinh và tuần áp dụng trước khi xác nhận.")

        s_list = (
            list(school_items if school_items is not None else (draft.get("school_classes") or draft.get("items") or []))
            if group in ("all", "school")
            else []
        )
        e_list = (
            list(extra_items if extra_items is not None else (draft.get("extra_classes") or []))
            if group in ("all", "extra")
            else []
        )
        if not s_list and not e_list:
            raise ValueError("Không có tiết học hay buổi học thêm nào để nhập.")

        if mode == "replace_week" and group in ("all", "school"):
            self._data.school_schedules = [
                s
                for s in self._data.school_schedules
                if not (s.get("student_id") == student_id and s.get("week_key") == week_key)
            ]

        saved_school = 0
        saved_extra = 0
        skipped_conflicts: list[str] = []

        for it in s_list:
            payload = {
                "student_id": student_id,
                "week_key": week_key,
                "weekday": int(it["weekday"]),
                "session": str(it.get("session") or ("afternoon" if int(it.get("period", 1)) > 5 else "morning")),
                "period": int(it.get("period", 1)),
                "start_time": _clean_hhmm(it.get("start_time")),
                "end_time": _clean_hhmm(it.get("end_time")),
                "subject": str(it["subject"]).strip(),
                "teacher": str(it.get("teacher", "")).strip(),
                "room": str(it.get("room", "")).strip(),
                "source": "ai_ocr",
            }
            try:
                self._school.save_schedule(payload)
                saved_school += 1
            except ValueError as exc:
                skipped_conflicts.append(str(exc))

        today_iso = dt.datetime.now(self._tz).date().isoformat()
        for it in e_list:
            payload = {
                "student_id": student_id,
                "subject": str(it["subject"]).strip(),
                "teacher": str(it.get("teacher", "")).strip(),
                "address": str(it.get("address", "")).strip(),
                "weekday": int(it["weekday"]),
                "start_time": _clean_hhmm(it["start_time"]),
                "end_time": _clean_hhmm(it["end_time"]),
                "effective_from": str(it.get("effective_from") or today_iso),
                "recurrence": "weekly",
                "enabled": True,
            }
            try:
                self._school.save_extra_class(payload)
                saved_extra += 1
            except ValueError as exc:
                skipped_conflicts.append(str(exc))

        if group == "school":
            draft["school_imported"] = True
            draft["status"] = "imported" if draft.get("extra_imported") or not (draft.get("extra_classes")) else "pending_confirmation"
        elif group == "extra":
            draft["extra_imported"] = True
            draft["status"] = "imported" if draft.get("school_imported") or not (draft.get("school_classes")) else "pending_confirmation"
        else:
            draft["school_imported"] = True
            draft["extra_imported"] = True
            draft["status"] = "imported"
        draft["student_id"] = student_id
        draft["week_key"] = week_key
        draft["imported_at"] = self._now_iso()
        draft["saved_count"] = saved_school + saved_extra
        draft["saved_school_count"] = saved_school
        draft["saved_extra_count"] = saved_extra
        draft["skipped_conflicts"] = skipped_conflicts
        return {
            "draft": draft,
            "saved_count": saved_school + saved_extra,
            "saved_school_count": saved_school,
            "saved_extra_count": saved_extra,
            "skipped_conflicts": skipped_conflicts,
        }

    def delete_draft(self, ocr_id: str) -> dict[str, Any]:
        before = len(self._data.ocr_timetables)
        self._data.ocr_timetables = [d for d in self._data.ocr_timetables if d.get("ocr_id") != ocr_id]
        if len(self._data.ocr_timetables) == before:
            raise ValueError("Không tìm thấy bản nháp OCR.")
        return {"deleted": ocr_id}
