# Trợ lý gia đình (Family Assistant)

[![HACS Custom Integration](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Trợ lý gia đình (Family Assistant)** (`ha_family_ai`) là HACS Native Custom Integration cho Home Assistant: Lịch Vạn Niên Việt Nam (UTC+7), Quản lý Sự kiện Âm/Dương lịch, Nhắc việc (HA To-do), Thời khóa biểu & Học thêm, AI OCR Thời khóa biểu đa kênh (HA Upload / Telegram / Zalo), AI Học tập, In tài liệu và AI Home (`ha_family_ai_llm_api`).

---

## Tiếng Việt

### Nguyên tắc cốt lõi
- **Local First & Zero Paid API:** Lịch vạn niên, sự kiện, nhắc việc, lịch học, nhắc đưa đón và nhắc học buổi tối chạy 100% cục bộ không cần AI. Không sử dụng API trả phí; tận dụng AI provider hiện có trong Home Assistant (`ai_task`, Gemini Web API, Ollama) cho OCR, học tập và hội thoại.
- **Không hardcode cho một gia đình:** Store khởi tạo trống (`Cả gia đình`, `Phụ huynh`), người dùng tự thêm thành viên, loa phòng, thiết bị nhận thông báo và kênh kết nối qua giao diện **Quản trị**.

### Cài đặt qua HACS (10 bước)
1. Mở **HACS** trong Home Assistant → chọn **Custom repositories**.
2. Nhập URL repository `ha-family-ai`, chọn Category **Integration** → **Add**.
3. Tìm **Trợ lý gia đình** và nhấn **Download**.
4. Khởi động lại Home Assistant (**Settings → System → Restart**).
5. Vào **Settings → Devices & Services → Add Integration** → thêm **Trợ lý gia đình**.
6. Mở tab **Quản trị → Gia đình & Thành viên** để thêm thành viên gia đình.
7. Cấu hình **AI Provider** (tab **AI Control** hoặc `ai_task` / Conversation Agent trong HA).
8. Cấu hình **Telegram / Zalo** (nếu dùng) bằng Chat ID / Thread ID được phép trong **Quản trị**.
9. Chọn **Loa phòng riêng** (`media_player`) và **Thiết bị nhận thông báo** (`notify.mobile_app_*`) cho từng thành viên.
10. Nhấn **Chạy Dry-Run 48h** trong **Quản trị** để kiểm tra mô phỏng trước khi bật thông báo thật.

### Điều kiện sử dụng tích hợp bên thứ ba
- **AI OCR / Học tập / AI Home:** Cần có `ai_task` hoặc Conversation Agent (ví dụ Google Generative AI / Ollama) đã cấu hình trong HA. Khi AI offline, lịch và nhắc việc vẫn hoạt động bình thường.
- **Telegram / Zalo:** Phụ thuộc integration `telegram_bot` hoặc `zalo_bot` đã đăng nhập; kết nối AI Home qua `conversation.process` + `ha_family_ai_llm_api` hoặc `ha_family_ai.ask_family_ai`.
- **Phát loa TTS:** Cần dịch vụ TTS (ví dụ `tts.wyoming_vietnamese`) và `media_player` đang online; không phát sang loa chung nếu loa phòng offline.
- **In tài liệu:** Cần entity máy in / IPP hợp lệ trong mạng nội bộ và xác nhận trước khi in thật.

---

## English

**Trợ lý gia đình** (`ha_family_ai`) is a Local-First, Zero-Paid-API Home Assistant HACS Custom Integration combining a Vietnamese Lunar/Solar Almanac, Family Events & Reminders (`calendar` + `todo`), School & Extra-Class Timetables, Multi-Channel AI OCR, Study Assistant, Print Queue, and Read-Only AI Home LLM Tools (`ha_family_ai_llm_api`).

### Installation via HACS
1. In Home Assistant, open **HACS → Custom repositories**, add this repository URL as **Integration**, and download **Trợ lý gia đình**.
2. Restart Home Assistant Core, then go to **Settings → Devices & Services → Add Integration → Trợ lý gia đình**.
3. Open **Quản trị (Admin)** in the sidebar panel to add family members, assign real `media_player` speakers and `notify` targets, configure optional Telegram/Zalo IDs, and run **Dry-Run 48h** before enabling alerts.

### Upgrade & Rollback
- Back up `.storage/ha_family_ai.data` (or export JSON Backup with SHA256 from **Quản trị**) before upgrading.
- See [CHANGELOG.md](CHANGELOG.md) and [SECURITY.md](SECURITY.md) for version history and security guidelines.
