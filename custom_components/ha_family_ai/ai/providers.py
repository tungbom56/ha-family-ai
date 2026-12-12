"""Local-first, zero-paid-API AI provider manager, queue & health check."""

from __future__ import annotations

import asyncio
import base64
import datetime as dt
import json
import logging
from pathlib import Path
import time
from typing import Any
from urllib.parse import urlparse
import urllib.request
import uuid

_LOGGER = logging.getLogger(__name__)

from ..const import DEFAULT_TIMEZONE
from ..lunar_service import _resolve_tzinfo

PAID_API_HOSTS: frozenset[str] = frozenset({
    "api.openai.com",
    "generativelanguage.googleapis.com",
    "api.anthropic.com",
    "api.groq.com",
    "api.mistral.ai",
})

MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB per uploaded image


def _is_paid_url(url: str) -> bool:
    try:
        host = (urlparse(str(url or "")).hostname or "").lower()
    except Exception:  # noqa: BLE001
        return True
    return host in PAID_API_HOSTS


def _http_json_sync(url: str, *, payload: dict[str, Any] | None = None, timeout: float = 15.0) -> dict[str, Any]:
    if _is_paid_url(url):
        raise ValueError(f"Từ chối kết nối API trả phí: {url}")
    data_bytes = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if payload is not None else {}
    req = urllib.request.Request(url, data=data_bytes, headers=headers, method="POST" if payload is not None else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 - local/configured non-paid endpoint only
        raw = resp.read().decode("utf-8", errors="replace")
        return json.loads(raw) if raw.strip() else {}


class AIProviderManager:
    """Manages Gemini Web API, Ollama, HA ai_task, shared queue, retries, and real health checks."""

    def __init__(self, store_data: Any, hass: Any = None, *, executor: Any = None) -> None:
        self._data = store_data
        self._hass = hass
        self._executor = executor  # Optional async callable(provider, prompt, images, settings) for testing
        self._tz = _resolve_tzinfo(DEFAULT_TIMEZONE)
        self._running_count = 0

    def _now_iso(self) -> str:
        return dt.datetime.now(self._tz).isoformat(timespec="seconds")

    def settings(self) -> dict[str, Any]:
        cfg = dict(getattr(self._data, "ai_settings", None) or {})
        cfg["allow_paid_api"] = False
        return cfg

    def update_settings(self, updates: dict[str, Any]) -> dict[str, Any]:
        cur = self.settings()
        for k in (
            "preferred_provider",
            "gemini_web_url",
            "gemini_model",
            "ollama_url",
            "ollama_model",
            "ha_ai_task_entity",
            "timeout_seconds",
            "max_retries",
            "max_concurrent",
            "retention_days",
            "auto_save_from_bot",
        ):
            if k in updates:
                val = updates[k]
                if k in ("gemini_web_url", "ollama_url") and val and _is_paid_url(str(val)):
                    raise ValueError("Không được cấu hình endpoint API trả phí.")
                cur[k] = val
        cur["timeout_seconds"] = max(5, min(180, int(cur.get("timeout_seconds", 45))))
        cur["max_retries"] = max(0, min(3, int(cur.get("max_retries", 1))))
        cur["max_concurrent"] = max(1, min(3, int(cur.get("max_concurrent", 1))))
        cur["retention_days"] = max(7, min(365, int(cur.get("retention_days", 90))))
        cur["auto_save_from_bot"] = bool(cur.get("auto_save_from_bot", False))
        cur["allow_paid_api"] = False
        self._data.ai_settings = cur
        return cur

    async def check_health(self) -> dict[str, Any]:
        """Perform real, non-fabricated health checks on configured AI providers."""
        cfg = self.settings()
        providers: dict[str, dict[str, Any]] = {}

        # 1. HA ai_task
        ha_ent = str(cfg.get("ha_ai_task_entity") or "").strip()
        ha_tasks: list[str] = []
        ha_status = "unconfigured"
        ha_detail = "Chưa cấu hình entity ai_task"
        if self._hass is not None and hasattr(self._hass, "states"):
            try:
                ha_tasks = [
                    st.entity_id
                    for st in self._hass.states.async_all()
                    if str(getattr(st, "entity_id", "")).startswith("ai_task.")
                ]
            except Exception:  # noqa: BLE001
                ha_tasks = []
            if ha_ent:
                st_obj = self._hass.states.get(ha_ent)
                if st_obj is None:
                    ha_status = "unavailable"
                    ha_detail = f"Không tìm thấy {ha_ent} trên HA"
                elif str(getattr(st_obj, "state", "")).lower() in ("unavailable", "unknown"):
                    ha_status = "offline"
                    ha_detail = f"{ha_ent} đang {st_obj.state}"
                else:
                    ha_status = "ready"
                    ha_detail = f"{ha_ent} ({st_obj.state})"
        providers["ha_ai_task"] = {
            "id": "ha_ai_task",
            "label": "Home Assistant AI Task",
            "status": ha_status,
            "detail": ha_detail,
            "entity_id": ha_ent,
            "discovered_entities": ha_tasks,
            "capabilities": {"text": True, "image": True},
            "quota": "Không giới hạn (cục bộ/HA)",
        }

        # 2. Gemini Web API add-on (OpenAI-compatible)
        gem_url = str(cfg.get("gemini_web_url") or "").strip().rstrip("/")
        gem_status = "unconfigured"
        gem_detail = "Chưa cấu hình Gemini Web URL"
        if gem_url:
            if _is_paid_url(gem_url):
                gem_status = "blocked"
                gem_detail = "Bị chặn: endpoint API trả phí"
            else:
                try:
                    res = await asyncio.to_thread(_http_json_sync, f"{gem_url}/models", timeout=3.0)
                    models = [m.get("id") for m in (res.get("data") or []) if isinstance(m, dict)]
                    gem_status = "ready"
                    gem_detail = f"Online ({len(models)} models)" if models else "Online"
                except Exception as exc:  # noqa: BLE001
                    gem_status = "offline"
                    gem_detail = f"Offline/Cookie/Timeout: {str(exc)[:80]}"
        providers["gemini_web"] = {
            "id": "gemini_web",
            "label": "Gemini Web API (Free Add-on)",
            "status": gem_status,
            "detail": gem_detail,
            "endpoint": gem_url,
            "model": cfg.get("gemini_model") or "gemini-2.5-flash",
            "capabilities": {"text": True, "image": True},
            "quota": "Chưa cung cấp bởi provider",
        }

        # 3. Ollama local
        ol_url = str(cfg.get("ollama_url") or "").strip().rstrip("/")
        ol_status = "unconfigured"
        ol_detail = "Chưa cấu hình Ollama URL"
        ol_models: list[str] = []
        if ol_url:
            try:
                res = await asyncio.to_thread(_http_json_sync, f"{ol_url}/api/tags", timeout=3.0)
                ol_models = [m.get("name") for m in (res.get("models") or []) if isinstance(m, dict) and m.get("name")]
                ol_status = "ready"
                ol_detail = f"Online ({len(ol_models)} models)"
            except Exception as exc:  # noqa: BLE001
                ol_status = "offline"
                ol_detail = f"Offline: {str(exc)[:80]}"
        providers["ollama"] = {
            "id": "ollama",
            "label": "Ollama Local",
            "status": ol_status,
            "detail": ol_detail,
            "endpoint": ol_url,
            "model": cfg.get("ollama_model") or (ol_models[0] if ol_models else ""),
            "discovered_models": ol_models,
            "capabilities": {"text": True, "image": any("vl" in m or "vision" in m or "llava" in m or "gemma3" in m for m in ol_models)},
            "quota": "Cục bộ (0 giới hạn)",
        }

        channels: dict[str, dict[str, Any]] = {
            "ha_upload": {"id": "ha_upload", "label": "HA Upload trực tiếp", "status": "ready", "detail": "Sẵn sàng (độc lập Bot)"},
            "telegram": {"id": "telegram", "label": "Telegram Bot", "status": "unconfigured", "detail": "Chưa xác minh"},
            "zalo": {"id": "zalo", "label": "Zalo Bot", "status": "blocked", "detail": "Chưa đăng nhập"},
        }
        if self._hass is not None:
            svcs = getattr(self._hass, "services", None)
            tg_ok = bool(svcs and hasattr(svcs, "has_service") and svcs.has_service("telegram_bot", "download_file"))
            channels["telegram"] = {
                "id": "telegram",
                "label": "Telegram Bot",
                "status": "ready" if tg_ok else "unconfigured",
                "detail": "Tự động nhận ảnh & phản hồi" if tg_ok else "Chưa cài service telegram_bot.download_file",
            }
            states = getattr(self._hass, "states", None)
            if states is not None and hasattr(states, "get"):
                z_login = states.get("binary_sensor.zalo_bot_zalo_login")
                z_srv = states.get("binary_sensor.zalo_bot_zalo_server")
                z_on = getattr(z_login, "state", "") == "on"
                z_srv_on = getattr(z_srv, "state", "") == "on"
                channels["zalo"] = {
                    "id": "zalo",
                    "label": "Zalo Bot",
                    "status": "blocked" if not z_on else "ready",
                    "detail": (
                        "Server ON, Login OFF — cần đăng nhập Zalo"
                        if (z_srv_on and not z_on)
                        else ("Đã đăng nhập (Webhook: /api/webhook/ha_family_ai_zalo_inbound)" if z_on else "Zalo Bot offline")
                    ),
                }

        return {
            "checked_at": self._now_iso(),
            "preferred_provider": cfg.get("preferred_provider", "ha_ai_task"),
            "allow_paid_api": False,
            "providers": providers,
            "channels": channels,
            "any_online": any(p["status"] == "ready" for p in providers.values()),
        }

    def get_control_view(self, health: dict[str, Any] | None = None) -> dict[str, Any]:
        return {
            "settings": self.settings(),
            "health": health,
            "queue": list(reversed(self._data.ai_queue[-30:])),
            "history": list(reversed(self._data.ai_history[-30:])),
            "errors": [h for h in reversed(self._data.ai_history[-50:]) if h.get("status") in ("error", "timeout")][:20],
            "stats": {
                "queued": sum(1 for q in self._data.ai_queue if q.get("status") in ("pending", "running")),
                "completed": sum(1 for h in self._data.ai_history if h.get("status") == "completed"),
                "failed": sum(1 for h in self._data.ai_history if h.get("status") in ("error", "timeout")),
            },
        }

    async def _invoke_provider(
        self,
        provider: str,
        prompt: str,
        *,
        images_b64: list[str] | None = None,
        structured_schema: dict[str, Any] | None = None,
    ) -> str:
        cfg = self.settings()
        timeout = float(cfg.get("timeout_seconds", 45))
        if self._executor is not None:
            return await asyncio.wait_for(
                self._executor(provider, prompt, images_b64 or [], cfg),
                timeout=timeout,
            )

        if provider == "ha_ai_task":
            ent = str(cfg.get("ha_ai_task_entity") or "").strip()
            if not ent:
                raise RuntimeError("Chưa cấu hình entity ai_task trên Home Assistant.")
            if self._hass is None or not hasattr(self._hass, "services"):
                raise RuntimeError("Home Assistant runtime không khả dụng.")
            if not self._hass.services.has_service("ai_task", "generate_data"):
                raise RuntimeError("Service ai_task.generate_data không khả dụng trên HA.")
            svc_data: dict[str, Any] = {
                "entity_id": ent,
                "task_name": "ha_family_ai_task",
                "instructions": prompt,
            }
            if structured_schema:
                svc_data["structure"] = structured_schema
            tmp_files: list[Path] = []
            try:
                if images_b64:
                    media_dirs = getattr(getattr(self._hass, "config", None), "media_dirs", None) or {}
                    local_media = Path(str(media_dirs.get("local") or "/media"))
                    tmp_dir = local_media / "ha_family_ai_tmp"

                    def _write_tmp_images() -> list[dict[str, str]]:
                        tmp_dir.mkdir(parents=True, exist_ok=True)
                        atts: list[dict[str, str]] = []
                        for idx, b64_str in enumerate(images_b64):
                            fname = f"ai_{uuid.uuid4().hex[:8]}_{idx}.jpg"
                            fpath = tmp_dir / fname
                            fpath.write_bytes(base64.b64decode(b64_str))
                            tmp_files.append(fpath)
                            atts.append({
                                "media_content_id": f"media-source://media_source/local/ha_family_ai_tmp/{fname}",
                                "media_content_type": "image/jpeg",
                            })
                        return atts

                    svc_data["attachments"] = await asyncio.to_thread(_write_tmp_images)
                resp = await asyncio.wait_for(
                    self._hass.services.async_call("ai_task", "generate_data", svc_data, blocking=True, return_response=True),
                    timeout=timeout,
                )
            finally:
                if tmp_files:
                    def _cleanup_tmp() -> None:
                        for fp in tmp_files:
                            try:
                                fp.unlink(missing_ok=True)
                            except OSError:
                                pass
                    await asyncio.to_thread(_cleanup_tmp)
            if isinstance(resp, dict):
                data = resp.get("data") if "data" in resp else resp
                return json.dumps(data, ensure_ascii=False) if isinstance(data, (dict, list)) else str(data)
            return str(resp or "")

        if provider == "gemini_web":
            base = str(cfg.get("gemini_web_url") or "").strip().rstrip("/")
            if not base:
                raise RuntimeError("Chưa cấu hình Gemini Web API URL.")
            content: list[dict[str, Any]] = [{"type": "text", "text": prompt}]
            for img in images_b64 or []:
                content.append({"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img}"}})
            payload = {
                "model": cfg.get("gemini_model") or "gemini-2.5-flash",
                "messages": [{"role": "user", "content": content}],
                "temperature": 0.1,
            }
            res = await asyncio.wait_for(
                asyncio.to_thread(_http_json_sync, f"{base}/chat/completions", payload=payload, timeout=timeout),
                timeout=timeout + 2.0,
            )
            choices = res.get("choices") or []
            if not choices:
                raise RuntimeError("Gemini Web API không trả về nội dung.")
            return str((choices[0].get("message") or {}).get("content") or "")

        if provider == "ollama":
            base = str(cfg.get("ollama_url") or "").strip().rstrip("/")
            model = str(cfg.get("ollama_model") or "").strip()
            if not base or not model:
                raise RuntimeError("Chưa cấu hình Ollama URL hoặc model.")
            msg: dict[str, Any] = {"role": "user", "content": prompt}
            if images_b64:
                msg["images"] = list(images_b64)
            payload = {"model": model, "messages": [msg], "stream": False}
            res = await asyncio.wait_for(
                asyncio.to_thread(_http_json_sync, f"{base}/api/chat", payload=payload, timeout=timeout),
                timeout=timeout + 2.0,
            )
            return str((res.get("message") or {}).get("content") or res.get("response") or "")

        raise ValueError(f"Provider không hợp lệ (không hỗ trợ API trả phí): {provider}")

    async def execute_task(
        self,
        *,
        task_type: str,
        title: str,
        prompt: str,
        images_b64: list[str] | None = None,
        provider: str | None = None,
        structured_schema: dict[str, Any] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Enqueue and run an AI task with bounded concurrency, retries, timeout, and offline safety."""
        cfg = self.settings()
        max_conc = int(cfg.get("max_concurrent", 1))
        if self._running_count >= max_conc:
            raise RuntimeError("Hàng đợi AI đang bận, vui lòng đợi tác vụ hiện tại hoàn tất.")

        chosen = str(provider or cfg.get("preferred_provider") or "ha_ai_task")
        task_id = f"ai_{uuid.uuid4().hex[:10]}"
        job = {
            "task_id": task_id,
            "task_type": task_type,
            "title": title,
            "provider": chosen,
            "status": "running",
            "created_at": self._now_iso(),
            "started_at": self._now_iso(),
            "finished_at": None,
            "duration_ms": None,
            "retries_used": 0,
            "error": None,
            "metadata": dict(metadata or {}),
        }
        self._data.ai_queue.append(job)
        self._running_count += 1
        t0 = time.monotonic()
        max_total_timeout = 120.0
        max_retries = int(cfg.get("max_retries", 1))
        _LOGGER.info("[%s] AI task started: type=%s provider=%s", task_id, task_type, chosen)

        try:
            last_err: Exception | None = None
            for attempt in range(max_retries + 1):
                if job["status"] == "cancelled":
                    raise RuntimeError("Tác vụ AI đã bị hủy bởi người dùng.")
                remaining = max_total_timeout - (time.monotonic() - t0)
                if remaining <= 2.0:
                    last_err = asyncio.TimeoutError("Vượt quá giới hạn tổng 120 giây.")
                    job["status"] = "timeout"
                    break
                job["retries_used"] = attempt
                try:
                    raw_text = await asyncio.wait_for(
                        self._invoke_provider(
                            chosen,
                            prompt,
                            images_b64=images_b64,
                            structured_schema=structured_schema,
                        ),
                        timeout=remaining,
                    )
                    job["status"] = "completed"
                    job["finished_at"] = self._now_iso()
                    job["duration_ms"] = int((time.monotonic() - t0) * 1000)
                    _LOGGER.info("[%s] AI task completed in %d ms (attempt=%d)", task_id, job["duration_ms"], attempt + 1)
                    self._data.ai_history.append({**job, "result_preview": raw_text[:240]})
                    return {"job": job, "raw_text": raw_text}
                except asyncio.TimeoutError as exc:
                    last_err = exc
                    job["status"] = "timeout"
                    _LOGGER.warning("[%s] AI task timeout on attempt %d (%d ms)", task_id, attempt + 1, int((time.monotonic() - t0) * 1000))
                except asyncio.CancelledError:
                    job["status"] = "timeout"
                    job["finished_at"] = self._now_iso()
                    job["duration_ms"] = int((time.monotonic() - t0) * 1000)
                    job["error"] = "Tác vụ AI bị hủy do quá thời gian chờ."
                    self._data.ai_history.append(dict(job))
                    raise
                except Exception as exc:  # noqa: BLE001
                    last_err = exc
                    job["status"] = "error"
                    _LOGGER.warning("[%s] AI task error on attempt %d: %s", task_id, attempt + 1, exc)
            job["finished_at"] = self._now_iso()
            job["duration_ms"] = int((time.monotonic() - t0) * 1000)
            job["error"] = str(last_err or "AI offline hoặc quá thời gian chờ")
            self._data.ai_history.append(dict(job))
            return {"job": job, "raw_text": "", "error": job["error"]}
        finally:
            self._running_count = max(0, self._running_count - 1)
            self._data.ai_queue = self._data.ai_queue[-100:]
            self._data.ai_history = self._data.ai_history[-100:]

    def cancel_task(self, task_id: str) -> dict[str, Any]:
        for job in self._data.ai_queue:
            if job.get("task_id") == task_id:
                job["status"] = "cancelled"
                job["finished_at"] = self._now_iso()
                return job
        raise ValueError("Không tìm thấy tác vụ AI cần hủy.")
