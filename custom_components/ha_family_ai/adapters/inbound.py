"""V1.0.1 Multi-Channel Inbound Router (Telegram Bot & Zalo Bot -> Shared OCR/Study/Print Queue)."""

from __future__ import annotations

import asyncio
import base64
import json
import logging
from pathlib import Path
import re
import tempfile
import time
from typing import Any, Callable
import urllib.request
import uuid

_LOGGER = logging.getLogger(__name__)

ZALO_WEBHOOK_ID = "ha_family_ai_zalo_inbound"


class MultiChannelInboundRouter:
    """Routes inbound photos/documents from Telegram & Zalo into shared engines with sender auth."""

    def __init__(
        self,
        hass: Any,
        store: Any,
        *,
        ocr_engine: Any,
        study_ai: Any,
        printer_manager: Any,
        notification_engine: Any,
        lunar_service: Any = None,
        query_engine: Any = None,
        on_data_changed: Callable[[str], None] | None = None,
    ) -> None:
        self._hass = hass
        self._store = store
        self._ocr = ocr_engine
        self._study = study_ai
        self._printer = printer_manager
        self._notif = notification_engine
        self._lunar = lunar_service
        self._query = query_engine
        self._on_data_changed = on_data_changed
        self._unsubs: list[Callable[[], None]] = []

    def _get_authorized_telegram_chat_ids(self) -> set[str]:
        allowed = {
            str(x).strip()
            for x in ((self._store.data.notification_settings or {}).get("default_telegram_chat_ids") or [])
            if str(x).strip()
        }
        ce = getattr(self._hass, "config_entries", None)
        if ce is not None and hasattr(ce, "async_entries"):
            try:
                for entry in ce.async_entries("telegram_bot"):
                    subentries = getattr(entry, "subentries", None) or {}
                    for sub in subentries.values():
                        sub_data = getattr(sub, "data", None) or {}
                        cid = str(sub_data.get("chat_id") or "").strip()
                        if cid:
                            allowed.add(cid)
            except Exception:  # noqa: BLE001
                pass
        return allowed

    def is_telegram_sender_allowed(self, chat_id: str | int) -> bool:
        cid = str(chat_id or "").strip()
        if not cid:
            return False
        return cid in self._get_authorized_telegram_chat_ids()

    def is_zalo_sender_allowed(self, thread_id: str) -> bool:
        tid = str(thread_id or "").strip()
        if not tid:
            return False
        allowed = [
            str(x).strip()
            for x in ((self._store.data.notification_settings or {}).get("default_zalo_thread_ids") or [])
            if str(x).strip()
        ]
        return tid in allowed

    async def _send_telegram(
        self,
        chat_id: str | int,
        text: str,
        *,
        inline_keyboard: list[Any] | None = None,
        thread_id: int | str | None = None,
    ) -> None:
        svcs = getattr(self._hass, "services", None)
        if svcs is None or not svcs.has_service("telegram_bot", "send_message"):
            return
        payload: dict[str, Any] = {"target": str(chat_id), "message": text}
        if thread_id is not None and str(thread_id).strip():
            payload["message_thread_id"] = int(thread_id) if str(thread_id).isdigit() else thread_id
        if inline_keyboard:
            payload["inline_keyboard"] = inline_keyboard
        try:
            await svcs.async_call("telegram_bot", "send_message", payload, blocking=True)
        except Exception as exc:  # noqa: BLE001 - retry plain text if parse_mode rejects special chars
            _LOGGER.warning("Telegram send_message failed (%s), retrying sanitized plain text", type(exc).__name__)
            safe_payload = dict(payload)
            safe_payload["message"] = re.sub(r"[\[\]`*_]", " ", str(text or ""))
            safe_payload.pop("inline_keyboard", None)
            try:
                await svcs.async_call("telegram_bot", "send_message", safe_payload, blocking=False)
            except Exception as exc2:  # noqa: BLE001
                _LOGGER.warning("Telegram fallback send_message failed: %s", type(exc2).__name__)

    async def _send_zalo(
        self,
        thread_id: str,
        text: str,
        *,
        msg_type: str = "1",
        account_selection: str | None = None,
    ) -> None:
        svcs = getattr(self._hass, "services", None)
        if svcs is None or not svcs.has_service("zalo_bot", "send_message"):
            return
        payload: dict[str, Any] = {"type": str(msg_type), "thread_id": str(thread_id), "message": text}
        if account_selection:
            payload["account_selection"] = account_selection
        try:
            await svcs.async_call("zalo_bot", "send_message", payload, blocking=False)
        except Exception:  # noqa: BLE001
            pass

    def _extract_telegram_file(self, data: dict[str, Any]) -> tuple[str | None, str, str]:
        photos = data.get("photo")
        if isinstance(photos, list) and photos:
            best = photos[-1]
            if isinstance(best, dict) and best.get("file_id"):
                return str(best["file_id"]), "telegram_photo.jpg", "image/jpeg"
        doc = data.get("document")
        if isinstance(doc, dict) and doc.get("file_id"):
            return str(doc["file_id"]), str(doc.get("file_name") or "telegram_doc"), str(doc.get("mime_type") or "application/pdf")
        if data.get("file_id"):
            return str(data["file_id"]), str(data.get("file_name") or "telegram_file.jpg"), str(data.get("mime_type") or "image/jpeg")
        return None, "", ""

    async def handle_telegram_event(self, event: Any) -> dict[str, Any]:
        """Handle inbound Telegram photo/document or inline callback without blocking HA."""
        data = dict(getattr(event, "data", None) or {})
        ev_type = str(getattr(event, "event_type", "") or "")
        thread_id = data.get("message_thread_id")

        if ev_type == "telegram_callback":
            chat_id = data.get("chat_id") or (data.get("from_id") or "")
            if not self.is_telegram_sender_allowed(chat_id):
                return {"status": "unauthorized"}
            cb_data = str(data.get("data") or "")
            if cb_data.startswith("ocr_confirm:"):
                ocr_id = cb_data.split(":", 1)[1]
                draft = next((d for d in self._store.data.ocr_timetables if d.get("ocr_id") == ocr_id), None)
                if draft and draft.get("source_chat_id") and str(draft["source_chat_id"]) != str(chat_id):
                    return {"status": "unauthorized"}
                if not draft or not draft.get("student_id") or not draft.get("week_key"):
                    await self._send_telegram(chat_id, "Thiếu thông tin học sinh/tuần — vui lòng xác nhận trên giao diện HA.", thread_id=thread_id)
                    return {"status": "needs_ui_confirm"}
                try:
                    res = self._ocr.confirm_import(ocr_id, student_id=draft["student_id"], week_key=draft["week_key"])
                    self._notif.sync_jobs()
                    await self._store.async_save()
                    if self._lunar:
                        self._lunar.clear_cache()
                    if self._on_data_changed is not None:
                        self._on_data_changed("ocr_import")
                    await self._send_telegram(
                        chat_id,
                        f"Đã lưu thành công: {res['saved_school_count']} tiết trường, {res['saved_extra_count']} buổi học thêm (Tuần {draft['week_key']}).",
                        thread_id=thread_id,
                    )
                    return {"status": "imported", **res}
                except ValueError as exc:
                    await self._send_telegram(chat_id, f"Không thể lưu: {exc}", thread_id=thread_id)
                    return {"status": "error", "error": str(exc)}
            if cb_data.startswith("ocr_cancel:"):
                ocr_id = cb_data.split(":", 1)[1]
                try:
                    self._ocr.delete_draft(ocr_id)
                    await self._store.async_save()
                except ValueError:
                    pass
                await self._send_telegram(chat_id, "Đã hủy bản nháp OCR.", thread_id=thread_id)
                return {"status": "cancelled"}
            return {"status": "ignored"}

        chat_id = data.get("chat_id") or data.get("user_id") or ""
        if not self.is_telegram_sender_allowed(chat_id):
            return {"status": "unauthorized"}

        file_id, fname, mime = self._extract_telegram_file(data)
        if not file_id:
            txt_q = str(data.get("text") or data.get("command") or "").strip()
            if self._query is not None and (txt_q.startswith("/lich") or txt_q.startswith("/hoi")):
                q_body = txt_q.split(" ", 1)[1].strip() if " " in txt_q else "hôm nay"
                ans = self._query.answer_question(q_body)
                await self._send_telegram(chat_id, ans["answer"], thread_id=thread_id)
                return {"status": "answered", "intent": ans.get("intent")}
            return {"status": "no_media"}

        svcs = getattr(self._hass, "services", None)
        if svcs is None or not svcs.has_service("telegram_bot", "download_file"):
            await self._send_telegram(chat_id, "Lỗi: service telegram_bot.download_file chưa sẵn sàng.", thread_id=thread_id)
            return {"status": "error", "error": "telegram_bot.download_file unavailable"}

        req_id = f"tg_{uuid.uuid4().hex[:8]}"
        t_start = time.monotonic()
        await self._send_telegram(chat_id, "Đã nhận ảnh thời khóa biểu. AI đang phân tích, vui lòng chờ.", thread_id=thread_id)
        media_dirs = getattr(getattr(self._hass, "config", None), "media_dirs", None) or {}
        if media_dirs.get("local"):
            tmp_dir = Path(str(media_dirs["local"])) / "ha_family_ai_tg"
        elif Path("/media").exists():
            tmp_dir = Path("/media/ha_family_ai_tg")
        else:
            tmp_dir = Path(tempfile.gettempdir()) / "ha_family_tg"
        tmp_dir.mkdir(parents=True, exist_ok=True)
        tmp_name = f"{req_id}_{Path(fname).name}"
        tmp_path = tmp_dir / tmp_name
        dl_path = tmp_path
        dl_payload: dict[str, Any] = {
            "file_id": file_id,
            "directory_path": str(tmp_dir),
            "file_name": tmp_name,
        }
        ce = getattr(self._hass, "config_entries", None)
        if ce is not None and hasattr(ce, "async_entries"):
            try:
                tg_entries = list(ce.async_entries("telegram_bot") or [])
                if tg_entries and getattr(tg_entries[0], "entry_id", None):
                    dl_payload["config_entry_id"] = tg_entries[0].entry_id
            except Exception:  # noqa: BLE001
                pass
        try:
            dl_resp = await asyncio.wait_for(
                svcs.async_call("telegram_bot", "download_file", dl_payload, blocking=True, return_response=True),
                timeout=25.0,
            )
            if isinstance(dl_resp, dict) and dl_resp.get("file_path"):
                dl_path = Path(dl_resp["file_path"])
            if not dl_path.exists():
                raise RuntimeError("Không tải được tệp từ Telegram.")
            raw_bytes = dl_path.read_bytes()
            if not raw_bytes:
                raise RuntimeError("Tệp tải từ Telegram bị rỗng (0 bytes).")
            if len(raw_bytes) > 5 * 1024 * 1024:
                raise RuntimeError("Tệp vượt quá giới hạn 5MB.")
            if mime not in ("image/jpeg", "image/png", "image/webp", "application/pdf") and not mime.startswith("image/"):
                raise RuntimeError(f"Định dạng tệp không hỗ trợ: {mime}")
            b64 = base64.b64encode(raw_bytes).decode("ascii")
            dl_ms = int((time.monotonic() - t_start) * 1000)
            _LOGGER.info("[%s] Telegram download_file OK (%d bytes, %s, %d ms)", req_id, len(raw_bytes), mime, dl_ms)
        except asyncio.TimeoutError:
            _LOGGER.warning("[%s] Telegram download_file timeout after 25s", req_id)
            await self._send_telegram(chat_id, f"Lỗi tải tệp từ Telegram: quá thời gian chờ 25 giây (mã {req_id}). Vui lòng gửi lại ảnh.", thread_id=thread_id)
            return {"status": "error", "error": "telegram download timeout", "request_id": req_id}
        except Exception as exc:  # noqa: BLE001
            _LOGGER.warning("[%s] Telegram download_file failed: %s", req_id, exc)
            await self._send_telegram(chat_id, f"Lỗi tải tệp từ Telegram: {exc}", thread_id=thread_id)
            return {"status": "error", "error": str(exc), "request_id": req_id}
        finally:
            for p_clean in {tmp_path, dl_path}:
                try:
                    p_clean.unlink(missing_ok=True)
                except OSError:
                    pass

        caption = str(data.get("caption") or data.get("text") or "").strip()
        try:
            return await self._route_media(
                source="telegram",
                reply_fn=lambda msg, kb=None: self._send_telegram(chat_id, msg, inline_keyboard=kb, thread_id=thread_id),
                b64=b64,
                filename=fname,
                mime_type=mime,
                caption=caption,
                source_chat_id=str(chat_id),
                request_id=req_id,
            )
        except Exception as exc:  # noqa: BLE001
            _LOGGER.exception("[%s] Telegram media route failed: %s", req_id, exc)
            await self._send_telegram(chat_id, f"Xử lý ảnh Telegram thất bại ({req_id}): {exc}. Vui lòng thử lại.", thread_id=thread_id)
            return {"status": "error", "error": str(exc), "request_id": req_id}

    async def handle_zalo_event(self, event: Any) -> dict[str, Any]:
        """Handle inbound Zalo image/document if Zalo Bot is logged in and authorized."""
        states = getattr(self._hass, "states", None)
        z_login = states.get("binary_sensor.zalo_bot_zalo_login") if states else None
        if getattr(z_login, "state", "off") != "on":
            return {"status": "blocked", "reason": "Zalo Bot chưa đăng nhập"}

        data = dict(getattr(event, "data", None) or {})
        return await self.handle_zalo_payload(data)

    async def handle_zalo_payload(self, data: dict[str, Any]) -> dict[str, Any]:
        """Process a normalized Zalo message/webhook payload through shared OCR/Study/Print queue."""
        states = getattr(self._hass, "states", None)
        z_login = states.get("binary_sensor.zalo_bot_zalo_login") if states else None
        if getattr(z_login, "state", "off") != "on":
            return {"status": "blocked", "reason": "Zalo Bot chưa đăng nhập"}

        inner = dict(data.get("data") or data)
        uid_from = str(inner.get("uidFrom") or data.get("sender_id") or "").strip()
        acc_map = (self._store.data.notification_settings or {}).get("zalo_account_map") or {}
        if bool(data.get("isSelf")) or bool(inner.get("isSelf")) or (isinstance(acc_map, dict) and uid_from in acc_map):
            return {"status": "ignored_self"}
        id_to = str(inner.get("idTo") or "").strip()
        is_group = bool(data.get("isGroup") or (id_to and id_to != uid_from and id_to != "0"))
        msg_type = "1" if is_group else "0"
        thread_id = str(
            data.get("thread_id")
            or data.get("threadId")
            or (id_to if is_group else uid_from)
            or id_to
            or uid_from
            or ""
        ).strip()
        if not self.is_zalo_sender_allowed(thread_id):
            return {"status": "unauthorized"}

        acc_id = str(data.get("_accountId") or "").strip()
        acc_map = (self._store.data.notification_settings or {}).get("zalo_account_map") or {}
        acc_sel = acc_map.get(acc_id) if isinstance(acc_map, dict) else None

        raw_content = inner.get("content")
        content_obj: dict[str, Any] = {}
        if isinstance(raw_content, dict):
            content_obj = raw_content
        elif isinstance(raw_content, str) and raw_content.strip().startswith("{"):
            try:
                parsed_c = json.loads(raw_content)
                if isinstance(parsed_c, dict):
                    content_obj = parsed_c
            except ValueError:
                pass

        # Support Zalo text confirmation/cancel for latest pending OCR draft
        text_cmd = str(raw_content if isinstance(raw_content, str) and not content_obj else data.get("text") or "").strip()
        cmd_low = text_cmd.lower()
        if cmd_low.startswith(("/xacnhan", "xác nhận", "/huy", "hủy")):
            pending_zalo = next(
                (d for d in reversed(self._store.data.ocr_timetables) if d.get("source") == "zalo" and d.get("status") == "pending_confirmation"),
                None,
            )
            if pending_zalo is None:
                return {"status": "no_pending_ocr"}
            if cmd_low.startswith(("/huy", "hủy")):
                self._ocr.delete_draft(pending_zalo["ocr_id"])
                await self._store.async_save()
                await self._send_zalo(thread_id, "Đã hủy bản nháp OCR.", msg_type=msg_type, account_selection=acc_sel)
                return {"status": "cancelled"}
            if not pending_zalo.get("student_id") or not pending_zalo.get("week_key"):
                await self._send_zalo(thread_id, "Thiếu học sinh hoặc tuần áp dụng — vui lòng xác nhận trên giao diện HA.", msg_type=msg_type, account_selection=acc_sel)
                return {"status": "needs_ui_confirm"}
            try:
                res = self._ocr.confirm_import(pending_zalo["ocr_id"], student_id=pending_zalo["student_id"], week_key=pending_zalo["week_key"])
                self._notif.sync_jobs()
                await self._store.async_save()
                if self._lunar:
                    self._lunar.clear_cache()
                if self._on_data_changed is not None:
                    self._on_data_changed("ocr_import")
                await self._send_zalo(
                    thread_id,
                    f"Đã lưu thành công: {res['saved_school_count']} tiết trường, {res['saved_extra_count']} buổi học thêm (Tuần {pending_zalo['week_key']}).",
                    msg_type=msg_type,
                    account_selection=acc_sel,
                )
                return {"status": "imported", **res}
            except ValueError as exc:
                await self._send_zalo(thread_id, f"Không thể lưu: {exc}", msg_type=msg_type, account_selection=acc_sel)
                return {"status": "error", "error": str(exc)}

        b64 = str(data.get("image_b64") or inner.get("image_b64") or "").strip()
        img_url = str(
            data.get("image_url")
            or inner.get("href")
            or content_obj.get("href")
            or ""
        ).strip()
        if not b64 and img_url.startswith(("http://", "https://")):
            try:
                raw_bytes = await asyncio.to_thread(lambda: urllib.request.urlopen(img_url, timeout=15).read())  # noqa: S310
                b64 = base64.b64encode(raw_bytes).decode("ascii")
            except Exception as exc:  # noqa: BLE001
                await self._send_zalo(thread_id, f"Lỗi tải ảnh từ Zalo: {exc}", msg_type=msg_type, account_selection=acc_sel)
                return {"status": "error", "error": str(exc)}

        if not b64:
            return {"status": "no_media"}
        await self._send_zalo(thread_id, "Đã nhận ảnh qua Zalo, đang phân tích...", msg_type=msg_type, account_selection=acc_sel)
        return await self._route_media(
            source="zalo",
            reply_fn=lambda msg, _kb=None: self._send_zalo(thread_id, msg, msg_type=msg_type, account_selection=acc_sel),
            b64=b64,
            filename=str(data.get("filename") or content_obj.get("title") or inner.get("title") or "zalo_photo.jpg"),
            mime_type=str(data.get("mime_type") or "image/jpeg"),
            caption=str(data.get("caption") or content_obj.get("description") or inner.get("description") or data.get("text") or ""),
        )

    async def _route_media(
        self,
        *,
        source: str,
        reply_fn: Callable[..., Any],
        b64: str,
        filename: str,
        mime_type: str,
        caption: str,
        source_chat_id: str | None = None,
        request_id: str | None = None,
    ) -> dict[str, Any]:
        req_id = request_id or f"{source}_{uuid.uuid4().hex[:8]}"
        t_ocr0 = time.monotonic()
        cap_low = caption.lower()
        if cap_low.startswith("/in") or mime_type == "application/pdf":
            try:
                job = self._printer.submit_job(filename=filename, mime_type=mime_type, content_b64=b64, source=source)
                await self._store.async_save()
                await reply_fn(f"Đã đưa tài liệu '{filename}' vào hàng đợi in ({job['job_id']}). Mở tab In tài liệu trên HA để xác nhận in thật.")
                return {"status": "queued_print", "job": job}
            except ValueError as exc:
                await reply_fn(f"Không thể đưa vào hàng đợi in: {exc}")
                return {"status": "error", "error": str(exc)}

        if cap_low.startswith("/hoc"):
            stu_id = "student_2" if ("bách" in cap_low or "bach" in cap_low) else "student_1"
            subj = caption[4:].strip() or "Bài tập"
            rec = await self._study.submit_work(student_id=stu_id, subject=subj, work_image_b64=b64, source=source)
            await self._store.async_save()
            if rec.get("status") == "error":
                await reply_fn(f"Chấm bài thất bại: {rec.get('error')}")
            else:
                await reply_fn(f"AI Học Tập ({rec['student_name']} - {rec['subject']}): {rec.get('summary')}\n{rec.get('disclaimer')}")
            return {"status": "study_done", "submission": rec}

        # Default: Timetable OCR with 30s progress notice & 120s hard total timeout
        async def _progress_notice() -> None:
            try:
                await asyncio.sleep(30.0)
                await reply_fn(f"AI vẫn đang phân tích thời khóa biểu (mã {req_id}, đã chờ 30 giây), vui lòng đợi thêm...")
            except asyncio.CancelledError:
                pass
            except Exception:  # noqa: BLE001
                pass

        prog_task = asyncio.create_task(_progress_notice())
        try:
            draft = await asyncio.wait_for(
                self._ocr.process_image(image_b64=b64, filename=filename, source=source),
                timeout=120.0,
            )
        except asyncio.TimeoutError:
            _LOGGER.warning("[%s] OCR hard timeout after 120s (%s)", req_id, source)
            await reply_fn(f"Quá thời gian xử lý OCR (tối đa 120 giây, mã {req_id}). Vui lòng bấm Thử lại hoặc gửi lại ảnh rõ hơn.")
            return {"status": "timeout", "error": "OCR timeout 120s", "request_id": req_id}
        finally:
            prog_task.cancel()
            try:
                await prog_task
            except BaseException:  # noqa: BLE001
                pass

        ocr_ms = int((time.monotonic() - t_ocr0) * 1000)
        _LOGGER.info("[%s] OCR finished in %d ms (status=%s)", req_id, ocr_ms, draft.get("status") if isinstance(draft, dict) else "unknown")
        if source_chat_id and isinstance(draft, dict):
            draft["source_chat_id"] = source_chat_id
        await self._store.async_save()

        if draft.get("duplicate_image"):
            await reply_fn(f"Ảnh '{filename}' đã được xử lý trước đó (chống trùng).")
            return {"status": "duplicate", "draft": draft}
        if draft.get("status") == "error":
            await reply_fn(f"Phân tích TKB thất bại: {draft.get('error')}")
            return {"status": "error", "draft": draft}

        s_cnt = len(draft.get("school_classes") or [])
        e_cnt = len(draft.get("extra_classes") or [])
        stu_lbl = draft.get("student_id") or "Chưa xác định"
        auto_save = bool((self._store.data.ai_settings or {}).get("auto_save_from_bot", False))

        if auto_save and draft.get("student_id") and not draft.get("needs_week_confirm") and not draft.get("warnings") and not draft.get("conflicts"):
            res = self._ocr.confirm_import(draft["ocr_id"], student_id=draft["student_id"], week_key=draft["week_key"])
            self._notif.sync_jobs()
            await self._store.async_save()
            if self._lunar:
                self._lunar.clear_cache()
            await reply_fn(f"Đã tự động lưu TKB ({stu_lbl}, Tuần {draft['week_key']}): {res['saved_school_count']} tiết trường, {res['saved_extra_count']} buổi học thêm.")
            return {"status": "auto_imported", **res}

        warn_txt = "\n".join(draft.get("warnings") or [])
        conf_txt = "\n".join(draft.get("conflicts") or [])
        summary = (
            f"Kết quả OCR ({source}):\n"
            f"- Học sinh: {stu_lbl}\n"
            f"- Tuần: {draft.get('week_key')}\n"
            f"- Lịch trường: {s_cnt} tiết | Học thêm: {e_cnt} buổi\n"
            f"{('Cảnh báo: ' + warn_txt) if warn_txt else ''}\n"
            f"{('Xung đột: ' + conf_txt) if conf_txt else ''}"
        ).strip()
        kb = [[["Xác nhận nhập", f"ocr_confirm:{draft['ocr_id']}"], ["Hủy", f"ocr_cancel:{draft['ocr_id']}"]]]
        await reply_fn(summary, kb)
        return {"status": "pending_confirmation", "draft": draft}

    def async_register(self) -> None:
        bus = getattr(self._hass, "bus", None)
        if bus is None or not hasattr(bus, "async_listen"):
            return
        for ev_name in ("telegram_text", "telegram_command", "telegram_attachment", "telegram_callback"):
            self._unsubs.append(bus.async_listen(ev_name, self.handle_telegram_event))
        self._unsubs.append(bus.async_listen("zalo_bot_message", self.handle_zalo_event))
        try:
            from homeassistant.components import webhook  # type: ignore[import-not-found]

            async def _zalo_webhook_handler(hass: Any, webhook_id: str, request: Any) -> Any:
                payload = await request.json()
                res = await self.handle_zalo_payload(dict(payload or {}))
                from aiohttp import web  # type: ignore[import-not-found]

                return web.json_response(res)

            webhook.async_register(
                self._hass,
                "ha_family_ai",
                "HA Family AI Zalo Inbound",
                ZALO_WEBHOOK_ID,
                _zalo_webhook_handler,
            )
            self._unsubs.append(lambda: webhook.async_unregister(self._hass, ZALO_WEBHOOK_ID))
        except Exception:  # noqa: BLE001 - webhook component optional in unit test stubs
            pass

    def async_unload(self) -> None:
        for unsub in self._unsubs:
            try:
                unsub()
            except Exception:  # noqa: BLE001
                pass
        self._unsubs.clear()
