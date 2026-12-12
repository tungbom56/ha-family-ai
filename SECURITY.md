# Security Policy

## Local-First & Privacy Principles
- `ha_family_ai` stores all family events, schedules, reminders, and drafts locally inside Home Assistant `.storage/ha_family_ai.data`.
- Never commit `.storage/`, backups, tokens, cookies, passwords, internal IP addresses, Telegram Chat IDs, Zalo Thread/Account IDs, or personal photos to Git.
- AI Home LLM tools (`ha_family_ai_llm_api`) expose **read-only** query functions only.
- Multi-channel inbound handlers (Telegram / Zalo) enforce sender allowlists configured by the Home Assistant administrator.

## Reporting a Vulnerability
Please open a private security advisory or confidential issue describing the reproduction steps without posting personal data, tokens, or logs containing secrets.
