"""Backup export & restore with SHA256 checksum verification (Module 09 / Phase 2)."""

from __future__ import annotations

import copy
import datetime as dt
import hashlib
import json
from typing import Any

from ..const import STORAGE_VERSION, VERSION

EXPORT_FORMAT_VERSION = 1


def _canonical_json(payload: dict[str, Any]) -> str:
    """Serialize payload deterministically for checksum verification."""
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def compute_payload_checksum(payload: dict[str, Any]) -> str:
    """Compute SHA256 hex digest of store payload."""
    return hashlib.sha256(_canonical_json(payload).encode("utf-8")).hexdigest()


def export_store_backup(store_data: Any, *, exported_at: str | None = None) -> dict[str, Any]:
    """Create checksum-protected JSON backup bundle without credentials."""
    raw = copy.deepcopy(store_data.to_dict())
    # Scrub any sensitive keys defensively
    notif_cfg = raw.get("notification_settings")
    if isinstance(notif_cfg, dict):
        for secret_key in ("token", "password", "cookie", "api_key"):
            notif_cfg.pop(secret_key, None)

    ts = exported_at or dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat(timespec="seconds")
    return {
        "export_format_version": EXPORT_FORMAT_VERSION,
        "integration_version": VERSION,
        "schema_version": STORAGE_VERSION,
        "exported_at": ts,
        "sha256": compute_payload_checksum(raw),
        "payload": raw,
    }


def validate_and_extract_backup(bundle: dict[str, Any]) -> dict[str, Any]:
    """Verify backup bundle structure and SHA256 checksum before restore."""
    if not isinstance(bundle, dict):
        raise ValueError("Gói backup không đúng định dạng object.")
    payload = bundle.get("payload")
    checksum = bundle.get("sha256")
    if not isinstance(payload, dict) or not isinstance(checksum, str):
        raise ValueError("Thiếu payload hoặc mã kiểm tra sha256 trong gói backup.")
    actual = compute_payload_checksum(payload)
    if actual != checksum:
        raise ValueError("Checksum SHA256 không khớp — dữ liệu backup có thể bị chỉnh sửa hoặc hỏng.")
    if not isinstance(payload.get("events", []), list):
        raise ValueError("Trường events trong backup không hợp lệ.")
    return copy.deepcopy(payload)
