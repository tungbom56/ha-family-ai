"""V0.5 AI Study Grading, Resubmission Comparison & Progress Reports."""

from __future__ import annotations

import base64
import datetime as dt
import hashlib
import json
import re
from typing import Any
import uuid

from ..ai.providers import AIProviderManager, MAX_IMAGE_BYTES
from ..const import DEFAULT_TIMEZONE
from ..lunar_service import _resolve_tzinfo
from .school import SchoolEngine

STUDY_DISCLAIMER = "Lưu ý: AI có thể nhận diện nhầm chữ viết tay hoặc ảnh mờ; kết quả chỉ mang tính gợi ý tham khảo, không khẳng định đúng tuyệt đối."


def _parse_study_json(raw_text: str) -> dict[str, Any]:
    txt = str(raw_text or "").strip()
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", txt, re.S)
    if m:
        txt = m.group(1)
    else:
        s, e = txt.find("{"), txt.rfind("}")
        if s >= 0 and e > s:
            txt = txt[s : e + 1]
    try:
        obj = json.loads(txt)
        if isinstance(obj, dict):
            return obj
    except Exception:  # noqa: BLE001
        pass
    return {
        "summary": txt[:400] if txt else "Chưa nhận được phân tích chi tiết.",
        "errors_found": [],
        "hints": ["Hãy kiểm tra lại từng bước giải và đối chiếu với đề bài."],
        "score_estimate": None,
        "confidence": 0.5,
        "uncertainty_note": "AI trả về dạng văn bản tự do hoặc ảnh chưa đủ rõ.",
    }


class StudyAIEngine:
    """Manages AI homework analysis, resubmission comparisons, and privacy-safe history."""

    def __init__(self, store_data: Any, ai_manager: AIProviderManager) -> None:
        self._data = store_data
        self._ai = ai_manager
        self._school = SchoolEngine(store_data)
        self._tz = _resolve_tzinfo(DEFAULT_TIMEZONE)

    def _now(self) -> dt.datetime:
        return dt.datetime.now(self._tz)

    def _now_iso(self) -> str:
        return self._now().isoformat(timespec="seconds")

    async def submit_work(
        self,
        *,
        student_id: str,
        subject: str,
        problem_image_b64: str | None = None,
        work_image_b64: str | None = None,
        notes: str = "",
        source: str = "upload",
        parent_submission_id: str | None = None,
        provider: str | None = None,
    ) -> dict[str, Any]:
        """Analyze student homework images via shared AI queue without storing raw images long-term."""
        stu = next((s for s in self._school.list_students() if s["id"] == student_id), None)
        if stu is None:
            raise ValueError("Học sinh không hợp lệ.")
        subj = str(subject or "").strip()
        if not subj:
            raise ValueError("Vui lòng chọn hoặc nhập môn học.")

        images: list[str] = []
        hashes: list[str] = []
        for label, raw in (("đề bài", problem_image_b64), ("bài làm", work_image_b64)):
            clean = str(raw or "").split(",")[-1].strip()
            if not clean:
                continue
            try:
                dec = base64.b64decode(clean, validate=True)
            except Exception as exc:  # noqa: BLE001
                raise ValueError(f"Ảnh {label} không đúng định dạng base64.") from exc
            if len(dec) > MAX_IMAGE_BYTES:
                raise ValueError(f"Ảnh {label} vượt quá giới hạn {MAX_IMAGE_BYTES // (1024 * 1024)}MB.")
            images.append(clean)
            hashes.append(hashlib.sha256(dec).hexdigest()[:16])

        if not images and not str(notes or "").strip():
            raise ValueError("Vui lòng tải ảnh đề bài/bài làm hoặc nhập nội dung cần hỏi.")

        # Determine attempt number & previous submission for comparison
        prev_sub = None
        if parent_submission_id:
            prev_sub = next((s for s in self._data.study_submissions if s.get("id") == parent_submission_id), None)
        if prev_sub is None:
            same = [s for s in self._data.study_submissions if s.get("student_id") == student_id and s.get("subject", "").lower() == subj.lower()]
            if same:
                prev_sub = same[-1]
        attempt = int(prev_sub.get("attempt_number", 1)) + 1 if prev_sub else 1

        prompt = (
            f"Bạn là trợ lý học tập môn {subj} cho học sinh {stu.get('grade', '')}.\n"
            "Hãy phân tích đề bài và bài làm trong ảnh (hoặc ghi chú), chỉ ra lỗi sai (nếu có), "
            "và đưa ra gợi ý từng bước để học sinh TỰ sửa bài (không chỉ chép đáp án). "
            "Nếu chữ mờ hoặc thiếu dữ liệu, hãy nêu rõ mức độ không chắc chắn.\n"
            f"Ghi chú thêm: {notes or 'Không có'}\n"
            "Trả về JSON: {\"summary\": \"...\", \"score_estimate\": 8.5, "
            "\"errors_found\": [\"...\"], \"hints\": [\"...\"], \"confidence\": 0.85, \"uncertainty_note\": \"...\"}"
        )

        res = await self._ai.execute_task(
            task_type="study_grading",
            title=f"Chấm bài {subj} (Lần {attempt})",
            prompt=prompt,
            images_b64=images,
            provider=provider,
            metadata={"student_id": student_id, "subject": subj, "attempt": attempt, "source": source},
        )

        sub_id = f"sub_{uuid.uuid4().hex[:10]}"
        if res.get("error") or not res.get("raw_text"):
            record = {
                "id": sub_id,
                "student_id": student_id,
                "student_name": stu["name"],
                "subject": subj,
                "attempt_number": attempt,
                "parent_submission_id": prev_sub["id"] if prev_sub else None,
                "source": source,
                "image_hashes": hashes,
                "notes": str(notes or "")[:300],
                "created_at": self._now_iso(),
                "status": "error",
                "error": res.get("error") or "AI không phản hồi.",
                "summary": "",
                "errors_found": [],
                "hints": [],
                "score_estimate": None,
                "confidence": 0.0,
                "uncertainty_note": "Không thể phân tích do AI đang offline hoặc quá thời gian.",
                "disclaimer": STUDY_DISCLAIMER,
                "comparison_with_previous": None,
            }
            self._data.study_submissions.append(record)
            return record

        parsed = _parse_study_json(res["raw_text"])
        conf = float(parsed.get("confidence", 0.75) or 0.75)
        score = parsed.get("score_estimate")
        if score is not None:
            try:
                score = round(max(0.0, min(10.0, float(score))), 1)
            except (TypeError, ValueError):
                score = None
        uncertainty = str(parsed.get("uncertainty_note") or "").strip()
        if conf < 0.8 and not uncertainty:
            uncertainty = f"Độ tin cậy nhận diện khoảng {int(conf * 100)}% — cần kiểm tra lại đề/bài làm."

        comp = None
        if prev_sub and prev_sub.get("status") == "completed":
            prev_score = prev_sub.get("score_estimate")
            delta = round(score - float(prev_score), 1) if (score is not None and prev_score is not None) else None
            comp = {
                "previous_id": prev_sub["id"],
                "previous_attempt": prev_sub.get("attempt_number", 1),
                "previous_score": prev_score,
                "score_delta": delta,
                "previous_errors_count": len(prev_sub.get("errors_found") or []),
                "current_errors_count": len(parsed.get("errors_found") or []),
            }

        record = {
            "id": sub_id,
            "student_id": student_id,
            "student_name": stu["name"],
            "subject": subj,
            "attempt_number": attempt,
            "parent_submission_id": prev_sub["id"] if prev_sub else None,
            "source": source,
            "image_hashes": hashes,
            "notes": str(notes or "")[:300],
            "created_at": self._now_iso(),
            "status": "completed",
            "error": None,
            "summary": str(parsed.get("summary") or ""),
            "errors_found": [str(x) for x in (parsed.get("errors_found") or []) if str(x).strip()],
            "hints": [str(x) for x in (parsed.get("hints") or []) if str(x).strip()],
            "score_estimate": score,
            "confidence": round(conf, 2),
            "uncertainty_note": uncertainty,
            "disclaimer": STUDY_DISCLAIMER,
            "comparison_with_previous": comp,
            "provider": res["job"].get("provider"),
        }
        self._data.study_submissions.append(record)
        self._data.study_submissions = self._data.study_submissions[-200:]
        return record

    def get_view(self, *, student_id: str = "all") -> dict[str, Any]:
        today = self._now().date()
        week_ago = today - dt.timedelta(days=7)
        month_ago = today - dt.timedelta(days=30)
        all_subs = list(getattr(self._data, "study_submissions", []) or [])
        filtered = [s for s in all_subs if student_id == "all" or s.get("student_id") == student_id]

        def _in_since(sub: dict[str, Any], since: dt.date) -> bool:
            try:
                return dt.date.fromisoformat(str(sub.get("created_at", ""))[:10]) >= since
            except ValueError:
                return False

        completed = [s for s in filtered if s.get("status") == "completed"]
        scored = [float(s["score_estimate"]) for s in completed if s.get("score_estimate") is not None]
        return {
            "students": self._school.list_students(include_disabled=False),
            "submissions": list(reversed(filtered[-50:])),
            "progress": {
                "today_count": sum(1 for s in filtered if _in_since(s, today)),
                "week_count": sum(1 for s in filtered if _in_since(s, week_ago)),
                "month_count": sum(1 for s in filtered if _in_since(s, month_ago)),
                "avg_score": round(sum(scored) / len(scored), 1) if scored else None,
                "total_count": len(filtered),
            },
            "disclaimer": STUDY_DISCLAIMER,
        }

    def delete_submission(self, submission_id: str) -> dict[str, Any]:
        before = len(self._data.study_submissions)
        self._data.study_submissions = [s for s in self._data.study_submissions if s.get("id") != submission_id]
        if len(self._data.study_submissions) == before:
            raise ValueError("Không tìm thấy bài nộp cần xóa.")
        return {"deleted": submission_id}

    def clear_history(self, student_id: str = "all") -> dict[str, Any]:
        before = len(self._data.study_submissions)
        if student_id == "all":
            self._data.study_submissions = []
        else:
            self._data.study_submissions = [s for s in self._data.study_submissions if s.get("student_id") != student_id]
        return {"cleared_count": before - len(self._data.study_submissions)}
