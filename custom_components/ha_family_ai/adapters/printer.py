"""V0.5 Document Printing Adapter (Brother HL-2130 / IPP) with confirmation & dedup."""

from __future__ import annotations

import base64
import datetime as dt
import hashlib
import struct
from typing import Any
from urllib.parse import urlparse
import urllib.request
import uuid

from ..const import DEFAULT_TIMEZONE
from ..lunar_service import _resolve_tzinfo

ALLOWED_MIME_TYPES: frozenset[str] = frozenset({
    "application/pdf",
    "image/png",
    "image/jpeg",
    "image/jpg",
})


def _build_ipp_print_job(ipp_uri: str, doc_bytes: bytes, *, doc_format: str, job_name: str, copies: int) -> bytes:
    """Build a minimal IPP/1.1 Print-Job request packet (RFC 8011)."""
    def _attr(tag: int, name: str, val: bytes) -> bytes:
        nb = name.encode("utf-8")
        return struct.pack(">BH", tag, len(nb)) + nb + struct.pack(">H", len(val)) + val

    buf = bytearray()
    buf += struct.pack(">BBHI", 1, 1, 0x0002, 1)  # IPP/1.1 Print-Job, request-id=1
    buf.append(0x01)  # operation-attributes-tag
    buf += _attr(0x47, "attributes-charset", b"utf-8")
    buf += _attr(0x48, "attributes-natural-language", b"en")
    buf += _attr(0x45, "printer-uri", ipp_uri.encode("utf-8"))
    buf += _attr(0x42, "requesting-user-name", b"ha_family_ai")
    buf += _attr(0x42, "job-name", job_name[:64].encode("utf-8", errors="ignore"))
    buf += _attr(0x49, "document-format", doc_format.encode("ascii", errors="ignore"))
    buf.append(0x02)  # job-attributes-tag
    buf += _attr(0x21, "copies", struct.pack(">i", max(1, min(20, int(copies)))))
    buf.append(0x03)  # end-of-attributes-tag
    buf += doc_bytes
    return bytes(buf)


def _send_ipp_sync(ipp_uri: str, packet: bytes, timeout: float = 10.0) -> tuple[int, bytes]:
    parsed = urlparse(ipp_uri)
    scheme = "https" if parsed.scheme == "ipps" else "http"
    http_url = f"{scheme}://{parsed.netloc}{parsed.path or '/ipp/print'}"
    req = urllib.request.Request(
        http_url,
        data=packet,
        headers={"Content-Type": "application/ipp"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 - local LAN IPP printer only
        return int(resp.status), resp.read()


class PrinterManager:
    """Manages real HA/IPP printer status, print queue, dedup, and explicit confirmation."""

    def __init__(self, store_data: Any, hass: Any = None, *, ipp_sender: Any = None) -> None:
        self._data = store_data
        self._hass = hass
        self._ipp_sender = ipp_sender  # Optional test hook(ipp_uri, doc_bytes, meta) -> (ok, detail)
        self._tz = _resolve_tzinfo(DEFAULT_TIMEZONE)
        self._pending_payloads: dict[str, dict[str, Any]] = {}

    def _now_iso(self) -> str:
        return dt.datetime.now(self._tz).isoformat(timespec="seconds")

    def settings(self) -> dict[str, Any]:
        return dict(getattr(self._data, "printer_settings", None) or {})

    def update_settings(self, updates: dict[str, Any]) -> dict[str, Any]:
        cur = self.settings()
        for k in ("printer_entity", "ipp_uri", "require_confirm", "default_copies", "max_file_mb"):
            if k in updates:
                cur[k] = updates[k]
        cur["require_confirm"] = bool(cur.get("require_confirm", True))
        cur["default_copies"] = max(1, min(20, int(cur.get("default_copies", 1))))
        cur["max_file_mb"] = max(1, min(25, int(cur.get("max_file_mb", 10))))
        self._data.printer_settings = cur
        return cur

    def get_printer_status(self) -> dict[str, Any]:
        """Inspect real printer entity on HA without fabricating online state."""
        cfg = self.settings()
        ent = str(cfg.get("printer_entity") or "").strip()
        discovered: list[dict[str, str]] = []
        ipp_uri = str(cfg.get("ipp_uri") or "").strip()

        if self._hass is not None and hasattr(self._hass, "states"):
            try:
                for st in self._hass.states.async_all():
                    eid = str(getattr(st, "entity_id", ""))
                    attrs = getattr(st, "attributes", {}) or {}
                    uri = str(attrs.get("uri_supported") or "")
                    if uri.startswith("ipp") or "printer" in eid or "brother" in eid:
                        discovered.append({"entity_id": eid, "state": str(st.state), "uri": uri})
            except Exception:  # noqa: BLE001
                discovered = []

            if not ent and discovered:
                ent = discovered[0]["entity_id"]
            if ent:
                st_obj = self._hass.states.get(ent)
                if st_obj is None:
                    return {
                        "status": "unavailable",
                        "label": "Không tìm thấy máy in",
                        "entity_id": ent,
                        "ipp_uri": ipp_uri,
                        "ready": False,
                        "discovered": discovered,
                    }
                attrs = getattr(st_obj, "attributes", {}) or {}
                if not ipp_uri and attrs.get("uri_supported"):
                    ipp_uri = str(attrs.get("uri_supported"))
                raw_state = str(getattr(st_obj, "state", "unknown")).lower()
                ready = raw_state in ("idle", "printing", "ready")
                lbl = (
                    "Sẵn sàng" if raw_state == "idle"
                    else "Đang in" if raw_state == "printing"
                    else "Đang tắt / Tạm dừng (stopped)" if raw_state == "stopped"
                    else f"Không khả dụng ({raw_state})"
                )
                return {
                    "status": raw_state,
                    "label": lbl,
                    "entity_id": ent,
                    "ipp_uri": ipp_uri,
                    "ready": ready,
                    "discovered": discovered,
                }

        return {
            "status": "unconfigured" if not ipp_uri else "unknown",
            "label": "Chưa cấu hình máy in" if not ipp_uri else "Chưa xác minh kết nối",
            "entity_id": ent,
            "ipp_uri": ipp_uri,
            "ready": False,
            "discovered": discovered,
        }

    def get_view(self) -> dict[str, Any]:
        return {
            "settings": self.settings(),
            "printer": self.get_printer_status(),
            "jobs": list(reversed(getattr(self._data, "print_jobs", []) or [])),
        }

    def submit_job(
        self,
        *,
        filename: str,
        mime_type: str,
        content_b64: str,
        copies: int = 1,
        page_range: str = "all",
        source: str = "upload",
        allow_duplicate: bool = False,
    ) -> dict[str, Any]:
        """Validate & queue a print job; requires explicit confirm_job before real IPP print."""
        mime = str(mime_type or "").lower().strip()
        if mime not in ALLOWED_MIME_TYPES:
            raise ValueError("Chỉ hỗ trợ file PDF, PNG hoặc JPEG.")
        raw_b64 = str(content_b64 or "").split(",")[-1].strip()
        if not raw_b64:
            raise ValueError("Thiếu nội dung tài liệu để in.")
        try:
            doc_bytes = base64.b64decode(raw_b64, validate=True)
        except Exception as exc:  # noqa: BLE001
            raise ValueError("Dữ liệu tài liệu base64 không hợp lệ.") from exc
        max_mb = int(self.settings().get("max_file_mb", 10))
        if len(doc_bytes) > max_mb * 1024 * 1024:
            raise ValueError(f"Tài liệu vượt quá giới hạn {max_mb}MB.")

        copies_int = max(1, min(20, int(copies)))
        doc_hash = hashlib.sha256(doc_bytes).hexdigest()
        dup = next(
            (
                j for j in self._data.print_jobs
                if j.get("content_sha256") == doc_hash and j.get("status") in ("pending_confirm", "queued", "printed")
            ),
            None,
        )
        if dup and not allow_duplicate:
            raise ValueError(f"Tài liệu này đã có lệnh in ({dup['job_id']}, trạng thái: {dup['status']}) — chặn in trùng.")

        job_id = f"prt_{uuid.uuid4().hex[:10]}"
        job = {
            "job_id": job_id,
            "filename": str(filename or "document")[:120],
            "mime_type": mime,
            "size_bytes": len(doc_bytes),
            "copies": copies_int,
            "page_range": str(page_range or "all").strip() or "all",
            "source": source,
            "content_sha256": doc_hash,
            "status": "pending_confirm",
            "created_at": self._now_iso(),
            "printed_at": None,
            "error": None,
        }
        self._pending_payloads[job_id] = {"bytes": doc_bytes, "mime": mime}
        self._data.print_jobs.append(job)
        self._data.print_jobs = self._data.print_jobs[-100:]
        return job

    async def confirm_job(self, job_id: str) -> dict[str, Any]:
        """Execute real IPP print only after explicit user confirmation and printer readiness check."""
        job = next((j for j in self._data.print_jobs if j.get("job_id") == job_id), None)
        if job is None:
            raise ValueError("Không tìm thấy lệnh in.")
        if job.get("status") in ("printed", "cancelled"):
            raise ValueError(f"Lệnh in đang ở trạng thái {job['status']}, không thể in lại.")

        p_status = self.get_printer_status()
        ipp_uri = p_status.get("ipp_uri") or self.settings().get("ipp_uri") or ""
        if not p_status.get("ready") and self._ipp_sender is None:
            job["status"] = "blocked"
            job["error"] = f"Máy in chưa sẵn sàng ({p_status.get('label')})."
            return job
        if not ipp_uri and self._ipp_sender is None:
            job["status"] = "blocked"
            job["error"] = "Chưa có địa chỉ IPP máy in hợp lệ."
            return job

        payload = self._pending_payloads.get(job_id)
        if payload is None:
            job["status"] = "failed"
            job["error"] = "Bộ nhớ tạm tài liệu không còn (cần tải lại file)."
            return job

        try:
            if self._ipp_sender is not None:
                ok, detail = await self._ipp_sender(ipp_uri, payload["bytes"], job)
                if not ok:
                    raise RuntimeError(detail or "IPP từ chối lệnh in")
            else:
                import asyncio

                pkt = _build_ipp_print_job(
                    ipp_uri,
                    payload["bytes"],
                    doc_format=payload["mime"],
                    job_name=job["filename"],
                    copies=job["copies"],
                )
                code, _ = await asyncio.to_thread(_send_ipp_sync, ipp_uri, pkt, 10.0)
                if code >= 400:
                    raise RuntimeError(f"IPP HTTP {code}")
            job["status"] = "printed"
            job["printed_at"] = self._now_iso()
            job["error"] = None
            self._pending_payloads.pop(job_id, None)
            return job
        except Exception as exc:  # noqa: BLE001
            job["status"] = "failed"
            job["error"] = str(exc)
            return job

    def cancel_job(self, job_id: str) -> dict[str, Any]:
        job = next((j for j in self._data.print_jobs if j.get("job_id") == job_id), None)
        if job is None:
            raise ValueError("Không tìm thấy lệnh in.")
        if job.get("status") == "printed":
            raise ValueError("Lệnh in đã hoàn thành, không thể hủy.")
        job["status"] = "cancelled"
        self._pending_payloads.pop(job_id, None)
        return job
