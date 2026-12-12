"""Constants for the HA Family AI integration."""

from __future__ import annotations

DOMAIN = "ha_family_ai"
VERSION = "2.0.0"
VERSION_LABEL = "V2.0.0"
NAME = "Trợ lý gia đình"

STORAGE_KEY = f"{DOMAIN}.data"
STORAGE_VERSION = 2

PANEL_URL_PATH = "ha-family-ai"
PANEL_TITLE = "Trợ lý gia đình"
PANEL_ICON = "mdi:calendar-heart"
PANEL_COMPONENT_NAME = "ha-family-ai-panel"
STATIC_URL_BASE = f"/{DOMAIN}_static"

DEFAULT_TIMEZONE = "Asia/Bangkok"
DEFAULT_ENABLE_PANEL = True
DEFAULT_SIDEBAR_TITLE = "Trợ lý gia đình"
DEFAULT_CACHE_MAX_DAYS = 180

CONF_ENABLE_PANEL = "enable_panel"
CONF_SIDEBAR_TITLE = "sidebar_title"
CONF_TIMEZONE = "timezone"
CONF_SHOW_ALMANAC_DETAILS = "show_almanac_details"
CONF_CACHE_MAX_DAYS = "cache_max_days"

PLATFORMS: tuple[str, ...] = ("sensor", "binary_sensor", "calendar", "todo")

SERVICE_CONVERT_DATE = "convert_date"
SERVICE_CREATE_EVENT = "create_event"
SERVICE_COMPLETE_REMINDER = "complete_reminder"
SERVICE_SNOOZE_REMINDER = "snooze_reminder"
SERVICE_EXPORT_BACKUP = "export_backup"

ATTR_CONVERSION_TYPE = "conversion_type"
ATTR_DAY = "day"
ATTR_MONTH = "month"
ATTR_YEAR = "year"
ATTR_IS_LEAP_MONTH = "is_leap_month"

# Phase 2 Business Policy Defaults
DEFAULT_LUNAR_30_POLICY = "move_to_29"  # move_to_29 | skip
DEFAULT_LEAP_MONTH_POLICY = "regular_month_only"  # regular_month_only | leap_only | both
DEFAULT_FEB_29_POLICY = "move_to_mar_01"  # move_to_mar_01 | move_to_feb_28 | skip
DEFAULT_REMINDER_OFFSETS_DAYS: tuple[int, ...] = (30, 15, 7, 3, 1, 0)
DEFAULT_NOTIFY_TIME = "09:00"
DEFAULT_TTS_TIME = "19:00"
DEFAULT_GRACE_WINDOW_MINUTES = 180
DEFAULT_MAX_RETRY_ATTEMPTS = 3

DEFAULT_QUIET_HOURS: dict[str, object] = {
    "enabled": True,
    "start": "22:00",
    "end": "07:00",
    "allow_text": True,
}

DEFAULT_FAMILY_MEMBERS: list[dict[str, Any]] = [
    {
        "id": "family_all",
        "name": "Cả gia đình",
        "role": "group",
        "grade": "",
        "school": "",
        "color": "#2563EB",
        "avatar": "GĐ",
        "speaker_entity": None,
        "notify_target": None,
        "enabled": True,
    },
    {
        "id": "parents",
        "name": "Phụ huynh",
        "role": "parent",
        "grade": "",
        "school": "",
        "color": "#10B981",
        "avatar": "PH",
        "speaker_entity": None,
        "notify_target": None,
        "enabled": True,
    },
]

EVENT_CATEGORIES: dict[str, dict[str, str]] = {
    "sinh_nhat": {"label": "Sinh nhật", "icon": "mdi:cake-variant", "emoji": "🎂", "color": "#db2777"},
    "gio": {"label": "Ngày giỗ", "icon": "mdi:candle", "emoji": "🕯️", "color": "#d97706"},
    "le": {"label": "Ngày lễ", "icon": "mdi:flag-variant", "emoji": "★", "color": "#15803d"},
    "ky_niem": {"label": "Kỷ niệm", "icon": "mdi:heart-multiple", "emoji": "❤️", "color": "#be123c"},
    "cong_viec": {"label": "Công việc", "icon": "mdi:checkbox-marked-circle-outline", "emoji": "💼", "color": "#475569"},
    "nhac_viec": {"label": "Nhắc việc", "icon": "mdi:bell-ring-outline", "emoji": "⏰", "color": "#c2410c"},
    "lich_hoc_truong": {"label": "Lịch học trường", "icon": "mdi:school-outline", "emoji": "🏫", "color": "#1d4ed8"},
    "hoc_them": {"label": "Học thêm", "icon": "mdi:book-open-page-variant", "emoji": "📚", "color": "#7e22ce"},
}

CATEGORY_ALIASES: dict[str, str] = {
    "birthday": "sinh_nhat",
    "anniversary_memorial": "gio",
    "holiday": "le",
    "anniversary": "ky_niem",
    "task": "cong_viec",
    "reminder": "nhac_viec",
    "school_class": "lich_hoc_truong",
    "extra_class": "hoc_them",
}
