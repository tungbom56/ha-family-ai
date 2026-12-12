const WEEKDAYS_SHORT = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"];
const MONTH_NAMES = [
  "Tháng 1", "Tháng 2", "Tháng 3", "Tháng 4", "Tháng 5", "Tháng 6",
  "Tháng 7", "Tháng 8", "Tháng 9", "Tháng 10", "Tháng 11", "Tháng 12",
];

const EVENT_TYPE_META = {
  gio: { label: "Ngày giỗ", icon: "🕯️", lucide: "flame", mdi: "mdi:candle", color: "#d97706", darkColor: "#fbbf24", bg: "rgba(245, 158, 11, 0.18)" },
  sinh_nhat: { label: "Sinh nhật", icon: "🎂", lucide: "cake", mdi: "mdi:cake-variant", color: "#db2777", darkColor: "#f472b6", bg: "rgba(236, 72, 153, 0.16)" },
  le: { label: "Ngày lễ", icon: "★", lucide: "flag", mdi: "mdi:flag-variant", color: "#15803d", darkColor: "#4ade80", bg: "rgba(22, 163, 74, 0.16)" },
  lich_hoc_truong: { label: "Lịch học trường", icon: "🏫", lucide: "school", mdi: "mdi:school-outline", color: "#1d4ed8", darkColor: "#60a5fa", bg: "rgba(37, 99, 235, 0.18)" },
  hoc_them: { label: "Học thêm", icon: "📚", lucide: "book", mdi: "mdi:book-open-page-variant", color: "#7e22ce", darkColor: "#c084fc", bg: "rgba(147, 51, 234, 0.18)" },
  cong_viec: { label: "Công việc", icon: "💼", lucide: "briefcase", mdi: "mdi:checkbox-marked-circle-outline", color: "#475569", darkColor: "#cbd5e1", bg: "rgba(100, 116, 139, 0.22)" },
  ky_niem: { label: "Kỷ niệm", icon: "❤️", lucide: "heart", mdi: "mdi:heart-multiple", color: "#be123c", darkColor: "#fb7185", bg: "rgba(225, 29, 72, 0.18)" },
  nhac_viec: { label: "Nhắc việc", icon: "⏰", lucide: "clock", mdi: "mdi:bell-ring-outline", color: "#c2410c", darkColor: "#fb923c", bg: "rgba(234, 88, 12, 0.20)" },
};

const LUCIDE_PATHS = {
  home: '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V20a1 1 0 0 0 1 1h4v-6h4v6h4a1 1 0 0 0 1-1V9.5"/>',
  calendar: '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
  party: '<path d="M5.8 11.3 2 22l10.7-3.79"/><path d="M4 3h.01M22 8h.01M15 2h.01M22 20h.01"/><path d="m22 2-2.24.75a2.9 2.9 0 0 0-1.96 3.12c.1.86-.57 1.63-1.45 1.63h-.38c-.86 0-1.6.6-1.76 1.44L14 10"/><path d="m11 13 4 4"/>',
  bell: '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>',
  book: '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/>',
  graduation: '<path d="M22 10v6M2 10l10-5 10 5-10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/>',
  printer: '<path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><path d="M6 9V3h12v6"/><rect x="6" y="14" width="12" height="8" rx="1"/>',
  bot: '<path d="M12 8V4H8"/><rect width="16" height="12" x="4" y="8" rx="2"/><path d="M2 14h2M20 14h2M15 13v2M9 13v2"/>',
  settings: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9c.26.6.77 1 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1Z"/>',
  grid: '<rect width="7" height="7" x="3" y="3" rx="1"/><rect width="7" height="7" x="14" y="3" rx="1"/><rect width="7" height="7" x="14" y="14" rx="1"/><rect width="7" height="7" x="3" y="14" rx="1"/>',
  user: '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
  flame: '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>',
  cake: '<path d="M20 21v-8a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8"/><path d="M4 16s.5-1 2-1 2.5 2 4 2 2.5-2 4-2 2.5 2 4 2 2-1 2-1"/><path d="M2 21h20"/><path d="M7 8v3M12 8v3M17 8v3"/><path d="M7 4h.01M12 4h.01M17 4h.01"/>',
  flag: '<path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/><line x1="4" x2="4" y1="22" y2="15"/>',
  briefcase: '<rect width="20" height="14" x="2" y="7" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>',
  heart: '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>',
  clock: '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
  school: '<path d="m4 6 8-4 8 4"/><path d="m18 10 4 2v8a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-8l4-2"/><path d="M14 22v-4a2 2 0 0 0-2-2v0a2 2 0 0 0-2 2v4"/><path d="M18 5v17"/><path d="M6 5v17"/><circle cx="12" cy="9" r="2"/>',
  menu: '<line x1="4" x2="20" y1="12" y2="12"/><line x1="4" x2="20" y1="6" y2="6"/><line x1="4" x2="20" y1="18" y2="18"/>',
  chevronRight: '<path d="m9 18 6-6-6-6"/>',
  search: '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
  edit: '<path d="M12 20h9"/><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
  trash: '<path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/>',
  calculator: '<rect width="16" height="20" x="4" y="2" rx="2"/><line x1="8" x2="16" y1="6" y2="6"/><line x1="16" x2="16" y1="14" y2="18"/><path d="M16 10h.01M12 10h.01M8 10h.01M12 14h.01M8 14h.01M12 18h.01M8 18h.01"/>',
  bookOpen: '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>',
  languages: '<path d="m5 8 6 6"/><path d="m4 14 6-6 2-3"/><path d="M2 5h12"/><path d="M7 2h1"/><path d="m22 22-5-10-5 10"/><path d="M14 18h6"/>',
  atom: '<circle cx="12" cy="12" r="1"/><path d="M20.2 20.2c2.04-2.03.02-7.36-4.5-11.9-4.54-4.52-9.87-6.54-11.9-4.5-2.04 2.03-.02 7.36 4.5 11.9 4.54 4.52 9.87 6.54 11.9 4.5Z"/><path d="M15.7 15.7c4.52-4.54 6.54-9.87 4.5-11.9-2.03-2.04-7.36-.02-11.9 4.5-4.52 4.54-6.54 9.87-4.5 11.9 2.03 2.04 7.36.02 11.9-4.5Z"/>',
  flaskConical: '<path d="M10 2v7.527a2 2 0 0 1-.211.896L4.72 20.55a1 1 0 0 0 .9 1.45h12.76a1 1 0 0 0 .9-1.45l-5.069-10.127A2 2 0 0 1 14 9.527V2"/><path d="M8.5 2h7"/><path d="M7 16h10"/>',
  leaf: '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/>',
  globe: '<circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/>',
  landmark: '<line x1="3" x2="21" y1="22" y2="22"/><line x1="6" x2="6" y1="18" y2="11"/><line x1="10" x2="10" y1="18" y2="11"/><line x1="14" x2="14" y1="18" y2="11"/><line x1="18" x2="18" y1="18" y2="11"/><polygon points="12 2 20 7 4 7"/>',
  monitor: '<rect width="20" height="14" x="2" y="3" rx="2"/><line x1="8" x2="16" y1="21" y2="21"/><line x1="12" x2="12" y1="17" y2="21"/>',
  music: '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>',
  palette: '<circle cx="13.5" cy="6.5" r=".5" fill="currentColor"/><circle cx="17.5" cy="10.5" r=".5" fill="currentColor"/><circle cx="8.5" cy="7.5" r=".5" fill="currentColor"/><circle cx="6.5" cy="12.5" r=".5" fill="currentColor"/><path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.926 0 1.648-.746 1.648-1.688 0-.437-.18-.835-.437-1.125-.29-.289-.438-.652-.438-1.125a1.64 1.64 0 0 1 1.668-1.668h1.996c3.051 0 5.555-2.503 5.555-5.554C21.965 6.012 17.461 2 12 2Z"/>',
  dumbbell: '<path d="m6.5 6.5 11 11"/><path d="m21 21-1-1"/><path d="m3 3 1 1"/><path d="m18 22 4-4"/><path d="m2 6 4-4"/><path d="m3 10 7-7"/><path d="m14 21 7-7"/>',
};

function getSubjectMeta(subject) {
  const s = String(subject || "").toLowerCase().trim();
  if (s.includes("toán") || s.includes("toan") || s.includes("hình") || s.includes("đại")) return { lucide: "calculator", color: "#2563EB", bg: "rgba(37,99,235,0.12)" };
  if (s.includes("văn") || s.includes("van") || s.includes("ngữ văn")) return { lucide: "bookOpen", color: "#D97706", bg: "rgba(217,119,6,0.12)" };
  if (s.includes("anh") || s.includes("ielts") || s.includes("english")) return { lucide: "languages", color: "#7C3AED", bg: "rgba(124,58,237,0.12)" };
  if (s.includes("lý") || s.includes("ly") || s.includes("khtn")) return { lucide: "atom", color: "#0284C7", bg: "rgba(2,132,199,0.12)" };
  if (s.includes("hóa") || s.includes("hoa")) return { lucide: "flaskConical", color: "#059669", bg: "rgba(5,150,105,0.12)" };
  if (s.includes("sinh")) return { lucide: "leaf", color: "#16A34A", bg: "rgba(22,163,74,0.12)" };
  if (s.includes("địa") || s.includes("dia")) return { lucide: "globe", color: "#0D9488", bg: "rgba(13,148,136,0.12)" };
  if (s.includes("sử") || s.includes("su") || s.includes("gdcd") || s.includes("ls&đl")) return { lucide: "landmark", color: "#B45309", bg: "rgba(180,83,9,0.12)" };
  if (s.includes("tin")) return { lucide: "monitor", color: "#4F46E5", bg: "rgba(79,70,229,0.12)" };
  if (s.includes("nhạc") || s.includes("nhac")) return { lucide: "music", color: "#DB2777", bg: "rgba(219,39,119,0.12)" };
  if (s.includes("mỹ") || s.includes("my") || s.includes("mt")) return { lucide: "palette", color: "#EA580C", bg: "rgba(234,88,12,0.12)" };
  if (s.includes("gdtc") || s.includes("thể") || s === "td") return { lucide: "dumbbell", color: "#DC2626", bg: "rgba(220,38,38,0.12)" };
  return { lucide: "book", color: "#475569", bg: "rgba(71,85,105,0.12)" };
}

function lucideIcon(name, size = 18) {
  const paths = LUCIDE_PATHS[name] || LUCIDE_PATHS.calendar;
  return `<svg class="lucide-svg" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths}</svg>`;
}

function formatViDate(iso) {
  if (!iso || !String(iso).includes("-")) return String(iso || "");
  const [y, m, d] = String(iso).split("-");
  if (!y || !m || !d) return String(iso);
  return `${d.padStart(2, "0")}/${m.padStart(2, "0")}/${y}`;
}

const POLICY_LABELS = {
  lunar_30: { move_to_29: "Chuyển sang ngày 29", skip: "Bỏ qua tháng thiếu" },
  leap: { regular_month_only: "Chỉ tháng thường", leap_only: "Chỉ tháng nhuận", both: "Cả thường & nhuận" },
  feb29: { move_to_mar_01: "Chuyển sang 01/03", move_to_feb_28: "Chuyển sang 28/02", skip: "Bỏ qua năm không nhuận" },
};

const OFFICIAL_TABS = [
  { id: "overview", lucide: "home", label: "Tổng quan", adminOnly: false },
  { id: "calendar", lucide: "calendar", label: "Lịch vạn niên", adminOnly: false },
  { id: "events", lucide: "party", label: "Sự kiện", adminOnly: false },
  { id: "reminders", lucide: "bell", label: "Nhắc việc", adminOnly: false },
  { id: "study_schedule", lucide: "book", label: "Lịch học", adminOnly: false },
  { id: "ai_study", lucide: "graduation", label: "AI học tập", adminOnly: false, comingSoon: "V0.5.0" },
  { id: "printing", lucide: "printer", label: "In tài liệu", adminOnly: false, comingSoon: "V0.5.0" },
  { id: "ai_control", lucide: "bot", label: "AI Control", adminOnly: false, comingSoon: "V0.4.0" },
  { id: "settings", lucide: "settings", label: "Quản trị", adminOnly: true },
];

const STATUS_BADGES = {
  pending: { label: "Chờ gửi", cls: "pill-pending" },
  sending: { label: "Đang gửi", cls: "pill-pending" },
  sent: { label: "Đã gửi", cls: "good" },
  failed: { label: "Thất bại", cls: "bad" },
  skipped: { label: "Bỏ qua", cls: "pill-warn" },
};

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function pad2(n) {
  return String(n).padStart(2, "0");
}

function toIsoDate(year, month, day) {
  return `${year}-${pad2(month)}-${pad2(day)}`;
}

function parseIsoDate(iso) {
  const [y, m, d] = iso.split("-").map(Number);
  return { year: y, month: m, day: d };
}

function shiftSolarDay(year, month, day, delta) {
  const dt = new Date(Date.UTC(year, month - 1, day + delta));
  return {
    year: dt.getUTCFullYear(),
    month: dt.getUTCMonth() + 1,
    day: dt.getUTCDate(),
  };
}

function formatWsError(err, fallback = "Lỗi tải dữ liệu lịch.") {
  if (typeof err === "number") {
    const codeMap = {
      1: "Không thể kết nối tới máy chủ Home Assistant.",
      2: "Phiên đăng nhập Home Assistant không hợp lệ hoặc đã hết hạn.",
      3: "Kết nối WebSocket tạm gián đoạn. Vui lòng bấm Thử lại.",
      4: "Thiếu địa chỉ kết nối Home Assistant.",
    };
    return codeMap[err] || `${fallback} (mã WS ${err})`;
  }
  if (typeof err === "string" && err.trim()) {
    return err.trim();
  }
  if (err && typeof err === "object") {
    if (typeof err.message === "string" && err.message.trim()) {
      return err.message.trim();
    }
    if (typeof err.code === "string" && err.code.trim()) {
      return `${fallback} (${err.code.trim()})`;
    }
  }
  return fallback;
}

class HaFamilyAIPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    const now = new Date();
    this._hass = null;
    this._narrow = false;
    this._section = "overview"; // overview | calendar | events | reminders | study_schedule | ai_study | printing | ai_control | settings
    this._showMoreSheet = false;
    this._showCalTools = false;
    this._overviewShowAllEvents = false;
    this._monthReturnCursor = null;
    this._view = "month"; // day | week | month | year
    this._tool = "calendar"; // calendar | converter | good_days
    this._cursor = { year: now.getFullYear(), month: now.getMonth() + 1, day: now.getDate() };
    this._selectedIso = toIsoDate(this._cursor.year, this._cursor.month, this._cursor.day);
    this._selectedDay = null;
    this._viewData = null;
    this._todaySummary = null;
    this._purposes = {
      tong_quat: "Tổng quát (việc thường ngày)",
      cuoi_hoi: "Cưới hỏi",
      khai_truong: "Khai trương / Giao dịch",
      xuat_hanh: "Xuất hành",
      dong_tho: "Động thổ / Xây dựng",
      nhap_trach: "Nhập trạch / Chuyển nhà",
      cau_tu_hoc_tap: "Học tập / Khai bút / Nhập học",
    };
    this._isAdmin = false;
    this._adminVerified = false;
    this._convertResult = null;
    this._convertError = "";
    this._goodDaysResult = null;
    this._goodDaysError = "";
    this._loading = false;
    this._dayLoading = false;
    this._dayError = "";
    this._eventsLoading = false;
    this._remindersLoading = false;
    this._settingsLoading = false;
    this._dryRunResult = null;
    this._error = "";
    this._notice = "";
    this._showDetailModal = false;
    this._initialized = false;
    this._bootstrapped = false;
    this._bootstrapping = false;
    this._renderedOnce = false;
    this._watchedConnection = null;
    this._boundOnConnReady = () => {
      if (!this._bootstrapped && !this._bootstrapping) {
        this._bootstrap();
      }
    };

    // Phase 2 state
    this._eventsData = { events: [], members: [], stats: { total: 0, enabled: 0, upcoming_7_days: 0, today: 0 } };
    this._eventSearch = "";
    this._eventFilterCategory = "all";
    this._eventFilterMember = "all";
    this._eventFilterCalType = "all";
    this._detailEventId = null;
    this._confirmDeleteEventId = null;
    this._showEventModal = false;
    this._eventModalMode = "event";
    this._editingEvent = null;
    this._eventDraft = null;
    this._eventConvertPreview = null;
    this._editScope = "series";
    this._editOccurrenceDate = null;
    this._remindersData = { today: [], upcoming: [], history: [], failed_alerts: [], idempotency_note: "" };
    this._remFilter = "all";
    this._remSearch = "";
    this._remSnoozeMins = 15;
    this._confirmDeleteRemKey = null;
    this._confirmRestoreBackup = false;
    this._themeOverride = "auto";
    try {
      const savedTheme = typeof window !== "undefined" ? window.localStorage?.getItem("ha_family_ai_theme") : null;
      if (savedTheme === "light" || savedTheme === "dark" || savedTheme === "auto") this._themeOverride = savedTheme;
    } catch { /* ignore storage restrictions */ }
    this._settingsData = null;

    // Phase 3.1 School & Member state
    this._schoolData = null;
    this._schoolLoading = false;
    this._schoolMode = "week";
    this._schoolSubTab = "school";
    this._schoolStudentId = "all";
    this._schoolDate = toIsoDate(now.getFullYear(), now.getMonth() + 1, now.getDate());
    this._schoolSelectedDay = null;
    this._showSchoolModal = false;
    this._editingSchedule = null;
    this._schoolBatchRows = 1;
    this._showExtraModal = false;
    this._editingExtra = null;
    this._extraEditScope = "series";
    this._extraOccDate = null;
    this._showExceptionModal = false;
    this._copyWeekConfirm = null;
    this._showMemberModal = false;
    this._editingMember = null;
    this._migrationPreview = null;
    this._selectedMigrationIds = new Set();
    this._backupJson = "";
    this._aiControlData = null;
    this._ocrDrafts = [];
    this._showOcrModal = false;
    this._ocrPreviewUrl = "";
    this._ocrRotation = 0;
    this._ocrFileName = "";
    this._ocrSubmitting = false;
    this._ocrError = "";
    this._ocrProgress = "";
    this._ocrDuplicateDraftId = null;
    this._ocrWeekDate = toIsoDate(now.getFullYear(), now.getMonth() + 1, now.getDate());
    this._studyAiData = null;
    this._studyStudentFilter = "all";
    this._printData = null;
    this._confirmPrintJobId = null;
  }

  set hass(hass) {
    const prevDark = this._isDarkMode();
    const prevAdmin = this._hasAdminAccess();
    this._hass = hass;
    this._applyThemeHint();
    this._attachConnectionListener(hass);
    const nextDark = this._isDarkMode();
    const nextAdmin = this._hasAdminAccess();

    if (!nextAdmin && this._section === "settings") {
      this._section = "overview";
    }

    if (hass && !this._bootstrapped && !this._bootstrapping && !this._isSocketDisconnected(hass)) {
      this._initialized = true;
      this._bootstrap();
      return;
    }

    if (!this._renderedOnce || prevDark !== nextDark || prevAdmin !== nextAdmin) {
      this._render();
    }
  }

  get hass() {
    return this._hass;
  }

  set narrow(val) {
    const next = Boolean(val);
    if (this._narrow !== next) {
      this._narrow = next;
      this._render();
    }
  }

  get narrow() {
    return this._narrow;
  }

  connectedCallback() {
    if (!this._renderedOnce) {
      this._render();
    }
    if (this._hass) {
      this._attachConnectionListener(this._hass);
      if (!this._bootstrapped && !this._bootstrapping && !this._isSocketDisconnected(this._hass)) {
        this._initialized = true;
        this._bootstrap();
      }
    }
  }

  disconnectedCallback() {
    this._detachConnectionListener();
  }

  _attachConnectionListener(hass) {
    const conn = hass?.connection || null;
    if (conn === this._watchedConnection) return;
    this._detachConnectionListener();
    if (conn && typeof conn.addEventListener === "function") {
      conn.addEventListener("ready", this._boundOnConnReady);
      this._watchedConnection = conn;
    }
  }

  _detachConnectionListener() {
    if (this._watchedConnection && typeof this._watchedConnection.removeEventListener === "function") {
      this._watchedConnection.removeEventListener("ready", this._boundOnConnReady);
    }
    this._watchedConnection = null;
  }

  _isSocketDisconnected(hass = this._hass) {
    if (!hass) return true;
    if (hass.connected === false) return true;
    if (hass.connection && hass.connection.connected === false) return true;
    return false;
  }

  _hasAdminAccess() {
    if (this._isAdmin) return true;
    if (this._adminVerified) return Boolean(this._isAdmin);
    return Boolean(this._hass?.user?.is_admin || this._hass?.user?.is_owner);
  }

  _isCompactViewport() {
    return Boolean(this._narrow || (typeof window !== "undefined" && Number(window.innerWidth) > 0 && window.innerWidth <= 980));
  }

  _shouldOpenDayModal() {
    return this._view !== "month" || this._isCompactViewport();
  }

  _applyThemeHint() {
    if (typeof this.setAttribute !== "function" || typeof this.removeAttribute !== "function") return;
    if (this._themeOverride === "dark") {
      this.setAttribute("data-dark", "true");
    } else if (this._themeOverride === "light") {
      this.removeAttribute("data-dark");
    } else if (this._hass?.themes?.darkMode === true) {
      this.setAttribute("data-dark", "true");
    } else if (this._hass?.themes?.darkMode === false) {
      this.removeAttribute("data-dark");
    }
  }

  _isDarkMode() {
    if (this._themeOverride === "dark") return true;
    if (this._themeOverride === "light") return false;
    return (typeof this.hasAttribute === "function" && this.hasAttribute("data-dark")) || this._hass?.themes?.darkMode === true;
  }

  async _waitForSocketReady(maxWaitMs = 3500) {
    const deadline = Date.now() + maxWaitMs;
    while (this._hass && this._isSocketDisconnected(this._hass) && Date.now() < deadline) {
      await new Promise((resolve) => setTimeout(resolve, 120));
    }
  }

  async _sendWsOnce(payload, timeoutMs = 12000) {
    const hass = this._hass;
    const sender =
      typeof hass?.callWS === "function"
        ? (msg) => hass.callWS(msg)
        : typeof hass?.connection?.sendMessagePromise === "function"
          ? (msg) => hass.connection.sendMessagePromise(msg)
          : null;
    if (!sender) {
      throw new Error("Chưa kết nối Home Assistant WebSocket.");
    }
    let timerId = null;
    const timeoutPromise = new Promise((_, reject) => {
      timerId = setTimeout(() => {
        reject(new Error("Quá thời gian chờ phản hồi từ Home Assistant. Vui lòng bấm Thử lại."));
      }, timeoutMs);
    });
    try {
      return await Promise.race([sender(payload), timeoutPromise]);
    } finally {
      if (timerId !== null) clearTimeout(timerId);
    }
  }

  async _callWS(payload) {
    if (!this._hass) {
      throw new Error("Chưa kết nối Home Assistant WebSocket.");
    }
    if (this._isSocketDisconnected(this._hass)) {
      await this._waitForSocketReady(3500);
    }
    try {
      return await this._sendWsOnce(payload);
    } catch (err) {
      const isTransientLost = err === 3 || err?.code === "connection_lost";
      if (isTransientLost) {
        await new Promise((resolve) => setTimeout(resolve, 350));
        await this._waitForSocketReady(2500);
        return this._sendWsOnce(payload);
      }
      throw err;
    }
  }

  async _refreshPing() {
    const ping = await this._callWS({ type: "ha_family_ai/ping" });
    if (ping?.purposes) {
      this._purposes = ping.purposes;
    }
    if (typeof ping?.is_admin === "boolean") {
      this._isAdmin = ping.is_admin;
      this._adminVerified = true;
      if (!this._isAdmin && this._section === "settings") {
        this._section = "overview";
      }
    }
    return ping;
  }

  async _bootstrap() {
    if (this._bootstrapping) return;
    this._bootstrapping = true;
    this._loading = true;
    this._error = "";
    this._render();
    try {
      try {
        const ping = await this._refreshPing();
        if (ping?.today && !this._viewData) {
          this._cursor = parseIsoDate(ping.today);
          this._selectedIso = ping.today;
          this._schoolDate = ping.today;
        }
      } catch (pingErr) {
        this._error = formatWsError(pingErr, "Không tải được dữ liệu Lịch vạn niên.");
      }
      await Promise.allSettled([
        this._loadCurrentView(),
        this._loadDayDetail(this._cursor, false),
        this._loadEventsSilent(),
        this._loadRemindersSilent(),
        this._loadSchoolSilent(),
      ]);
      this._bootstrapped = Boolean(this._viewData || this._todaySummary);
    } catch (err) {
      this._error = formatWsError(err, "Không tải được dữ liệu Lịch vạn niên.");
    } finally {
      this._loading = false;
      this._bootstrapping = false;
      this._render();
    }
  }

  async _loadEventsSilent() {
    try {
      const res = await this._callWS({ type: "ha_family_ai/list_events" });
      if (res && Array.isArray(res.events)) {
        this._eventsData = res;
      }
    } catch {
      // Non-blocking overview summary refresh
    }
  }

  async _loadRemindersSilent() {
    try {
      const res = await this._callWS({ type: "ha_family_ai/list_reminders" });
      if (res && typeof res === "object" && ("today" in res || "upcoming" in res)) {
        this._remindersData = res;
      }
    } catch {
      // Non-blocking overview summary refresh
    }
  }

  async _retryActiveSection() {
    this._error = "";
    this._dayError = "";
    if (!this._bootstrapped) {
      await this._bootstrap();
      if (this._section !== "overview" && this._section !== "calendar") {
        await this._switchSection(this._section);
      }
      return;
    }
    if (this._section === "overview") {
      await Promise.allSettled([this._loadDayDetail(this._cursor, false), this._loadEventsSilent(), this._loadRemindersSilent(), this._loadStudyAISilent(), this._loadPrintSilent()]);
      this._render();
    } else if (this._section === "events") {
      await this._loadEvents();
    } else if (this._section === "reminders") {
      await this._loadReminders();
    } else if (this._section === "study_schedule") {
      await this._loadSchool();
    } else if (this._section === "ai_study") {
      await this._loadStudyAI();
    } else if (this._section === "printing") {
      await this._loadPrintView();
    } else if (this._section === "ai_control") {
      await this._loadAIControl(true);
    } else if (this._section === "settings") {
      await this._loadSettings();
    } else if (this._section === "calendar") {
      await Promise.all([this._loadCurrentView(), this._loadDayDetail(this._cursor, this._showDetailModal)]);
    } else {
      this._render();
    }
  }

  async _switchSection(sec) {
    this._showMoreSheet = false;
    if (sec === "settings" && !this._hasAdminAccess()) {
      this._section = "overview";
      this._render();
      return;
    }
    this._section = sec;
    this._showDetailModal = false;
    this._error = "";
    if (sec === "overview") {
      await Promise.allSettled([
        !this._todaySummary ? this._loadDayDetail(this._cursor, false) : Promise.resolve(),
        this._loadEventsSilent(),
        this._loadRemindersSilent(),
        this._loadSchoolSilent(),
        this._loadStudyAISilent(),
        this._loadPrintSilent(),
      ]);
      this._render();
    } else if (sec === "events") {
      await this._loadEvents();
    } else if (sec === "reminders") {
      await this._loadReminders();
    } else if (sec === "study_schedule") {
      await this._loadSchool();
    } else if (sec === "ai_study") {
      await this._loadStudyAI();
    } else if (sec === "printing") {
      await this._loadPrintView();
    } else if (sec === "ai_control") {
      await this._loadAIControl(true);
    } else if (sec === "settings") {
      await this._loadSettings();
    } else if (sec === "calendar") {
      await this._loadCurrentView();
    } else {
      this._render();
    }
  }

  async _loadSchoolSilent() {
    try {
      this._schoolData = await this._callWS({
        type: "ha_family_ai/get_school_view",
        mode: this._schoolMode || "week",
        date: this._schoolDate || this._selectedIso,
        student_id: this._schoolStudentId || "all",
      });
    } catch {
      /* optional overview summary */
    }
  }

  async _loadStudyAISilent() {
    try {
      this._studyAiData = await this._callWS({ type: "ha_family_ai/get_study_ai_view", student_id: this._studyStudentFilter || "all" });
    } catch { /* optional */ }
  }

  async _loadStudyAI() {
    try {
      this._studyAiData = await this._callWS({ type: "ha_family_ai/get_study_ai_view", student_id: this._studyStudentFilter || "all" });
    } catch (err) {
      this._error = err?.message || "Không tải được dữ liệu AI học tập.";
    }
    this._render();
  }

  async _loadPrintSilent() {
    try {
      this._printData = await this._callWS({ type: "ha_family_ai/get_print_view" });
    } catch { /* optional */ }
  }

  async _loadPrintView() {
    try {
      this._printData = await this._callWS({ type: "ha_family_ai/get_print_view" });
    } catch (err) {
      this._error = err?.message || "Không tải được trạng thái máy in.";
    }
    this._render();
  }

  async _loadAIControl(checkHealth = false) {
    try {
      this._aiControlData = await this._callWS({ type: "ha_family_ai/get_ai_control", check_health: checkHealth });
    } catch (err) {
      this._error = err?.message || "Không tải được AI Control.";
    }
    this._render();
  }

  async _loadOcrDrafts() {
    try {
      const res = await this._callWS({ type: "ha_family_ai/list_ocr_timetables" });
      this._ocrDrafts = res?.drafts || [];
    } catch { /* ignore */ }
  }

  async _loadSchool() {
    this._schoolLoading = true;
    this._error = "";
    this._render();
    try {
      this._schoolData = await this._callWS({
        type: "ha_family_ai/get_school_view",
        mode: this._schoolMode || "week",
        date: this._schoolDate || this._selectedIso,
        student_id: this._schoolStudentId || "all",
      });
    } catch (err) {
      this._error = formatWsError(err, "Không tải được thời khóa biểu.");
    } finally {
      this._schoolLoading = false;
      this._render();
    }
  }

  async _loadEvents() {
    this._eventsLoading = true;
    this._error = "";
    this._render();
    try {
      this._eventsData = await this._callWS({ type: "ha_family_ai/list_events" });
    } catch (err) {
      this._error = formatWsError(err, "Không tải được danh sách sự kiện.");
    } finally {
      this._eventsLoading = false;
      this._render();
    }
  }

  async _loadReminders() {
    this._remindersLoading = true;
    this._error = "";
    this._render();
    try {
      const [remRes] = await Promise.all([
        this._callWS({ type: "ha_family_ai/list_reminders" }),
        this._loadEventsSilent(),
      ]);
      this._remindersData = remRes;
    } catch (err) {
      this._error = formatWsError(err, "Không tải được danh sách nhắc việc.");
    } finally {
      this._remindersLoading = false;
      this._render();
    }
  }

  async _loadSettings() {
    this._settingsLoading = true;
    this._error = "";
    this._render();
    try {
      if (!this._adminVerified) {
        await this._refreshPing();
      }
      if (!this._hasAdminAccess()) {
        this._settingsData = null;
        this._section = "calendar";
        return;
      }
      const [settingsRes] = await Promise.all([
        this._callWS({ type: "ha_family_ai/get_settings" }),
        this._loadEventsSilent(),
        this._loadRemindersSilent(),
      ]);
      this._settingsData = settingsRes;
    } catch (err) {
      this._error = formatWsError(err, "Không tải được cài đặt hệ thống.");
    } finally {
      this._settingsLoading = false;
      this._render();
    }
  }

  async _loadDayDetail(target, openModal = true) {
    this._selectedIso = toIsoDate(target.year, target.month, target.day);
    this._dayLoading = true;
    this._dayError = "";
    if (openModal && this._view !== "day") {
      this._showDetailModal = true;
    }
    this._render();
    try {
      const detail = await this._callWS({
        type: "ha_family_ai/get_day",
        day: target.day,
        month: target.month,
        year: target.year,
      });
      this._selectedDay = detail;
      if (!this._todaySummary) {
        this._todaySummary = detail;
      }
    } catch (err) {
      if (this._selectedDay && this._selectedDay.solar_date !== this._selectedIso) {
        this._selectedDay = null;
      }
      this._dayError = formatWsError(err, "Không lấy được chi tiết ngày.");
    } finally {
      this._dayLoading = false;
      this._render();
    }
  }

  async _loadCurrentView() {
    this._loading = true;
    this._error = "";
    this._render();
    try {
      if (this._view === "day") {
        this._viewData = await this._callWS({
          type: "ha_family_ai/get_day",
          day: this._cursor.day,
          month: this._cursor.month,
          year: this._cursor.year,
        });
        this._selectedDay = this._viewData;
        this._selectedIso = this._viewData.solar_date;
        this._dayError = "";
      } else if (this._view === "week") {
        this._viewData = await this._callWS({
          type: "ha_family_ai/get_week",
          day: this._cursor.day,
          month: this._cursor.month,
          year: this._cursor.year,
        });
      } else if (this._view === "month") {
        this._viewData = await this._callWS({
          type: "ha_family_ai/get_month",
          month: this._cursor.month,
          year: this._cursor.year,
        });
      } else if (this._view === "year") {
        this._viewData = await this._callWS({
          type: "ha_family_ai/get_year",
          year: this._cursor.year,
        });
      }
      this._bootstrapped = Boolean(this._viewData);
    } catch (err) {
      this._error = formatWsError(err, "Lỗi tải dữ liệu lịch.");
    } finally {
      this._loading = false;
      this._render();
    }
  }

  async _goToday() {
    try {
      const ping = await this._callWS({ type: "ha_family_ai/ping" });
      if (ping?.today) {
        this._cursor = parseIsoDate(ping.today);
      }
    } catch {
      const now = new Date();
      this._cursor = { year: now.getFullYear(), month: now.getMonth() + 1, day: now.getDate() };
    }
    this._selectedIso = toIsoDate(this._cursor.year, this._cursor.month, this._cursor.day);
    this._section = "calendar";
    this._tool = "calendar";
    await Promise.all([this._loadCurrentView(), this._loadDayDetail(this._cursor, false)]);
  }

  async _navigate(step) {
    if (this._view === "day") {
      this._cursor = shiftSolarDay(this._cursor.year, this._cursor.month, this._cursor.day, step);
      this._selectedIso = toIsoDate(this._cursor.year, this._cursor.month, this._cursor.day);
    } else if (this._view === "week") {
      this._cursor = shiftSolarDay(this._cursor.year, this._cursor.month, this._cursor.day, step * 7);
    } else if (this._view === "month") {
      let m = this._cursor.month + step;
      let y = this._cursor.year;
      if (m < 1) { m = 12; y -= 1; } else if (m > 12) { m = 1; y += 1; }
      this._cursor = { year: y, month: m, day: 1 };
    } else {
      this._cursor = { year: this._cursor.year + step, month: 1, day: 1 };
    }
    await this._loadCurrentView();
  }

  _toggleSidebar() {
    this.dispatchEvent(new CustomEvent("hass-toggle-menu", { bubbles: true, composed: true }));
  }

  _periodTitle() {
    if (this._view === "day") return `Ngày ${pad2(this._cursor.day)}/${pad2(this._cursor.month)}/${this._cursor.year}`;
    if (this._view === "week" && this._viewData?.week_start) {
      const s = parseIsoDate(this._viewData.week_start);
      const e = parseIsoDate(this._viewData.week_end);
      return `Tuần ${pad2(s.day)}/${pad2(s.month)} – ${pad2(e.day)}/${pad2(e.month)}/${e.year}`;
    }
    if (this._view === "month") return `${MONTH_NAMES[this._cursor.month - 1]} / ${this._cursor.year}`;
    return `Năm ${this._cursor.year}`;
  }

  _visibleTabs() {
    const isAdmin = this._hasAdminAccess();
    return OFFICIAL_TABS.filter((t) => !t.adminOnly || isAdmin);
  }

  _renderHeader() {
    const notifCount = (this._remindersData?.today || []).length;
    const accountLabel = this._hass?.user?.name || (this._hasAdminAccess() ? "Quản trị viên" : "Thành viên");
    const todayBanner = this._todaySummary
      ? `Gia đình của bạn · Âm ${this._todaySummary.lunar_day}/${this._todaySummary.lunar_month}${this._todaySummary.is_leap_month ? " (N)" : ""}`
      : "Gia đình của bạn";

    return `
      <header class="topbar">
        <div class="topbar-left">
          ${this._narrow ? `<button type="button" class="icon-btn" data-action="toggle-menu" aria-label="Mở menu HA">${lucideIcon("menu", 18)}</button>` : ""}
          <span class="brand-logo" aria-hidden="true">${lucideIcon("home", 19)}</span>
          <div>
            <div class="brand-title">Trợ lý gia đình</div>
            <div class="brand-sub">${escapeHtml(todayBanner)}</div>
          </div>
        </div>
        <div class="topbar-actions">
          <button type="button" class="icon-pill" data-action="section" data-section="reminders" title="Nhắc việc hôm nay" aria-label="Thông báo nhắc việc">
            ${lucideIcon("bell", 17)}${notifCount > 0 ? `<span class="notif-badge">${notifCount}</span>` : ""}
          </button>
          <span class="account-chip" title="${escapeHtml(accountLabel)}">${lucideIcon("user", 15)} <span class="account-name">${escapeHtml(accountLabel)}</span></span>
        </div>
      </header>
    `;
  }

  _renderCalendarToolbar() {
    if (this._section !== "calendar") return "";
    const toolActive = this._tool === "converter" || this._tool === "good_days";
    const toolLabel = this._tool === "converter" ? "Đổi ngày" : this._tool === "good_days" ? "Ngày tốt" : "Công cụ";
    return `
      <div class="calendar-toolbar card">
        <div class="cal-row-1">
          <div class="cal-nav-left">
            <button type="button" class="icon-btn cal-step" data-action="prev" aria-label="Trước">‹</button>
            <span class="period-label">${escapeHtml(this._periodTitle())}</span>
            <button type="button" class="icon-btn cal-step" data-action="next" aria-label="Sau">›</button>
          </div>
          <div class="cal-nav-right">
            <label class="icon-btn date-pick-btn" title="Chọn nhanh ngày bất kỳ" aria-label="Chọn ngày">
              ${lucideIcon("calendar", 16)}
              <input type="date" class="quick-date-input" aria-label="Chọn nhanh ngày bất kỳ" min="1800-01-01" max="2199-12-31" value="${escapeHtml(this._selectedIso)}" data-action="quick-date" />
            </label>
            <button type="button" class="btn cal-today-btn" data-action="today">Hôm nay</button>
          </div>
        </div>
        <div class="cal-row-2">
          <div class="segmented cal-view-seg" role="tablist" aria-label="Chế độ xem">
            ${[["day", "Ngày"], ["week", "Tuần"], ["month", "Tháng"], ["year", "Năm"]]
        .map(([key, label]) => `<button type="button" class="seg-btn ${this._tool === "calendar" && this._view === key ? "active" : ""}" data-action="view" data-view="${key}">${label}</button>`)
        .join("")}
          </div>
          <div class="cal-tools-wrap">
            <button type="button" class="btn cal-tools-btn ${toolActive ? "primary" : ""}" data-action="toggle-cal-tools" aria-expanded="${this._showCalTools ? "true" : "false"}">
              ${escapeHtml(toolLabel)} ▾
            </button>
            ${this._showCalTools ? `
              <div class="cal-tools-menu card" role="menu" aria-label="Công cụ lịch">
                <button type="button" class="cal-menu-item ${this._tool === "converter" ? "active" : ""}" data-action="tool" data-tool="converter">Đổi ngày âm dương</button>
                <button type="button" class="cal-menu-item ${this._tool === "good_days" ? "active" : ""}" data-action="tool" data-tool="good_days">Tìm ngày tốt</button>
              </div>
            ` : ""}
          </div>
        </div>
      </div>
    `;
  }

  _renderSidebar() {
    const tabs = this._visibleTabs();
    return `
      <aside class="sidebar" aria-label="Menu chức năng">
        <div class="sidebar-label">Chức năng</div>
        <nav class="sidebar-nav">
          ${tabs.map((t) => `
            <button type="button" class="side-item ${this._section === t.id ? "active" : ""}" data-action="section" data-section="${t.id}">
              <span class="side-icon">${lucideIcon(t.lucide, 18)}</span>
              <span class="side-text">${escapeHtml(t.label)}</span>
              ${t.comingSoon ? `<span class="soon-dot" title="Đang phát triển">•</span>` : ""}
            </button>
          `).join("")}
        </nav>
      </aside>
    `;
  }

  _renderBottomNav() {
    const studyActive = this._section === "study_schedule" || this._section === "ai_study";
    const items = [
      { id: "overview", lucide: "home", label: "Trang chủ", active: this._section === "overview" },
      { id: "calendar", lucide: "calendar", label: "Lịch", active: this._section === "calendar" },
      { id: "reminders", lucide: "bell", label: "Nhắc việc", active: this._section === "reminders" },
      { id: "study_schedule", lucide: "graduation", label: "Học tập", active: studyActive },
    ];
    return `
      <nav class="bottom-nav" aria-label="Điều hướng di động">
        ${items.map((it) => `
          <button type="button" class="bnav-btn ${it.active && !this._showMoreSheet ? "active" : ""}" data-action="section" data-section="${it.id}">
            <span class="bnav-icon">${lucideIcon(it.lucide, 20)}</span>
            <span class="bnav-label">${escapeHtml(it.label)}</span>
          </button>
        `).join("")}
        <button type="button" class="bnav-btn ${this._showMoreSheet ? "active" : ""}" data-action="toggle-more" aria-expanded="${this._showMoreSheet ? "true" : "false"}">
          <span class="bnav-icon">${lucideIcon("grid", 20)}</span>
          <span class="bnav-label">Thêm</span>
        </button>
      </nav>
    `;
  }

  _renderMoreSheet() {
    if (!this._showMoreSheet) return "";
    const tabs = this._visibleTabs();
    return `
      <div class="more-backdrop" data-action="close-more">
        <div class="more-sheet card" role="dialog" aria-label="Danh mục chức năng">
          <div class="detail-head" style="margin-bottom:8px;">
            <strong>Danh mục chức năng</strong>
            <button type="button" class="icon-btn" data-action="close-more" aria-label="Đóng">✕</button>
          </div>
          <div class="more-grid">
            ${tabs.map((t) => `
              <button type="button" class="more-tile ${this._section === t.id ? "active" : ""}" data-action="section" data-section="${t.id}">
                <span class="more-icon">${lucideIcon(t.lucide, 20)}</span>
                <span class="more-label">${escapeHtml(t.label)}</span>
              </button>
            `).join("")}
          </div>
        </div>
      </div>
    `;
  }

  _renderOverviewTab() {
    if (!this._todaySummary && (this._loading || this._bootstrapping)) {
      return this._renderStateCard({ state: "loading", title: "Đang tải Tổng quan...", detail: "Đang lấy dữ liệu ngày âm dương và sự kiện từ Home Assistant." });
    }
    if (!this._todaySummary && this._error) {
      return this._renderStateCard({ state: "error", title: "Không tải được Tổng quan", detail: this._error, retryAction: "retry-load", retryLabel: "Thử lại" });
    }
    const info = this._todaySummary;
    const solarIso = info?.solar_date || this._selectedIso;
    const { year: sYear, month: sMonth, day: sDay } = parseIsoDate(solarIso);
    const events = Array.isArray(this._eventsData?.events) ? this._eventsData.events : [];
    const totalEvents = this._eventsData?.stats?.total ?? events.length;
    const todayRemList = Array.isArray(this._remindersData?.today) ? this._remindersData.today : [];
    const todayRemCount = todayRemList.length;

    const upcomingEvents = [...events]
      .filter((e) => e.days_left !== null && e.days_left !== undefined)
      .sort((a, b) => a.days_left - b.days_left || String(a.next_occurrence?.start_date || "").localeCompare(String(b.next_occurrence?.start_date || "")));
    const shownUpcoming = this._overviewShowAllEvents ? upcomingEvents : upcomingEvents.slice(0, 3);
    const hasMoreUpcoming = upcomingEvents.length > 3;

    const todaySchedule = [
      ...events
        .filter((e) => e.days_left === 0 && e.status?.enabled !== false)
        .map((e) => ({
          time: e.date?.start_time || "Cả ngày",
          sortKey: e.date?.start_time || "00:00",
          title: e.title,
          sub: (EVENT_TYPE_META[e.category] || EVENT_TYPE_META.nhac_viec).label,
          lucide: (EVENT_TYPE_META[e.category] || EVENT_TYPE_META.nhac_viec).lucide,
          color: (EVENT_TYPE_META[e.category] || EVENT_TYPE_META.nhac_viec).color,
          bg: (EVENT_TYPE_META[e.category] || EVENT_TYPE_META.nhac_viec).bg,
        })),
      ...todayRemList.map((r) => {
        const hhmm = String(r.scheduled_at || "").slice(11, 16) || "Nhắc";
        return {
          time: hhmm,
          sortKey: hhmm,
          title: r.event_title || "Nhắc việc",
          sub: `Nhắc việc · ${r.channel || "HA"}`,
          lucide: "bell",
          color: "#F59E0B",
          bg: "rgba(245, 158, 11, 0.16)",
        };
      }),
      ...((info?.school_classes || []).filter((c) => !c.cancelled).map((c) => ({
        time: c.start_time || "07:00",
        sortKey: c.start_time || "07:00",
        title: `${c.subject} (${c.student_name})`,
        sub: `Ở trường · Tiết ${c.period}${c.room ? ` · Phòng ${c.room}` : ""}`,
        lucide: "school",
        color: c.student_color || "#3B82F6",
        bg: "rgba(59, 130, 246, 0.14)",
      }))),
      ...((info?.extra_classes || []).map((ex) => ({
        time: ex.start_time || "17:00",
        sortKey: ex.start_time || "17:00",
        title: `${ex.subject} (${ex.student_name})`,
        sub: `Học thêm${ex.teacher ? ` · GV: ${ex.teacher}` : ""}${ex.address ? ` · ${ex.address}` : ""}`,
        lucide: "book",
        color: "#7C3AED",
        bg: "rgba(124, 58, 237, 0.14)",
      }))),
    ].sort((a, b) => a.sortKey.localeCompare(b.sortKey));

    const dark = this._isDarkMode();

    return `
      <div class="stack-gap overview-stack">
        <button type="button" class="card overview-hero" data-action="section" data-section="calendar" aria-label="Mở Lịch vạn niên">
          <div class="hero-left">
            <div class="hero-month">Tháng ${sMonth}</div>
            <div class="hero-day">${sDay}</div>
            <div class="hero-year">${sYear}</div>
          </div>
          <div class="hero-right">
            <div class="hero-weekday">${info ? escapeHtml(info.weekday) : ""}</div>
            ${info ? `<div class="hero-lunar">Âm lịch: <strong>${info.lunar_day}/${info.lunar_month}${info.is_leap_month ? " (Nhuận)" : ""}/${info.lunar_year}</strong></div>
            <div class="hero-meta">Ngày ${escapeHtml(info.can_chi.day)} · Năm ${escapeHtml(info.can_chi.year)}</div>
            <div class="hero-meta">Tiết ${escapeHtml(info.tiet_khi)}</div>` : `<div class="hero-meta">Chạm để mở Lịch vạn niên</div>`}
          </div>
        </button>

        <div class="stats-grid">
          <button type="button" class="stat-card card" style="--stat-accent:#EC4899" data-action="section" data-section="events">
            <div class="stat-top">
              <span class="stat-icon-box" style="color:#EC4899;background:rgba(236,72,153,0.14)">${lucideIcon("party", 18)}</span>
              <span class="stat-val" style="color:#EC4899">${totalEvents}</span>
            </div>
            <div class="stat-lbl">Sự kiện</div>
          </button>
          <button type="button" class="stat-card card" style="--stat-accent:#F59E0B" data-action="section" data-section="reminders">
            <div class="stat-top">
              <span class="stat-icon-box" style="color:#F59E0B;background:rgba(245,158,11,0.16)">${lucideIcon("bell", 18)}</span>
              <span class="stat-val" style="color:#F59E0B">${todayRemCount}</span>
            </div>
            <div class="stat-lbl">Nhắc việc</div>
          </button>
          <button type="button" class="stat-card card" style="--stat-accent:#3B82F6" data-action="section" data-section="study_schedule">
            <div class="stat-top">
              <span class="stat-icon-box" style="color:#3B82F6;background:rgba(59,130,246,0.14)">${lucideIcon("book", 18)}</span>
              <span class="stat-val" style="color:#3B82F6">${this._schoolData?.stats?.today_count ?? 0}</span>
            </div>
            <div class="stat-lbl">Lịch học hôm nay</div>
            <div class="muted-text" style="margin:0;font-size:0.7rem;">Tuần: ${this._schoolData?.stats?.week_total ?? 0} trường · ${this._schoolData?.stats?.week_extra_total ?? 0} thêm</div>
          </button>
          <button type="button" class="stat-card card" style="--stat-accent:#8B5CF6" data-action="section" data-section="ai_study">
            <div class="stat-top">
              <span class="stat-icon-box" style="color:#8B5CF6;background:rgba(139,92,246,0.14)">${lucideIcon("graduation", 18)}</span>
              <span class="stat-val" style="color:#8B5CF6">${this._studyAiData?.progress?.total_count ?? 0}</span>
            </div>
            <div class="stat-lbl">Bài tập AI</div>
          </button>
        </div>

        <div class="card">
          <div class="section-head">
            <h2 class="sec-title">Sự kiện sắp tới</h2>
            <div class="ev-actions">
              ${hasMoreUpcoming ? `<button type="button" class="btn-link" data-action="toggle-overview-events">${this._overviewShowAllEvents ? "Thu gọn" : `Xem thêm (${upcomingEvents.length - 3})`}</button>` : ""}
              <button type="button" class="btn-ghost" data-action="section" data-section="events">Tất cả</button>
            </div>
          </div>
          <div class="event-list-wrap">
            ${shownUpcoming.length
        ? shownUpcoming.map((ev) => {
          const meta = EVENT_TYPE_META[ev.category] || EVENT_TYPE_META.nhac_viec;
          const color = dark ? meta.darkColor : meta.color;
          const countdown = ev.days_left === 0 ? "Hôm nay" : `Còn ${ev.days_left} ngày`;
          const dateFormatted = formatViDate(ev.next_occurrence?.start_date || "");
          return `
                  <div class="ov-event-row">
                    <span class="ev-icon" style="color:${color};background:${meta.bg}">${lucideIcon(meta.lucide, 17)}</span>
                    <div class="ov-event-mid">
                      <div class="ev-title">${escapeHtml(ev.title)}</div>
                      <div class="muted-text">${escapeHtml(dateFormatted)}${ev.next_occurrence?.lunar_display ? ` · Âm ${escapeHtml(ev.next_occurrence.lunar_display)}` : ""}</div>
                    </div>
                    <span class="pill countdown-pill ${ev.days_left === 0 ? "good" : "pill-pending"}">${escapeHtml(countdown)}</span>
                  </div>`;
        }).join("")
        : `<div class="empty-card">Chưa có sự kiện sắp tới.</div>`}
          </div>
        </div>

        <div class="card">
          <div class="section-head">
            <h2 class="sec-title">Lịch trình hôm nay</h2>
            <span class="muted-text" style="margin-top:0;">${escapeHtml(formatViDate(solarIso))}</span>
          </div>
          <div class="event-list-wrap">
            ${todaySchedule.length
        ? todaySchedule.map((item) => `
                  <div class="ov-event-row">
                    <span class="ev-icon" style="color:${item.color};background:${item.bg}">${lucideIcon(item.lucide, 17)}</span>
                    <div class="ov-event-mid">
                      <div class="ev-title">${escapeHtml(item.title)}</div>
                      <div class="muted-text">${escapeHtml(item.sub)}</div>
                    </div>
                    <span class="pill pill-pending countdown-pill">${escapeHtml(item.time)}</span>
                  </div>`).join("")
        : `<div class="empty-card">Hôm nay chưa có sự kiện, nhắc việc hoặc lịch học nào.</div>`}
          </div>
        </div>

        <div class="card">
          <div class="section-head">
            <h2 class="sec-title">Gia đình</h2>
          </div>
          <div class="family-row">
            ${(this._schoolData?.students?.length ? this._schoolData.students : [
        
        
      ]).map((stu) => {
        const stSum = this._schoolData?.summary_by_student?.[stu.id] || { today: 0, tomorrow: 0 };
        const nxt = this._schoolData?.next_by_student?.[stu.id];
        const hasAnySchedule = Boolean(nxt || stSum.today > 0 || stSum.tomorrow > 0);
        const subText = nxt
          ? `Hôm nay: ${stSum.today} · Ngày mai: ${stSum.tomorrow} · Tiếp: ${nxt.subject}${nxt.start_time ? ` (${nxt.start_time})` : ""}`
          : hasAnySchedule
            ? `Hôm nay: ${stSum.today} · Ngày mai: ${stSum.tomorrow} · Hôm nay không có lịch`
            : `${stu.grade || "Học sinh"} · Chưa có tiết sắp tới (chưa nhập dữ liệu)`;
        const col = stu.color || "#2563EB";
        return `
                <button type="button" class="family-card" data-action="school-student" data-student="${escapeHtml(stu.id)}">
                  <span class="avatar-circle" style="background:${col}22;color:${col};">${escapeHtml(stu.avatar || stu.name.slice(0, 2).toUpperCase())}</span>
                  <div class="family-info">
                    <div class="ev-title">${escapeHtml(stu.name)} <span class="muted-text" style="font-weight:500;">${escapeHtml(stu.grade || "")}</span></div>
                    <div class="muted-text">${escapeHtml(subText)}</div>
                  </div>
                </button>`;
      }).join("")}
          </div>
        </div>
      </div>
    `;
  }

  _renderComingSoonTab(tabId) {
    const tab = OFFICIAL_TABS.find((t) => t.id === tabId) || { lucide: "settings", label: "Chức năng", comingSoon: "" };
    return `
      <div class="card state-card">
        <div class="stat-icon-box" style="width:44px;height:44px;color:var(--primary-color,#2563EB);background:rgba(37,99,235,0.12);margin-bottom:8px;">${lucideIcon(tab.lucide, 24)}</div>
        <h2 style="margin:0 0 6px 0;font-size:1.15rem;">${escapeHtml(tab.label)}</h2>
        <div class="pill pill-pending" style="display:inline-block;margin-bottom:8px;">Đang phát triển</div>
        <div class="muted-text">Phân hệ này đang được phát triển cho phiên bản tiếp theo${tab.comingSoon ? ` (${escapeHtml(tab.comingSoon)})` : ""}. Dữ liệu lịch và sự kiện hiện tại không bị ảnh hưởng.</div>
      </div>
    `;
  }

  _renderStateCard({ state, title, detail = "", retryAction = "retry-load", retryLabel = "Thử lại", closeModal = false }) {
    const isError = state === "error";
    return `
      <div class="card state-card ${isError ? "state-error" : ""}">
        <div class="detail-head" style="margin-bottom:4px;">
          <strong>${escapeHtml(title)}</strong>
          ${closeModal ? `<button type="button" class="icon-btn" data-action="close-modal" aria-label="Đóng">✕</button>` : ""}
        </div>
        ${detail ? `<div class="muted-text" style="margin-bottom:10px;">${escapeHtml(detail)}</div>` : ""}
        ${state !== "loading" && retryAction ? `<div><button type="button" class="btn primary" data-action="${escapeHtml(retryAction)}">${escapeHtml(retryLabel)}</button></div>` : ""}
      </div>
    `;
  }

  _renderEventBadges(cell, dark) {
    const items = [];
    for (const h of cell.holidays || []) {
      const meta = EVENT_TYPE_META.le;
      const color = h.is_public_holiday ? (dark ? "#f87171" : "#dc2626") : (dark ? meta.darkColor : meta.color);
      const bg = h.is_public_holiday ? "rgba(220,38,38,0.16)" : meta.bg;
      items.push({ label: h.name, lucide: meta.lucide, color, bg });
    }
    for (const ev of cell.events || []) {
      const meta = EVENT_TYPE_META[ev.type] || EVENT_TYPE_META.nhac_viec;
      const color = dark ? meta.darkColor : meta.color;
      const suffix = ev.is_demo && !String(ev.title || "").includes("[DEMO]") ? " [DEMO]" : "";
      items.push({ label: `${ev.title}${suffix}`, lucide: meta.lucide, color, bg: meta.bg });
    }
    if ((cell.school_classes || []).length) {
      const meta = EVENT_TYPE_META.lich_hoc_truong;
      items.push({ label: `Lịch học: ${cell.school_classes.length} tiết`, lucide: meta.lucide, color: dark ? meta.darkColor : meta.color, bg: meta.bg });
    }
    if ((cell.extra_classes || []).length) {
      const meta = EVENT_TYPE_META.hoc_them;
      items.push({ label: `Học thêm: ${cell.extra_classes.length} buổi`, lucide: meta.lucide, color: dark ? meta.darkColor : meta.color, bg: meta.bg });
    }
    if (!items.length) return "";
    const maxIcons = this._narrow || (typeof window !== "undefined" && window.innerWidth <= 600) ? 2 : 3;
    const shown = items.slice(0, maxIcons);
    const overflow = items.length - shown.length;
    return `
      <div class="cell-badges">
        ${shown.map((it) => `<span class="badge-icon" style="color:${it.color};background:${it.bg}" title="${escapeHtml(it.label)}">${lucideIcon(it.lucide, 11)}</span>`).join("")}
        ${overflow > 0 ? `<span class="badge-more">+${overflow}</span>` : ""}
      </div>
    `;
  }

  _renderLegend() {
    const dark = this._isDarkMode();
    return `
      <div class="legend" aria-label="Chú giải lịch">
        <span class="legend-item"><span class="hd-dot good"></span> Hoàng đạo</span>
        <span class="legend-item"><span class="hd-dot bad"></span> Hắc đạo</span>
        ${Object.entries(EVENT_TYPE_META).map(([, meta]) => `<span class="legend-item" style="color:${dark ? meta.darkColor : meta.color}">${lucideIcon(meta.lucide, 13)} ${escapeHtml(meta.label)}</span>`).join("")}
      </div>
    `;
  }

  _renderMonthView() {
    if (!this._viewData?.cells) {
      if (this._loading || this._bootstrapping) {
        return this._renderStateCard({ state: "loading", title: "Đang tải dữ liệu tháng...", detail: "Đang đồng bộ lịch âm dương từ Home Assistant." });
      }
      if (this._error) {
        return this._renderStateCard({ state: "error", title: "Không tải được dữ liệu tháng", detail: this._error, retryAction: "retry-load", retryLabel: "Thử lại" });
      }
      return this._renderStateCard({ state: "empty", title: "Chưa có dữ liệu lịch tháng", detail: "Bấm Tải lại để lấy dữ liệu từ máy chủ Home Assistant.", retryAction: "retry-load", retryLabel: "Tải lại" });
    }
    if (!this._viewData.cells.length) {
      return this._renderStateCard({ state: "empty", title: "Tháng này không có ô lịch khả dụng", retryAction: "retry-load", retryLabel: "Tải lại" });
    }
    const dark = this._isDarkMode();
    const isPreviewDemo = typeof window !== "undefined" && new URLSearchParams(window.location?.search || "").get("demo") === "1";
    const hasDemo = isPreviewDemo && Boolean(this._viewData.has_demo_events);
    const monthEvents = [];
    const cellsHtml = this._viewData.cells
      .map((cell, idx) => {
        if (cell.out_of_range) {
          return `<div class="day-cell outside"><span class="solar-num">-</span></div>`;
        }
        if (cell.in_current_month !== false) {
          for (const h of cell.holidays || []) {
            if (h.category !== "lunar_phase") {
              monthEvents.push({
                solar_date: cell.solar_date,
                solar_year: cell.solar_year,
                solar_month: cell.solar_month,
                solar_day: cell.solar_day,
                lunar_display: `${cell.lunar_day}/${cell.lunar_month}${cell.is_leap_month ? " Nhuận" : ""}`,
                title: h.name,
                category: "le",
                sub: h.is_public_holiday ? "Nghỉ lễ" : "Ngày lễ",
              });
            }
          }
          for (const ev of cell.events || []) {
            monthEvents.push({
              solar_date: cell.solar_date,
              solar_year: cell.solar_year,
              solar_month: cell.solar_month,
              solar_day: cell.solar_day,
              lunar_display: `${cell.lunar_day}/${cell.lunar_month}${cell.is_leap_month ? " Nhuận" : ""}`,
              title: ev.title,
              category: ev.type || "nhac_viec",
              sub: (EVENT_TYPE_META[ev.type] || EVENT_TYPE_META.nhac_viec).label,
            });
          }
        }
        const isSunday = idx % 7 === 6;
        const isSelected = cell.solar_date === this._selectedIso;
        const lunarLabel = cell.is_mung_1 ? `${cell.lunar_day}/${cell.lunar_month}` : `${cell.lunar_day}`;
        const classes = [
          "day-cell",
          cell.in_current_month === false ? "outside" : "",
          cell.is_today ? "today" : "",
          isSelected ? "selected" : "",
          isSunday ? "sunday" : "",
          cell.is_leap_month ? "is-leap" : "",
        ].filter(Boolean).join(" ");

        return `
          <button type="button" class="${classes}" data-action="select-day" data-year="${cell.solar_year}" data-month="${cell.solar_month}" data-day="${cell.solar_day}">
            <div class="cell-top">
              <span class="solar-num ${isSunday ? "sunday-text" : ""}">${cell.solar_day}</span>
              <span class="hd-dot ${cell.is_hoang_dao ? "good" : "bad"}" title="${cell.is_hoang_dao ? "Hoàng đạo" : "Hắc đạo"}"></span>
            </div>
            <div class="cell-lunar ${cell.is_mung_1 ? "first-lunar" : ""}">
              ${escapeHtml(lunarLabel)}${cell.is_leap_month ? `<span class="leap-tag">N</span>` : ""}
            </div>
            ${this._renderEventBadges(cell, dark)}
          </button>
        `;
      })
      .join("");

    monthEvents.sort((a, b) => String(a.solar_date).localeCompare(String(b.solar_date)));

    return `
      <div class="stack-gap">
        <div class="month-board card">
          <div class="weekday-row">
            ${WEEKDAYS_SHORT.map((w, idx) => `<div class="weekday-head ${idx === 6 ? "sunday" : ""}">${w}</div>`).join("")}
          </div>
          <div class="month-grid">${cellsHtml}</div>
          ${this._renderLegend()}
          ${hasDemo ? `<div class="demo-banner">Chế độ Preview cục bộ: các nhãn [DEMO] chỉ là dữ liệu minh họa.</div>` : ""}
        </div>

        <div class="card">
          <div class="section-head">
            <h2 class="sec-title">Sự kiện trong ${escapeHtml(MONTH_NAMES[this._cursor.month - 1])} (${monthEvents.length})</h2>
            <button type="button" class="btn-ghost" data-action="new-event">+ Thêm sự kiện</button>
          </div>
          <div class="event-list-wrap">
            ${monthEvents.length
        ? monthEvents.map((it) => {
          const meta = EVENT_TYPE_META[it.category] || EVENT_TYPE_META.nhac_viec;
          const color = dark ? meta.darkColor : meta.color;
          return `
                  <button type="button" class="ov-event-row month-ev-btn" data-action="select-day" data-year="${it.solar_year}" data-month="${it.solar_month}" data-day="${it.solar_day}">
                    <span class="ev-icon" style="color:${color};background:${meta.bg}">${lucideIcon(meta.lucide, 16)}</span>
                    <div class="ov-event-mid">
                      <div class="ev-title">${escapeHtml(it.title)}</div>
                      <div class="muted-text">${escapeHtml(formatViDate(it.solar_date))} · Âm ${escapeHtml(it.lunar_display)} · ${escapeHtml(it.sub)}</div>
                    </div>
                    <span class="pill pill-pending countdown-pill">${pad2(it.solar_day)}/${pad2(it.solar_month)}</span>
                  </button>`;
        }).join("")
        : `<div class="empty-card">Tháng này chưa có sự kiện hoặc ngày lễ nào.</div>`}
          </div>
        </div>
      </div>
    `;
  }

  _renderWeekView() {
    if (!this._viewData?.days) {
      if (this._loading || this._bootstrapping) {
        return this._renderStateCard({ state: "loading", title: "Đang tải dữ liệu tuần..." });
      }
      if (this._error) {
        return this._renderStateCard({ state: "error", title: "Không tải được dữ liệu tuần", detail: this._error, retryAction: "retry-load", retryLabel: "🔄 Thử lại" });
      }
      return this._renderStateCard({ state: "empty", title: "Chưa có dữ liệu lịch tuần", retryAction: "retry-load", retryLabel: "Tải lại" });
    }
    const dark = this._isDarkMode();
    const cards = this._viewData.days
      .map((d, idx) => {
        if (d.out_of_range) return `<div class="week-card card outside">Ngoài phạm vi</div>`;
        const isSunday = idx === 6;
        const isSelected = d.solar_date === this._selectedIso;
        return `
          <button type="button" class="week-card card ${d.is_today ? "today" : ""} ${isSelected ? "selected" : ""}" data-action="select-day" data-year="${d.solar_year}" data-month="${d.solar_month}" data-day="${d.solar_day}">
            <div class="week-head">
              <strong class="${isSunday ? "sunday-text" : ""}">${escapeHtml(d.weekday)}</strong>
              <span class="pill ${d.is_hoang_dao ? "good" : "bad"}">${escapeHtml(d.hoang_dao_star)}</span>
            </div>
            <div class="week-solar ${isSunday ? "sunday-text" : ""}">${pad2(d.solar_day)}/${pad2(d.solar_month)}/${d.solar_year}</div>
            <div class="week-lunar">Âm: <strong>${d.lunar_day}/${d.lunar_month}${d.is_leap_month ? " (Nhuận)" : ""}</strong> · ${escapeHtml(d.can_chi_day)}</div>
            <div class="week-tk">Tiết: ${escapeHtml(d.tiet_khi)}</div>
            ${this._renderEventBadges(d, dark)}
          </button>
        `;
      })
      .join("");
    return `<div class="week-grid">${cards}</div>`;
  }

  _renderYearView() {
    if (!this._viewData?.months) {
      if (this._loading || this._bootstrapping) {
        return this._renderStateCard({ state: "loading", title: "Đang tải dữ liệu năm..." });
      }
      if (this._error) {
        return this._renderStateCard({ state: "error", title: "Không tải được dữ liệu năm", detail: this._error, retryAction: "retry-load", retryLabel: "🔄 Thử lại" });
      }
      return this._renderStateCard({ state: "empty", title: "Chưa có dữ liệu lịch năm", retryAction: "retry-load", retryLabel: "Tải lại" });
    }
    const blocks = this._viewData.months
      .map((m) => {
        const blanks = Array.from({ length: m.first_weekday }, () => `<span class="mini-blank"></span>`).join("");
        const days = m.days
          .map((d, idx) => {
            const isSunday = (m.first_weekday + idx) % 7 === 6;
            const isSelected = d.solar_date === this._selectedIso;
            const cls = [
              "mini-day",
              d.is_today ? "today" : "",
              isSelected ? "selected" : "",
              d.has_holiday || isSunday ? "sunday-text" : "",
              d.is_mung_1 ? "is-mung1" : "",
              d.is_leap_month ? "is-leap" : "",
            ].filter(Boolean).join(" ");
            return `<button type="button" class="${cls}" data-action="select-day" data-year="${this._viewData.year}" data-month="${m.month}" data-day="${d.solar_day}" title="${d.solar_day}/${m.month}: ${d.lunar_day}/${d.lunar_month}${d.is_leap_month ? " Nhuận" : ""} Âm${d.holiday_names.length ? " - " + escapeHtml(d.holiday_names.join(", ")) : ""}">${d.solar_day}</button>`;
          })
          .join("");
        return `
          <div class="year-month card">
            <button type="button" class="ym-title" data-action="jump-month" data-month="${m.month}" data-year="${this._viewData.year}">${MONTH_NAMES[m.month - 1]}</button>
            <div class="mini-weekdays">${WEEKDAYS_SHORT.map((w, idx) => `<span class="${idx === 6 ? "sunday-text" : ""}">${w}</span>`).join("")}</div>
            <div class="mini-grid">${blanks}${days}</div>
          </div>
        `;
      })
      .join("");
    return `<div class="year-grid">${blocks}</div>`;
  }

  _renderDayDetailCard(info, inModal) {
    const validInfo = info && info.can_chi && info.hoang_dao ? info : null;
    if (this._dayLoading && (!validInfo || validInfo.solar_date !== this._selectedIso)) {
      return this._renderStateCard({
        state: "loading",
        title: `Đang tải chi tiết ngày ${this._selectedIso}...`,
        closeModal: inModal,
      });
    }
    if (this._dayError && (!validInfo || validInfo.solar_date !== this._selectedIso)) {
      return this._renderStateCard({
        state: "error",
        title: `Không lấy được chi tiết ngày ${this._selectedIso}`,
        detail: this._dayError,
        retryAction: "retry-day",
        retryLabel: "🔄 Thử lại",
        closeModal: inModal,
      });
    }
    if (!validInfo) {
      if (this._view === "day") {
        if (this._loading || this._bootstrapping) {
          return this._renderStateCard({ state: "loading", title: "Đang tải chi tiết ngày..." });
        }
        if (this._error) {
          return this._renderStateCard({ state: "error", title: "Không tải được chi tiết ngày", detail: this._error, retryAction: "retry-load", retryLabel: "🔄 Thử lại" });
        }
      }
      return this._renderStateCard({
        state: "empty",
        title: "Chi tiết ngày",
        detail: "Chọn một ngày trên lịch để xem âm dương, giờ hoàng đạo và sự kiện.",
        retryAction: "retry-day",
        retryLabel: "Xem ngày đang chọn",
        closeModal: inModal,
      });
    }
    info = validInfo;
    const isSunday = info.weekday === "Chủ Nhật";
    const dark = this._isDarkMode();
    const naText = (val) => (val === null || val === undefined || val === "" ? "Chưa có dữ liệu" : String(val));
    const { year: sYear, month: sMonth, day: sDay } = parseIsoDate(info.solar_date || this._selectedIso);

    const holidays = (info.holidays || [])
      .map((h) => {
        const meta = EVENT_TYPE_META.le;
        return `<span class="badge" style="color:${h.is_public_holiday ? (dark ? "#f87171" : "#dc2626") : (dark ? meta.darkColor : meta.color)};background:${h.is_public_holiday ? "rgba(220,38,38,0.16)" : meta.bg}">${lucideIcon(meta.lucide, 12)} ${escapeHtml(h.name)}</span>`;
      })
      .join("");

    const eventsList = (info.events || [])
      .map((ev) => {
        const meta = EVENT_TYPE_META[ev.type] || EVENT_TYPE_META.nhac_viec;
        const suffix = ev.is_demo && !String(ev.title || "").includes("[DEMO]") ? " [DEMO]" : "";
        const yearNote = ev.origin_year_label ? ` (${escapeHtml(ev.origin_year_label)})` : "";
        return `<span class="badge" style="color:${dark ? meta.darkColor : meta.color};background:${meta.bg}">${lucideIcon(meta.lucide, 12)} ${escapeHtml(ev.title)}${suffix}${yearNote}</span>`;
      })
      .join("");

    const dayReminders = (this._remindersData?.today || []).filter((r) => r.occurrence_date === info.solar_date);
    const remHtml = dayReminders.map((r) => `
      <div class="ov-event-row">
        <span class="ev-icon" style="color:#F59E0B;background:rgba(245,158,11,0.16)">${lucideIcon("bell", 15)}</span>
        <div class="ov-event-mid">
          <div class="ev-title">${escapeHtml(r.event_title || "Nhắc việc")}</div>
          <div class="muted-text">${escapeHtml(r.channel || "HA")} · ${escapeHtml(String(r.scheduled_at || "").slice(11, 16) || "Hôm nay")}</div>
        </div>
        <span class="pill pill-pending countdown-pill">${escapeHtml((STATUS_BADGES[r.state] || STATUS_BADGES.pending).label)}</span>
      </div>`).join("");

    const goodHours = (info.gio_hoang_dao || [])
      .map((h) => `<span class="hour-chip good">${escapeHtml(h.can_chi)} (${escapeHtml(h.time_range)})</span>`)
      .join("");
    const badHours = (info.gio_hac_dao || [])
      .map((h) => `<span class="hour-chip bad">${escapeHtml(h.can_chi)} (${escapeHtml(h.time_range)})</span>`)
      .join("");

    return `
      <div class="stack-gap day-view-wrap">
        ${!inModal ? `
          <div class="day-nav-bar">
            <button type="button" class="btn-ghost" data-action="back-to-month">‹ Lịch tháng</button>
            <span class="muted-text" style="margin:0;">Vuốt trái/phải để đổi ngày</span>
          </div>
        ` : `
          <div style="display:flex;justify-content:flex-end;">
            <button type="button" class="icon-btn" data-action="close-modal" aria-label="Đóng">✕</button>
          </div>
        `}

        <div class="tearoff-sheet" data-swipe-day="1" aria-label="Tờ lịch bóc ngày ${escapeHtml(info.solar_display)}">
          <div class="tearoff-header">
            <span>THÁNG ${pad2(sMonth)} · ${sYear}</span>
            <span class="tearoff-hd ${info.hoang_dao?.is_hoang_dao ? "is-good" : "is-bad"}">${info.hoang_dao?.is_hoang_dao ? "Hoàng đạo" : "Hắc đạo"}</span>
          </div>
          <div class="tearoff-body">
            <div class="tearoff-weekday ${isSunday ? "is-sunday" : ""}">${escapeHtml(info.weekday)}</div>
            <div class="tearoff-solar">${sDay}</div>
            <div class="tearoff-lunar">
              Âm lịch: <strong>${pad2(info.lunar_day)}/${pad2(info.lunar_month)}${info.is_leap_month ? " (Nhuận)" : ""}</strong> · năm ${escapeHtml(naText(info.can_chi?.year))}
            </div>
            <div class="tearoff-meta">${escapeHtml(naText(info.lunar_month_type))} · Tiết ${escapeHtml(naText(info.tiet_khi))}${info.tiet_khi_transition ? " (Chuyển tiết)" : ""}</div>
            <div class="tearoff-canchi">
              <span>Ngày <strong>${escapeHtml(naText(info.can_chi?.day))}</strong></span>
              <span>Tháng <strong>${escapeHtml(naText(info.can_chi?.month))}</strong></span>
              <span>Năm <strong>${escapeHtml(naText(info.can_chi?.year))}</strong></span>
            </div>
          </div>
        </div>

        <div class="card day-events-card">
          <div class="section-head" style="margin-bottom:6px;">
            <h3 class="sec-title">Sự kiện & Nhắc việc (${(info.holidays || []).length + (info.events || []).length + dayReminders.length})</h3>
            <button type="button" class="btn primary btn-compact" data-action="add-event-on-date" data-date="${escapeHtml(info.solar_date)}" data-lunar-day="${info.lunar_day}" data-lunar-month="${info.lunar_month}" data-lunar-year="${info.lunar_year}">+ Thêm</button>
          </div>
          ${holidays || eventsList ? `<div class="detail-holidays" style="margin-bottom:0;">${holidays}${eventsList}</div>` : `<div class="muted-text" style="margin-top:0;">Chưa có sự kiện trong ngày.</div>`}
          ${remHtml ? `<div class="event-list-wrap" style="margin-top:6px;">${remHtml}</div>` : ""}
        </div>

        ${(info.school_classes || []).length ? `
          <div class="card day-events-card">
            <div class="section-head" style="margin-bottom:6px;">
              <h3 class="sec-title">Lịch học ở trường (${info.school_classes.length} tiết)</h3>
              <button type="button" class="btn-ghost" data-action="section" data-section="study_schedule">Xem TKB</button>
            </div>
            <div class="event-list-wrap">
              ${info.school_classes.map((sc) => `
                <div class="ov-event-row">
                  <span class="ev-icon" style="color:${escapeHtml(sc.student_color || "#2563EB")};background:rgba(37,99,235,0.12)">${lucideIcon("school", 15)}</span>
                  <div class="ov-event-mid">
                    <div class="ev-title">Tiết ${sc.period}: ${escapeHtml(sc.subject)}</div>
                    <div class="muted-text">${escapeHtml(sc.student_name)} · ${escapeHtml(sc.start_time)}–${escapeHtml(sc.end_time)}${sc.teacher ? ` · ${escapeHtml(sc.teacher)}` : ""}</div>
                  </div>
                </div>`).join("")}
            </div>
          </div>
        ` : ""}

        ${(info.extra_classes || []).length ? `
          <div class="card day-events-card">
            <div class="section-head" style="margin-bottom:6px;">
              <h3 class="sec-title">Lịch học thêm (${info.extra_classes.length} buổi)</h3>
              <button type="button" class="btn-ghost" data-action="section" data-section="study_schedule">Xem lịch học</button>
            </div>
            <div class="event-list-wrap">
              ${info.extra_classes.map((ex) => `
                <div class="ov-event-row">
                  <span class="ev-icon" style="color:${escapeHtml(ex.student_color || "#7C3AED")};background:rgba(124,58,237,0.12)">${lucideIcon("book", 15)}</span>
                  <div class="ov-event-mid">
                    <div class="ev-title">${escapeHtml(ex.subject)}</div>
                    <div class="muted-text">${escapeHtml(ex.student_name)} · ${escapeHtml(ex.start_time)}–${escapeHtml(ex.end_time)}${ex.teacher ? ` · GV: ${escapeHtml(ex.teacher)}` : ""}${ex.address ? ` · ${escapeHtml(ex.address)}` : ""}</div>
                  </div>
                </div>`).join("")}
            </div>
          </div>
        ` : ""}

        <details class="detail-group card">
          <summary class="group-summary">Lịch pháp & Ngũ hành</summary>
          <div class="group-body section-grid">
            <div class="info-box">
              <div><strong>Can Chi năm:</strong> ${escapeHtml(naText(info.can_chi?.year))}</div>
              <div><strong>Can Chi tháng:</strong> ${escapeHtml(naText(info.can_chi?.month))}</div>
              <div><strong>Can Chi ngày:</strong> ${escapeHtml(naText(info.can_chi?.day))} (Giờ đầu: ${escapeHtml(naText(info.can_chi?.hour_0))})</div>
              <div><strong>Tiết khí:</strong> ${escapeHtml(naText(info.tiet_khi))}${info.tiet_khi_transition ? " (Chuyển tiết)" : ""}</div>
            </div>
            <div class="info-box">
              <div><strong>Ngũ hành (Can/Chi):</strong> ${escapeHtml(naText(info.ngu_hanh?.can_day))} / ${escapeHtml(naText(info.ngu_hanh?.chi_day))}</div>
              <div><strong>Nạp âm:</strong> ${escapeHtml(naText(info.ngu_hanh?.nap_am))} (${escapeHtml(naText(info.ngu_hanh?.nap_am_element))})</div>
              <div><strong>Sao ngày:</strong> ${escapeHtml(naText(info.hoang_dao?.star))} (${escapeHtml(naText(info.hoang_dao?.rating))})</div>
            </div>
          </div>
        </details>

        ${(info.extra_classes || []).length ? `
          <div class="card day-events-card">
            <div class="section-head" style="margin-bottom:6px;">
              <h3 class="sec-title">Lịch học thêm (${info.extra_classes.length} buổi)</h3>
              <button type="button" class="btn-ghost" data-action="section" data-section="study_schedule">Xem lịch học</button>
            </div>
            <div class="event-list-wrap">
              ${info.extra_classes.map((ex) => `
                <div class="ov-event-row">
                  <span class="ev-icon" style="color:${escapeHtml(ex.student_color || "#7C3AED")};background:rgba(124,58,237,0.12)">${lucideIcon("book", 15)}</span>
                  <div class="ov-event-mid">
                    <div class="ev-title">${escapeHtml(ex.subject)}</div>
                    <div class="muted-text">${escapeHtml(ex.student_name)} · ${escapeHtml(ex.start_time)}–${escapeHtml(ex.end_time)}${ex.teacher ? ` · GV: ${escapeHtml(ex.teacher)}` : ""}${ex.address ? ` · ${escapeHtml(ex.address)}` : ""}</div>
                  </div>
                </div>`).join("")}
            </div>
          </div>
        ` : ""}

        <details class="detail-group card">
          <summary class="group-summary">12 Khung giờ Hoàng đạo / Hắc đạo</summary>
          <div class="group-body">
            <div class="sub-label">Giờ Hoàng đạo (tốt):</div>
            <div class="hours-wrap">${goodHours || `<span class="muted-text">Chưa có dữ liệu</span>`}</div>
            <div class="sub-label" style="margin-top:8px;">Giờ Hắc đạo (xấu):</div>
            <div class="hours-wrap">${badHours || `<span class="muted-text">Chưa có dữ liệu</span>`}</div>
          </div>
        </details>

        ${(info.extra_classes || []).length ? `
          <div class="card day-events-card">
            <div class="section-head" style="margin-bottom:6px;">
              <h3 class="sec-title">Lịch học thêm (${info.extra_classes.length} buổi)</h3>
              <button type="button" class="btn-ghost" data-action="section" data-section="study_schedule">Xem lịch học</button>
            </div>
            <div class="event-list-wrap">
              ${info.extra_classes.map((ex) => `
                <div class="ov-event-row">
                  <span class="ev-icon" style="color:${escapeHtml(ex.student_color || "#7C3AED")};background:rgba(124,58,237,0.12)">${lucideIcon("book", 15)}</span>
                  <div class="ov-event-mid">
                    <div class="ev-title">${escapeHtml(ex.subject)}</div>
                    <div class="muted-text">${escapeHtml(ex.student_name)} · ${escapeHtml(ex.start_time)}–${escapeHtml(ex.end_time)}${ex.teacher ? ` · GV: ${escapeHtml(ex.teacher)}` : ""}${ex.address ? ` · ${escapeHtml(ex.address)}` : ""}</div>
                  </div>
                </div>`).join("")}
            </div>
          </div>
        ` : ""}

        <details class="detail-group card">
          <summary class="group-summary">Thập nhị trực (${escapeHtml(naText(info.thap_nhi_truc?.name))}) & Nhị thập bát tú (${escapeHtml(naText(info.nhi_thap_bat_tu?.name))})</summary>
          <div class="group-body section-grid">
            <div class="info-box">
              <div class="box-title">Trực ${escapeHtml(naText(info.thap_nhi_truc?.name))} (${escapeHtml(naText(info.thap_nhi_truc?.rating))})</div>
              <div><strong>Nên:</strong> ${escapeHtml(naText((info.thap_nhi_truc?.good_for || []).join(", ")))}</div>
              <div><strong>Kiêng:</strong> ${escapeHtml(naText((info.thap_nhi_truc?.avoid || []).join(", ")))}</div>
            </div>
            <div class="info-box">
              <div class="box-title">${escapeHtml(naText(info.nhi_thap_bat_tu?.full_name))} (${escapeHtml(naText(info.nhi_thap_bat_tu?.rating))})</div>
              <div><strong>Hợp:</strong> ${escapeHtml(naText(info.nhi_thap_bat_tu?.good_for))}</div>
              <div><strong>Kỵ:</strong> ${escapeHtml(naText(info.nhi_thap_bat_tu?.avoid))}</div>
            </div>
          </div>
        </details>

        ${(info.extra_classes || []).length ? `
          <div class="card day-events-card">
            <div class="section-head" style="margin-bottom:6px;">
              <h3 class="sec-title">Lịch học thêm (${info.extra_classes.length} buổi)</h3>
              <button type="button" class="btn-ghost" data-action="section" data-section="study_schedule">Xem lịch học</button>
            </div>
            <div class="event-list-wrap">
              ${info.extra_classes.map((ex) => `
                <div class="ov-event-row">
                  <span class="ev-icon" style="color:${escapeHtml(ex.student_color || "#7C3AED")};background:rgba(124,58,237,0.12)">${lucideIcon("book", 15)}</span>
                  <div class="ov-event-mid">
                    <div class="ev-title">${escapeHtml(ex.subject)}</div>
                    <div class="muted-text">${escapeHtml(ex.student_name)} · ${escapeHtml(ex.start_time)}–${escapeHtml(ex.end_time)}${ex.teacher ? ` · GV: ${escapeHtml(ex.teacher)}` : ""}${ex.address ? ` · ${escapeHtml(ex.address)}` : ""}</div>
                  </div>
                </div>`).join("")}
            </div>
          </div>
        ` : ""}

        <details class="detail-group card">
          <summary class="group-summary">Hướng xuất hành & Tuổi xung khắc</summary>
          <div class="group-body info-box">
            <div><strong>Hỷ thần:</strong> ${escapeHtml(naText(info.huong_xuat_hanh?.hy_than))} · <strong>Tài thần:</strong> ${escapeHtml(naText(info.huong_xuat_hanh?.tai_than))}</div>
            <div><strong>Tuổi xung khắc:</strong> ${escapeHtml(naText((info.tuoi_xung_khac || []).join(", ")))}</div>
            <div><strong>Lục hợp:</strong> ${escapeHtml(naText(info.tuoi_hop?.luc_hop))} · <strong>Tam hợp:</strong> ${escapeHtml(naText((info.tuoi_hop?.tam_hop || []).join(", ")))} (${escapeHtml(naText(info.tuoi_hop?.tam_hop_cuc))})</div>
          </div>
        </details>

        ${(info.extra_classes || []).length ? `
          <div class="card day-events-card">
            <div class="section-head" style="margin-bottom:6px;">
              <h3 class="sec-title">Lịch học thêm (${info.extra_classes.length} buổi)</h3>
              <button type="button" class="btn-ghost" data-action="section" data-section="study_schedule">Xem lịch học</button>
            </div>
            <div class="event-list-wrap">
              ${info.extra_classes.map((ex) => `
                <div class="ov-event-row">
                  <span class="ev-icon" style="color:${escapeHtml(ex.student_color || "#7C3AED")};background:rgba(124,58,237,0.12)">${lucideIcon("book", 15)}</span>
                  <div class="ov-event-mid">
                    <div class="ev-title">${escapeHtml(ex.subject)}</div>
                    <div class="muted-text">${escapeHtml(ex.student_name)} · ${escapeHtml(ex.start_time)}–${escapeHtml(ex.end_time)}${ex.teacher ? ` · GV: ${escapeHtml(ex.teacher)}` : ""}${ex.address ? ` · ${escapeHtml(ex.address)}` : ""}</div>
                  </div>
                </div>`).join("")}
            </div>
          </div>
        ` : ""}

        <details class="detail-group card">
          <summary class="group-summary">Việc nên làm & Kiêng kỵ (Tham khảo)</summary>
          <div class="group-body info-box">
            <div><strong>Nên làm:</strong> ${escapeHtml(naText((info.viec_nen_lam || []).join("; ")))}</div>
            <div style="margin-top:4px;"><strong>Kiêng kỵ:</strong> ${escapeHtml(naText((info.viec_kieng_ky || []).join("; ")))}</div>
          </div>
        </details>

        <div class="rule-note">Hệ quy tắc: ${escapeHtml(naText(info.rule_system))} · Thông tin truyền thống chỉ mang tính tham khảo.</div>
      </div>
    `;
  }

  _renderConverterTool() {
    const today = this._cursor;
    const res = this._convertResult;
    return `
      <div class="tool-wrap card">
        <h2>Chuyển đổi Dương lịch ↔ Âm lịch Việt Nam (UTC+7)</h2>
        <form id="convert-form" class="tool-form">
          <label>Hướng quy đổi
            <select name="conversion_type">
              <option value="solar_to_lunar">Dương lịch → Âm lịch</option>
              <option value="lunar_to_solar">Âm lịch → Dương lịch</option>
            </select>
          </label>
          <label>Ngày <input type="number" name="day" min="1" max="31" value="${today.day}" required /></label>
          <label>Tháng <input type="number" name="month" min="1" max="12" value="${today.month}" required /></label>
          <label>Năm (1800–2199) <input type="number" name="year" min="1800" max="2199" value="${today.year}" required /></label>
          <label class="check-row"><input type="checkbox" name="is_leap_month" /> Tháng nhuận (chỉ dùng khi Âm → Dương)</label>
          <button type="submit" class="btn primary">Quy đổi ngay</button>
        </form>

        ${this._convertError ? `<div class="error-banner">${escapeHtml(this._convertError)}</div>` : ""}
        ${res ? `<div class="result-box">
          <div><strong>Dương lịch:</strong> ${escapeHtml(res.solar_display)} (${escapeHtml(res.almanac?.weekday || "")})</div>
          <div><strong>Âm lịch:</strong> ${res.lunar_day}/${res.lunar_month}${res.is_leap_month ? " (Nhuận)" : ""}/${res.lunar_year} · ${escapeHtml(res.lunar_month_type)}</div>
          <div><strong>Can Chi:</strong> Năm ${escapeHtml(res.almanac?.can_chi?.year || "")}, Tháng ${escapeHtml(res.almanac?.can_chi?.month || "")}, Ngày ${escapeHtml(res.almanac?.can_chi?.day || "")}</div>
          <button class="btn" data-action="jump-date" data-date="${escapeHtml(res.solar_date)}" style="margin-top:8px;">Xem chi tiết ngày này</button>
        </div>` : ""}
      </div>
    `;
  }

  _renderGoodDaysTool() {
    const startIso = `${this._cursor.year}-${pad2(this._cursor.month)}-01`;
    const endDateObj = new Date(Date.UTC(this._cursor.year, this._cursor.month, 0));
    const endIso = `${this._cursor.year}-${pad2(this._cursor.month)}-${pad2(endDateObj.getUTCDate())}`;
    const purposeOptions = Object.entries(this._purposes)
      .map(([k, label]) => `<option value="${escapeHtml(k)}">${escapeHtml(label)}</option>`)
      .join("");
    const rows = (this._goodDaysResult?.results || [])
      .map((item) => `
        <div class="good-row">
          <div>
            <strong>${escapeHtml(item.weekday)}, ${escapeHtml(item.solar_display)}</strong>
            <span class="muted-text"> (Âm: ${escapeHtml(item.lunar_display)} · ${escapeHtml(item.can_chi_day)})</span>
            <div class="muted-text">${escapeHtml((item.reasons || []).join(" · "))}</div>
            <div class="muted-text">Giờ tốt: ${escapeHtml((item.gio_hoang_dao || []).join(", "))}</div>
          </div>
          <button class="btn" data-action="jump-date" data-date="${escapeHtml(item.solar_date)}">Chi tiết</button>
        </div>`)
      .join("");

    return `
      <div class="tool-wrap card">
        <h2>Tra cứu ngày tốt theo mục đích</h2>
        <form id="good-days-form" class="tool-form">
          <label>Từ ngày <input type="date" name="start_date" value="${startIso}" required /></label>
          <label>Đến ngày <input type="date" name="end_date" value="${endIso}" required /></label>
          <label>Mục đích <select name="purpose">${purposeOptions}</select></label>
          <button type="submit" class="btn primary">Tra cứu</button>
        </form>

        ${this._goodDaysError ? `<div class="error-banner">${escapeHtml(this._goodDaysError)}</div>` : ""}
        ${this._goodDaysResult ? `<div class="good-list"><div class="muted-text">Tìm thấy ${this._goodDaysResult.count} ngày phù hợp (tham khảo theo Ngọc Hạp Thông Thư / Hiệp Kỷ):</div>${rows || `<div class="empty-card">Không có ngày đạt ngưỡng tốt trong khoảng đã chọn.</div>`}</div>` : ""}
      </div>
    `;
  }

  _defaultFreqForCategory(cat) {
    if (["sinh_nhat", "gio", "ky_niem", "le"].includes(cat)) return "yearly";
    if (["lich_hoc_truong", "hoc_them"].includes(cat)) return "weekly";
    return "none";
  }

  _initEventDraft(ev = {}) {
    const cat = ev.category || "sinh_nhat";
    const calType = ev.calendar_type || (cat === "gio" ? "lunar" : "solar");
    const dCfg = ev.date || {};
    const lCfg = dCfg.lunar || {};
    const rec = ev.recurrence || {};
    const pol = ev.edge_policies || {};
    const rem = ev.reminders || {};
    const ch = rem.channels || {};
    const meta = EVENT_TYPE_META[cat] || EVENT_TYPE_META.nhac_viec;
    return {
      id: ev.id || null,
      title: ev.title || "",
      category: cat,
      calendar_type: calType,
      start_date: dCfg.start_date || this._selectedIso,
      end_date: dCfg.end_date || dCfg.start_date || this._selectedIso,
      all_day: dCfg.all_day !== false,
      start_time: dCfg.start_time || "08:00",
      end_time: dCfg.end_time || "09:00",
      lunar_day: lCfg.day || this._todaySummary?.lunar_day || 1,
      lunar_month: lCfg.month || this._todaySummary?.lunar_month || 1,
      lunar_year: lCfg.year ?? "",
      is_leap_month: Boolean(lCfg.is_leap_month),
      frequency: rec.frequency || this._defaultFreqForCategory(cat),
      interval: rec.interval || 1,
      lunar_day_30_policy: pol.lunar_day_30_policy || "move_to_29",
      lunar_leap_month_policy: pol.lunar_leap_month_policy || "regular_month_only",
      feb_29_policy: pol.feb_29_policy || "move_to_mar_01",
      color: ev.appearance?.color || meta.color,
      icon: ev.appearance?.icon || meta.mdi,
      family_members: ev.family_members || ["family_all"],
      rem_enabled: Boolean(rem.enabled),
      offsets_days: rem.offsets_days?.length ? rem.offsets_days : [7, 1, 0],
      notify_time: rem.notify_time || "09:00",
      tts_time: rem.tts_time || "19:00",
      ch_ha: ev.id ? Boolean(ch.ha_notify?.length || ch.ha?.enabled) : ch.ha?.enabled !== false,
      ch_tts: Boolean(ch.tts?.enabled),
      ch_telegram: Boolean(ch.telegram?.enabled),
      ch_zalo: Boolean(ch.zalo?.enabled),
      description: ev.description || "",
      scope: "series",
    };
  }

  async _refreshEventConvertPreview() {
    const d = this._eventDraft;
    if (!d || !this._hass) return;
    if (!this._settingsData && this._hasAdminAccess()) {
      this._callWS({ type: "ha_family_ai/get_settings" }).then((s) => {
        this._settingsData = s;
        if (this._showEventModal) this._render();
      }).catch(() => { });
    }
    try {
      if (d.calendar_type === "solar" && d.start_date) {
        const { year, month, day } = parseIsoDate(d.start_date);
        const res = await this._callWS({ type: "ha_family_ai/convert_date", conversion_type: "solar_to_lunar", day, month, year });
        this._eventConvertPreview = `Âm lịch: ${pad2(res.lunar_day)}/${pad2(res.lunar_month)}${res.is_leap_month ? " (Nhuận)" : ""}/${res.lunar_year} (${res.almanac?.can_chi?.year || ""})`;
      } else if (d.calendar_type === "lunar") {
        const yr = d.lunar_year ? Number(d.lunar_year) : this._cursor.year;
        const res = await this._callWS({
          type: "ha_family_ai/convert_date",
          conversion_type: "lunar_to_solar",
          day: Number(d.lunar_day || 1),
          month: Number(d.lunar_month || 1),
          year: yr,
          is_leap_month: Boolean(d.is_leap_month),
        });
        this._eventConvertPreview = `Dương lịch${d.lunar_year ? "" : ` (năm ${yr})`}: ${res.solar_display}`;
      }
    } catch (err) {
      this._eventConvertPreview = err?.message || "Ngày chưa hợp lệ để quy đổi";
    }
    this._render();
  }

  _renderEventsTab() {
    const allEvents = this._eventsData?.events || [];
    const members = this._eventsData?.members || [];
    const dark = this._isDarkMode();

    const totalCount = allEvents.length;
    const birthdayCount = allEvents.filter((e) => e.category === "sinh_nhat").length;
    const gioCount = allEvents.filter((e) => e.category === "gio").length;
    const otherCount = Math.max(0, totalCount - birthdayCount - gioCount);

    const q = this._eventSearch.trim().toLowerCase();
    const filtered = allEvents
      .filter((ev) => {
        if (this._eventFilterCategory !== "all" && ev.category !== this._eventFilterCategory) return false;
        if (this._eventFilterCalType !== "all" && ev.calendar_type !== this._eventFilterCalType) return false;
        if (this._eventFilterMember !== "all" && !(ev.family_members || []).includes(this._eventFilterMember)) return false;
        if (q && !`${ev.title || ""} ${ev.description || ""}`.toLowerCase().includes(q)) return false;
        return true;
      })
      .sort((a, b) => {
        const da = a.days_left === null || a.days_left === undefined ? 999999 : a.days_left;
        const db = b.days_left === null || b.days_left === undefined ? 999999 : b.days_left;
        if (da !== db) return da - db;
        return String(a.next_occurrence?.start_date || "").localeCompare(String(b.next_occurrence?.start_date || ""));
      });

    const freqLabels = { yearly: "Hằng năm", monthly: "Hằng tháng", weekly: "Hằng tuần", daily: "Hằng ngày", none: "Một lần", custom: "Tùy chỉnh" };
    const rows = filtered.map((ev) => {
      const meta = EVENT_TYPE_META[ev.category] || EVENT_TYPE_META.nhac_viec;
      const enabled = ev.status?.enabled !== false;
      const remEnabled = ev.reminders?.enabled === true;
      const nxt = ev.next_occurrence;
      const countdown = ev.days_left === null || ev.days_left === undefined
        ? "Một lần"
        : (ev.days_left === 0 ? "Hôm nay" : `Còn ${ev.days_left} ngày`);
      const iconColor = ev.appearance?.color || (dark ? meta.darkColor : meta.color);
      const dateStr = ev.calendar_type === "lunar"
        ? `Âm ${pad2(ev.date?.lunar?.day)}/${pad2(ev.date?.lunar?.month)}${ev.date?.lunar?.is_leap_month ? " (N)" : ""}${ev.origin_year_label ? ` · ${ev.origin_year_label}` : ""}`
        : `Dương ${formatViDate(ev.date?.start_date)}`;
      const nextStr = nxt?.start_date ? formatViDate(nxt.start_date) : "";
      const isConfirming = this._confirmDeleteEventId === ev.id;

      return `
        <div class="ev-card card ${enabled ? "" : "is-disabled"}">
          <div class="ev-card-main" data-action="open-event-detail" data-id="${escapeHtml(ev.id)}" role="button" tabindex="0">
            <span class="ev-icon" style="color:${iconColor};background:${meta.bg}">${lucideIcon(meta.lucide, 18)}</span>
            <div class="ev-card-body">
              <div class="ev-card-top">
                <div class="ev-title">${escapeHtml(ev.title)}</div>
                <span class="pill ${ev.days_left === 0 ? "good" : "pill-pending"} countdown-pill">${escapeHtml(countdown)}</span>
              </div>
              <div class="muted-text">${escapeHtml(dateStr)}${nextStr ? ` · Tới: ${escapeHtml(nextStr)}` : ""}</div>
              <div class="ev-card-meta">
                <span class="mini-tag">${escapeHtml(freqLabels[ev.recurrence?.frequency || "yearly"] || "Hằng năm")}</span>
                <span class="mini-tag ${remEnabled ? "is-on" : ""}">${remEnabled ? `Nhắc ${escapeHtml(ev.reminders?.notify_time || "09:00")}` : "Tắt nhắc"}</span>
              </div>
            </div>
          </div>
          <div class="ev-card-foot">
            <button type="button" class="btn-ghost" data-action="toggle-event-rem" data-id="${escapeHtml(ev.id)}" data-rem="${remEnabled ? "false" : "true"}">${remEnabled ? "Tắt nhắc" : "Bật nhắc"}</button>
            <button type="button" class="btn-ghost" data-action="edit-event" data-id="${escapeHtml(ev.id)}">${lucideIcon("edit", 13)} Sửa</button>
            ${isConfirming
          ? `<button type="button" class="btn danger-btn btn-compact" data-action="confirm-delete-event" data-id="${escapeHtml(ev.id)}">Xác nhận xóa</button>
                 <button type="button" class="btn-ghost" data-action="cancel-delete-event">Hủy</button>`
          : `<button type="button" class="btn-ghost danger-text" data-action="delete-event" data-id="${escapeHtml(ev.id)}">${lucideIcon("trash", 13)} Xóa</button>`}
          </div>
        </div>
      `;
    }).join("");

    return `
      <div class="stack-gap">
        <div class="ev-stats-grid">
          <div class="card ev-stat"><span class="ev-stat-val">${totalCount}</span><span class="ev-stat-lbl">Tổng sự kiện</span></div>
          <div class="card ev-stat"><span class="ev-stat-val" style="color:#EC4899;">${birthdayCount}</span><span class="ev-stat-lbl">Sinh nhật</span></div>
          <div class="card ev-stat"><span class="ev-stat-val" style="color:#F59E0B;">${gioCount}</span><span class="ev-stat-lbl">Ngày giỗ</span></div>
          <div class="card ev-stat"><span class="ev-stat-val" style="color:#3B82F6;">${otherCount}</span><span class="ev-stat-lbl">Sự kiện khác</span></div>
        </div>

        <div class="card">
          <div class="section-head">
            <h2 class="sec-title">Sự kiện gia đình & cá nhân</h2>
            <button type="button" class="btn primary btn-compact" data-action="new-event">+ Thêm sự kiện</button>
          </div>

          <div class="filter-bar">
            <div class="search-wrap">
              <span class="search-ico">${lucideIcon("search", 15)}</span>
              <input type="search" id="event-search-input" placeholder="Tìm tên hoặc ghi chú..." value="${escapeHtml(this._eventSearch)}" />
            </div>
            <div class="filter-selects">
              <select id="filter-member-sel" aria-label="Lọc theo thành viên">
                <option value="all" ${this._eventFilterMember === "all" ? "selected" : ""}>Tất cả thành viên</option>
                ${members.map((m) => `<option value="${escapeHtml(m.id)}" ${this._eventFilterMember === m.id ? "selected" : ""}>${escapeHtml(m.name)}</option>`).join("")}
              </select>
              <select id="filter-caltype-sel" aria-label="Lọc theo loại lịch">
                <option value="all" ${this._eventFilterCalType === "all" ? "selected" : ""}>Cả Âm & Dương</option>
                <option value="solar" ${this._eventFilterCalType === "solar" ? "selected" : ""}>Dương lịch</option>
                <option value="lunar" ${this._eventFilterCalType === "lunar" ? "selected" : ""}>Âm lịch</option>
              </select>
            </div>
            <div class="chips">
              <button type="button" class="chip ${this._eventFilterCategory === "all" ? "active" : ""}" data-action="filter-cat" data-cat="all">Tất cả</button>
              ${Object.entries(EVENT_TYPE_META).map(([k, m]) => `<button type="button" class="chip ${this._eventFilterCategory === k ? "active" : ""}" data-action="filter-cat" data-cat="${k}">${lucideIcon(m.lucide, 12)} ${escapeHtml(m.label)}</button>`).join("")}
            </div>
          </div>

          <div class="event-list-wrap">${rows || `<div class="empty-card">Chưa có sự kiện nào phù hợp.</div>`}</div>
        </div>
      </div>
    `;
  }

  _renderEventDetailModal() {
    if (!this._detailEventId) return "";
    const ev = (this._eventsData?.events || []).find((x) => x.id === this._detailEventId);
    if (!ev) return "";
    const meta = EVENT_TYPE_META[ev.category] || EVENT_TYPE_META.nhac_viec;
    const remEnabled = ev.reminders?.enabled === true;
    const membersMap = new Map((this._eventsData?.members || []).map((m) => [m.id, m.name]));
    const memberNames = (ev.family_members || []).map((id) => membersMap.get(id) || id).join(", ");
    const freqLabels = { yearly: "Hằng năm", monthly: "Hằng tháng", weekly: "Hằng tuần", daily: "Hằng ngày", none: "Một lần", custom: "Tùy chỉnh" };
    return `
      <div class="modal-backdrop" data-action="close-event-detail">
        <div class="modal-sheet card" style="max-width:480px;">
          <div class="modal-head">
            <div style="display:flex;align-items:center;gap:8px;">
              <span class="ev-icon" style="color:${ev.appearance?.color || meta.color};background:${meta.bg}">${lucideIcon(meta.lucide, 18)}</span>
              <div>
                <h2 style="margin:0;font-size:1.05rem;">${escapeHtml(ev.title)}</h2>
                <div class="muted-text" style="margin:0;">${escapeHtml(meta.label)}</div>
              </div>
            </div>
            <button type="button" class="icon-btn" data-action="close-event-detail" aria-label="Đóng">✕</button>
          </div>
          <div class="info-box stack-gap" style="gap:6px;margin:10px 0;">
            <div><strong>Loại lịch:</strong> ${ev.calendar_type === "lunar" ? `Âm lịch ${pad2(ev.date?.lunar?.day)}/${pad2(ev.date?.lunar?.month)}${ev.date?.lunar?.is_leap_month ? " (Nhuận)" : ""} (${escapeHtml(ev.origin_year_label || "Chưa rõ năm")})` : `Dương lịch ${escapeHtml(formatViDate(ev.date?.start_date))}`}</div>
            ${ev.next_occurrence?.start_date ? `<div><strong>Lần tới:</strong> ${escapeHtml(formatViDate(ev.next_occurrence.start_date))} (${ev.days_left === 0 ? "Hôm nay" : `Còn ${ev.days_left} ngày`})</div>` : ""}
            <div><strong>Lặp lại:</strong> ${escapeHtml(freqLabels[ev.recurrence?.frequency || "yearly"] || "Hằng năm")}</div>
            <div><strong>Thành viên:</strong> ${escapeHtml(memberNames || "Cả gia đình")}</div>
            <div><strong>Nhắc nhở:</strong> ${remEnabled ? `Bật (${(ev.reminders?.offsets_days || []).join(", ")} ngày trước · ${escapeHtml(ev.reminders?.notify_time || "09:00")})` : "Đang tắt"}</div>
            ${ev.description ? `<div><strong>Ghi chú:</strong> ${escapeHtml(ev.description)}</div>` : ""}
          </div>
          <div class="modal-footer">
            <button type="button" class="btn" data-action="toggle-event-rem" data-id="${escapeHtml(ev.id)}" data-rem="${remEnabled ? "false" : "true"}">${remEnabled ? "Tắt nhắc" : "Bật nhắc"}</button>
            <button type="button" class="btn primary" data-action="edit-event" data-id="${escapeHtml(ev.id)}">Sửa sự kiện</button>
          </div>
        </div>
      </div>
    `;
  }

  _renderRemindersTab() {
    const r = this._remindersData || { today: [], upcoming: [], history: [], failed_alerts: [] };
    const eventsById = new Map((this._eventsData?.events || []).map((e) => [e.id, e]));
    const membersMap = new Map((this._eventsData?.members || []).map((m) => [m.id, m.name]));
    const freqLabels = { yearly: "Hằng năm", monthly: "Hằng tháng", weekly: "Hằng tuần", daily: "Hằng ngày", none: "Không lặp", custom: "Tùy chỉnh" };
    const chLabels = { ha_notify: "HA Notify", ha: "HA Notify", tts: "Loa TTS", telegram: "Telegram", zalo: "Zalo" };
    const nowIso = new Date().toISOString().slice(0, 16);

    const todayList = (r.today || []).map((j) => ({ ...j, _bucket: "today" }));
    const upcomingList = (r.upcoming || []).map((j) => ({ ...j, _bucket: "upcoming" }));
    const historyList = (r.history || []).map((h) => ({ ...h, event_id: h.event_id, event_title: h.event_title || h.event_id, scheduled_at: h.sent_at, state: h.status === "sent" ? "completed" : h.status, _bucket: "completed" }));
    const activeJobs = [...todayList, ...upcomingList];
    const overdueCount = activeJobs.filter((j) => j.state === "failed" || (j.state === "pending" && String(j.scheduled_at || "").slice(0, 16) < nowIso)).length;
    const completedCount = historyList.filter((h) => h.status === "sent" || h.status === "completed").length;

    const pool = this._remFilter === "today"
      ? todayList
      : this._remFilter === "upcoming"
        ? upcomingList
        : this._remFilter === "completed"
          ? historyList
          : [...todayList, ...upcomingList];

    const q = this._remSearch.trim().toLowerCase();
    const filtered = pool
      .map((j) => {
        const ev = eventsById.get(j.event_id);
        const memberNames = (ev?.family_members || []).map((id) => membersMap.get(id) || id).join(", ") || "Cả gia đình";
        const freq = freqLabels[ev?.recurrence?.frequency || "none"] || "Không lặp";
        const remOn = ev ? ev.reminders?.enabled !== false : true;
        return { ...j, _ev: ev, _members: memberNames, _freq: freq, _remOn: remOn };
      })
      .filter((j) => !q || `${j.event_title || ""} ${j._members}`.toLowerCase().includes(q))
      .sort((a, b) => String(a.scheduled_at || "").localeCompare(String(b.scheduled_at || "")));

    const renderCard = (j) => {
      const isOverdue = j.state === "failed" || (j.state === "pending" && String(j.scheduled_at || "").slice(0, 16) < nowIso && j._bucket !== "completed");
      const badge = isOverdue && j.state !== "failed"
        ? { label: "Quá hạn", cls: "pill-warn" }
        : (STATUS_BADGES[j.state] || STATUS_BADGES.pending);
      const timeStr = j.scheduled_at ? `${formatViDate(String(j.scheduled_at).slice(0, 10))} ${String(j.scheduled_at).slice(11, 16)}`.trim() : formatViDate(j.occurrence_date);
      const rowKey = `${j.event_id}:${j.occurrence_date}`;
      const isConfirmDel = this._confirmDeleteRemKey === rowKey;
      const isRecurring = j._ev && (j._ev.recurrence?.frequency || "none") !== "none";

      return `
        <div class="ev-card card ${j._remOn ? "" : "is-disabled"}">
          <div class="ev-card-main">
            <span class="ev-icon" style="color:#F59E0B;background:rgba(245,158,11,0.16)">${lucideIcon("bell", 18)}</span>
            <div class="ev-card-body">
              <div class="ev-card-top">
                <div class="ev-title">${escapeHtml(j.event_title)}</div>
                <span class="pill ${badge.cls} countdown-pill">${escapeHtml(badge.label)}</span>
              </div>
              <div class="muted-text">${escapeHtml(timeStr)} · ${escapeHtml(j._members)}</div>
              <div class="ev-card-meta">
                <span class="mini-tag">${escapeHtml(j._freq)}</span>
                <span class="mini-tag">${escapeHtml(chLabels[j.channel] || j.channel || "HA Notify")}</span>
                ${j.target ? `<span class="mini-tag">${escapeHtml(j.target)}</span>` : ""}
              </div>
            </div>
          </div>
          ${j._bucket !== "completed" ? `
            <div class="ev-card-foot">
              <button type="button" class="btn primary btn-compact" data-action="complete-rem" data-id="${escapeHtml(j.event_id)}" data-occ="${escapeHtml(j.occurrence_date)}">Hoàn thành</button>
              <button type="button" class="btn-ghost" data-action="snooze-rem" data-id="${escapeHtml(j.event_id)}" data-occ="${escapeHtml(j.occurrence_date)}">Nhắc lại ${this._remSnoozeMins}p</button>
              ${j._ev ? `<button type="button" class="btn-ghost" data-action="edit-rem" data-id="${escapeHtml(j.event_id)}" data-occ="${escapeHtml(j.occurrence_date)}">${lucideIcon("edit", 13)} Sửa</button>` : ""}
              ${j._ev ? `<button type="button" class="btn-ghost" data-action="toggle-event-rem" data-id="${escapeHtml(j.event_id)}" data-rem="${j._remOn ? "false" : "true"}">${j._remOn ? "Tắt" : "Bật"}</button>` : ""}
              ${isConfirmDel ? `
                ${isRecurring ? `<button type="button" class="btn danger-btn btn-compact" data-action="confirm-delete-rem" data-id="${escapeHtml(j.event_id)}" data-occ="${escapeHtml(j.occurrence_date)}" data-scope="single">Xóa lần này</button>` : ""}
                <button type="button" class="btn danger-btn btn-compact" data-action="confirm-delete-rem" data-id="${escapeHtml(j.event_id)}" data-occ="${escapeHtml(j.occurrence_date)}" data-scope="series">${isRecurring ? "Xóa cả chuỗi" : "Xác nhận xóa"}</button>
                <button type="button" class="btn-ghost" data-action="cancel-delete-rem">Hủy</button>
              ` : `<button type="button" class="btn-ghost danger-text" data-action="delete-rem" data-key="${escapeHtml(rowKey)}">${lucideIcon("trash", 13)} Xóa</button>`}
            </div>
          ` : (j.error ? `<div class="muted-text" style="color:var(--error-color,#dc2626);">Lý do: ${escapeHtml(j.error)}</div>` : "")}
        </div>
      `;
    };

    const histRows = (r.history || []).map((h) => `
      <div class="event-row">
        <div>
          <div class="ev-title">${escapeHtml(h.event_title || h.event_id)}</div>
          <div class="muted-text">${escapeHtml(h.sent_at)} · ${escapeHtml(chLabels[h.channel] || h.channel)} → ${escapeHtml(h.target)}${h.error ? ` · Lý do: ${escapeHtml(h.error)}` : ""}</div>
        </div>
        <span class="pill ${(STATUS_BADGES[h.status] || STATUS_BADGES.skipped).cls}">${escapeHtml((STATUS_BADGES[h.status] || STATUS_BADGES.skipped).label)}</span>
      </div>`).join("");

    return `
      <div class="stack-gap">
        ${r.failed_alerts?.length ? `<div class="error-banner"><strong>Cảnh báo:</strong> Có ${r.failed_alerts.length} lượt gửi thất bại gần đây.</div>` : ""}
        <div class="ev-stats-grid">
          <div class="card ev-stat"><span class="ev-stat-val" style="color:#2563EB;">${todayList.length}</span><span class="ev-stat-lbl">Hôm nay</span></div>
          <div class="card ev-stat"><span class="ev-stat-val" style="color:#F59E0B;">${upcomingList.length}</span><span class="ev-stat-lbl">Sắp tới</span></div>
          <div class="card ev-stat"><span class="ev-stat-val" style="color:#dc2626;">${overdueCount}</span><span class="ev-stat-lbl">Quá hạn</span></div>
          <div class="card ev-stat"><span class="ev-stat-val" style="color:#16a34a;">${completedCount}</span><span class="ev-stat-lbl">Hoàn thành</span></div>
        </div>

        <div class="card">
          <div class="section-head">
            <h2 class="sec-title">Quản lý nhắc việc</h2>
            <button type="button" class="btn primary btn-compact" data-action="new-reminder">+ Thêm nhắc việc</button>
          </div>
          <div class="filter-bar">
            <div class="search-wrap">
              <span class="search-ico">${lucideIcon("search", 15)}</span>
              <input type="search" id="rem-search-input" placeholder="Tìm theo tên hoặc thành viên..." value="${escapeHtml(this._remSearch)}" />
            </div>
            <div class="rem-snooze-row">
              <div class="chips">
                ${[["all", "Tất cả"], ["today", "Hôm nay"], ["upcoming", "Sắp tới"], ["completed", "Hoàn thành"]]
        .map(([k, lbl]) => `<button type="button" class="chip ${this._remFilter === k ? "active" : ""}" data-action="filter-rem" data-filter="${k}">${lbl}</button>`).join("")}
              </div>
              <label class="rem-snooze-sel">Hoãn mặc định
                <select id="rem-snooze-mins" aria-label="Thời gian nhắc lại">
                  ${[5, 10, 15, 30, 60].map((m) => `<option value="${m}" ${this._remSnoozeMins === m ? "selected" : ""}>${m} phút</option>`).join("")}
                </select>
              </label>
            </div>
          </div>
          <div class="event-list-wrap">${filtered.map(renderCard).join("") || `<div class="empty-card">Chưa có nhắc việc nào trong mục này.</div>`}</div>
        </div>

        <details class="detail-group card">
          <summary class="group-summary">Lịch sử thông báo gần nhất (${(r.history || []).length})</summary>
          <div class="group-body event-list-wrap">
            ${histRows || `<div class="muted-text">Chưa có lịch sử gửi thông báo.</div>`}
            ${r.idempotency_note ? `<div class="rule-note">${escapeHtml(r.idempotency_note)}</div>` : ""}
          </div>
        </details>
      </div>
    `;
  }

  _shiftSchoolDate(step) {
    const cur = parseIsoDate(this._schoolDate || this._selectedIso);
    const delta = this._schoolMode === "day" ? step : this._schoolMode === "week" ? step * 7 : step * 28;
    const next = shiftSolarDay(cur.year, cur.month, cur.day, delta);
    this._schoolDate = toIsoDate(next.year, next.month, next.day);
    this._schoolSelectedDay = null;
    this._loadSchool();
  }

  _renderSchoolTab() {
    if (!this._schoolData && this._schoolLoading) {
      return this._renderStateCard({ state: "loading", title: "Đang tải Thời khóa biểu..." });
    }
    if (!this._schoolData && this._error) {
      return this._renderStateCard({ state: "error", title: "Không tải được Thời khóa biểu", detail: this._error, retryAction: "retry-load", retryLabel: "Thử lại" });
    }
    const sd = this._schoolData || {
      mode: this._schoolMode,
      week_key: "",
      week_start: this._schoolDate,
      week_end: this._schoolDate,
      students: [],
      stats: { today_count: 0, tomorrow_count: 0, week_total: 0, week_subjects: 0 },
      days: [],
      exceptions: [],
    };
    const students = sd.students || [];
    const stats = sd.stats || { today_count: 0, tomorrow_count: 0, week_total: 0, week_subjects: 0 };
    const days = sd.days || [];
    const isAdmin = this._hasAdminAccess();
    const activeDayIso = this._schoolSelectedDay && days.some((d) => d.date === this._schoolSelectedDay)
      ? this._schoolSelectedDay
      : (days.find((d) => d.is_today)?.date || days[0]?.date || this._schoolDate);
    const activeDayObj = days.find((d) => d.date === activeDayIso) || days[0];

    const hasSatSchool = (days[5]?.classes || []).length > 0;
    const hasSunSchool = (days[6]?.classes || []).length > 0;
    const shownDays = days.slice(0, 5).concat(hasSatSchool ? [days[5]] : []).concat(hasSunSchool ? [days[6]] : []).filter(Boolean);
    const colSpanAll = shownDays.length + 1;
    const periodTitle = this._schoolMode === "day"
      ? `Ngày ${formatViDate(sd.anchor_date || this._schoolDate)}`
      : this._schoolMode === "month"
        ? `Tháng ${sd.month || parseIsoDate(this._schoolDate).month}/${sd.year || parseIsoDate(this._schoolDate).year}`
        : `${sd.week_key} (${formatViDate(sd.week_start).slice(0, 5)}–${formatViDate(sd.week_end).slice(0, 5)})`;

    const allWeekClasses = shownDays.flatMap((d) => d.classes || []);
    const periodsUsed = Array.from(new Set(allWeekClasses.map((c) => Number(c.period)))).sort((a, b) => a - b);
    const maxPeriod = Math.max(5, ...(periodsUsed.length ? periodsUsed : [5]));
    const morningPeriods = Array.from({ length: Math.min(5, maxPeriod) }, (_, i) => i + 1);
    const afternoonPeriods = maxPeriod > 5 ? Array.from({ length: maxPeriod - 5 }, (_, i) => i + 6) : [6, 7];

    const renderTableRow = (pNum) => {
      const cells = shownDays.map((d) => {
        const matches = (d.classes || []).filter((c) => Number(c.period) === pNum);
        return `
          <td class="${d.is_today ? "is-today-col" : ""}">
            ${matches.map((c) => {
              const sm = getSubjectMeta(c.subject);
              return `
                <button type="button" class="school-cell-btn ${c.cancelled ? "is-cancelled" : ""}" style="--subj-color:${sm.color};background:${sm.bg};" data-action="inspect-school" data-id="${escapeHtml(c.id)}">
                  <span style="color:${sm.color};display:inline-flex;flex-shrink:0;">${lucideIcon(sm.lucide, 13)}</span>
                  <span class="sc-subj-txt">${escapeHtml(c.subject)}</span>
                </button>`;
            }).join("")}
          </td>
        `;
      }).join("");
      return `<tr><td class="sc-period-col">${pNum > 5 ? `C${pNum - 5}` : `S${pNum}`}</td>${cells}</tr>`;
    };

    const renderCompactClassRow = (c) => {
      const sm = getSubjectMeta(c.subject);
      return `
        <button type="button" class="ocr-row-btn ${c.cancelled ? "is-disabled" : ""}" style="border-left:3px solid ${sm.color};" data-action="inspect-school" data-id="${escapeHtml(c.id)}">
          <span style="display:flex;align-items:center;gap:8px;min-width:0;">
            <span class="ev-icon" style="width:26px;height:26px;color:${sm.color};background:${sm.bg};">${lucideIcon(sm.lucide, 14)}</span>
            <span style="text-align:left;min-width:0;"><strong>${c.period > 5 ? `Chiều T${c.period - 5}` : `Sáng T${c.period}`} · ${escapeHtml(c.subject)}</strong>${c.teacher ? `<br><span class="muted-text">GV: ${escapeHtml(c.teacher)}</span>` : ""}</span>
          </span>
          <span class="muted-text" style="flex-shrink:0;">${c.start_time ? `${escapeHtml(c.start_time)}–${escapeHtml(c.end_time)}` : "Chi tiết"}</span>
        </button>`;
    };

    const extraList = (sd.extra_classes || []).filter((ex) => this._schoolStudentId === "all" || ex.student_id === this._schoolStudentId);
    const weekdayNamesFull = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"];
    const extraGrouped = weekdayNamesFull.map((wName, wi) => ({
      wi,
      wName,
      items: extraList.filter((ex) => Number(ex.weekday) === wi).sort((a, b) => String(a.start_time || "").localeCompare(String(b.start_time || ""))),
    })).filter((g) => g.items.length > 0);

    return `
      <div class="stack-gap">
        <div class="card" style="padding:8px 10px;">
          <div class="section-head" style="margin-bottom:0;">
            <div class="segmented" role="tablist" aria-label="Chế độ lịch học">
              <button type="button" class="seg-btn ${this._schoolSubTab === "school" ? "active" : ""}" data-action="school-subtab" data-subtab="school">Ở trường</button>
              <button type="button" class="seg-btn ${this._schoolSubTab === "extra" ? "active" : ""}" data-action="school-subtab" data-subtab="extra">Học thêm (${extraList.length})</button>
            </div>
            ${isAdmin ? `<button type="button" class="btn primary btn-compact" data-action="new-extra">+ Học thêm</button>` : ""}
          </div>
        </div>

        <div class="student-bar card">
          <button type="button" class="stu-pill ${this._schoolStudentId === "all" ? "active" : ""}" data-action="school-student" data-student="all">Tất cả học sinh</button>
          ${students.map((st) => `
            <button type="button" class="stu-pill ${this._schoolStudentId === st.id ? "active" : ""}" style="--stu-color:${escapeHtml(st.color || "#2563EB")}" data-action="school-student" data-student="${escapeHtml(st.id)}">
              <span class="hd-dot" style="background:${escapeHtml(st.color || "#2563EB")}"></span>
              ${escapeHtml(st.name)}${st.grade ? ` – ${escapeHtml(st.grade)}` : ""}
            </button>
          `).join("")}
        </div>

        ${this._schoolSubTab === "extra" ? this._renderExtraClassesBody(sd, students, isAdmin) : `

        <div class="ev-stats-grid">
          <div class="card ev-stat"><span class="ev-stat-val" style="color:#2563EB;">${stats.today_count}</span><span class="ev-stat-lbl">Tiết hôm nay</span></div>
          <div class="card ev-stat"><span class="ev-stat-val" style="color:#EC4899;">${stats.tomorrow_count}</span><span class="ev-stat-lbl">Tiết ngày mai</span></div>
          <div class="card ev-stat"><span class="ev-stat-val" style="color:#059669;">${stats.week_total}</span><span class="ev-stat-lbl">Tổng tiết tuần</span></div>
          <div class="card ev-stat"><span class="ev-stat-val" style="color:#7C3AED;">${stats.week_subjects}</span><span class="ev-stat-lbl">Môn trong tuần</span></div>
        </div>

        <div class="calendar-toolbar school-toolbar card">
          <div class="cal-row-1">
            <div class="cal-nav-left">
              <button type="button" class="icon-btn cal-step" data-action="school-prev" aria-label="Trước">‹</button>
              <span class="period-label">${escapeHtml(periodTitle)}</span>
              <button type="button" class="icon-btn cal-step" data-action="school-next" aria-label="Sau">›</button>
            </div>
            <div class="cal-nav-right">
              <label class="icon-btn date-pick-btn" title="Chọn nhanh ngày">
                ${lucideIcon("calendar", 16)}
                <input type="date" class="quick-date-input" value="${escapeHtml(this._schoolDate)}" data-action="school-quick-date" />
              </label>
              <button type="button" class="btn cal-today-btn" data-action="school-today">Hôm nay</button>
            </div>
          </div>
          <div class="cal-row-2">
            <div class="segmented cal-view-seg" role="tablist">
              ${[["week", "Tuần"], ["day", "Ngày"], ["month", "Tháng"]].map(([k, lbl]) => `<button type="button" class="seg-btn ${this._schoolMode === k ? "active" : ""}" data-action="school-mode" data-mode="${k}">${lbl}</button>`).join("")}
            </div>
            ${isAdmin ? `
              <div class="ev-actions">
                <button type="button" class="btn primary btn-compact" data-action="new-school">+ Thêm tiết</button>
                <button type="button" class="btn-ghost" data-action="new-extra">+ Học thêm</button>
                <button type="button" class="btn-ghost" data-action="open-ocr-modal">AI OCR TKB</button>
                <button type="button" class="btn-ghost" data-action="copy-school-week">Chép tuần</button>
                <button type="button" class="btn-ghost" data-action="new-school-exc">Ngày nghỉ</button>
              </div>
            ` : ""}
          </div>
          ${this._copyWeekConfirm ? `
            <div class="demo-banner" style="margin-top:4px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;">
              <span>Tuần ${escapeHtml(this._copyWeekConfirm.to_week)} đã có ${this._copyWeekConfirm.existing_count} tiết. Thay thế toàn bộ?</span>
              <div class="ev-actions">
                <button type="button" class="btn danger-btn btn-compact" data-action="confirm-copy-week">Xác nhận thay thế</button>
                <button type="button" class="btn-ghost" data-action="cancel-copy-week">Hủy</button>
              </div>
            </div>
          ` : ""}
        </div>

        ${this._schoolMode === "week" ? `
          <div class="card" style="padding:10px;">
            <div class="section-head" style="margin-bottom:6px;">
              <h3 class="sec-title">Thời khóa biểu ở trường (Toàn tuần)</h3>
              <span class="muted-text" style="margin:0;">Chạm môn học để xem/sửa</span>
            </div>
            <div class="school-table-wrap">
              <table class="school-table school-table-compact">
                <thead>
                  <tr>
                    <th class="sc-period-col">Tiết</th>
                    ${shownDays.map((d) => `<th class="${d.is_today ? "is-today-col" : ""}">${escapeHtml(WEEKDAYS_SHORT[d.weekday] || d.weekday_name)}<div class="muted-text" style="margin:0;font-weight:500;font-size:0.68rem;">${escapeHtml(formatViDate(d.date).slice(0, 5))}</div></th>`).join("")}
                  </tr>
                </thead>
                <tbody>
                  <tr class="school-session-head"><td colspan="${colSpanAll}">Buổi sáng (Tiết 1–5)</td></tr>
                  ${morningPeriods.map(renderTableRow).join("")}
                  ${afternoonPeriods.length ? `<tr class="school-session-head"><td colspan="${colSpanAll}">Buổi chiều (Tiết 6+)</td></tr>${afternoonPeriods.map(renderTableRow).join("")}` : ""}
                </tbody>
              </table>
            </div>
          </div>

          <div class="card">
            <div class="section-head">
              <h3 class="sec-title">Lịch học thêm trong tuần (${extraList.length} buổi)</h3>
              ${isAdmin ? `<button type="button" class="btn-ghost" data-action="new-extra">+ Thêm học thêm</button>` : ""}
            </div>
            ${extraGrouped.length ? `
              <div class="stack-gap" style="gap:8px;">
                ${extraGrouped.map((grp) => `
                  <div class="ocr-day-card">
                    <div class="sub-label" style="margin:0 0 6px 0;">${escapeHtml(grp.wName)} (${grp.items.length})</div>
                    <div style="display:flex;flex-direction:column;gap:5px;">
                      ${grp.items.map((ex) => {
                        const sm = getSubjectMeta(ex.subject);
                        const stu = students.find((s) => s.id === ex.student_id) || {};
                        const enabled = ex.enabled !== false;
                        return `
                          <div class="ocr-row-btn ${enabled ? "" : "is-disabled"}" style="border-left:3px solid ${sm.color};cursor:default;">
                            <div style="display:flex;align-items:center;gap:8px;min-width:0;flex:1;">
                              <span class="ev-icon" style="width:26px;height:26px;color:${sm.color};background:${sm.bg};">${lucideIcon(sm.lucide, 14)}</span>
                              <div style="text-align:left;min-width:0;">
                                <strong>${escapeHtml(ex.subject)}</strong>${this._schoolStudentId === "all" && stu.name ? ` <span class="muted-text">(${escapeHtml(stu.name)})</span>` : ""}
                                <div class="muted-text" style="margin:0;">${ex.start_time || "??"}–${ex.end_time || "??"}${ex.teacher ? ` · GV: ${escapeHtml(ex.teacher)}` : ""}${ex.address ? ` · ${escapeHtml(ex.address)}` : ""}</div>
                              </div>
                            </div>
                            ${isAdmin ? `<div class="ev-actions" style="flex-shrink:0;"><button type="button" class="btn-ghost" data-action="edit-extra" data-scope="series" data-id="${escapeHtml(ex.id)}">Sửa</button><button type="button" class="btn-ghost danger-text" data-action="delete-extra" data-scope="series" data-id="${escapeHtml(ex.id)}">✕</button></div>` : ""}
                          </div>`;
                      }).join("")}
                    </div>
                  </div>
                `).join("")}
              </div>
            ` : `<div class="empty-card">Chưa có lịch học thêm định kỳ nào.</div>`}
          </div>
        ` : this._schoolMode === "day" ? `
          <div class="card">
            <div class="section-head">
              <h3 class="sec-title">${escapeHtml(days[0]?.weekday_name || "")} · ${escapeHtml(formatViDate(days[0]?.date || this._schoolDate))}</h3>
            </div>
            <div class="event-list-wrap">
              ${(days[0]?.classes || []).length ? days[0].classes.map(renderCompactClassRow).join("") : `<div class="empty-card">Không có tiết học trong ngày này.</div>`}
            </div>
          </div>
        ` : `
          <div class="card">
            <div class="section-head"><h3 class="sec-title">Lịch học trong tháng (${days.filter((d) => (d.classes || []).length).length} ngày có tiết)</h3></div>
            <div class="event-list-wrap">
              ${days.filter((d) => (d.classes || []).length).map((d) => `
                <div class="info-box">
                  <div class="section-head" style="margin-bottom:4px;">
                    <strong>${escapeHtml(d.weekday_name)} · ${escapeHtml(formatViDate(d.date))}</strong>
                    <span class="pill pill-pending">${d.classes.length} tiết</span>
                  </div>
                  <div class="muted-text" style="margin:0;">${d.classes.map((c) => `T${c.period}: ${escapeHtml(c.subject)}${this._schoolStudentId === "all" ? ` (${escapeHtml(c.student_name)})` : ""}`).join(" · ")}</div>
                </div>
              `).join("") || `<div class="empty-card">Tháng này chưa có lịch học nào.</div>`}
            </div>
          </div>
        `}

        ${(sd.exceptions || []).length ? `
          <div class="card">
            <div class="section-head"><h3 class="sec-title">Ngày nghỉ / Tiết nghỉ (${sd.exceptions.length})</h3></div>
            <div class="event-list-wrap">
              ${sd.exceptions.map((ex) => `
                <div class="ov-event-row">
                  <div class="ov-event-mid">
                    <div class="ev-title">${escapeHtml(formatViDate(ex.date))} · ${escapeHtml(ex.reason)}</div>
                    <div class="muted-text">${escapeHtml(ex.scope === "day" ? "Cả ngày" : ex.scope === "morning" ? "Buổi sáng" : ex.scope === "afternoon" ? "Buổi chiều" : `Tiết ${ex.period}`)} · ${escapeHtml(ex.student_id === "all" ? "Tất cả học sinh" : (students.find((s) => s.id === ex.student_id)?.name || ex.student_id))}</div>
                  </div>
                  ${isAdmin ? `<button type="button" class="btn-ghost danger-text" data-action="delete-school-exc" data-id="${escapeHtml(ex.id)}">Xóa</button>` : ""}
                </div>
              `).join("")}
            </div>
          </div>
        ` : ""}
        `}
      </div>
    `;
  }

  _renderSchoolDetailModal() {
    const c = this._inspectingSchool;
    if (!c) return "";
    const sm = getSubjectMeta(c.subject);
    const isAdmin = this._hasAdminAccess();
    const weekdayNames = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"];
    return `
      <div class="modal-backdrop" data-action="close-school-detail">
        <div class="modal-sheet card smart-modal" style="max-width:420px;">
          <div class="modal-head">
            <div style="display:flex;align-items:center;gap:8px;">
              <span class="ev-icon" style="color:${sm.color};background:${sm.bg};">${lucideIcon(sm.lucide, 18)}</span>
              <h2 style="margin:0;font-size:1.02rem;">${escapeHtml(c.subject)}</h2>
            </div>
            <button type="button" class="icon-btn" data-action="close-school-detail" aria-label="Đóng">✕</button>
          </div>
          <div class="smart-form" style="padding:12px 14px;">
            <div class="muted-text"><strong>Học sinh:</strong> ${escapeHtml(c.student_name || c.student_id)}</div>
            <div class="muted-text"><strong>Thời gian:</strong> ${escapeHtml(weekdayNames[Number(c.weekday)] || "")} · ${c.period > 5 ? `Chiều Tiết ${c.period - 5}` : `Sáng Tiết ${c.period}`}${c.start_time ? ` (${escapeHtml(c.start_time)}–${escapeHtml(c.end_time)})` : ""}</div>
            <div class="muted-text"><strong>Giáo viên:</strong> ${escapeHtml(c.teacher || "Chưa cập nhật")}</div>
            <div class="muted-text"><strong>Phòng học:</strong> ${escapeHtml(c.room || "Chưa cập nhật")}</div>
            ${c.cancelled ? `<div class="pill pill-warn">Nghỉ: ${escapeHtml(c.cancel_reason || "Nghỉ học")}</div>` : ""}
          </div>
          <div class="modal-footer" style="margin:0;">
            <button type="button" class="btn" data-action="close-school-detail">Đóng</button>
            ${isAdmin ? `<button type="button" class="btn danger-btn" data-action="delete-school" data-id="${escapeHtml(c.id)}">Xóa</button><button type="button" class="btn primary" data-action="edit-school" data-id="${escapeHtml(c.id)}">Sửa tiết</button>` : ""}
          </div>
        </div>
      </div>
    `;
  }

  _renderExtraClassesBody(sd, students, isAdmin) {
    const rawList = sd.extra_classes || [];
    const list = rawList.filter((ex) => this._schoolStudentId === "all" || ex.student_id === this._schoolStudentId);
    const weekdayNames = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"];
    const recLabels = { weekly: "Hằng tuần", biweekly: "2 tuần/lần", custom: "Tùy chỉnh" };
    return `
      <div class="ev-stats-grid">
        <div class="card ev-stat"><span class="ev-stat-val" style="color:#7C3AED;">${list.length}</span><span class="ev-stat-lbl">Lớp học thêm</span></div>
        <div class="card ev-stat"><span class="ev-stat-val" style="color:#059669;">${list.filter((e) => e.enabled !== false).length}</span><span class="ev-stat-lbl">Đang hoạt động</span></div>
      </div>
      <div class="stack-gap">
        ${list.length ? list.map((ex) => {
      const stu = students.find((s) => s.id === ex.student_id) || {};
      const col = stu.color || "#7C3AED";
      const recTxt = ex.recurrence === "custom" ? `Mỗi ${ex.interval_weeks || 1} tuần` : (recLabels[ex.recurrence] || "Hằng tuần");
      const enabled = ex.enabled !== false;
      const nextOcc = ex.next_date || ex.effective_from || "";
      return `
            <div class="ev-card card ${enabled ? "" : "is-disabled"}" style="border-left:4px solid ${escapeHtml(col)}">
              <div class="ev-card-main">
                <span class="ev-icon" style="color:#7C3AED;background:rgba(124,58,237,0.14)">${lucideIcon("book", 17)}</span>
                <div class="ev-card-body">
                  <div class="ev-card-top">
                    <div class="ev-title">${escapeHtml(ex.subject)}</div>
                    <span class="pill ${enabled ? "good" : "pill-warn"} countdown-pill">${enabled ? "Đang bật" : "Đã tắt"}</span>
                  </div>
                  <div class="muted-text">${escapeHtml(stu.name || ex.student_name || ex.student_id)} · ${escapeHtml(weekdayNames[Number(ex.weekday) % 7] || "")} (${escapeHtml(ex.start_time)}–${escapeHtml(ex.end_time)}) · ${escapeHtml(recTxt)}</div>
                  <div class="muted-text">${ex.teacher ? `GV: ${escapeHtml(ex.teacher)}` : "Chưa rõ GV"}${ex.address ? ` · Đ/c: ${escapeHtml(ex.address)}` : ""}</div>
                  ${ex.notes ? `<div class="muted-text" style="font-style:italic;">${escapeHtml(ex.notes)}</div>` : ""}
                </div>
              </div>
              ${isAdmin ? `
                <div class="ev-card-foot">
                  <button type="button" class="btn-ghost" data-action="edit-extra" data-scope="series" data-id="${escapeHtml(ex.id)}">${lucideIcon("edit", 13)} Sửa</button>
                  ${nextOcc ? `<button type="button" class="btn-ghost" data-action="edit-extra" data-scope="single" data-date="${escapeHtml(nextOcc)}" data-id="${escapeHtml(ex.id)}">Sửa buổi tới</button>` : ""}
                  <button type="button" class="btn-ghost" data-action="toggle-extra" data-id="${escapeHtml(ex.id)}" data-enabled="${enabled ? "0" : "1"}">${enabled ? "Tắt" : "Bật"}</button>
                  ${nextOcc ? `<button type="button" class="btn-ghost danger-text" data-action="delete-extra" data-scope="single" data-date="${escapeHtml(nextOcc)}" data-id="${escapeHtml(ex.id)}">Hủy buổi</button>` : ""}
                  <button type="button" class="btn-ghost danger-text" data-action="delete-extra" data-scope="series" data-id="${escapeHtml(ex.id)}">${lucideIcon("trash", 13)} Xóa</button>
                </div>
              ` : ""}
            </div>`;
    }).join("") : `<div class="card empty-card">Chưa có lịch học thêm định kỳ nào.</div>`}
      </div>
    `;
  }

  _renderExtraModal() {
    if (!this._showExtraModal) return "";
    const ex = this._editingExtra || {};
    const students = this._schoolData?.students || [];
    const isEdit = Boolean(ex.id);
    const scope = this._extraEditScope || "series";
    const occDate = this._extraOccDate || "";
    const todayIso = this._selectedIso || toIsoDate(new Date().getFullYear(), new Date().getMonth() + 1, new Date().getDate());

    return `
      <div class="modal-backdrop" data-action="close-extra-modal">
        <div class="modal-sheet card smart-modal">
          <div class="modal-head">
            <h2 style="margin:0;font-size:1.05rem;">${isEdit ? (scope === "single" ? `Sửa buổi học thêm (${formatViDate(occDate)})` : "Chỉnh sửa lịch học thêm") : "Thêm lịch học thêm định kỳ"}</h2>
            <button type="button" class="icon-btn" data-action="close-extra-modal" aria-label="Đóng">✕</button>
          </div>
          <form id="extra-crud-form" class="smart-form">
            <div class="form-row-2">
              <label>Học sinh *
                <select name="student_id" required>
                  ${students.map((st) => `<option value="${escapeHtml(st.id)}" ${(ex.student_id || (this._schoolStudentId !== "all" ? this._schoolStudentId : students[0]?.id)) === st.id ? "selected" : ""}>${escapeHtml(st.name)}${st.grade ? ` (${escapeHtml(st.grade)})` : ""}</option>`).join("")}
                </select>
              </label>
              <label>Môn học *
                <input type="text" name="subject" required value="${escapeHtml(ex.subject || "")}" placeholder="VD: Tiếng Anh IELTS" />
              </label>
            </div>
            <div class="form-row-2">
              <label>Giáo viên
                <input type="text" name="teacher" value="${escapeHtml(ex.teacher || "")}" placeholder="VD: Cô Thảo" />
              </label>
              <label>Địa chỉ học
                <input type="text" name="address" value="${escapeHtml(ex.address || "")}" placeholder="VD: 123 Nguyễn Trãi" />
              </label>
            </div>
            <div class="form-row-2">
              <label>Thứ trong tuần *
                <select name="weekday" required>
                  ${["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"].map((lbl, idx) => `<option value="${idx}" ${Number(ex.weekday ?? 0) === idx ? "selected" : ""}>${lbl}</option>`).join("")}
                </select>
              </label>
              <label>Chu kỳ lặp
                <select name="recurrence">
                  <option value="weekly" ${(ex.recurrence || "weekly") === "weekly" ? "selected" : ""}>Hằng tuần</option>
                  <option value="biweekly" ${ex.recurrence === "biweekly" ? "selected" : ""}>2 tuần / lần</option>
                  <option value="custom" ${ex.recurrence === "custom" ? "selected" : ""}>Tùy chỉnh số tuần</option>
                </select>
              </label>
            </div>
            <div class="form-row-2">
              <label>Giờ bắt đầu *
                <input type="time" name="start_time" required value="${escapeHtml(ex.start_time || "17:30")}" />
              </label>
              <label>Giờ kết thúc *
                <input type="time" name="end_time" required value="${escapeHtml(ex.end_time || "19:00")}" />
              </label>
            </div>
            <div class="form-row-2">
              <label>Hiệu lực từ *
                <input type="date" name="effective_from" required value="${escapeHtml(ex.effective_from || todayIso)}" />
              </label>
              <label>Đến ngày (tùy chọn)
                <input type="date" name="effective_to" value="${escapeHtml(ex.effective_to || "")}" />
              </label>
            </div>
            <div class="form-row-2">
              <label>Số tuần lặp (nếu tùy chỉnh)
                <input type="number" name="interval_weeks" min="1" max="12" value="${Number(ex.interval_weeks || 1)}" />
              </label>
              <label class="check-row" style="align-self:end;padding-bottom:6px;">
                <input type="checkbox" name="enabled" ${ex.enabled !== false ? "checked" : ""} /> Đang bật lịch này
              </label>
            </div>
            <label>Ghi chú
              <input type="text" name="notes" value="${escapeHtml(ex.notes || "")}" placeholder="Dụng cụ, phòng học..." />
            </label>
            <div class="modal-footer">
              <button type="button" class="btn" data-action="close-extra-modal">Hủy</button>
              <button type="submit" class="btn primary">Lưu lịch học thêm</button>
            </div>
          </form>

        </div>
      </div>
    `;
  }

  _renderSchoolModal() {
    if (!this._showSchoolModal) return "";
    const s = this._editingSchedule || {};
    const students = this._schoolData?.students || [];
    const curWeek = this._schoolData?.week_key || "";
    const isEdit = Boolean(s.id);
    const rows = isEdit ? [0] : Array.from({ length: this._schoolBatchRows || 1 }, (_, i) => i);

    return `
      <div class="modal-backdrop" data-action="close-school-modal">
        <div class="modal-sheet card smart-modal">
          <div class="modal-head">
            <h2 style="margin:0;font-size:1.05rem;">${isEdit ? "Chỉnh sửa tiết học" : "Thêm tiết học vào thời khóa biểu"}</h2>
            <button type="button" class="icon-btn" data-action="close-school-modal" aria-label="Đóng">✕</button>
          </div>
          <form id="school-crud-form" class="smart-form">
            <div class="form-row-2">
              <label>Học sinh *
                <select name="student_id" required>
                  ${students.map((st) => `<option value="${escapeHtml(st.id)}" ${(s.student_id || (this._schoolStudentId !== "all" ? this._schoolStudentId : students[0]?.id)) === st.id ? "selected" : ""}>${escapeHtml(st.name)}${st.grade ? ` (${escapeHtml(st.grade)})` : ""}</option>`).join("")}
                </select>
              </label>
              <label>Thứ *
                <select name="weekday" required>
                  ${["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"].map((lbl, idx) => `<option value="${idx}" ${Number(s.weekday ?? 0) === idx ? "selected" : ""}>${lbl}</option>`).join("")}
                </select>
              </label>
            </div>
            <label>Tuần áp dụng (ISO YYYY-Www) * <input type="text" name="week_key" value="${escapeHtml(s.week_key || curWeek)}" pattern="\\d{4}-W\\d{2}" required /></label>

            ${rows.map((idx) => `
              <div class="rem-box stack-gap" style="gap:8px;">
                ${!isEdit && rows.length > 1 ? `<div class="sub-label" style="margin:0;">Tiết #${idx + 1}</div>` : ""}
                <div class="form-row-2">
                  <label>Môn học * <input type="text" name="subject_${idx}" value="${escapeHtml(idx === 0 ? (s.subject || "") : "")}" placeholder="Ví dụ: Toán học" required maxlength="80" /></label>
                  <label>Tiết (1–12) * <input type="number" name="period_${idx}" min="1" max="12" value="${idx === 0 ? (s.period || 1) : Math.min(12, Number(s.period || 1) + idx)}" required /></label>
                </div>
                <div class="form-row-2">
                  <label>Giờ bắt đầu * <input type="time" name="start_time_${idx}" value="${escapeHtml(idx === 0 ? (s.start_time || "07:15") : "08:05")}" required /></label>
                  <label>Giờ kết thúc * <input type="time" name="end_time_${idx}" value="${escapeHtml(idx === 0 ? (s.end_time || "08:00") : "08:50")}" required /></label>
                </div>
                <div class="form-row-2">
                  <label>Giáo viên <input type="text" name="teacher_${idx}" value="${escapeHtml(idx === 0 ? (s.teacher || "") : "")}" placeholder="Tùy chọn" /></label>
                  <label>Phòng học <input type="text" name="room_${idx}" value="${escapeHtml(idx === 0 ? (s.room || "") : "")}" placeholder="Tùy chọn" /></label>
                </div>
              </div>
            `).join("")}

            ${!isEdit ? `<div><button type="button" class="btn-ghost" data-action="add-school-row">+ Thêm tiết khác trong ngày</button></div>` : ""}
            <label>Ghi chú <input type="text" name="notes" value="${escapeHtml(s.notes || "")}" placeholder="Ghi chú tùy chọn..." /></label>
            <div class="modal-footer">
              <button type="button" class="btn" data-action="close-school-modal">Hủy</button>
              <button type="submit" class="btn primary">Lưu lịch học</button>
            </div>
          </form>

        </div>
      </div>
    `;
  }

  _renderExceptionModal() {
    if (!this._showExceptionModal) return "";
    const students = this._schoolData?.students || [];
    return `
      <div class="modal-backdrop" data-action="close-exc-modal">
        <div class="modal-sheet card smart-modal" style="max-width:460px;">
          <div class="modal-head">
            <h2 style="margin:0;font-size:1.05rem;">Thêm ngày nghỉ / buổi nghỉ / tiết nghỉ</h2>
            <button type="button" class="icon-btn" data-action="close-exc-modal" aria-label="Đóng">✕</button>
          </div>
          <form id="school-exc-form" class="smart-form">
            <label>Áp dụng cho
              <select name="student_id">
                <option value="all">Tất cả học sinh</option>
                ${students.map((st) => `<option value="${escapeHtml(st.id)}">${escapeHtml(st.name)}</option>`).join("")}
              </select>
            </label>
            <div class="form-row-2">
              <label>Ngày nghỉ * <input type="date" name="date" value="${escapeHtml(this._schoolDate)}" required /></label>
              <label>Phạm vi *
                <select name="scope">
                  <option value="day">Nghỉ cả ngày</option>
                  <option value="morning">Nghỉ buổi sáng</option>
                  <option value="afternoon">Nghỉ buổi chiều</option>
                  <option value="period">Nghỉ 1 tiết cụ thể</option>
                </select>
              </label>
            </div>
            <label>Số tiết (nếu nghỉ theo tiết) <input type="number" name="period" min="1" max="12" placeholder="1–12" /></label>
            <label>Lý do <input type="text" name="reason" placeholder="Ví dụ: Nghỉ lễ / Họp phụ huynh" required /></label>
            <div class="modal-footer">
              <button type="button" class="btn" data-action="close-exc-modal">Hủy</button>
              <button type="submit" class="btn primary">Lưu ngày nghỉ</button>
            </div>
          </form>

        </div>
      </div>
    `;
  }

  _renderMemberModal() {
    if (!this._showMemberModal) return "";
    const m = this._editingMember || { role: "student", color: "#2563EB", enabled: true };
    const disc = this._settingsData?.discovered_targets || { media_players: [], notify_targets: [] };
    return `
      <div class="modal-backdrop" data-action="close-member-modal">
        <div class="modal-sheet card smart-modal" style="max-width:500px;">
          <div class="modal-head">
            <h2 style="margin:0;font-size:1.05rem;">${m.id ? "Cập nhật thành viên" : "Thêm thành viên gia đình"}</h2>
            <button type="button" class="icon-btn" data-action="close-member-modal" aria-label="Đóng">✕</button>
          </div>
          <form id="member-crud-form" class="smart-form">
            <div class="form-row-2">
              <label>Họ tên * <input type="text" name="name" value="${escapeHtml(m.name || "")}" required maxlength="60" /></label>
              <label>Vai trò
                <select name="role">
                  <option value="student" ${m.role === "student" ? "selected" : ""}>Học sinh</option>
                  <option value="parent" ${m.role === "parent" ? "selected" : ""}>Phụ huynh</option>
                  <option value="group" ${m.role === "group" ? "selected" : ""}>Nhóm chung</option>
                </select>
              </label>
            </div>
            <div class="form-row-2">
              <label>Lớp <input type="text" name="grade" value="${escapeHtml(m.grade || "")}" placeholder="Ví dụ: Lớp 1" /></label>
              <label>Trường học <input type="text" name="school" value="${escapeHtml(m.school || "")}" placeholder="Tên trường (tùy chọn)" /></label>
            </div>
            <div class="form-row-2">
              <label>Màu nhận diện <input type="color" name="color" value="${escapeHtml(m.color || "#2563EB")}" style="width:60px;padding:2px;" /></label>
              <label>Chữ viết tắt Avatar <input type="text" name="avatar" value="${escapeHtml(m.avatar || "")}" maxlength="4" placeholder="BT / TB" /></label>
            </div>
            <label>Loa phòng riêng (Entity Home Assistant thực tế)
              <select name="speaker_entity">
                <option value="">— Chưa cấu hình —</option>
                ${(disc.media_players || []).map((eid) => `<option value="${escapeHtml(eid)}" ${m.speaker_entity === eid ? "selected" : ""}>${escapeHtml(eid)}</option>`).join("")}
              </select>
            </label>
            <label>Thiết bị nhận thông báo (HA Notify thực tế)
              <select name="notify_target">
                <option value="">— Chưa cấu hình —</option>
                ${(disc.notify_targets || []).map((svc) => `<option value="${escapeHtml(svc)}" ${m.notify_target === svc ? "selected" : ""}>${escapeHtml(svc)}</option>`).join("")}
              </select>
            </label>
            <div class="form-row-2">
              <label>Telegram Chat ID <input type="text" name="telegram_chat_id" value="${escapeHtml(m.telegram_chat_id || "")}" placeholder="VD: -1001234567890" /></label>
              <label>Zalo Thread ID <input type="text" name="zalo_thread_id" value="${escapeHtml(m.zalo_thread_id || "")}" placeholder="ID người/nhóm Zalo" /></label>
            </div>
            <div class="section-grid">
              <label class="check-row"><input type="checkbox" name="pickup_dropoff_recipient" ${m.pickup_dropoff_recipient === true || (m.role === "parent" && m.pickup_dropoff_recipient !== false) ? "checked" : ""} /> Nhận nhắc đưa đón</label>
              <label class="check-row"><input type="checkbox" name="evening_study_enabled" ${m.evening_study_enabled !== false ? "checked" : ""} /> Nhắc học buổi tối</label>
              <label class="check-row"><input type="checkbox" name="bag_prep_enabled" ${m.bag_prep_enabled !== false ? "checked" : ""} /> Nhắc chuẩn bị sách vở</label>
            </div>
            <label>Khung giờ tiết học riêng (VD: 1=07:15-08:00, 2=08:05-08:50)
              <input type="text" name="period_slots" value="${escapeHtml(Object.entries(m.period_slots || {}).map(([k, v]) => `${k}=${v}`).join(", "))}" placeholder="1=07:15-08:00, 6=13:30-14:15" />
            </label>
            <label class="check-row"><input type="checkbox" name="enabled" ${m.enabled !== false ? "checked" : ""} /> Đang sử dụng</label>
            <div class="modal-footer">
              <button type="button" class="btn" data-action="close-member-modal">Hủy</button>
              <button type="submit" class="btn primary">Lưu thành viên</button>
            </div>
          </form>

        </div>
      </div>
    `;
  }

  _renderSettingsTab() {
    if (!this._hasAdminAccess()) {
      return `<div class="card"><div class="error-banner">Thao tác Quản trị, Migration và Backup/Restore chỉ dành cho quản trị viên (Admin).</div></div>`;
    }
    const s = this._settingsData;
    if (!s) {
      if (this._settingsLoading) {
        return this._renderStateCard({ state: "loading", title: "Đang tải cài đặt hệ thống..." });
      }
      if (this._error) {
        return this._renderStateCard({ state: "error", title: "Không tải được cài đặt hệ thống", detail: this._error, retryAction: "retry-load", retryLabel: "Thử lại" });
      }
      return this._renderStateCard({ state: "empty", title: "Chưa tải dữ liệu cài đặt", retryAction: "retry-load", retryLabel: "Tải cài đặt" });
    }

    const p = s.preferences || {};
    const ns = s.notification_settings || {};
    const qh = ns.quiet_hours || { enabled: true, start: "22:00", end: "07:00", allow_text: true };
    const ch = s.channel_status || {};
    const disc = s.discovered_targets || { notify_targets: [], media_players: [], tts_entities: [] };
    const members = s.family_members || this._eventsData?.members || [];
    const totalEvents = (this._eventsData?.events || []).length;
    const totalPendingRem = (this._remindersData?.today || []).length + (this._remindersData?.upcoming || []).length;
    const totalHist = (this._remindersData?.history || []).length;
    const mig = this._migrationPreview;
    const migRows = (mig?.items || []).map((it) => `
      <tr>
        <td><input type="checkbox" data-action="mig-select" data-eid="${escapeHtml(it.legacy_entry_id)}" ${this._selectedMigrationIds.has(it.legacy_entry_id) ? "checked" : ""} ${it.duplicate ? "disabled" : ""} /></td>
        <td>${escapeHtml(it.title)}</td>
        <td>${it.calendar_type === "lunar" ? "Âm lịch" : "Dương lịch"}</td>
        <td>${escapeHtml(it.date_display)}</td>
        <td>${(it.warnings || []).map((w) => `<span class="pill pill-warn">${escapeHtml(w)}</span>`).join(" ") || `<span class="pill good">Sẵn sàng</span>`}</td>
        <td>Đã tắt</td>
      </tr>`).join("");

    const tgBadge = ch.telegram_status === "ready"
      ? { text: `Sẵn sàng gửi (${ch.telegram_recipients_count || 1})`, cls: "good" }
      : ch.telegram_status === "no_recipients" || (ch.telegram_available && !ch.telegram_recipients_count)
        ? { text: "Chưa cấu hình người nhận", cls: "pill-warn" }
        : ch.telegram_available
          ? { text: "Đã kết nối", cls: "good" }
          : { text: "Lỗi kết nối", cls: "bad" };
    const zaloBadge = ch.zalo_status === "ready"
      ? { text: `Sẵn sàng gửi (${ch.zalo_recipients_count || 1})`, cls: "good" }
      : ch.zalo_status === "connected_no_recipients" || ch.zalo_login_state === "on"
        ? { text: "Đã kết nối · Chưa cấu hình người nhận", cls: "pill-warn" }
        : ch.zalo_login_state === "unknown" || !ch.zalo_login_state
          ? { text: "Chưa hỗ trợ / Chưa xác minh", cls: "pill-warn" }
          : { text: "Lỗi kết nối", cls: "bad" };

    return `
      <div class="stack-gap">
        <details class="detail-group card" open>
          <summary class="group-summary">Gia đình & Thành viên (${members.length})</summary>
          <div class="group-body stack-gap" style="gap:8px;">
            <div class="section-head" style="margin-bottom:0;">
              <span class="muted-text" style="margin:0;">Loa & thiết bị đọc trực tiếp từ entity Home Assistant thực tế.</span>
              <button type="button" class="btn primary btn-compact" data-action="new-member">+ Thêm thành viên</button>
            </div>
            <div class="admin-member-grid">
              ${members.map((m) => {
      const dMap = (s.device_status_map || {})[m.id] || {};
      const spkSt = m.enabled === false ? "disabled" : (dMap.speaker_status || (m.speaker_entity ? "unavailable" : "unconfigured"));
      const ntfSt = m.enabled === false ? "disabled" : (dMap.notify_status || (m.notify_target ? "unavailable" : "unconfigured"));
      const tgSt = m.enabled === false ? "disabled" : (dMap.telegram_status || (m.telegram_chat_id ? "unavailable" : "unconfigured"));
      const zlSt = m.enabled === false ? "disabled" : (dMap.zalo_status || (m.zalo_thread_id ? "unavailable" : "unconfigured"));
      const stBadge = (st) => st === "ready"
        ? `<span class="pill good">Sẵn sàng</span>`
        : st === "disabled"
          ? `<span class="pill pill-pending">Đã tắt</span>`
          : st === "unavailable"
            ? `<span class="pill bad">Offline</span>`
            : `<span class="pill pill-warn">Chưa chọn thiết bị</span>`;
      return `
                  <div class="info-box ${m.enabled === false ? "is-disabled" : ""}">
                    <div class="section-head" style="margin-bottom:4px;">
                      <div style="display:flex;align-items:center;gap:6px;">
                        <span class="avatar-circle" style="width:26px;height:26px;font-size:0.72rem;background:${escapeHtml(m.color || "#2563EB")}22;color:${escapeHtml(m.color || "#2563EB")};">${escapeHtml(m.avatar || m.name.slice(0, 2).toUpperCase())}</span>
                        <strong>${escapeHtml(m.name)}</strong>
                      </div>
                      <button type="button" class="btn-ghost" data-action="edit-member" data-id="${escapeHtml(m.id)}">Sửa</button>
                    </div>
                    <div class="muted-text" style="margin:0 0 4px 0;">${escapeHtml([m.grade, m.school].filter(Boolean).join(" · ") || (m.role === "parent" ? "Phụ huynh" : "Nhóm gia đình"))}</div>
                    <div class="muted-text" style="margin:2px 0;">Loa TTS: ${escapeHtml(m.speaker_entity || "Chưa gán")} ${stBadge(spkSt)}</div>
                    <div class="muted-text" style="margin:2px 0;">HA App: ${escapeHtml(m.notify_target || "Chưa gán")} ${stBadge(ntfSt)}</div>
                    <div class="muted-text" style="margin:2px 0;">Telegram: ${escapeHtml(m.telegram_chat_id || "Chưa gán")} ${stBadge(tgSt)}</div>
                    <div class="muted-text" style="margin:2px 0;">Zalo: ${escapeHtml(m.zalo_thread_id || "Chưa gán")} ${stBadge(zlSt)}</div>
                    <div class="ev-card-meta" style="margin-top:4px;">
                      <span class="mini-tag">Đưa đón: ${m.pickup_dropoff_recipient ? "Nhận" : "Không"}</span>
                      ${m.role === "student" ? `<span class="mini-tag">Học tối: ${m.evening_study_enabled !== false ? "Bật" : "Tắt"}</span><span class="mini-tag">Sách vở: ${m.bag_prep_enabled !== false ? "Bật" : "Tắt"}</span>` : ""}
                    </div>
                  </div>
                `;
    }).join("")}
            </div>
          </div>
        </details>

        <form id="settings-form" class="stack-gap">
          <details class="detail-group card" open>
            <summary class="group-summary">Thông báo & Kênh kết nối</summary>
            <div class="group-body stack-gap" style="gap:10px;">
              <div class="kpi-row">
                <span class="pill ${ch.ha_notify_available ? "good" : "pill-warn"}">HA Notify: ${ch.ha_notify_available ? "Đã kết nối" : "Chưa cấu hình"}</span>
                <span class="pill ${ch.tts_service_available ? "good" : "pill-warn"}">Loa TTS: ${ch.tts_service_available ? "Đã kết nối" : "Chưa cấu hình"}</span>
                <span class="pill ${tgBadge.cls}">Telegram: ${tgBadge.text}</span>
                <span class="pill ${zaloBadge.cls}">Zalo: ${zaloBadge.text}</span>
              </div>
              ${(ch.speakers || []).length ? `<div class="muted-text">Loa đang chọn: ${ch.speakers.map((sp) => `${escapeHtml(sp.entity_id)} (${sp.online ? "Online" : "Offline"})`).join(" · ")}</div>` : ""}
              <div class="section-grid">
                <label class="check-row"><input type="checkbox" name="qh_enabled" ${qh.enabled ? "checked" : ""} /> Bật Quiet Hours (tắt loa đêm)</label>
                <label>Từ giờ <input type="time" name="qh_start" value="${escapeHtml(qh.start || "22:00")}" /></label>
                <label>Đến giờ <input type="time" name="qh_end" value="${escapeHtml(qh.end || "07:00")}" /></label>
                <label class="check-row"><input type="checkbox" name="qh_allow_text" ${qh.allow_text !== false ? "checked" : ""} /> Gửi tin nhắn chữ trong Quiet Hours</label>
                <label class="check-row"><input type="checkbox" name="fallback_offline" ${ns.fallback_on_speaker_offline !== false ? "checked" : ""} /> Fallback sang Notify khi loa offline</label>
              </div>
              <div class="section-grid">
                <label>HA Notify mặc định <input type="text" name="notify_targets" value="${escapeHtml((ns.default_notify_targets || []).join(", "))}" placeholder="${escapeHtml((disc.notify_targets || []).slice(0, 3).join(", "))}" /></label>
                <label>Entity TTS <input type="text" name="tts_entity" value="${escapeHtml(ns.default_tts_entity || "tts.wyoming_vietnamese")}" /></label>
                <label>Loa mặc định <input type="text" name="media_players" value="${escapeHtml((ns.default_media_players || []).join(", "))}" placeholder="${escapeHtml((disc.media_players || []).slice(0, 3).join(", "))}" /></label>
                <label>Telegram Chat IDs <input type="text" name="telegram_ids" value="${escapeHtml((ns.default_telegram_chat_ids || []).join(", "))}" /></label>
                <label>Zalo Thread IDs <input type="text" name="zalo_ids" value="${escapeHtml((ns.default_zalo_thread_ids || []).join(", "))}" /></label>
              </div>
              <div><button type="submit" class="btn primary">Lưu cấu hình</button></div>
            </div>
          </details>

        <details class="detail-group card">
            <summary class="group-summary">Giao diện & Quy tắc lịch</summary>
            <div class="group-body stack-gap" style="gap:10px;">
              <div class="section-head" style="margin-bottom:0;">
                <span class="sub-label" style="margin:0;">Chế độ hiển thị</span>
                <div class="segmented" role="tablist">
                  <button type="button" class="seg-btn ${this._themeOverride === "light" ? "active" : ""}" data-action="set-theme-override" data-theme="light">Sáng</button>
                  <button type="button" class="seg-btn ${this._themeOverride === "dark" ? "active" : ""}" data-action="set-theme-override" data-theme="dark">Tối</button>
                  <button type="button" class="seg-btn ${this._themeOverride === "auto" ? "active" : ""}" data-action="set-theme-override" data-theme="auto">Theo hệ thống</button>
                </div>
              </div>
              <div class="info-box">Định dạng ngày: <strong>DD/MM/YYYY</strong> · Múi giờ: <strong>Việt Nam (UTC+7 / Asia/Bangkok)</strong></div>
              <div class="section-grid">
                <label>Ngày 30 tháng thiếu
                  <select name="lunar_day_30_policy">
                    <option value="move_to_29" ${p.lunar_day_30_policy === "move_to_29" ? "selected" : ""}>Chuyển sang ngày 29</option>
                    <option value="skip" ${p.lunar_day_30_policy === "skip" ? "selected" : ""}>Bỏ qua năm thiếu</option>
                  </select>
                </label>
                <label>Tháng nhuận âm lịch
                  <select name="lunar_leap_month_policy">
                    <option value="regular_month_only" ${p.lunar_leap_month_policy === "regular_month_only" ? "selected" : ""}>Chỉ tháng thường</option>
                    <option value="leap_only" ${p.lunar_leap_month_policy === "leap_only" ? "selected" : ""}>Chỉ tháng nhuận</option>
                    <option value="both" ${p.lunar_leap_month_policy === "both" ? "selected" : ""}>Nhắc cả 2 tháng</option>
                  </select>
                </label>
                <label>Ngày 29/02 năm thường
                  <select name="feb_29_policy">
                    <option value="move_to_mar_01" ${p.feb_29_policy === "move_to_mar_01" ? "selected" : ""}>Chuyển sang 01/03</option>
                    <option value="move_to_feb_28" ${p.feb_29_policy === "move_to_feb_28" ? "selected" : ""}>Chuyển sang 28/02</option>
                    <option value="skip" ${p.feb_29_policy === "skip" ? "selected" : ""}>Bỏ qua</option>
                  </select>
                </label>
              </div>
              <div><button type="submit" class="btn primary">Lưu quy tắc lịch</button></div>
            </div>
          </details>
        </form>

        ${(() => {
        const sr = s.study_reminder_settings || {};
        const pd = sr.pickup_dropoff || {};
        const pdCh = pd.channels || {};
        const ev = sr.evening_study || {};
        const slots = Array.isArray(ev.slots) && ev.slots.length ? ev.slots : [
          { id: "prep_1900", time: "19:00", label: "Chuẩn bị bài", enabled: true },
          { id: "review_1910", time: "19:10", label: "Ôn bài", enabled: true },
          { id: "homework_1920", time: "19:20", label: "Làm bài tập", enabled: true },
          { id: "extra_1930", time: "19:30", label: "Kiểm tra bài ngày mai", enabled: true },
        ];
        const bag = sr.bag_prep || {};
        const ttsOpts = (disc.tts_entities && disc.tts_entities.length ? disc.tts_entities : [ev.tts_entity || "tts.wyoming_vietnamese"]);
        const studentsOnly = members.filter((m) => m.role === "student");
        return `
          <form id="pickup-dropoff-form" class="stack-gap">
            <details class="detail-group card">
              <summary class="group-summary">Nhắc đưa đón học thêm (V0.3.3) · ${pd.enabled ? "Đang bật" : "Đang tắt"}</summary>
              <div class="group-body stack-gap" style="gap:10px;">
                <div class="muted-text" style="margin:0;">Tự động nhắc trước giờ bắt đầu và trước giờ tan học thêm. Mặc định tắt trên production.</div>
                <div class="section-grid">
                  <label class="check-row"><input type="checkbox" name="pd_enabled" ${pd.enabled ? "checked" : ""} /> Bật nhắc đưa đón tự động</label>
                  <label class="check-row"><input type="checkbox" name="pd_dropoff" ${pd.dropoff_enabled !== false ? "checked" : ""} /> Nhắc đưa đi học</label>
                  <label class="check-row"><input type="checkbox" name="pd_pickup" ${pd.pickup_enabled !== false ? "checked" : ""} /> Nhắc đi đón tan học</label>
                  <label>Nhắc trước (phút) <input type="number" name="pd_minutes" min="5" max="120" value="${Number(pd.minutes_before ?? 20)}" /></label>
                </div>
                <label>Người nhận (HA Notify, cách nhau bởi dấu phẩy)
                  <input type="text" name="pd_targets" value="${escapeHtml((pd.notify_targets || []).join(", "))}" placeholder="${escapeHtml((disc.notify_targets || []).slice(0, 3).join(", "))}" />
                </label>
                <div class="section-grid">
                  <label class="check-row"><input type="checkbox" name="pd_ch_ha" ${pdCh.ha_notify !== false ? "checked" : ""} /> Kênh HA Notify</label>
                  <label class="check-row"><input type="checkbox" name="pd_ch_tg" ${pdCh.telegram ? "checked" : ""} /> Kênh Telegram</label>
                  <label class="check-row"><input type="checkbox" name="pd_ch_zl" ${pdCh.zalo ? "checked" : ""} /> Kênh Zalo</label>
                </div>
                <div><button type="submit" class="btn primary">Lưu nhắc đưa đón</button></div>
              </div>
            </details>
          </form>

          <form id="study-rem-form" class="stack-gap">
            <details class="detail-group card">
              <summary class="group-summary">Nhắc học tập, Sách vở & Loa từng phòng (V0.3.4 / V0.3.5) · ${ev.enabled || bag.enabled ? "Đang bật" : "Đang tắt"}</summary>
              <div class="group-body stack-gap" style="gap:10px;">
                <div class="muted-text" style="margin:0;">Dùng template tiếng Việt cục bộ (0 AI) theo lịch ngày mai. Chỉ phát vào loa riêng từng phòng, <strong>không</strong> phát sang loa chung nếu loa phòng offline.</div>
                <div class="section-grid">
                  <label class="check-row"><input type="checkbox" name="ev_enabled" ${ev.enabled ? "checked" : ""} /> Bật nhắc buổi tối (19:00–19:30)</label>
                  <label>TTS Entity buổi tối
                    <select name="ev_tts">
                      ${ttsOpts.map((t) => `<option value="${escapeHtml(t)}" ${(ev.tts_entity || "tts.wyoming_vietnamese") === t ? "selected" : ""}>${escapeHtml(t)}</option>`).join("")}
                    </select>
                  </label>
                </div>
                <div class="section-grid">
                  ${slots.map((sl, idx) => `
                    <div class="info-box" style="display:flex;align-items:center;gap:8px;justify-content:space-between;">
                      <label class="check-row" style="margin:0;"><input type="checkbox" name="slot_en_${idx}" ${sl.enabled !== false ? "checked" : ""} /> <span>${escapeHtml(sl.label)}</span></label>
                      <input type="time" name="slot_time_${idx}" value="${escapeHtml(sl.time || "19:00")}" style="width:108px;" />
                      <input type="hidden" name="slot_id_${idx}" value="${escapeHtml(sl.id || `slot_${idx}`)}" />
                      <input type="hidden" name="slot_lbl_${idx}" value="${escapeHtml(sl.label || "")}" />
                    </div>
                  `).join("")}
                </div>
                <div class="section-grid">
                  <label class="check-row"><input type="checkbox" name="bag_enabled" ${bag.enabled ? "checked" : ""} /> Bật nhắc chuẩn bị sách vở</label>
                  <label>Giờ nhắc sách vở <input type="time" name="bag_time" value="${escapeHtml(bag.time || "21:00")}" /></label>
                  <label>TTS Entity sách vở
                    <select name="bag_tts">
                      ${ttsOpts.map((t) => `<option value="${escapeHtml(t)}" ${(bag.tts_entity || "tts.wyoming_vietnamese") === t ? "selected" : ""}>${escapeHtml(t)}</option>`).join("")}
                    </select>
                  </label>
                </div>
                <div class="info-box">
                  <strong>Định tuyến loa riêng từng phòng (Strict Room Routing):</strong>
                  ${studentsOnly.map((st) => {
          const dMap = (s.device_status_map || {})[st.id] || {};
          const spkSt = dMap.speaker_status || (st.speaker_entity ? "unavailable" : "unconfigured");
          const lbl = spkSt === "ready" ? "Sẵn sàng" : spkSt === "unavailable" ? "Không khả dụng" : "Chưa cấu hình";
          return `<div class="muted-text" style="margin:2px 0;">• ${escapeHtml(st.name)}: <code>${escapeHtml(st.speaker_entity || "Chưa gán")}</code> (${lbl})</div>`;
        }).join("")}
                </div>
                <input type="hidden" name="slot_count" value="${slots.length}" />
                <div><button type="submit" class="btn primary">Lưu nhắc học tập</button></div>
              </div>
            </details>
          </form>
        `;
      })()}

        <details class="detail-group card">
          <summary class="group-summary">Dữ liệu, Migration & Sao lưu</summary>
          <div class="group-body stack-gap" style="gap:10px;">
            <div class="kpi-row">
              <span class="pill pill-pending">Sự kiện: ${totalEvents}</span>
              <span class="pill pill-warn">Nhắc chờ gửi: ${totalPendingRem}</span>
              <span class="pill good">Lịch sử gửi: ${totalHist}</span>
              <span class="pill pill-pending">Tiết học: ${s.school_stats?.total_schedules ?? 0}</span>
              <span class="pill pill-pending">Học thêm: ${s.school_stats?.total_extra_classes ?? 0}</span>
              <span class="pill pill-warn">Ngày nghỉ: ${s.school_stats?.total_exceptions ?? 0}</span>
            </div>
            <div class="info-box">
              <div class="section-head" style="margin-bottom:6px;">
                <strong>Migration Read-Only từ am_lich_viet_nam</strong>
                <div class="ev-actions">
                  <button type="button" class="btn btn-compact" data-action="preview-mig">Quét xem trước</button>
                  ${mig ? `<button type="button" class="btn primary btn-compact" data-action="apply-mig">Import đã chọn</button><button type="button" class="btn danger-btn btn-compact" data-action="rollback-mig">Rollback</button>` : ""}
                </div>
              </div>
              ${mig ? `<div style="overflow-x:auto;">
                ${mig.legacy_automation_active ? `<div class="demo-banner">Automation cũ đang bật → sự kiện import mặc định tắt nhắc để tránh trùng.</div>` : ""}
                <table class="mig-table">
                  <thead><tr><th>Chọn</th><th>Tên sự kiện</th><th>Lịch</th><th>Ngày gốc</th><th>Cảnh báo</th><th>Nhắc</th></tr></thead>
                  <tbody>${migRows || `<tr><td colspan="6">Không tìm thấy entry nguồn.</td></tr>`}</tbody>
                </table>
              </div>` : `<div class="muted-text">Giữ nguyên integration cũ và 10 sự kiện gia đình, không tự bật thông báo.</div>`}
            </div>
            <div class="ev-actions">
              <button type="button" class="btn primary" data-action="export-backup">Xuất JSON Backup (SHA256)</button>
              ${this._confirmRestoreBackup
        ? `<button type="button" class="btn danger-btn" data-action="confirm-restore-backup">Xác nhận khôi phục</button>
                   <button type="button" class="btn-ghost" data-action="cancel-restore-backup">Hủy</button>`
        : `<button type="button" class="btn" data-action="restore-backup">Khôi phục từ JSON</button>`}
            </div>
            <textarea id="backup-json-area" rows="4" placeholder="Dán chuỗi JSON backup (có sha256) tại đây...">${escapeHtml(this._backupJson)}</textarea>
          </div>
        </details>

        <details class="detail-group card">
          <summary class="group-summary">AI Home &amp; Native Entities (${(s.native_entities || []).length})</summary>
          <div class="group-body stack-gap" style="gap:10px;">
            ${(() => {
              const aiHome = s.ai_home_status || {};
              const connected = aiHome.connected_agents || [];
              const convAgents = aiHome.conversation_agents || [];
              const nativeEnts = s.native_entities || [];
              const dr = this._dryRunResult;
              return `
                <div class="kpi-row">
                  <span class="pill ${aiHome.llm_api_registered !== false ? "good" : "pill-warn"}">LLM API: ${escapeHtml(aiHome.llm_api_id || "ha_family_ai_llm_api")}</span>
                  <span class="pill ${aiHome.ask_service_ready ? "good" : "pill-warn"}">ask_family_ai: ${aiHome.ask_service_ready ? "Sẵn sàng" : "Chưa sẵn sàng"}</span>
                  <span class="pill ${connected.length ? "good" : "pill-pending"}">Agent liên kết: ${connected.length ? escapeHtml(connected.join(", ")) : `${convAgents.length} agent`}</span>
                </div>
                <div class="info-box">
                  <div class="section-head" style="margin-bottom:6px;">
                    <strong>Kiểm thử thông báo an toàn (Dry-Run)</strong>
                    <button type="button" class="btn btn-compact" data-action="run-dry-run">Chạy Dry-Run 48h</button>
                  </div>
                  <div class="muted-text" style="margin:0;">Mô phỏng lịch nhắc sắp tới trong 48 giờ mà <strong>không</strong> phát loa hay gửi tin nhắn thật.</div>
                  ${dr ? `<div class="rule-note" style="margin-top:6px;">
                    <div><strong>${escapeHtml(dr.summary_reason || `Kết quả mô phỏng: ${Number(dr.count || 0)} mục chờ gửi.`)}</strong></div>
                    <div class="kpi-row" style="margin-top:4px;">
                      <span class="pill good">Đủ điều kiện: ${Number(dr.eligible_count ?? dr.count ?? 0)}</span>
                      <span class="pill pill-pending">Dự kiến: ${Number(dr.planned_count ?? 0)}</span>
                      <span class="pill pill-warn">Đang tắt: ${Number(dr.disabled_count ?? 0)}</span>
                      <span class="pill pill-warn">Thiếu thiết bị: ${Number(dr.missing_target_count ?? 0)}</span>
                      <span class="pill bad">Thiếu giờ: ${Number(dr.missing_time_count ?? 0)}</span>
                    </div>
                    ${(dr.diagnostics || []).length ? `<div style="margin-top:6px;max-height:140px;overflow:auto;display:grid;gap:4px;">
                      ${dr.diagnostics.slice(0, 8).map((dg) => `<div style="display:flex;justify-content:space-between;gap:8px;font-size:0.76rem;"><span>${escapeHtml(dg.title || dg.category)} · ${escapeHtml(String(dg.scheduled_at || "").slice(11, 16) || String(dg.scheduled_at || ""))}</span><span class="muted-text" style="margin:0;">${escapeHtml(dg.reason || dg.status)}</span></div>`).join("")}
                    </div>` : ""}
                  </div>` : ""}
                </div>
                <div class="info-box">
                  <strong>Native Entities (${nativeEnts.length})</strong>
                  ${nativeEnts.length ? `<div style="max-height:170px;overflow:auto;margin-top:6px;display:grid;gap:4px;">
                    ${nativeEnts.map((ne) => `<div style="display:flex;justify-content:space-between;gap:8px;font-size:0.78rem;"><code>${escapeHtml(ne.entity_id)}</code><span class="pill pill-pending">${escapeHtml(ne.state)}</span></div>`).join("")}
                  </div>` : `<div class="muted-text">Chưa có danh sách entity (chỉ hiển thị khi chạy trên Home Assistant).</div>`}
                </div>
              `;
            })()}
          </div>
        </details>

        <details class="detail-group card">
          <summary class="group-summary">Hệ thống & Nhật ký</summary>
          <div class="group-body stack-gap" style="gap:6px;">
            <div class="info-box">
              <div><strong>Phiên bản integration:</strong> V2.0.0</div>
              <div><strong>Trạng thái Scheduler:</strong> Hoạt động cục bộ (${totalPendingRem} nhắc việc đang xếp lịch)</div>
              <div><strong>Trạng thái API:</strong> WebSocket đã kết nối</div>
              <div><strong>Lỗi gửi gần nhất:</strong> ${(this._remindersData?.failed_alerts || []).length ? `${this._remindersData.failed_alerts.length} lỗi` : "0 lỗi"}</div>
            </div>
          </div>
        </details>
      </div>
    `;
  }

  _renderEventModal() {
    const d = this._eventDraft || this._initEventDraft(this._editingEvent || {});
    const members = this._eventsData?.members || [];
    const selectedMembers = new Set(d.family_members || ["family_all"]);
    const selectedOffsets = new Set(d.offsets_days || [7, 1, 0]);
    const notifSettings = this._settingsData?.notification_settings || {};
    const speakers = (notifSettings.default_media_players || []).join(", ");
    const chStat = this._settingsData?.channel_status || null;
    const hasTelegram = Boolean((notifSettings.default_telegram_chat_ids || []).length || (chStat?.telegram_recipients_count || 0) > 0);
    const hasZalo = Boolean((notifSettings.default_zalo_thread_ids || []).length || (chStat?.zalo_recipients_count || 0) > 0);
    const ttsDisabled = Boolean(chStat && !chStat.tts_service_available);
    const tgDisabled = Boolean(chStat && (!chStat.telegram_available || !hasTelegram));
    const zaloDisabled = Boolean(chStat && (chStat.zalo_login_state !== "on" || !hasZalo));
    const zaloLbl = chStat?.zalo_login_state === "on" && !hasZalo ? " (Thiếu người nhận)" : zaloDisabled ? " (Chưa kết nối)" : "";
    const tgLbl = chStat?.telegram_available && !hasTelegram ? " (Thiếu người nhận)" : tgDisabled ? " (Chưa cấu hình)" : "";
    const showTextTime = Boolean(d.ch_ha || (d.ch_telegram && !tgDisabled) || (d.ch_zalo && !zaloDisabled));
    const isMultiDay = Boolean(d.multi_day || (d.end_date && d.end_date !== d.start_date));
    const isReminderMode = this._eventModalMode === "reminder";
    const meta = EVENT_TYPE_META[d.category] || EVENT_TYPE_META.nhac_viec;

    return `
      <div class="modal-backdrop" data-action="close-event-modal">
        <div class="modal-sheet card smart-modal">
          <div class="modal-head">
            <div style="display:flex;align-items:center;gap:8px;">
              <span class="ev-icon" style="color:${escapeHtml(d.color || meta.color)};background:${meta.bg}">${lucideIcon(isReminderMode ? "bell" : meta.lucide, 18)}</span>
              <h2 style="margin:0;font-size:1.05rem;">${isReminderMode ? (d.id ? "Chỉnh sửa nhắc việc" : "Thêm nhắc việc mới") : (d.id ? "Chỉnh sửa sự kiện" : "Thêm sự kiện mới")}</h2>
            </div>
            <button type="button" class="icon-btn" data-action="close-event-modal" aria-label="Đóng">✕</button>
          </div>
          <form id="event-crud-form" class="smart-form">
            ${isReminderMode ? `
              <input type="hidden" name="category" value="nhac_viec" />
              <label>Tên nhắc việc * <input type="text" name="title" value="${escapeHtml(d.title)}" placeholder="Ví dụ: Đóng tiền học / Chuẩn bị bài" required maxlength="120" /></label>
            ` : `
              <div class="form-row-2">
                <label>Loại sự kiện *
                  <select name="category" id="ev-cat-sel">
                    ${Object.entries(EVENT_TYPE_META).map(([k, m]) => `<option value="${k}" ${d.category === k ? "selected" : ""}>${escapeHtml(m.label)}</option>`).join("")}
                  </select>
                </label>
                <label>Tên sự kiện * <input type="text" name="title" value="${escapeHtml(d.title)}" placeholder="Ví dụ: Sinh nhật thành viên" required maxlength="120" /></label>
              </div>
            `}

            <div class="form-block">
              <span class="sub-label">Thành viên liên quan</span>
              <div class="chips">${members.map((m) => `<label class="check-chip"><input type="checkbox" name="member_ids" value="${escapeHtml(m.id)}" ${selectedMembers.has(m.id) ? "checked" : ""} /> <span>${escapeHtml(m.name)}</span></label>`).join("")}</div>
            </div>

            <div class="form-block">
              <div class="section-head" style="margin-bottom:6px;">
                <span class="sub-label" style="margin:0;">Loại lịch</span>
                <div class="segmented" role="tablist">
                  <button type="button" class="seg-btn ${d.calendar_type === "solar" ? "active" : ""}" data-action="set-draft-caltype" data-caltype="solar">Dương lịch</button>
                  <button type="button" class="seg-btn ${d.calendar_type === "lunar" ? "active" : ""}" data-action="set-draft-caltype" data-caltype="lunar">Âm lịch</button>
                </div>
              </div>
              <input type="hidden" name="calendar_type" value="${escapeHtml(d.calendar_type)}" />

              ${d.calendar_type === "solar" ? `
                <div class="form-row-2-keep">
                  <label>${isMultiDay ? "Ngày bắt đầu" : "Ngày diễn ra"} <input type="date" name="start_date" id="ev-start-date" value="${escapeHtml(d.start_date)}" required /></label>
                  ${isMultiDay ? `<label>Ngày kết thúc <input type="date" name="end_date" value="${escapeHtml(d.end_date || d.start_date)}" /></label>` : `<div class="form-block" style="justify-content:flex-end;padding-bottom:6px;"><label class="check-row"><input type="checkbox" id="ev-multiday-chk" data-action="toggle-multi-day" ${isMultiDay ? "checked" : ""} /> Nhiều ngày</label></div>`}
                </div>
                ${isMultiDay ? `<label class="check-row" style="margin-top:4px;"><input type="checkbox" id="ev-multiday-chk" data-action="toggle-multi-day" checked /> Nhiều ngày</label>` : ""}
              ` : `
                <div class="lunar-inputs">
                  <label>Ngày âm <input type="number" name="lunar_day" id="ev-lunar-day" min="1" max="30" value="${d.lunar_day}" required /></label>
                  <label>Tháng âm <input type="number" name="lunar_month" id="ev-lunar-month" min="1" max="12" value="${d.lunar_month}" required /></label>
                  <label>Năm gốc (tùy chọn) <input type="number" name="lunar_year" id="ev-lunar-year" min="1800" max="2199" placeholder="Chưa rõ" value="${escapeHtml(d.lunar_year)}" /></label>
                </div>
                <label class="check-row" style="margin-top:6px;"><input type="checkbox" name="is_leap_month" id="ev-leap-chk" ${d.is_leap_month ? "checked" : ""} /> Tháng âm nhuận</label>
              `}

              ${this._eventConvertPreview ? `<div class="conv-preview">${lucideIcon("calendar", 14)} <span>Quy đổi: <strong>${escapeHtml(this._eventConvertPreview)}</strong></span></div>` : ""}
            </div>

            <div class="form-row-2-keep">
              <div class="form-block" style="justify-content:center;">
                <label class="check-row"><input type="checkbox" name="all_day" id="ev-allday-chk" ${d.all_day ? "checked" : ""} /> Cả ngày</label>
              </div>
              <label>Lặp lại
                <select name="frequency">
                  ${[["yearly", "Hằng năm"], ["monthly", "Hằng tháng"], ["weekly", "Hằng tuần"], ["daily", "Hằng ngày"], ["none", "Không lặp (1 lần)"], ["custom", "Tùy chỉnh"]]
        .map(([k, lbl]) => `<option value="${k}" ${d.frequency === k ? "selected" : ""}>${lbl}</option>`).join("")}
                </select>
              </label>
            </div>

            ${!d.all_day ? `
              <div class="form-row-2-keep">
                <label>Giờ bắt đầu <input type="time" name="start_time" value="${escapeHtml(d.start_time)}" /></label>
                <label>Giờ kết thúc <input type="time" name="end_time" value="${escapeHtml(d.end_time)}" /></label>
              </div>
            ` : ""}

            <div class="form-block rem-box">
              <label class="check-row" style="font-weight:700;">
                <input type="checkbox" name="rem_enabled" id="ev-rem-chk" ${d.rem_enabled ? "checked" : ""} /> Bật nhắc nhở
              </label>
              ${d.rem_enabled ? `
                <div class="stack-gap" style="gap:8px;margin-top:8px;">
                  <div>
                    <div class="sub-label">Nhắc trước</div>
                    <div class="rem-offsets-grid">${[30, 15, 7, 3, 1, 0].map((off) => `<label class="check-row"><input type="checkbox" name="offset_days" value="${off}" ${selectedOffsets.has(off) ? "checked" : ""} /> <span>${off === 0 ? "Đúng ngày" : off + " ngày"}</span></label>`).join("")}</div>
                  </div>
                  <div>
                    <div class="sub-label">Kênh thông báo</div>
                    <div class="rem-channels-grid">
                      <label class="check-row"><input type="checkbox" name="ch_ha" id="ev-ch-ha" ${d.ch_ha ? "checked" : ""} /> <span>HA Notify</span></label>
                      <label class="check-row" style="${ttsDisabled ? "opacity:0.55;cursor:not-allowed;" : ""}"><input type="checkbox" name="ch_tts" id="ev-ch-tts" ${d.ch_tts && !ttsDisabled ? "checked" : ""} ${ttsDisabled ? "disabled" : ""} /> <span>Loa TTS${ttsDisabled ? " (Chưa cấu hình)" : ""}</span></label>
                      <label class="check-row" style="${tgDisabled ? "opacity:0.55;cursor:not-allowed;" : ""}"><input type="checkbox" name="ch_telegram" id="ev-ch-tg" ${d.ch_telegram && !tgDisabled ? "checked" : ""} ${tgDisabled ? "disabled" : ""} /> <span>Telegram${tgLbl}</span></label>
                      <label class="check-row" style="${zaloDisabled ? "opacity:0.55;cursor:not-allowed;" : ""}"><input type="checkbox" name="ch_zalo" id="ev-ch-zalo" ${d.ch_zalo && !zaloDisabled ? "checked" : ""} ${zaloDisabled ? "disabled" : ""} /> <span>Zalo${zaloLbl}</span></label>
                    </div>
                    ${ttsDisabled || tgDisabled || zaloDisabled ? `<div class="muted-text">Kiểm tra chi tiết trạng thái kênh trong Quản trị.</div>` : ""}
                  </div>
                  <div class="form-row-2">
                    ${showTextTime ? `<label>Giờ nhắc HA / Tin nhắn <input type="time" name="notify_time" value="${escapeHtml(d.notify_time)}" /></label>` : ""}
                    ${d.ch_tts && !ttsDisabled ? `<label>Giờ phát Loa TTS <input type="time" name="tts_time" value="${escapeHtml(d.tts_time)}" />${speakers ? `<span class="muted-text">Loa: ${escapeHtml(speakers)}</span>` : ""}</label>` : ""}
                  </div>
                </div>
              ` : ""}
            </div>

            <details class="ev-advanced">
              <summary class="group-summary">Cấu hình nâng cao & ghi chú</summary>
              <div class="group-body smart-form" style="gap:8px;">
                <div class="form-row-2">
                  <label>Chu kỳ lặp (interval) <input type="number" name="interval" min="1" max="366" value="${d.interval}" /></label>
                  <label>Màu & Icon
                    <div style="display:flex;gap:6px;">
                      <input type="color" name="color" value="${escapeHtml(d.color)}" style="width:44px;padding:2px;" />
                      <input type="text" name="icon" value="${escapeHtml(d.icon)}" style="flex:1;" />
                    </div>
                  </label>
                </div>
                <div class="form-row-2">
                  <label>Ngày 30 tháng thiếu
                    <select name="lunar_day_30_policy">
                      <option value="move_to_29" ${d.lunar_day_30_policy === "move_to_29" ? "selected" : ""}>Chuyển ngày 29</option>
                      <option value="skip" ${d.lunar_day_30_policy === "skip" ? "selected" : ""}>Bỏ qua</option>
                    </select>
                  </label>
                  <label>Tháng nhuận
                    <select name="lunar_leap_month_policy">
                      <option value="regular_month_only" ${d.lunar_leap_month_policy === "regular_month_only" ? "selected" : ""}>Chỉ tháng thường</option>
                      <option value="leap_only" ${d.lunar_leap_month_policy === "leap_only" ? "selected" : ""}>Chỉ tháng nhuận</option>
                      <option value="both" ${d.lunar_leap_month_policy === "both" ? "selected" : ""}>Cả hai</option>
                    </select>
                  </label>
                </div>
                <label>Ngày 29/02 năm thường
                  <select name="feb_29_policy">
                    <option value="move_to_mar_01" ${d.feb_29_policy === "move_to_mar_01" ? "selected" : ""}>Chuyển 01/03</option>
                    <option value="move_to_feb_28" ${d.feb_29_policy === "move_to_feb_28" ? "selected" : ""}>Chuyển 28/02</option>
                    <option value="skip" ${d.feb_29_policy === "skip" ? "selected" : ""}>Bỏ qua</option>
                  </select>
                </label>
                <label>Ghi chú <textarea name="description" rows="2" placeholder="Ghi chú tùy chọn...">${escapeHtml(d.description)}</textarea></label>
              </div>
            </details>

            ${d.id && this._editOccurrenceDate ? `<label>Phạm vi cập nhật
              <select name="scope">
                <option value="series">Áp dụng cho cả chuỗi</option>
                <option value="single">Chỉ sửa riêng lần ${escapeHtml(formatViDate(this._editOccurrenceDate))}</option>
              </select>
            </label>` : ""}

            <div class="modal-footer">
              <button type="button" class="btn" data-action="close-event-modal">Hủy</button>
              <button type="submit" class="btn primary">${isReminderMode ? "Lưu nhắc việc" : "Lưu sự kiện"}</button>
            </div>
          </form>

        </div>
      </div>
    `;
  }

  _renderOcrModal() {
    if (!this._showOcrModal) return "";
    const students = this._schoolData?.students || [];
    const anchor = parseIsoDate(this._ocrWeekDate || this._schoolDate || this._selectedIso);
    const jsD = new Date(Date.UTC(anchor.year, anchor.month - 1, anchor.day));
    const dayNum = jsD.getUTCDay() || 7;
    const mon = shiftSolarDay(anchor.year, anchor.month, anchor.day, 1 - dayNum);
    const sun = shiftSolarDay(mon.year, mon.month, mon.day, 6);
    jsD.setUTCDate(jsD.getUTCDate() + 4 - dayNum);
    const yearStart = new Date(Date.UTC(jsD.getUTCFullYear(), 0, 1));
    const weekNo = Math.ceil((((jsD - yearStart) / 86400000) + 1) / 7);
    const curWeek = `${jsD.getUTCFullYear()}-W${String(weekNo).padStart(2, "0")}`;
    const weekRange = `${formatViDate(toIsoDate(mon.year, mon.month, mon.day)).slice(0, 5)} – ${formatViDate(toIsoDate(sun.year, sun.month, sun.day))}`;
    const drafts = this._ocrDrafts || [];
    const weekdayNames = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ nhật"];
    const statusLabels = { pending_confirmation: "Chờ xác nhận", imported: "Đã lưu", error: "Lỗi", timeout: "Quá thời gian", cancelled: "Đã hủy" };
    const srcLabels = { upload: "HA Upload", telegram: "Telegram", zalo: "Zalo" };

    const activeTab = this._ocrTab === "drafts" ? "drafts" : "upload";
    const activeDraft = drafts.find((x) => x.ocr_id === this._ocrActiveDraftId) || drafts[0] || null;
    const renderUploadTab = () => `
      <form id="ocr-upload-form" class="smart-form" style="padding:0;overflow:visible;">
        <div class="muted-text" style="margin:0;">Dùng Gemini Vision / Ollama / HA AI Task (0 API trả phí). Không tự ghi đè lịch hiện tại hoặc bản nháp tốt khi AI lỗi.</div>
        ${this._ocrError ? `<div class="error-banner" style="margin:0;"><span>${escapeHtml(this._ocrError)}</span><button type="button" class="btn btn-compact" data-action="ocr-reanalyze">Thử lại</button></div>` : ""}
        ${this._ocrProgress ? `<div class="notice-banner" style="margin:0;">${escapeHtml(this._ocrProgress)}</div>` : ""}
        <div class="form-row-2">
          <label>Học sinh (tùy chọn)
            <select name="student_id">
              <option value="">Tự nhận diện từ ảnh</option>
              ${students.map((st) => `<option value="${escapeHtml(st.id)}">${escapeHtml(st.name)} (${escapeHtml(st.grade || "")})</option>`).join("")}
            </select>
          </label>
          <div>
            <span class="sub-label" style="margin:0 0 4px 0;">Tuần áp dụng (${escapeHtml(weekRange)})</span>
            <div style="display:flex;gap:4px;align-items:center;">
              <button type="button" class="icon-btn" data-action="ocr-week-prev" title="Tuần trước">‹</button>
              <input type="text" name="week_key" value="${escapeHtml(curWeek)}" required style="flex:1;min-width:0;" />
              <button type="button" class="icon-btn" data-action="ocr-week-next" title="Tuần sau">›</button>
            </div>
          </div>
        </div>
        <label>Chọn ảnh từ điện thoại / máy tính (PNG/JPEG) *
          <input id="ocr-file-input" type="file" name="ocr_file" accept="image/*" ${this._ocrPreviewUrl ? "" : "required"} />
        </label>
        ${this._ocrPreviewUrl ? `
          <div class="info-box" style="display:flex;align-items:center;gap:10px;justify-content:space-between;flex-wrap:wrap;">
            <img src="${this._ocrPreviewUrl}" alt="Xem trước ảnh TKB" style="width:72px;height:72px;object-fit:cover;border-radius:8px;transform:rotate(${this._ocrRotation}deg);border:1px solid var(--divider-color,rgba(128,128,128,0.3));" />
            <div style="flex:1;min-width:140px;">
              <div class="ev-title">${escapeHtml(this._ocrFileName || "Ảnh đã chọn")}</div>
              <div class="muted-text">Góc xoay: ${this._ocrRotation}° (tự tối ưu kích thước)</div>
            </div>
            <button type="button" class="btn-ghost" data-action="ocr-rotate">↻ Xoay 90°</button>
          </div>
        ` : ""}
        ${this._ocrDuplicateDraftId ? `
          <div class="demo-banner" style="margin:0;">
            <div style="margin-bottom:6px;"><strong>Ảnh này đã có bản nháp OCR trước đó.</strong> Bạn muốn làm gì?</div>
            <div class="ev-actions" style="flex-wrap:wrap;">
              <button type="button" class="btn btn-compact" data-action="ocr-open-existing" data-id="${escapeHtml(this._ocrDuplicateDraftId)}">Mở bản nháp hiện có</button>
              <button type="button" class="btn primary btn-compact" data-action="ocr-reanalyze">Phân tích lại ảnh</button>
              <button type="button" class="btn-ghost" data-action="ocr-clear-file">Chọn ảnh khác</button>
            </div>
          </div>
        ` : ""}
      </form>
    `;

    const renderDraftsTab = () => {
      if (!drafts.length) return `<div class="muted-text">Chưa có bản nháp OCR nào. Hãy chuyển sang tab <strong>Tải ảnh mới</strong>.</div>`;
      const d = activeDraft;
      const scList = d.school_classes || d.items || [];
      const exList = d.extra_classes || [];
      const warns = (d.warnings || []).filter((w) => !String(w).includes("Lịch trường") || !String(w).includes("thiếu giờ học"));
      const dayCards = weekdayNames.map((wName, wi) => {
        const daySchool = scList.map((it, idx) => ({ ...it, _idx: idx })).filter((it) => Number(it.weekday) === wi);
        const morning = daySchool.filter((it) => it.session !== "afternoon" && Number(it.period) <= 5).sort((a, b) => Number(a.period) - Number(b.period));
        const afternoon = daySchool.filter((it) => it.session === "afternoon" || Number(it.period) > 5).sort((a, b) => Number(a.period) - Number(b.period));
        const dayExtra = exList.map((it, idx) => ({ ...it, _idx: idx })).filter((it) => Number(it.weekday) === wi);
        if (!daySchool.length && !dayExtra.length) return "";
        const renderSchoolRow = (it) => {
          const eKey = `${d.ocr_id}:school:${it._idx}`;
          const isEditing = this._ocrEditKey === eKey && d.status === "pending_confirmation";
          const perDisp = Number(it.period) > 5 ? Number(it.period) - 5 : Number(it.period);
          if (!isEditing) {
            return `<button type="button" class="ocr-row-btn" data-action="ocr-toggle-edit" data-key="${escapeHtml(eKey)}">
              <span><strong>Tiết ${perDisp}</strong> · ${escapeHtml(it.subject || "—")}</span>
              <span class="muted-text">${d.status === "pending_confirmation" ? "Sửa" : ""}</span>
            </button>`;
          }
          return `<div class="info-box" style="margin:4px 0;display:flex;flex-direction:column;gap:6px;">
            <div class="form-row-2">
              <select data-ocr-edit="${escapeHtml(d.ocr_id)}" data-grp="school" data-idx="${it._idx}" data-fld="weekday">${weekdayNames.map((wn, wj) => `<option value="${wj}" ${Number(it.weekday) === wj ? "selected" : ""}>${wn}</option>`).join("")}</select>
              <select data-ocr-edit="${escapeHtml(d.ocr_id)}" data-grp="school" data-idx="${it._idx}" data-fld="session"><option value="morning" ${it.session !== "afternoon" && Number(it.period) <= 5 ? "selected" : ""}>Sáng</option><option value="afternoon" ${it.session === "afternoon" || Number(it.period) > 5 ? "selected" : ""}>Chiều</option></select>
            </div>
            <div class="form-row-2">
              <input type="number" min="1" max="10" data-ocr-edit="${escapeHtml(d.ocr_id)}" data-grp="school" data-idx="${it._idx}" data-fld="period" value="${perDisp}" />
              <input type="text" data-ocr-edit="${escapeHtml(d.ocr_id)}" data-grp="school" data-idx="${it._idx}" data-fld="subject" value="${escapeHtml(it.subject || "")}" placeholder="Môn học" />
            </div>
            <div class="ev-actions"><button type="button" class="btn-ghost danger-text" data-action="ocr-del-row" data-grp="school" data-idx="${it._idx}" data-id="${escapeHtml(d.ocr_id)}">Xóa tiết</button><button type="button" class="btn btn-compact" data-action="ocr-toggle-edit" data-key="">Xong</button></div>
          </div>`;
        };
        const renderExtraRow = (it) => {
          const eKey = `${d.ocr_id}:extra:${it._idx}`;
          const isEditing = this._ocrEditKey === eKey && d.status === "pending_confirmation";
          const missTime = !it.start_time || !it.end_time;
          const missAddr = !it.address;
          if (!isEditing) {
            return `<button type="button" class="ocr-row-btn" data-action="ocr-toggle-edit" data-key="${escapeHtml(eKey)}">
              <span style="text-align:left;"><strong>${escapeHtml(it.subject || "—")}</strong>${it.teacher ? ` (${escapeHtml(it.teacher)})` : ""}<br><span class="muted-text">${escapeHtml(it.start_time || "??")}–${escapeHtml(it.end_time || "??")}${it.address ? ` · ${escapeHtml(it.address)}` : ""}</span></span>
              <span style="display:flex;gap:4px;flex-wrap:wrap;justify-content:flex-end;">${missTime ? `<span class="pill pill-warn" style="font-size:0.65rem;">Thiếu giờ</span>` : ""}${missAddr ? `<span class="pill" style="font-size:0.65rem;">Thiếu địa chỉ</span>` : ""}</span>
            </button>`;
          }
          return `<div class="info-box" style="margin:4px 0;display:flex;flex-direction:column;gap:6px;">
            <div class="form-row-2">
              <select data-ocr-edit="${escapeHtml(d.ocr_id)}" data-grp="extra" data-idx="${it._idx}" data-fld="weekday">${weekdayNames.map((wn, wj) => `<option value="${wj}" ${Number(it.weekday) === wj ? "selected" : ""}>${wn}</option>`).join("")}</select>
              <input type="text" data-ocr-edit="${escapeHtml(d.ocr_id)}" data-grp="extra" data-idx="${it._idx}" data-fld="subject" value="${escapeHtml(it.subject || "")}" placeholder="Môn học thêm" />
            </div>
            <div class="form-row-2">
              <input type="time" data-ocr-edit="${escapeHtml(d.ocr_id)}" data-grp="extra" data-idx="${it._idx}" data-fld="start_time" value="${escapeHtml(it.start_time || "")}" />
              <input type="time" data-ocr-edit="${escapeHtml(d.ocr_id)}" data-grp="extra" data-idx="${it._idx}" data-fld="end_time" value="${escapeHtml(it.end_time || "")}" />
            </div>
            <input type="text" data-ocr-edit="${escapeHtml(d.ocr_id)}" data-grp="extra" data-idx="${it._idx}" data-fld="address" value="${escapeHtml(it.address || "")}" placeholder="Địa chỉ học thêm..." />
            <div class="ev-actions"><button type="button" class="btn-ghost danger-text" data-action="ocr-del-row" data-grp="extra" data-idx="${it._idx}" data-id="${escapeHtml(d.ocr_id)}">Xóa buổi</button><button type="button" class="btn btn-compact" data-action="ocr-toggle-edit" data-key="">Xong</button></div>
          </div>`;
        };
        return `<details class="ocr-day-card" ${wi === 0 ? "open" : ""}>
          <summary style="cursor:pointer;font-weight:700;display:flex;justify-content:space-between;align-items:center;gap:6px;">
            <span>${escapeHtml(wName)}</span>
            <span class="muted-text" style="font-weight:500;">${daySchool.length} tiết trường · ${dayExtra.length} học thêm</span>
          </summary>
          <div style="margin-top:6px;display:flex;flex-direction:column;gap:4px;">
            ${morning.length ? `<div class="sub-label" style="margin:2px 0;">Buổi sáng (${morning.length})</div>${morning.map(renderSchoolRow).join("")}` : ""}
            ${afternoon.length ? `<div class="sub-label" style="margin:2px 0;">Buổi chiều (${afternoon.length})</div>${afternoon.map(renderSchoolRow).join("")}` : ""}
            ${dayExtra.length ? `<div class="sub-label" style="margin:2px 0;">Học thêm (${dayExtra.length})</div>${dayExtra.map(renderExtraRow).join("")}` : ""}
          </div>
        </details>`;
      }).join("");

      return `
        <div class="stack-gap" style="gap:8px;">
          ${drafts.length > 1 ? `
            <select id="ocr-draft-picker" data-action="ocr-pick-draft">
              ${drafts.slice(0, 10).map((x) => `<option value="${escapeHtml(x.ocr_id)}" ${x.ocr_id === d.ocr_id ? "selected" : ""}>${escapeHtml(x.filename || x.ocr_id)} (${escapeHtml(statusLabels[x.status] || x.status)})</option>`).join("")}
            </select>
          ` : ""}
          <div class="info-box" data-ocr-id="${escapeHtml(d.ocr_id)}">
            <div class="section-head" style="margin-bottom:4px;">
              <strong>${escapeHtml(d.filename || d.ocr_id)}</strong>
              <div style="display:flex;gap:4px;align-items:center;flex-wrap:wrap;">
                <span class="mini-tag">${escapeHtml(srcLabels[d.source] || d.source || "Upload")}</span>
                ${d.provider ? `<span class="mini-tag">${escapeHtml(d.provider)}</span>` : ""}
                <span class="pill ${d.status === "imported" ? "good" : d.status === "error" ? "bad" : "pill-warn"}">${escapeHtml(statusLabels[d.status] || d.status)}</span>
                <button type="button" class="btn-ghost danger-text" data-action="ocr-delete-draft" data-id="${escapeHtml(d.ocr_id)}" title="Xóa bản nháp">✕</button>
              </div>
            </div>
            <div class="muted-text">Trường: <strong>${scList.length}</strong> tiết · Học thêm: <strong>${exList.length}</strong> buổi · Tuần: <strong>${escapeHtml(d.week_key || curWeek)}</strong></div>
            ${d.error ? `<div class="muted-text" style="color:var(--error-color,#dc2626);">${escapeHtml(d.error)}</div>` : ""}
            ${warns.length ? `<details style="margin:4px 0;"><summary class="muted-text" style="color:#d97706;cursor:pointer;">⚠ Cảnh báo (${warns.length})</summary>${warns.map((w) => `<div class="muted-text" style="color:#d97706;">• ${escapeHtml(w)}</div>`).join("")}</details>` : ""}
            ${(d.conflicts || []).map((c) => `<div class="muted-text" style="color:var(--error-color,#dc2626);">⛔ ${escapeHtml(c)}</div>`).join("")}
            ${d.status === "pending_confirmation" ? `
              <div class="ev-actions" style="margin:6px 0;flex-wrap:wrap;">
                <select id="ocr-stu-${escapeHtml(d.ocr_id)}" style="padding:4px 6px;">
                  ${students.map((st) => `<option value="${escapeHtml(st.id)}" ${d.student_id === st.id ? "selected" : ""}>${escapeHtml(st.name)}</option>`).join("")}
                </select>
                <button type="button" class="btn-ghost" data-action="ocr-add-row" data-grp="school" data-id="${escapeHtml(d.ocr_id)}">+ Thêm tiết</button>
                <button type="button" class="btn-ghost" data-action="ocr-add-row" data-grp="extra" data-id="${escapeHtml(d.ocr_id)}">+ Thêm học thêm</button>
              </div>
            ` : ""}
            <div style="display:flex;flex-direction:column;gap:6px;margin-top:6px;">
              ${dayCards || `<div class="muted-text">Bản nháp chưa có tiết học nào.</div>`}
            </div>
          </div>
        </div>
      `;
    };

    return `
      <div class="modal-backdrop" data-action="close-ocr-modal">
        <div class="modal-sheet card ocr-modal">
          <div class="ocr-modal-head">
            <div class="section-head" style="margin-bottom:6px;">
              <h2 style="margin:0;font-size:1.02rem;">AI OCR Thời Khóa Biểu · V2.0.0</h2>
              <button type="button" class="icon-btn" data-action="close-ocr-modal" aria-label="Đóng">✕</button>
            </div>
            <div class="ocr-tabs">
              <button type="button" class="ocr-tab-btn ${activeTab === "upload" ? "active" : ""}" data-action="ocr-switch-tab" data-tab="upload">Tải ảnh mới</button>
              <button type="button" class="ocr-tab-btn ${activeTab === "drafts" ? "active" : ""}" data-action="ocr-switch-tab" data-tab="drafts">Lịch sử &amp; bản nháp (${drafts.length})</button>
            </div>
          </div>
          <div class="ocr-modal-body">
            ${activeTab === "upload" ? renderUploadTab() : renderDraftsTab()}
          </div>
          <div class="ocr-modal-foot">
            <button type="button" class="btn" data-action="close-ocr-modal">Đóng</button>
            ${activeTab === "upload" ? `
              ${this._ocrPreviewUrl ? `<button type="button" class="btn-ghost" data-action="ocr-clear-file">Chọn ảnh khác</button>` : ""}
              ${this._ocrSubmitting ? `<button type="button" class="btn danger-btn" data-action="ocr-cancel-running">Hủy xử lý</button>` : ""}
              <button type="submit" form="ocr-upload-form" class="btn primary" ${this._ocrSubmitting ? "disabled" : ""}>${this._ocrSubmitting ? "Đang phân tích..." : "Phân tích ảnh OCR"}</button>
            ` : `
              <button type="button" class="btn-ghost" data-action="ocr-switch-tab" data-tab="upload">Tải ảnh mới</button>
              ${activeDraft && activeDraft.status === "pending_confirmation" && ((activeDraft.school_classes || activeDraft.items || []).length || (activeDraft.extra_classes || []).length) ? `
                ${(activeDraft.school_classes || activeDraft.items || []).length && !activeDraft.school_imported ? `<button type="button" class="btn btn-compact" data-action="confirm-ocr" data-group="school" data-id="${escapeHtml(activeDraft.ocr_id)}" data-week="${escapeHtml(activeDraft.week_key || curWeek)}">Lưu trường</button>` : ""}
                ${(activeDraft.extra_classes || []).length && !activeDraft.extra_imported ? `<button type="button" class="btn btn-compact" data-action="confirm-ocr" data-group="extra" data-id="${escapeHtml(activeDraft.ocr_id)}" data-week="${escapeHtml(activeDraft.week_key || curWeek)}">Lưu học thêm</button>` : ""}
                <button type="button" class="btn primary" data-action="confirm-ocr" data-group="all" data-id="${escapeHtml(activeDraft.ocr_id)}" data-week="${escapeHtml(activeDraft.week_key || curWeek)}">Xác nhận nhập TKB</button>
              ` : ""}
            `}
          </div>
        </div>
      </div>
    `;
  }

  _renderAIStudyTab() {
    const d = this._studyAiData || { students: [], submissions: [], progress: { today_count: 0, week_count: 0, month_count: 0, avg_score: null, total_count: 0 }, disclaimer: "" };
    const students = d.students || [];
    const prog = d.progress || {};
    const subs = d.submissions || [];
    const isAdmin = this._hasAdminAccess();
    return `
      <div class="stack-gap">
        <div class="student-bar card">
          <button type="button" class="stu-pill ${this._studyStudentFilter === "all" ? "active" : ""}" data-action="study-filter-stu" data-student="all">Tất cả học sinh</button>
          ${students.map((st) => `
            <button type="button" class="stu-pill ${this._studyStudentFilter === st.id ? "active" : ""}" data-action="study-filter-stu" data-student="${escapeHtml(st.id)}">
              <span class="hd-dot" style="background:${escapeHtml(st.color || "#2563EB")}"></span>${escapeHtml(st.name)}
            </button>
          `).join("")}
        </div>

        <div class="ev-stats-grid">
          <div class="card ev-stat"><span class="ev-stat-val" style="color:#2563EB;">${prog.today_count ?? 0}</span><span class="ev-stat-lbl">Hôm nay</span></div>
          <div class="card ev-stat"><span class="ev-stat-val" style="color:#8B5CF6;">${prog.week_count ?? 0}</span><span class="ev-stat-lbl">7 ngày qua</span></div>
          <div class="card ev-stat"><span class="ev-stat-val" style="color:#059669;">${prog.month_count ?? 0}</span><span class="ev-stat-lbl">30 ngày qua</span></div>
          <div class="card ev-stat"><span class="ev-stat-val" style="color:#F59E0B;">${prog.avg_score ?? "—"}</span><span class="ev-stat-lbl">Điểm TB ước tính</span></div>
        </div>

        <form id="study-ai-form" class="card smart-form">
          <div class="section-head" style="margin-bottom:4px;">
            <h2 class="sec-title">Nộp bài & Gợi ý sửa lỗi (AI Học Tập)</h2>
            <span class="pill pill-pending">0 API trả phí</span>
          </div>
          <div class="muted-text" style="margin:0;">${escapeHtml(d.disclaimer || "Kết quả AI chỉ mang tính tham khảo, không khẳng định đúng tuyệt đối.")}</div>
          <div class="form-row-2">
            <label>Học sinh *
              <select name="student_id" required>
                ${students.map((st) => `<option value="${escapeHtml(st.id)}" ${this._studyStudentFilter === st.id ? "selected" : ""}>${escapeHtml(st.name)} (${escapeHtml(st.grade || "")})</option>`).join("")}
              </select>
            </label>
            <label>Môn học *
              <input type="text" name="subject" required placeholder="VD: Toán, Tiếng Anh, Vật lý" />
            </label>
          </div>
          <div class="form-row-2">
            <label>Ảnh đề bài (tùy chọn, ≤ 5MB)
              <input type="file" name="problem_file" accept="image/*" />
            </label>
            <label>Ảnh bài làm (tùy chọn, ≤ 5MB)
              <input type="file" name="work_file" accept="image/*" />
            </label>
          </div>
          <label>Ghi chú / Câu hỏi cần AI gợi ý
            <textarea name="notes" rows="2" placeholder="Nhập đề bài hoặc phần bài làm cần kiểm tra..."></textarea>
          </label>
          <div><button type="submit" class="btn primary">Phân tích & Chấm bài</button></div>
        </form>

        <div class="card">
          <div class="section-head">
            <h3 class="sec-title">Lịch sử bài tập (${subs.length})</h3>
            ${isAdmin && subs.length ? `<button type="button" class="btn-ghost danger-text" data-action="clear-study">Xóa lịch sử</button>` : ""}
          </div>
          <div class="event-list-wrap">
            ${subs.length ? subs.map((s) => `
              <div class="info-box">
                <div class="section-head" style="margin-bottom:4px;">
                  <strong>${escapeHtml(s.student_name)} · ${escapeHtml(s.subject)} (Lần ${s.attempt_number || 1})</strong>
                  <span class="pill ${s.status === "completed" ? "good" : "bad"}">${s.score_estimate != null ? `${s.score_estimate}/10` : escapeHtml(s.status)}</span>
                </div>
                ${s.summary ? `<div class="muted-text" style="margin:2px 0;">${escapeHtml(s.summary)}</div>` : ""}
                ${(s.errors_found || []).length ? `<div class="muted-text" style="color:var(--error-color,#dc2626);">Lỗi cần xem lại: ${s.errors_found.map(escapeHtml).join("; ")}</div>` : ""}
                ${(s.hints || []).length ? `<div class="muted-text" style="color:#059669;">Gợi ý tự sửa: ${s.hints.map(escapeHtml).join("; ")}</div>` : ""}
                ${s.uncertainty_note ? `<div class="muted-text" style="color:#d97706;">⚠ ${escapeHtml(s.uncertainty_note)}</div>` : ""}
                ${s.comparison_with_previous ? `<div class="muted-text">So với lần ${s.comparison_with_previous.previous_attempt}: ${s.comparison_with_previous.score_delta != null ? `${s.comparison_with_previous.score_delta >= 0 ? "+" : ""}${s.comparison_with_previous.score_delta} điểm` : "Đã cập nhật"}</div>` : ""}
                ${isAdmin ? `<div class="ev-actions" style="margin-top:4px;"><button type="button" class="btn-ghost danger-text" data-action="del-study" data-id="${escapeHtml(s.id)}">Xóa</button></div>` : ""}
              </div>
            `).join("") : `<div class="empty-card">Chưa có bài nộp nào.</div>`}
          </div>
        </div>
      </div>
    `;
  }

  _renderPrintingTab() {
    const p = this._printData || { settings: {}, printer: { status: "unconfigured", label: "Chưa cấu hình", ready: false }, jobs: [] };
    const pr = p.printer || {};
    const jobs = p.jobs || [];
    const isAdmin = this._hasAdminAccess();
    return `
      <div class="stack-gap">
        <div class="card">
          <div class="section-head" style="margin-bottom:4px;">
            <h2 class="sec-title">Máy in tài liệu (${escapeHtml(pr.entity_id || "Brother HL-2130")})</h2>
            <span class="pill ${pr.ready ? "good" : "pill-warn"}">${escapeHtml(pr.label || pr.status)}</span>
          </div>
          <div class="muted-text" style="margin:0;">IPP URI: <code>${escapeHtml(pr.ipp_uri || "Chưa cấu hình")}</code> · Luôn yêu cầu xác nhận trước khi in thật và chống in trùng SHA256.</div>
        </div>

        ${isAdmin ? `
          <form id="print-submit-form" class="card smart-form">
            <h3 class="sec-title">Tải tài liệu vào hàng đợi in</h3>
            <div class="form-row-2">
              <label>Chọn PDF hoặc Ảnh (≤ 10MB) *
                <input type="file" name="print_file" accept=".pdf,image/png,image/jpeg" required />
              </label>
              <label>Số bản in
                <input type="number" name="copies" min="1" max="20" value="${Number(p.settings?.default_copies || 1)}" />
              </label>
            </div>
            <label>Phạm vi trang
              <input type="text" name="page_range" value="all" placeholder="all hoặc 1-3,5" />
            </label>
            <div><button type="submit" class="btn primary">Đưa vào hàng đợi in</button></div>
          </form>
        ` : `<div class="card empty-card">Chỉ Quản trị viên (Admin) mới có quyền gửi lệnh in thật.</div>`}

        <div class="card">
          <div class="section-head"><h3 class="sec-title">Hàng đợi & Lịch sử in (${jobs.length})</h3></div>
          <div class="event-list-wrap">
            ${jobs.length ? jobs.map((j) => `
              <div class="info-box">
                <div class="section-head" style="margin-bottom:4px;">
                  <strong>${escapeHtml(j.filename)} (${j.copies} bản · ${escapeHtml(j.page_range)})</strong>
                  <span class="pill ${j.status === "printed" ? "good" : j.status === "blocked" || j.status === "failed" ? "bad" : "pill-warn"}">${escapeHtml(j.status)}</span>
                </div>
                <div class="muted-text">${Math.round((j.size_bytes || 0) / 1024)} KB · ${escapeHtml(j.created_at || "")}${j.error ? ` · ${escapeHtml(j.error)}` : ""}</div>
                ${isAdmin && (j.status === "pending_confirm" || j.status === "blocked") ? `
                  <div class="ev-actions" style="margin-top:6px;">
                    <button type="button" class="btn primary btn-compact" data-action="confirm-print" data-id="${escapeHtml(j.job_id)}">Xác nhận in thật</button>
                    <button type="button" class="btn-ghost danger-text" data-action="cancel-print" data-id="${escapeHtml(j.job_id)}">Hủy</button>
                  </div>
                ` : ""}
              </div>
            `).join("") : `<div class="empty-card">Hàng đợi in đang trống.</div>`}
          </div>
        </div>
      </div>
    `;
  }

  _renderAIControlTab() {
    const c = this._aiControlData || { settings: {}, health: null, queue: [], errors: [], stats: { queued: 0, completed: 0, failed: 0 } };
    const st = c.settings || {};
    const h = c.health || {};
    const providers = Object.values(h.providers || {});
    const channels = Object.values(h.channels || {});
    const isAdmin = this._hasAdminAccess();
    return `
      <div class="stack-gap">
        <div class="card">
          <div class="section-head">
            <h2 class="sec-title">AI Control Center & Đa kênh (Zero Paid API)</h2>
            <button type="button" class="btn-ghost" data-action="refresh-ai-health">Kiểm tra Health thật</button>
          </div>
          <div class="muted-text" style="margin:0;">Ba kênh HA Upload / Telegram / Zalo độc lập. Khi AI offline, Lịch vạn niên, Sự kiện, Nhắc việc và nhập Thời khóa biểu thủ công vẫn hoạt động bình thường.</div>
          ${channels.length ? `
            <div class="admin-member-grid" style="margin-top:8px;">
              ${channels.map((ch) => `
                <div class="info-box">
                  <div class="section-head" style="margin-bottom:2px;">
                    <strong>${escapeHtml(ch.label)}</strong>
                    <span class="pill ${ch.status === "ready" ? "good" : "pill-warn"}">${escapeHtml(ch.status)}</span>
                  </div>
                  <div class="muted-text">${escapeHtml(ch.detail || "")}</div>
                </div>
              `).join("")}
            </div>
          ` : ""}
          <div class="admin-member-grid" style="margin-top:8px;">
            ${providers.length ? providers.map((pv) => `
              <div class="info-box">
                <div class="section-head" style="margin-bottom:4px;">
                  <strong>${escapeHtml(pv.label)}</strong>
                  <span class="pill ${pv.status === "ready" ? "good" : "pill-warn"}">${escapeHtml(pv.status)}</span>
                </div>
                <div class="muted-text">${escapeHtml(pv.detail || "")}</div>
                <div class="muted-text">Text: ${pv.capabilities?.text ? "Có" : "Không"} · Ảnh: ${pv.capabilities?.image ? "Có" : "Không"} · Quota: ${escapeHtml(pv.quota || "—")}</div>
              </div>
            `).join("") : `<div class="muted-text">Nhấn "Kiểm tra Health thật" để kiểm tra Gemini Web API, Ollama và HA ai_task.</div>`}
          </div>
        </div>

        ${isAdmin ? `
          <form id="ai-control-form" class="card smart-form">
            <h3 class="sec-title">Cấu hình Provider ưu tiên</h3>
            <div class="form-row-2">
              <label>Provider ưu tiên
                <select name="preferred_provider">
                  <option value="ha_ai_task" ${st.preferred_provider === "ha_ai_task" ? "selected" : ""}>HA AI Task (ai_task.*)</option>
                  <option value="gemini_web" ${st.preferred_provider === "gemini_web" ? "selected" : ""}>Gemini Web API (Free Add-on)</option>
                  <option value="ollama" ${st.preferred_provider === "ollama" ? "selected" : ""}>Ollama Local</option>
                </select>
              </label>
              <label>HA AI Task Entity
                <input type="text" name="ha_ai_task_entity" value="${escapeHtml(st.ha_ai_task_entity || "ai_task.ollama")}" />
              </label>
            </div>
            <div class="form-row-2">
              <label>Gemini Web URL (local/add-on)
                <input type="text" name="gemini_web_url" value="${escapeHtml(st.gemini_web_url || "http://127.0.0.1:5002/v1")}" />
              </label>
              <label>Ollama URL (local)
                <input type="text" name="ollama_url" value="${escapeHtml(st.ollama_url || "http://127.0.0.1:11434")}" />
              </label>
            </div>
            <div class="form-row-2">
              <label>Timeout (giây) <input type="number" name="timeout_seconds" min="5" max="180" value="${Number(st.timeout_seconds || 45)}" /></label>
              <label>Số lần thử lại tối đa <input type="number" name="max_retries" min="0" max="3" value="${Number(st.max_retries ?? 1)}" /></label>
            </div>
            <label class="check-row"><input type="checkbox" name="auto_save_from_bot" ${st.auto_save_from_bot ? "checked" : ""} /> Tự động lưu TKB từ Telegram/Zalo khi đủ thông tin và không xung đột</label>
            <div><button type="submit" class="btn primary">Lưu cấu hình AI</button></div>
          </form>
        ` : ""}

        <div class="card">
          <div class="section-head"><h3 class="sec-title">Hàng đợi & Lịch sử tác vụ AI (${(c.queue || []).length})</h3></div>
          <div class="event-list-wrap">
            ${(c.queue || []).slice(0, 10).map((q) => `
              <div class="info-box">
                <div class="section-head" style="margin-bottom:2px;">
                  <strong>${escapeHtml(q.title || q.task_type)}</strong>
                  <span class="pill ${q.status === "completed" ? "good" : q.status === "running" ? "pill-pending" : "bad"}">${escapeHtml(q.status)}</span>
                </div>
                <div class="muted-text">${escapeHtml(q.provider)} · ${q.duration_ms != null ? `${q.duration_ms}ms` : "đang xử lý"}${q.error ? ` · ${escapeHtml(q.error)}` : ""}</div>
              </div>
            `).join("") || `<div class="empty-card">Chưa có tác vụ AI nào.</div>`}
          </div>
        </div>
      </div>
    `;
  }

  _renderBody() {
    if (this._section === "overview") return this._renderOverviewTab();
    if (this._section === "events") return this._renderEventsTab();
    if (this._section === "reminders") return this._renderRemindersTab();
    if (this._section === "study_schedule") return this._renderSchoolTab();
    if (this._section === "ai_study") return this._renderAIStudyTab();
    if (this._section === "printing") return this._renderPrintingTab();
    if (this._section === "ai_control") return this._renderAIControlTab();
    if (this._section === "settings") return this._renderSettingsTab();
    if (this._tool === "converter") return this._renderConverterTool();
    if (this._tool === "good_days") return this._renderGoodDaysTool();
    if (this._view === "day") {
      const targetIso = toIsoDate(this._cursor.year, this._cursor.month, this._cursor.day);
      const dayObj = (this._viewData?.can_chi ? this._viewData : null)
        || (this._selectedDay?.can_chi && this._selectedDay.solar_date === targetIso ? this._selectedDay : null);
      return this._renderDayDetailCard(dayObj, false);
    }
    if (this._view === "week") return this._renderWeekView();
    if (this._view === "year") return this._renderYearView();
    return this._renderMonthView();
  }

  _render() {
    if (!this.shadowRoot) return;
    this._renderedOnce = true;
    const showTopError = Boolean(
      this._error &&
      (this._section !== "calendar" || this._tool !== "calendar" || Boolean(this._viewData)) &&
      (this._section !== "overview" || Boolean(this._todaySummary))
    );
    const showDayModal = Boolean(
      this._showDetailModal && (this._selectedDay || this._dayLoading || this._dayError)
    );
    this.shadowRoot.innerHTML = `
      <style>
        :host {
          --primary-color: #2563EB;
          display: block; min-height: 100%; width: 100%; max-width: 100%; overflow-x: hidden; box-sizing: border-box;
          background: var(--primary-background-color, #f1f5f9); color: var(--primary-text-color, #0f172a);
          font-family: var(--paper-font-body1_-_font-family, system-ui, -apple-system, Segoe UI, Roboto, sans-serif);
          font-size: 14px; line-height: 1.42; padding: 10px 12px;
        }
        :host([data-dark="true"]) {
          color-scheme: dark; --primary-background-color: #0b1120; --card-background-color: #162033;
          --secondary-background-color: #1e293b; --primary-text-color: #f1f5f9; --secondary-text-color: #94a3b8;
          --divider-color: rgba(148, 163, 184, 0.22); --primary-color: #3b82f6; --error-color: #f87171;
          background: #0b1120; color: #f1f5f9;
        }
        * { box-sizing: border-box; min-width: 0; }
        button { touch-action: manipulation; -webkit-tap-highlight-color: transparent; font-family: inherit; }
        .lucide-svg { display: inline-block; vertical-align: middle; flex-shrink: 0; }
        .container { width: 100%; max-width: 1440px; margin: 0 auto; }
        .card { background: var(--card-background-color, var(--ha-card-background, #ffffff)); border: 1px solid var(--divider-color, rgba(15,23,42,0.10)); border-radius: 13px; padding: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.05); }
        .topbar { display: flex; flex-wrap: nowrap; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 10px; }
        .topbar-left { display: flex; align-items: center; gap: 8px; min-width: 0; }
        .brand-logo { width: 32px; height: 32px; border-radius: 9px; background: var(--primary-color, #2563EB); color: #fff; display: grid; place-items: center; flex-shrink: 0; }
        .brand-title { font-size: clamp(1.125rem, 2.2vw, 1.32rem); font-weight: 700; line-height: 1.15; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
        .brand-sub { font-size: 0.78rem; color: var(--secondary-text-color, #475569); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
        .topbar-actions { display: flex; align-items: center; gap: 6px; flex-shrink: 0; }
        .icon-pill { position: relative; border: 1px solid var(--divider-color, rgba(128,128,128,0.28)); background: var(--card-background-color, #fff); color: inherit; border-radius: 999px; padding: 5px 9px; font-size: 0.88rem; cursor: pointer; display: inline-flex; align-items: center; gap: 4px; }
        .notif-badge { background: #dc2626; color: #fff; border-radius: 999px; font-size: 0.66rem; font-weight: 700; padding: 1px 5px; line-height: 1.2; }
        .account-chip { display: inline-flex; align-items: center; gap: 4px; padding: 4px 9px; border-radius: 999px; background: var(--secondary-background-color, rgba(128,128,128,0.12)); font-size: 0.8rem; font-weight: 600; max-width: 145px; }
        .account-name { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
        .app-shell { display: grid; grid-template-columns: 214px minmax(0, 1fr); gap: 12px; align-items: start; }
        .sidebar { background: var(--card-background-color, #fff); border: 1px solid var(--divider-color, rgba(15,23,42,0.10)); border-radius: 13px; padding: 8px; position: sticky; top: 10px; }
        .sidebar-label { font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; color: var(--secondary-text-color, #64748b); padding: 4px 8px 6px; }
        .sidebar-nav { display: flex; flex-direction: column; gap: 3px; }
        .side-item { width: 100%; border: none; background: transparent; color: inherit; border-radius: 9px; padding: 8px 10px; font-size: 0.9rem; font-weight: 500; cursor: pointer; display: flex; align-items: center; gap: 9px; text-align: left; }
        .side-item:hover { background: var(--secondary-background-color, rgba(37,99,235,0.08)); }
        .side-item.active { background: var(--primary-color, #2563EB); color: #fff; font-weight: 600; }
        .side-icon { width: 20px; display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0; }
        .side-text { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
        .soon-dot { font-size: 0.8rem; opacity: 0.65; }
        .app-main { min-width: 0; }
        .overview-stack { gap: 10px !important; }
        .overview-hero {
          width: 100%; text-align: left; cursor: pointer; color: inherit;
          display: flex; align-items: center; justify-content: space-between; gap: 12px;
          background: linear-gradient(135deg, rgba(37,99,235,0.12), rgba(59,130,246,0.05));
          border-color: rgba(37,99,235,0.24); padding: 12px 14px;
        }
        :host([data-dark="true"]) .overview-hero {
          background: linear-gradient(135deg, rgba(59,130,246,0.22), rgba(30,41,59,0.75));
          border-color: rgba(96,165,250,0.28);
        }
        .hero-left { display: flex; flex-direction: column; align-items: center; justify-content: center; min-width: 78px; padding-right: 12px; border-right: 1px solid var(--divider-color, rgba(37,99,235,0.22)); }
        .hero-month { font-size: 0.78rem; font-weight: 700; color: var(--primary-color, #2563EB); text-transform: uppercase; }
        .hero-day { font-size: 2rem; font-weight: 800; line-height: 1.05; color: var(--primary-color, #2563EB); }
        .hero-year { font-size: 0.76rem; color: var(--secondary-text-color, #475569); font-weight: 600; }
        .hero-right { flex: 1; text-align: right; display: flex; flex-direction: column; gap: 2px; }
        .hero-weekday { font-size: 1.08rem; font-weight: 700; }
        .hero-lunar { font-size: 0.88rem; }
        .hero-meta { font-size: 0.8rem; color: var(--secondary-text-color, #475569); }
        .stats-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; }
        .stat-card { text-align: left; cursor: pointer; display: flex; flex-direction: column; gap: 4px; color: inherit; padding: 9px 11px; }
        .stat-top { display: flex; align-items: center; justify-content: space-between; gap: 6px; }
        .stat-icon-box { width: 30px; height: 30px; border-radius: 8px; display: grid; place-items: center; flex-shrink: 0; }
        .stat-val { font-size: 1.25rem; font-weight: 800; line-height: 1.1; }
        .stat-val.soon-dash { color: var(--secondary-text-color, #64748b); font-size: 1.1rem; }
        .stat-lbl { font-size: 0.8rem; color: var(--secondary-text-color, #475569); font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
        .soon-inline { font-weight: 500; font-size: 0.72rem; opacity: 0.85; }
        .section-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 8px; }
        .sec-title { margin: 0; font-size: 1.04rem; font-weight: 700; }
        .btn-link { border: none; background: transparent; color: var(--primary-color, #2563EB); font-size: 0.82rem; font-weight: 600; cursor: pointer; padding: 3px 6px; }
        .btn-ghost { border: 1px solid var(--divider-color, rgba(128,128,128,0.28)); background: transparent; color: inherit; border-radius: 7px; padding: 3px 9px; font-size: 0.8rem; font-weight: 600; cursor: pointer; }
        .ov-event-row { display: flex; align-items: center; gap: 10px; padding: 8px 10px; border-radius: 10px; border: 1px solid var(--divider-color, rgba(128,128,128,0.18)); background: var(--secondary-background-color, rgba(128,128,128,0.04)); }
        .ov-event-mid { flex: 1; min-width: 0; }
        .ov-event-mid .ev-title { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; font-size: 0.92rem; }
        .countdown-pill { flex-shrink: 0; white-space: nowrap; }
        .v03-slot-note { font-size: 0.76rem; color: var(--secondary-text-color, #64748b); padding-top: 2px; }
        .family-row { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }
        .family-card { border: 1px solid var(--divider-color, rgba(128,128,128,0.20)); background: var(--secondary-background-color, rgba(128,128,128,0.04)); color: inherit; border-radius: 10px; padding: 9px 10px; display: flex; align-items: center; gap: 9px; text-align: left; cursor: pointer; }
        .avatar-circle { width: 34px; height: 34px; border-radius: 999px; display: grid; place-items: center; font-weight: 700; font-size: 0.82rem; flex-shrink: 0; }
        .family-info { min-width: 0; }
        .calendar-toolbar { display: flex; flex-direction: column; gap: 7px; margin-bottom: 10px; padding: 8px 10px; }
        .cal-row-1, .cal-row-2 { display: flex; align-items: center; justify-content: space-between; gap: 6px; width: 100%; }
        .cal-nav-left, .cal-nav-right { display: flex; align-items: center; gap: 5px; min-width: 0; }
        .cal-step { padding: 4px 10px; font-weight: 700; font-size: 1rem; line-height: 1.1; }
        .cal-today-btn { padding: 5px 9px; font-size: 0.82rem; font-weight: 600; white-space: nowrap; }
        .date-pick-btn { position: relative; display: inline-flex; align-items: center; justify-content: center; width: 34px; height: 32px; padding: 0; overflow: hidden; cursor: pointer; }
        .quick-date-input { position: absolute; inset: 0; opacity: 0; width: 100%; height: 100%; cursor: pointer; border: none; padding: 0; }
        .cal-view-seg { flex: 1; min-width: 0; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); }
        .cal-view-seg .seg-btn { padding: 5px 4px; font-size: 0.82rem; text-align: center; white-space: nowrap; }
        .cal-tools-wrap { position: relative; flex-shrink: 0; }
        .cal-tools-btn { padding: 5px 10px; font-size: 0.82rem; font-weight: 600; white-space: nowrap; }
        .cal-tools-menu { position: absolute; right: 0; top: calc(100% + 4px); z-index: 40; min-width: 175px; padding: 5px; display: flex; flex-direction: column; gap: 3px; box-shadow: 0 8px 24px rgba(15, 23, 42, 0.16); }
        .cal-menu-item { border: none; background: transparent; color: inherit; text-align: left; padding: 7px 9px; border-radius: 7px; font-size: 0.84rem; font-weight: 600; cursor: pointer; }
        .cal-menu-item:hover, .cal-menu-item.active { background: rgba(37, 99, 235, 0.14); color: var(--primary-color, #2563EB); }
        .period-label { font-weight: 700; font-size: 0.94rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; text-align: center; }
        .btn, .icon-btn, .seg-btn, .chip { border: 1px solid var(--divider-color, rgba(128,128,128,0.3)); background: var(--card-background-color, #fff); color: inherit; border-radius: 8px; padding: 6px 10px; font-size: 0.88rem; cursor: pointer; }
        .btn.primary, .seg-btn.active, .chip.active { background: var(--primary-color, #2563EB); color: #fff; border-color: transparent; font-weight: 600; }
        .danger-btn { color: var(--error-color, #dc2626); border-color: rgba(220,38,38,0.4); }
        .segmented { display: inline-flex; flex-wrap: wrap; background: var(--secondary-background-color, rgba(128,128,128,0.12)); padding: 3px; border-radius: 10px; gap: 2px; }
        .seg-btn { border: none; background: transparent; padding: 5px 9px; border-radius: 7px; }
        .stats-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; }
        .stat-card { text-align: left; cursor: pointer; display: flex; flex-direction: column; gap: 4px; color: inherit; }
        .stat-icon { font-size: 1.35rem; }
        .stat-val { font-size: 1.35rem; font-weight: 700; color: var(--primary-color, #2563EB); }
        .stat-val.soon-text { font-size: 0.92rem; color: var(--secondary-text-color, #64748b); }
        .stat-lbl { font-size: 0.86rem; color: var(--secondary-text-color, #475569); font-weight: 600; }
        .bottom-nav { display: none; }
        .more-backdrop { position: fixed; inset: 0; background: rgba(0,0,0,0.46); z-index: 98; display: flex; align-items: flex-end; justify-content: center; padding: 10px 10px calc(74px + env(safe-area-inset-bottom, 0px)); }
        .more-sheet { width: 100%; max-width: 480px; }
        .more-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }
        .more-tile { border: 1px solid var(--divider-color, rgba(128,128,128,0.22)); background: var(--secondary-background-color, rgba(128,128,128,0.06)); color: inherit; border-radius: 12px; padding: 10px 6px; display: flex; flex-direction: column; align-items: center; gap: 4px; cursor: pointer; }
        .more-tile.active { background: var(--primary-color, #2563EB); color: #fff; border-color: transparent; }
        .more-icon { font-size: 1.3rem; }
        .more-label { font-size: 0.78rem; font-weight: 600; text-align: center; line-height: 1.2; }
        .month-layout { display: grid; grid-template-columns: minmax(0, 1.7fr) minmax(320px, 1fr); gap: 14px; align-items: start; }
        .weekday-row, .month-grid { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 6px; }
        .weekday-head { text-align: center; font-weight: 700; font-size: 0.84rem; padding: 4px 0; color: var(--secondary-text-color, #475569); }
        .weekday-head.sunday, .sunday-text { color: var(--error-color, #dc2626) !important; }
        .day-cell { text-align: left; height: 64px; min-height: 64px; padding: 4px 5px; border-radius: 9px; border: 1px solid var(--divider-color, rgba(128,128,128,0.22)); background: var(--secondary-background-color, rgba(128,128,128,0.04)); color: inherit; cursor: pointer; display: flex; flex-direction: column; justify-content: space-between; overflow: hidden; box-sizing: border-box; }
        .day-cell.outside { opacity: 0.42; }
        .day-cell.selected, .week-card.selected { background: rgba(37, 99, 235, 0.14); border-color: var(--primary-color, #2563EB); }
        .day-cell.today, .week-card.today { border: 2px solid var(--primary-color, #2563EB); }
        .day-cell.is-leap { border-style: dashed; }
        .cell-top { display: flex; justify-content: space-between; align-items: center; gap: 2px; }
        .solar-num { font-size: 1.08rem; font-weight: 700; line-height: 1.1; }
        .cell-lunar { font-size: 0.72rem; color: var(--secondary-text-color, #475569); display: flex; align-items: center; gap: 3px; }
        .cell-lunar.first-lunar { color: var(--primary-color, #2563EB); font-weight: 700; }
        .leap-tag { font-size: 0.6rem; padding: 0 3px; border-radius: 4px; background: rgba(147, 51, 234, 0.18); color: #a855f7; font-weight: 600; }
        .hd-dot { width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; display: inline-block; }
        .good { background: #16a34a; color: #fff; }
        .bad { background: #dc2626; color: #fff; }
        .pill-warn { background: rgba(245, 158, 11, 0.22); color: #b45309; }
        .pill-pending { background: rgba(37, 99, 235, 0.14); color: #2563EB; }
        :host([data-dark="true"]) .pill-warn { color: #fcd34d; }
        :host([data-dark="true"]) .pill-pending { color: #60a5fa; }
        .cell-badges { display: flex; flex-wrap: wrap; align-items: center; gap: 2px; margin-top: 2px; width: 100%; }
        .badge-icon { display: inline-flex; align-items: center; justify-content: center; width: 17px; height: 17px; border-radius: 5px; flex-shrink: 0; }
        .badge { display: inline-flex; align-items: center; gap: 4px; font-size: 0.74rem; padding: 2px 7px; border-radius: 6px; font-weight: 600; }
        .badge-more { font-size: 0.62rem; padding: 0 4px; border-radius: 4px; background: var(--secondary-background-color, rgba(128,128,128,0.2)); color: var(--secondary-text-color, inherit); font-weight: 700; }
        .legend { display: flex; flex-wrap: wrap; gap: 8px 12px; margin-top: 8px; font-size: 0.76rem; color: var(--secondary-text-color, #475569); }
        .legend-item { display: inline-flex; align-items: center; gap: 4px; }
        .month-ev-btn { width: 100%; text-align: left; cursor: pointer; color: inherit; }
        .day-nav-bar { display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 0 2px; }
        .day-events-card { padding: 9px 11px; }
        .btn-compact { padding: 4px 10px; font-size: 0.8rem; }
        .tearoff-sheet { border-radius: 16px; overflow: hidden; border: 1px solid #d97706; box-shadow: 0 6px 20px rgba(165, 30, 36, 0.16); background: #FFF8E7; color: #1F2937; touch-action: pan-y; }
        .tearoff-header { background: linear-gradient(135deg, #991B1B, #A51E24); color: #FDE047; padding: 8px 14px; font-weight: 800; letter-spacing: 0.04em; display: flex; align-items: center; justify-content: space-between; font-size: 0.94rem; }
        .tearoff-hd { font-size: 0.74rem; padding: 2px 8px; border-radius: 999px; font-weight: 700; }
        .tearoff-hd.is-good { background: #16a34a; color: #fff; }
        .tearoff-hd.is-bad { background: rgba(255,255,255,0.2); color: #FEF08A; }
        .tearoff-body { padding: 12px 12px 10px; text-align: center; display: flex; flex-direction: column; align-items: center; gap: 4px; }
        .tearoff-weekday { font-size: 1.1rem; font-weight: 700; color: #374151; }
        .tearoff-weekday.is-sunday { color: #A51E24; }
        .tearoff-solar { font-size: clamp(4rem, 13vw, 5.4rem); font-weight: 800; line-height: 0.96; color: #A51E24; margin: 2px 0; }
        .tearoff-lunar { font-size: 1.06rem; font-weight: 600; color: #1F2937; background: rgba(165, 30, 36, 0.08); padding: 3px 12px; border-radius: 999px; }
        .tearoff-lunar strong { color: #991B1B; }
        .tearoff-meta { font-size: 0.82rem; color: #6B7280; }
        .tearoff-canchi { display: flex; flex-wrap: wrap; justify-content: center; gap: 4px 12px; margin-top: 4px; padding-top: 6px; border-top: 1px dashed rgba(165,30,36,0.25); font-size: 0.82rem; color: #374151; }
        .detail-group { padding: 10px 12px; }
        .group-summary { font-weight: 700; cursor: pointer; font-size: 0.94rem; list-style: none; display: flex; align-items: center; justify-content: space-between; }
        .group-summary::-webkit-details-marker { display: none; }
        .group-summary::after { content: "▾"; font-size: 0.85rem; opacity: 0.7; }
        .detail-group[open] > .group-summary::after { content: "▴"; }
        .group-body { margin-top: 8px; }
        .demo-banner { margin-top: 10px; padding: 8px 10px; border-radius: 8px; background: rgba(245, 158, 11, 0.18); color: #b45309; font-size: 0.82rem; }
        :host([data-dark="true"]) .demo-banner { color: #fbbf24; }
        .week-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 10px; }
        .week-card { text-align: left; cursor: pointer; display: flex; flex-direction: column; gap: 6px; color: inherit; }
        .week-head { display: flex; justify-content: space-between; align-items: center; }
        .week-solar { font-size: 1.25rem; font-weight: 700; }
        .pill { font-size: 0.74rem; padding: 2px 8px; border-radius: 999px; font-weight: 600; white-space: nowrap; }
        .year-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; }
        .ym-title { background: none; border: none; color: inherit; font-weight: 700; font-size: 1rem; margin-bottom: 6px; cursor: pointer; padding: 0; }
        .mini-weekdays, .mini-grid { display: grid; grid-template-columns: repeat(7, 1fr); gap: 2px; text-align: center; font-size: 0.74rem; }
        .mini-day { border: none; background: transparent; color: inherit; border-radius: 5px; padding: 3px 0; cursor: pointer; }
        .mini-day.today { background: var(--primary-color, #0284c7); color: #fff !important; font-weight: 700; }
        .detail-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-start; gap: 10px; margin-bottom: 10px; }
        .detail-weekday { font-size: 1.2rem; font-weight: 700; }
        .detail-lunar { color: var(--secondary-text-color, #475569); margin-top: 2px; }
        .detail-holidays { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }
        .section-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 10px; margin-top: 10px; }
        .info-box, .info-block { background: var(--secondary-background-color, rgba(128,128,128,0.06)); border-radius: 10px; padding: 10px; font-size: 0.88rem; line-height: 1.45; }
        .info-block { margin-top: 10px; }
        .box-title { font-weight: 700; margin-bottom: 5px; }
        .hours-wrap { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 4px; }
        .hour-chip { font-size: 0.76rem; padding: 3px 7px; border-radius: 6px; }
        .rule-note, .muted-text { font-size: 0.8rem; color: var(--secondary-text-color, #475569); margin-top: 4px; }
        .tool-form { display: flex; flex-wrap: wrap; gap: 10px; align-items: flex-end; margin: 12px 0; }
        .tool-form label, #settings-form label { display: flex; flex-direction: column; gap: 4px; font-size: 0.84rem; max-width: 100%; }
        input, select, textarea { padding: 6px 8px; border-radius: 8px; border: 1px solid var(--divider-color, rgba(128,128,128,0.3)); background: var(--card-background-color, #fff); color: inherit; font: inherit; max-width: 100%; }
        label.check-row { flex-direction: row !important; align-items: center !important; gap: 6px !important; }
        .kpi-row, .chips, .ev-actions { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
        .filter-bar { display: flex; flex-direction: column; gap: 8px; margin-bottom: 12px; }
        .stack-gap { display: flex; flex-direction: column; gap: 14px; }
        .event-list-wrap { display: flex; flex-direction: column; gap: 8px; }
        .event-row { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; padding: 10px; border-radius: 10px; border: 1px solid var(--divider-color, rgba(128,128,128,0.22)); background: var(--secondary-background-color, rgba(128,128,128,0.04)); }
        .event-row.is-disabled { opacity: 0.58; }
        .ev-left { display: flex; gap: 10px; align-items: flex-start; }
        .ev-icon { width: 34px; height: 34px; border-radius: 9px; display: grid; place-items: center; font-size: 16px; flex-shrink: 0; }
        .ev-title { font-weight: 700; }
        .mig-table { width: 100%; border-collapse: collapse; font-size: 0.84rem; }
        .mig-table th, .mig-table td { padding: 8px; border-bottom: 1px solid var(--divider-color, rgba(128,128,128,0.2)); text-align: left; }
        .result-box, .good-row { padding: 10px; border-radius: 10px; background: var(--secondary-background-color, rgba(128,128,128,0.06)); margin-top: 10px; }
        .good-row { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; }
        .error-banner { background: rgba(220,38,38,0.14); color: var(--error-color, #dc2626); padding: 10px; border-radius: 8px; margin-bottom: 10px; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; }
        .state-error { border-color: rgba(220,38,38,0.45); }
        .notice-banner { background: rgba(34,197,94,0.16); color: #15803d; padding: 10px; border-radius: 8px; margin-bottom: 10px; }
        :host([data-dark="true"]) .notice-banner { color: #86efac; }
        .modal-backdrop { position: fixed; inset: 0; background: rgba(0,0,0,0.52); display: flex; align-items: center; justify-content: center; padding: 12px; z-index: 120; }
        .modal-sheet { max-width: 720px; width: 100%; max-height: 90vh; overflow-y: auto; }
        .smart-modal { max-width: 600px; max-height: 90dvh; padding: 0; display: flex; flex-direction: column; overflow: hidden; }
        .modal-head { flex: 0 0 auto; display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 12px 14px; border-bottom: 1px solid var(--divider-color, rgba(128,128,128,0.2)); }
        .smart-form { flex: 1 1 auto; min-height: 0; display: flex; flex-direction: column; gap: 10px; padding: 12px 14px; overflow-y: auto; -webkit-overflow-scrolling: touch; touch-action: pan-y; }
        .rem-offsets-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px 8px; }
        .rem-channels-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px 10px; }
        .school-table-compact { width: 100%; border-collapse: collapse; font-size: 0.76rem; }
        .school-table-compact th, .school-table-compact td { border: 1px solid var(--divider-color, rgba(128,128,128,0.2)); padding: 3px; text-align: center; vertical-align: middle; min-width: 54px; }
        .school-table-compact .sc-period-col { position: sticky; left: 0; background: var(--card-background-color, #fff); font-weight: 700; min-width: 34px; width: 34px; z-index: 2; }
        .school-table-compact .is-today-col { background: rgba(37,99,235,0.08); }
        .school-cell-btn { width: 100%; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px; padding: 4px 3px; border-radius: 6px; border: 1px solid transparent; border-left: 3px solid var(--subj-color, #2563EB); color: inherit; cursor: pointer; font-size: 0.72rem; font-weight: 600; line-height: 1.15; }
        .school-cell-btn.is-cancelled { opacity: 0.5; text-decoration: line-through; }
        .sc-subj-txt { display: block; max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
        :host([data-dark="true"]) .school-table-compact .sc-period-col { background: #1e293b; }
        .smart-form label { display: flex; flex-direction: column; gap: 4px; font-size: 0.84rem; font-weight: 600; }
        .form-row-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }
        .form-row-2-keep { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; align-items: end; }
        .lunar-inputs { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px; }
        .form-block { display: flex; flex-direction: column; gap: 4px; }
        .check-chip { display: inline-flex; align-items: center; gap: 4px; padding: 4px 8px; border-radius: 999px; border: 1px solid var(--divider-color, rgba(128,128,128,0.28)); background: var(--secondary-background-color, rgba(128,128,128,0.06)); font-size: 0.78rem; cursor: pointer; font-weight: 500; }
        .conv-preview { display: inline-flex; align-items: center; gap: 6px; margin-top: 6px; padding: 6px 10px; border-radius: 8px; background: rgba(37,99,235,0.10); color: var(--primary-color, #2563EB); font-size: 0.8rem; }
        :host([data-dark="true"]) .conv-preview { color: #93c5fd; }
        .rem-box { padding: 10px; border-radius: 10px; border: 1px solid var(--divider-color, rgba(128,128,128,0.22)); background: var(--secondary-background-color, rgba(128,128,128,0.04)); }
        .ev-advanced { padding: 8px 10px; border-radius: 10px; border: 1px dashed var(--divider-color, rgba(128,128,128,0.3)); }
        .modal-footer { position: sticky; bottom: 0; background: var(--card-background-color, #ffffff); border-top: 1px solid var(--divider-color, rgba(128,128,128,0.2)); padding: 10px 14px calc(10px + env(safe-area-inset-bottom, 0px)); margin: 6px -14px 0; display: flex; justify-content: flex-end; gap: 8px; z-index: 5; }
        .ocr-modal { max-width: 640px; width: 100%; max-height: 90dvh; display: flex; flex-direction: column; overflow: hidden; padding: 0; }
        .ocr-modal-head { flex: 0 0 auto; border-bottom: 1px solid var(--divider-color, rgba(128,128,128,0.2)); padding: 10px 14px; }
        .ocr-tabs { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px; }
        .ocr-tab-btn { padding: 7px 10px; border-radius: 8px; border: 1px solid var(--divider-color, rgba(128,128,128,0.25)); background: transparent; color: inherit; font-weight: 600; font-size: 0.84rem; cursor: pointer; }
        .ocr-tab-btn.active { background: var(--primary-color, #2563EB); color: #fff; border-color: transparent; }
        .ocr-modal-body { flex: 1 1 auto; min-height: 0; overflow-y: auto; -webkit-overflow-scrolling: touch; overscroll-behavior: contain; touch-action: pan-y; padding: 12px 14px; }
        .ocr-modal-foot { flex: 0 0 auto; border-top: 1px solid var(--divider-color, rgba(128,128,128,0.2)); padding: 10px 14px calc(10px + env(safe-area-inset-bottom, 0px)); background: var(--card-background-color, #ffffff); display: flex; justify-content: flex-end; gap: 8px; flex-wrap: wrap; }
        .ocr-day-card { padding: 8px 10px; border-radius: 10px; border: 1px solid var(--divider-color, rgba(128,128,128,0.22)); background: var(--secondary-background-color, rgba(128,128,128,0.04)); }
        .ocr-row-btn { width: 100%; display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 6px 8px; border-radius: 8px; border: 1px solid var(--divider-color, rgba(128,128,128,0.18)); background: var(--card-background-color, #fff); color: inherit; cursor: pointer; font-size: 0.82rem; }
        :host([data-dark="true"]) .ocr-modal-foot { background: #1e293b; }
        :host([data-dark="true"]) .ocr-row-btn { background: #0f172a; }
        .ev-stats-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; }
        .ev-stat { padding: 9px 10px; display: flex; flex-direction: column; gap: 2px; }
        .ev-stat-val { font-size: 1.2rem; font-weight: 800; line-height: 1.1; }
        .ev-stat-lbl { font-size: 0.76rem; color: var(--secondary-text-color, #475569); font-weight: 600; }
        .search-wrap { position: relative; display: flex; align-items: center; }
        .search-ico { position: absolute; left: 10px; opacity: 0.55; pointer-events: none; display: inline-flex; }
        #event-search-input, #rem-search-input { width: 100%; padding-left: 30px; }
        .filter-selects { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }
        .ev-card { padding: 10px; display: flex; flex-direction: column; gap: 8px; }
        .ev-card.is-disabled { opacity: 0.58; }
        .ev-card-main { display: flex; align-items: flex-start; gap: 10px; cursor: pointer; }
        .ev-card-body { flex: 1; min-width: 0; }
        .ev-card-top { display: flex; align-items: flex-start; justify-content: space-between; gap: 8px; }
        .ev-card-meta { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 4px; }
        .mini-tag { font-size: 0.7rem; padding: 1px 7px; border-radius: 999px; background: var(--secondary-background-color, rgba(128,128,128,0.12)); color: var(--secondary-text-color, #475569); font-weight: 600; }
        .mini-tag.is-on { background: rgba(22,163,74,0.15); color: #15803d; }
        :host([data-dark="true"]) .mini-tag.is-on { color: #86efac; }
        .ev-card-foot { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 6px; padding-top: 6px; border-top: 1px solid var(--divider-color, rgba(128,128,128,0.16)); }
        .danger-text { color: var(--error-color, #dc2626); }
        .rem-snooze-row { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; }
        .rem-snooze-sel { display: inline-flex; align-items: center; gap: 6px; font-size: 0.8rem; color: var(--secondary-text-color, #475569); }
        .admin-member-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 8px; }
        .student-bar { display: flex; flex-wrap: wrap; gap: 6px; padding: 8px 10px; }
        .school-toolbar .cal-row-2 { flex-wrap: wrap; }
        .school-toolbar .cal-view-seg { min-width: 180px; }
        .stu-pill { display: inline-flex; align-items: center; gap: 6px; border: 1px solid var(--divider-color, rgba(128,128,128,0.28)); background: var(--secondary-background-color, rgba(128,128,128,0.06)); color: inherit; border-radius: 999px; padding: 6px 12px; font-size: 0.84rem; font-weight: 600; cursor: pointer; }
        .stu-pill.active { background: var(--stu-color, var(--primary-color, #2563EB)); color: #fff; border-color: transparent; }
        .school-table-wrap { overflow-x: auto; }
        .school-table { width: 100%; border-collapse: collapse; font-size: 0.8rem; table-layout: fixed; min-width: 720px; }
        .school-table th, .school-table td { border: 1px solid var(--divider-color, rgba(128,128,128,0.22)); padding: 6px; vertical-align: top; }
        .school-table th { text-align: center; background: var(--secondary-background-color, rgba(128,128,128,0.06)); }
        .school-table th.is-today-col { background: rgba(37,99,235,0.12); color: var(--primary-color, #2563EB); }
        .sc-period-col { width: 58px; font-weight: 700; text-align: center; background: var(--secondary-background-color, rgba(128,128,128,0.04)); }
        .school-session-head td { font-weight: 700; font-size: 0.78rem; padding: 5px 8px; background: rgba(37,99,235,0.08); color: var(--primary-color, #2563EB); }
        .school-cell-chip { padding: 4px 6px; border-radius: 6px; background: var(--secondary-background-color, rgba(128,128,128,0.06)); margin-bottom: 4px; }
        .school-cell-chip.is-cancelled { opacity: 0.55; text-decoration: line-through; }
        .sc-subj { font-weight: 700; font-size: 0.8rem; }
        .sc-mini-act { display: flex; gap: 6px; margin-top: 2px; }
        .school-mobile-only { display: none; }
        .mob-week-strip { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 4px; padding: 6px; }
        .mob-day-btn { border: 1px solid var(--divider-color, rgba(128,128,128,0.22)); background: transparent; color: inherit; border-radius: 8px; padding: 6px 2px; display: flex; flex-direction: column; align-items: center; gap: 2px; font-size: 0.72rem; cursor: pointer; }
        .mob-day-btn.today { border-color: var(--primary-color, #2563EB); }
        .mob-day-btn.active { background: var(--primary-color, #2563EB); color: #fff; border-color: transparent; }
        @media (max-width: 980px) {
          .school-desktop-only { display: none; }
          .school-mobile-only { display: flex; }
          .app-shell { grid-template-columns: 1fr; }
          .sidebar { display: none; }
          .app-main { padding-bottom: calc(82px + env(safe-area-inset-bottom, 0px)); }
          .bottom-nav {
            position: fixed; left: 0; right: 0; bottom: 0; z-index: 97;
            display: grid; grid-template-columns: repeat(5, minmax(0, 1fr));
            background: var(--card-background-color, #ffffff);
            border-top: 1px solid var(--divider-color, rgba(15,23,42,0.14));
            padding: 6px 4px calc(6px + env(safe-area-inset-bottom, 0px));
            box-shadow: 0 -2px 12px rgba(0,0,0,0.08);
          }
          .bnav-btn { border: none; background: transparent; color: var(--secondary-text-color, #64748b); display: flex; flex-direction: column; align-items: center; gap: 2px; padding: 4px 2px; cursor: pointer; font-size: 0.72rem; font-weight: 600; }
          .bnav-btn.active { color: var(--primary-color, #2563EB); }
          .bnav-icon { font-size: 1.15rem; line-height: 1.1; }
          .bnav-label { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 100%; }
          .stats-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
          .month-layout { grid-template-columns: 1fr; }
        }
        @media (max-width: 600px) {
          :host { padding: 8px; font-size: 14px; }
          .card { padding: 10px; border-radius: 12px; }
          .ev-stats-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
          .form-row-2 { grid-template-columns: 1fr; }
          .modal-backdrop { padding: 6px; align-items: flex-end; }
          .smart-modal { max-height: 92vh; border-radius: 16px 16px 12px 12px; }
          .account-name { display: none; }
          .weekday-row, .month-grid { gap: 3px; }
          .day-cell { height: 52px; min-height: 52px; padding: 3px; border-radius: 8px; }
          .solar-num { font-size: 0.94rem; }
          .cell-lunar { font-size: 0.64rem; }
          .badge-icon { width: 14px; height: 14px; }
          .period-label { font-size: 0.86rem; }
        }
      </style>
      <div class="container">
        ${this._renderHeader()}
        <div class="app-shell">
          ${this._renderSidebar()}
          <main class="app-main">
            ${this._renderCalendarToolbar()}
            ${this._notice ? `<div class="notice-banner">${escapeHtml(this._notice)}</div>` : ""}
            ${showTopError ? `<div class="error-banner"><span>${escapeHtml(this._error)}</span><button type="button" class="btn" data-action="retry-load">Thử lại</button></div>` : ""}
            ${(this._loading || this._bootstrapping) && !this._viewData && this._section === "calendar" && this._tool === "calendar" ? this._renderStateCard({ state: "loading", title: "Đang tải dữ liệu Lịch vạn niên..." }) : this._renderBody()}
          </main>
        </div>
        ${this._renderBottomNav()}
        ${this._renderMoreSheet()}
        ${showDayModal ? `<div class="modal-backdrop" data-action="close-modal"><div class="modal-sheet">${this._renderDayDetailCard(this._selectedDay, true)}</div></div>` : ""}
        ${this._showEventModal ? this._renderEventModal() : ""}
        ${this._inspectingSchool ? this._renderSchoolDetailModal() : ""}
        ${this._renderEventDetailModal()}
        ${this._renderSchoolModal()}
        ${this._renderExtraModal()}
        ${this._renderOcrModal()}
        ${this._renderExceptionModal()}
        ${this._renderMemberModal()}
      </div>
    `;
    this._bindEvents();
  }

  _bindEvents() {
    if (!this.shadowRoot) return;
    this.shadowRoot.querySelectorAll("[data-action]").forEach((el) => {
      const action = el.getAttribute("data-action");
      if (action === "quick-date") {
        el.addEventListener("change", async (ev) => {
          const val = ev.currentTarget.value;
          if (!val) return;
          this._cursor = parseIsoDate(val);
          this._tool = "calendar";
          await Promise.all([this._loadCurrentView(), this._loadDayDetail(this._cursor, this._shouldOpenDayModal())]);
        });
        return;
      }
      if (action === "school-quick-date") {
        el.addEventListener("change", async (ev) => {
          const val = ev.currentTarget.value;
          if (!val) return;
          this._schoolDate = val;
          this._schoolSelectedDay = val;
          await this._loadSchool();
        });
        return;
      }
      if (action === "mig-select") {
        el.addEventListener("change", (ev) => {
          const eid = ev.currentTarget.getAttribute("data-eid");
          if (ev.currentTarget.checked) this._selectedMigrationIds.add(eid);
          else this._selectedMigrationIds.delete(eid);
        });
        return;
      }
      el.addEventListener("click", async (ev) => {
        const target = ev.currentTarget;
        this._notice = "";
        if (action === "close-modal") {
          if (ev.target !== el && el.classList.contains("modal-backdrop")) return;
          this._showDetailModal = false;
          this._render();
          return;
        }
        if (action === "close-event-modal") {
          if (ev.target !== el && el.classList.contains("modal-backdrop")) return;
          this._showEventModal = false;
          this._editingEvent = null;
          this._render();
          return;
        }
        if (action === "close-more") {
          if (ev.target !== el && el.classList.contains("more-backdrop")) return;
          this._showMoreSheet = false;
          this._render();
          return;
        }
        if (action === "toggle-overview-events") {
          this._overviewShowAllEvents = !this._overviewShowAllEvents;
          this._render();
          return;
        }
        if (action === "toggle-more") {
          this._showMoreSheet = !this._showMoreSheet;
          this._render();
          return;
        }
        if (action === "toggle-cal-tools") {
          this._showCalTools = !this._showCalTools;
          this._render();
          return;
        }
        if (action === "toggle-menu") this._toggleSidebar();
        else if (action === "retry-load") await this._retryActiveSection();
        else if (action === "retry-day") await this._loadDayDetail(this._cursor, this._showDetailModal || this._shouldOpenDayModal());
        else if (action === "today") await this._goToday();
        else if (action === "prev") await this._navigate(-1);
        else if (action === "next") await this._navigate(1);
        else if (action === "day-prev") { this._view = "day"; await this._navigate(-1); }
        else if (action === "day-next") { this._view = "day"; await this._navigate(1); }
        else if (action === "back-to-month") {
          const ret = this._monthReturnCursor || { year: this._cursor.year, month: this._cursor.month, day: 1 };
          this._cursor = { year: ret.year, month: ret.month, day: 1 };
          this._view = "month";
          this._viewData = null;
          this._showDetailModal = false;
          await this._loadCurrentView();
        }
        else if (action === "section") { this._showCalTools = false; await this._switchSection(target.getAttribute("data-section") || "calendar"); }
        else if (action === "view") {
          this._showCalTools = false;
          const nextView = target.getAttribute("data-view") || "month";
          this._tool = "calendar";
          if (this._view !== nextView) {
            this._view = nextView;
            this._viewData = null;
          }
          this._showDetailModal = false;
          await this._loadCurrentView();
        } else if (action === "tool") {
          this._showCalTools = false;
          this._tool = target.getAttribute("data-tool") || "converter";
          this._showDetailModal = false;
          this._render();
        } else if (action === "select-day") {
          if (this._view === "month") {
            this._monthReturnCursor = { year: this._cursor.year, month: this._cursor.month, day: 1 };
          }
          this._cursor = { year: Number(target.getAttribute("data-year")), month: Number(target.getAttribute("data-month")), day: Number(target.getAttribute("data-day")) };
          this._selectedIso = toIsoDate(this._cursor.year, this._cursor.month, this._cursor.day);
          this._tool = "calendar";
          this._view = "day";
          this._viewData = null;
          this._showDetailModal = false;
          await this._loadCurrentView();
        } else if (action === "jump-month") {
          this._cursor = { year: Number(target.getAttribute("data-year")), month: Number(target.getAttribute("data-month")), day: 1 };
          this._view = "month";
          this._viewData = null;
          await this._loadCurrentView();
        } else if (action === "jump-date") {
          const iso = target.getAttribute("data-date");
          if (iso) { this._cursor = parseIsoDate(iso); this._selectedIso = iso; this._tool = "calendar"; this._view = "day"; this._viewData = null; await this._loadCurrentView(); }
        } else if (action === "new-event" || action === "add-event-on-date") {
          const isFromCal = action === "add-event-on-date";
          if (isFromCal) {
            const iso = target.getAttribute("data-date") || this._selectedIso;
            this._selectedIso = iso;
          }
          if (!this._eventsData.members.length) await this._loadEvents();
          const lDay = Number(target.getAttribute("data-lunar-day")) || this._todaySummary?.lunar_day || 1;
          const lMon = Number(target.getAttribute("data-lunar-month")) || this._todaySummary?.lunar_month || 1;
          const lYr = Number(target.getAttribute("data-lunar-year")) || "";
          this._editingEvent = {
            category: isFromCal ? "nhac_viec" : "sinh_nhat",
            calendar_type: "solar",
            date: { start_date: this._selectedIso, end_date: this._selectedIso, all_day: true, lunar: { day: lDay, month: lMon, year: lYr } },
          };
          this._eventModalMode = "reminder";
          this._eventDraft = this._initEventDraft(this._editingEvent);
          this._eventConvertPreview = null;
          this._editOccurrenceDate = null;
          this._showDetailModal = false;
          this._showEventModal = true;
          this._render();
          this._refreshEventConvertPreview();
        } else if (action === "open-event-detail") {
          this._detailEventId = target.getAttribute("data-id");
          this._render();
        } else if (action === "close-event-detail") {
          if (ev.target !== el && el.classList.contains("modal-backdrop")) return;
          this._detailEventId = null;
          this._render();
        } else if (action === "edit-event") {
          const id = target.getAttribute("data-id");
          const found = (this._eventsData.events || []).find((x) => x.id === id);
          if (found) {
            this._detailEventId = null;
            this._eventModalMode = "event";
            this._editingEvent = found;
            this._eventDraft = this._initEventDraft(found);
            this._eventConvertPreview = null;
            this._editOccurrenceDate = found.next_occurrence?.occurrence_date || null;
            this._showEventModal = true;
            this._render();
            this._refreshEventConvertPreview();
          }
        } else if (action === "set-draft-caltype") {
          const nextCal = target.getAttribute("data-caltype") || "solar";
          const crudForm = this.shadowRoot.getElementById("event-crud-form");
          if (crudForm && this._eventDraft) {
            const fd = new FormData(crudForm);
            this._eventDraft.title = String(fd.get("title") || "");
            this._eventDraft.category = String(fd.get("category") || this._eventDraft.category);
          }
          if (this._eventDraft) this._eventDraft.calendar_type = nextCal;
          this._eventConvertPreview = null;
          this._render();
          this._refreshEventConvertPreview();
        } else if (action === "toggle-event-rem") {
          const id = target.getAttribute("data-id");
          const nextRem = target.getAttribute("data-rem") === "true";
          const found = (this._eventsData.events || []).find((x) => x.id === id);
          if (found) {
            const updated = { ...found, reminders: { ...(found.reminders || {}), enabled: nextRem } };
            await this._callWS({ type: "ha_family_ai/save_event", event_id: id, scope: "series", event: updated });
            this._notice = nextRem ? "Đã bật nhắc nhở cho sự kiện." : "Đã tắt nhắc nhở cho sự kiện.";
            await Promise.all([this._loadEvents(), this._loadCurrentView()]);
          }
        } else if (action === "toggle-event") {
          await this._callWS({ type: "ha_family_ai/toggle_event", event_id: target.getAttribute("data-id"), enabled: target.getAttribute("data-enabled") === "true" });
          await this._loadEvents();
        } else if (action === "delete-event") {
          this._confirmDeleteEventId = target.getAttribute("data-id");
          this._render();
        } else if (action === "cancel-delete-event") {
          this._confirmDeleteEventId = null;
          this._render();
        } else if (action === "confirm-delete-event") {
          await this._callWS({ type: "ha_family_ai/delete_event", event_id: target.getAttribute("data-id"), scope: "series" });
          this._confirmDeleteEventId = null;
          this._detailEventId = null;
          this._notice = "Đã xóa sự kiện và hủy các nhắc nhở tương lai.";
          await Promise.all([this._loadEvents(), this._loadCurrentView()]);
        } else if (action === "filter-cat") {
          this._eventFilterCategory = target.getAttribute("data-cat") || "all";
          this._render();
        } else if (action === "new-reminder") {
          if (!this._eventsData.members.length) await this._loadEventsSilent();
          this._editingEvent = {
            category: "nhac_viec",
            calendar_type: "solar",
            date: { start_date: this._selectedIso, end_date: this._selectedIso, all_day: false, start_time: "09:00", end_time: "09:30" },
            recurrence: { frequency: "none", interval: 1 },
            reminders: { enabled: true, offsets_days: [0], notify_time: "09:00", tts_time: "19:00", channels: { ha: { enabled: true } } },
          };
          this._eventModalMode = "reminder";
          this._eventDraft = this._initEventDraft(this._editingEvent);
          this._eventModalMode = "event";
          this._eventConvertPreview = null;
          this._editOccurrenceDate = null;
          this._showEventModal = true;
          this._render();
          this._refreshEventConvertPreview();
        } else if (action === "edit-rem") {
          const id = target.getAttribute("data-id");
          const occ = target.getAttribute("data-occ");
          const found = (this._eventsData.events || []).find((x) => x.id === id);
          if (found) {
            this._eventModalMode = "reminder";
            this._editingEvent = found;
            this._eventDraft = this._initEventDraft(found);
            this._eventConvertPreview = null;
            this._editOccurrenceDate = occ || found.next_occurrence?.occurrence_date || null;
            this._showEventModal = true;
            this._render();
            this._refreshEventConvertPreview();
          }
        } else if (action === "filter-rem") {
          this._remFilter = target.getAttribute("data-filter") || "all";
          this._render();
        } else if (action === "delete-rem") {
          this._confirmDeleteRemKey = target.getAttribute("data-key");
          this._render();
        } else if (action === "cancel-delete-rem") {
          this._confirmDeleteRemKey = null;
          this._render();
        } else if (action === "confirm-delete-rem") {
          const id = target.getAttribute("data-id");
          const occ = target.getAttribute("data-occ");
          const scope = target.getAttribute("data-scope") || "series";
          await this._callWS({ type: "ha_family_ai/delete_event", event_id: id, scope, ...(scope === "single" && occ ? { occurrence_date: occ } : {}) });
          this._confirmDeleteRemKey = null;
          this._notice = scope === "single" ? `Đã hủy lần nhắc ${formatViDate(occ)}.` : "Đã xóa nhắc việc và hủy chuỗi lặp.";
          await Promise.all([this._loadReminders(), this._loadEventsSilent(), this._loadCurrentView()]);
        } else if (action === "snooze-rem") {
          const mins = Number(target.getAttribute("data-mins") || this._remSnoozeMins || 15);
          await this._callWS({ type: "ha_family_ai/snooze_reminder", event_id: target.getAttribute("data-id"), occurrence_date: target.getAttribute("data-occ"), minutes: mins });
          this._notice = `Đã hoãn nhắc lại sau ${mins} phút.`;
          await this._loadReminders();
        } else if (action === "complete-rem") {
          await this._callWS({ type: "ha_family_ai/complete_reminder", event_id: target.getAttribute("data-id"), occurrence_date: target.getAttribute("data-occ") });
          this._notice = "Đã đánh dấu hoàn thành.";
          await Promise.all([this._loadReminders(), this._loadEventsSilent()]);
        } else if (action === "set-theme-override") {
          const nextTheme = target.getAttribute("data-theme") || "auto";
          this._themeOverride = nextTheme;
          try { window.localStorage?.setItem("ha_family_ai_theme", nextTheme); } catch { /* ignore */ }
          this._applyThemeHint();
          this._render();
        } else if (action === "run-dry-run") {
          this._dryRunResult = await this._callWS({ type: "ha_family_ai/dry_run_notifications", hours_ahead: 48 });
          this._notice = `Dry-Run 48h hoàn tất: ${Number(this._dryRunResult?.count || 0)} mục mô phỏng (không gửi thật).`;
          this._render();
        } else if (action === "preview-mig") {
          this._migrationPreview = await this._callWS({ type: "ha_family_ai/preview_migration" });
          this._selectedMigrationIds = new Set((this._migrationPreview.items || []).filter((i) => i.selected_by_default).map((i) => i.legacy_entry_id));
          this._render();
        } else if (action === "apply-mig") {
          const res = await this._callWS({ type: "ha_family_ai/apply_migration", selected_entry_ids: Array.from(this._selectedMigrationIds) });
          this._notice = `Đã import ${res.imported_count} sự kiện (bỏ qua trùng: ${res.skipped_duplicate_count}). Nhắc tự động giữ ở trạng thái Tắt.`;
          this._migrationPreview = await this._callWS({ type: "ha_family_ai/preview_migration" });
          this._render();
        } else if (action === "rollback-mig") {
          const res = await this._callWS({ type: "ha_family_ai/rollback_migration" });
          this._notice = `Đã rollback ${res.removed_count} sự kiện import.`;
          this._migrationPreview = await this._callWS({ type: "ha_family_ai/preview_migration" });
          this._render();
        } else if (action === "export-backup") {
          const bundle = await this._callWS({ type: "ha_family_ai/export_backup" });
          this._backupJson = JSON.stringify(bundle, null, 2);
          this._notice = `Đã xuất JSON Backup kèm SHA256 (${bundle.sha256.slice(0, 12)}...).`;
          this._render();
        } else if (action === "restore-backup") {
          this._confirmRestoreBackup = true;
          this._render();
        } else if (action === "cancel-restore-backup") {
          this._confirmRestoreBackup = false;
          this._render();
        } else if (action === "confirm-restore-backup") {
          const area = this.shadowRoot.getElementById("backup-json-area");
          try {
            const parsed = JSON.parse(area?.value || "{}");
            const res = await this._callWS({ type: "ha_family_ai/restore_backup", bundle: parsed });
            this._confirmRestoreBackup = false;
            this._notice = `Khôi phục thành công ${res.events_count} sự kiện.`;
            await Promise.all([this._loadEventsSilent(), this._loadRemindersSilent(), this._loadSchoolSilent()]);
          } catch (err) {
            this._error = err?.message || "JSON backup hoặc SHA256 không hợp lệ.";
          }
          this._render();
        } else if (action === "school-student") {
          this._schoolStudentId = target.getAttribute("data-student") || "all";
          this._section = "study_schedule";
          await this._loadSchool();
        } else if (action === "school-mode") {
          this._schoolMode = target.getAttribute("data-mode") || "week";
          await this._loadSchool();
        } else if (action === "school-prev") {
          this._shiftSchoolDate(-1);
        } else if (action === "school-next") {
          this._shiftSchoolDate(1);
        } else if (action === "school-today") {
          this._schoolDate = this._todaySummary?.solar_date || this._selectedIso;
          this._schoolSelectedDay = this._schoolDate;
          await this._loadSchool();
        } else if (action === "school-select-day") {
          this._schoolSelectedDay = target.getAttribute("data-date");
          this._render();
        } else if (action === "new-school") {
          const wd = target.getAttribute("data-weekday");
          this._editingSchedule = { weekday: wd !== null ? Number(wd) : 0, period: 1, start_time: "07:15", end_time: "08:00" };
          this._schoolBatchRows = 1;
          this._showSchoolModal = true;
          this._render();
        } else if (action === "add-school-row") {
          this._schoolBatchRows = Math.min(6, (this._schoolBatchRows || 1) + 1);
          this._render();
        } else if (action === "close-school-modal") {
          if (ev.target !== el && el.classList.contains("modal-backdrop")) return;
          this._showSchoolModal = false;
          this._editingSchedule = null;
          this._render();
        } else if (action === "inspect-school") {
          const id = target.getAttribute("data-id");
          const allCls = (this._schoolData?.days || []).flatMap((d) => d.classes || []);
          this._inspectingSchool = allCls.find((c) => c.id === id) || null;
          this._render();
        } else if (action === "close-school-detail") {
          if (ev.target !== el && el.classList.contains("modal-backdrop")) return;
          this._inspectingSchool = null;
          this._render();
        } else if (action === "toggle-multi-day") {
          if (this._eventDraft) {
            this._eventDraft.multi_day = Boolean(target.checked);
            if (!this._eventDraft.multi_day) this._eventDraft.end_date = this._eventDraft.start_date;
            this._render();
          }
        } else if (action === "edit-school") {
          this._inspectingSchool = null;
          const id = target.getAttribute("data-id");
          const allCls = (this._schoolData?.days || []).flatMap((d) => d.classes || []);
          const found = allCls.find((c) => c.id === id);
          if (found) {
            this._editingSchedule = found;
            this._schoolBatchRows = 1;
            this._showSchoolModal = true;
            this._render();
          }
        } else if (action === "delete-school") {
          this._inspectingSchool = null;
          await this._callWS({ type: "ha_family_ai/delete_school_schedule", schedule_id: target.getAttribute("data-id") });
          this._notice = "Đã xóa tiết học.";
          await Promise.all([this._loadSchool(), this._loadCurrentView()]);
        } else if (action === "copy-school-week") {
          const stu = this._schoolStudentId !== "all" ? this._schoolStudentId : (this._schoolData?.students?.[0]?.id || "student_1");
          const curWk = this._schoolData?.week_key;
          const prevDate = shiftSolarDay(parseIsoDate(this._schoolDate).year, parseIsoDate(this._schoolDate).month, parseIsoDate(this._schoolDate).day, -7);
          const prevData = await this._callWS({ type: "ha_family_ai/get_school_view", mode: "week", date: toIsoDate(prevDate.year, prevDate.month, prevDate.day), student_id: stu });
          const res = await this._callWS({ type: "ha_family_ai/copy_school_week", student_id: stu, from_week: prevData.week_key, to_week: curWk, replace_existing: false });
          if (res.requires_confirm) {
            this._copyWeekConfirm = res;
            this._copyWeekConfirm.student_id = stu;
            this._render();
          } else {
            this._notice = `Đã sao chép ${res.copied_count} tiết từ tuần ${res.from_week}.`;
            await Promise.all([this._loadSchool(), this._loadCurrentView()]);
          }
        } else if (action === "confirm-copy-week") {
          const c = this._copyWeekConfirm;
          if (c) {
            const res = await this._callWS({ type: "ha_family_ai/copy_school_week", student_id: c.student_id, from_week: c.from_week, to_week: c.to_week, replace_existing: true });
            this._copyWeekConfirm = null;
            this._notice = `Đã thay thế và sao chép ${res.copied_count} tiết từ tuần ${res.from_week}.`;
            await Promise.all([this._loadSchool(), this._loadCurrentView()]);
          }
        } else if (action === "cancel-copy-week") {
          this._copyWeekConfirm = null;
          this._render();
        } else if (action === "new-school-exc") {
          this._showExceptionModal = true;
          this._render();
        } else if (action === "close-exc-modal") {
          if (ev.target !== el && el.classList.contains("modal-backdrop")) return;
          this._showExceptionModal = false;
          this._render();
        } else if (action === "delete-school-exc") {
          await this._callWS({ type: "ha_family_ai/delete_school_exception", exception_id: target.getAttribute("data-id") });
          this._notice = "Đã xóa ngày nghỉ.";
          await Promise.all([this._loadSchool(), this._loadCurrentView()]);
        } else if (action === "new-member") {
          this._editingMember = { role: "student", color: "#2563EB", enabled: true };
          this._showMemberModal = true;
          this._render();
        } else if (action === "edit-member") {
          const mid = target.getAttribute("data-id");
          const found = (this._settingsData?.family_members || []).find((m) => m.id === mid);
          if (found) {
            this._editingMember = found;
            this._showMemberModal = true;
            this._render();
          }
        } else if (action === "close-member-modal") {
          if (ev.target !== el && el.classList.contains("modal-backdrop")) return;
          this._showMemberModal = false;
          this._editingMember = null;
          this._render();
        } else if (action === "school-subtab") {
          this._schoolSubTab = target.getAttribute("data-subtab") || "school";
          this._render();
        } else if (action === "new-extra") {
          this._editingExtra = { student_id: this._schoolStudentId !== "all" ? this._schoolStudentId : (this._schoolData?.students?.[0]?.id || "student_1"), recurrence: "weekly", interval_weeks: 1, enabled: true };
          this._extraEditScope = "series";
          this._extraOccDate = null;
          this._showExtraModal = true;
          this._render();
        } else if (action === "edit-extra") {
          const eid = target.getAttribute("data-id");
          const found = (this._schoolData?.extra_classes || []).find((x) => x.id === eid);
          if (found) {
            this._editingExtra = found;
            this._extraEditScope = target.getAttribute("data-scope") || "series";
            this._extraOccDate = target.getAttribute("data-date") || null;
            this._showExtraModal = true;
            this._render();
          }
        } else if (action === "close-extra-modal") {
          if (ev.target !== el && el.classList.contains("modal-backdrop")) return;
          this._showExtraModal = false;
          this._editingExtra = null;
          this._render();
        } else if (action === "toggle-extra") {
          const eid = target.getAttribute("data-id");
          const en = target.getAttribute("data-enabled") === "1";
          await this._callWS({ type: "ha_family_ai/toggle_extra_class", extra_id: eid, enabled: en });
          this._notice = en ? "Đã bật lịch học thêm." : "Đã tắt lịch học thêm.";
          await Promise.all([this._loadSchool(), this._loadCurrentView()]);
        } else if (action === "delete-extra") {
          const eid = target.getAttribute("data-id");
          const scope = target.getAttribute("data-scope") || "series";
          const occDate = target.getAttribute("data-date") || undefined;
          await this._callWS({ type: "ha_family_ai/delete_extra_class", extra_id: eid, scope, occurrence_date: occDate });
          this._notice = scope === "single" ? `Đã hủy buổi học thêm ngày ${formatViDate(occDate || "")}.` : "Đã xóa lịch học thêm.";
          await Promise.all([this._loadSchool(), this._loadCurrentView()]);
        } else if (action === "open-ocr-modal") {
          this._showOcrModal = true;
          this._ocrTab = "upload";
          this._ocrEditKey = null;
          this._ocrError = "";
          this._ocrProgress = "";
          await this._loadOcrDrafts();
          this._render();
        } else if (action === "ocr-switch-tab") {
          this._ocrTab = target.getAttribute("data-tab") === "drafts" ? "drafts" : "upload";
          this._render();
        } else if (action === "ocr-toggle-edit") {
          const k = target.getAttribute("data-key") || "";
          this._ocrEditKey = this._ocrEditKey === k ? null : (k || null);
          this._render();
        } else if (action === "close-ocr-modal") {
          if (ev.target !== el && el.classList.contains("modal-backdrop")) return;
          this._showOcrModal = false;
          this._render();
        } else if (action === "ocr-rotate") {
          this._ocrRotation = (this._ocrRotation + 90) % 360;
          this._render();
        } else if (action === "ocr-week-prev" || action === "ocr-week-next") {
          const cur = parseIsoDate(this._ocrWeekDate || this._schoolDate || this._selectedIso);
          const shifted = shiftSolarDay(cur.year, cur.month, cur.day, action === "ocr-week-next" ? 7 : -7);
          this._ocrWeekDate = toIsoDate(shifted.year, shifted.month, shifted.day);
          this._render();
        } else if (action === "ocr-clear-file") {
          this._ocrPreviewUrl = "";
          this._ocrFileName = "";
          this._ocrDuplicateDraftId = null;
          this._ocrError = "";
          this._ocrProgress = "";
          this._render();
        } else if (action === "ocr-open-existing") {
          this._ocrDuplicateDraftId = null;
          this._ocrActiveDraftId = target.getAttribute("data-id");
          this._ocrTab = "drafts";
          this._render();
        } else if (action === "ocr-delete-draft") {
          const oid = target.getAttribute("data-id");
          await this._callWS({ type: "ha_family_ai/delete_ocr_timetable", ocr_id: oid });
          this._ocrDuplicateDraftId = null;
          this._ocrProgress = "Đã xóa bản nháp OCR.";
          await this._loadOcrDrafts();
          this._render();
        } else if (action === "ocr-cancel-running") {
          this._ocrAborted = true;
          this._ocrSubmitting = false;
          this._ocrProgress = "";
          this._ocrError = "Đã hủy thao tác phân tích trên giao diện.";
          this._render();
        } else if (action === "ocr-reanalyze") {
          if (!this._ocrPreviewUrl) {
            this._ocrError = "Vui lòng chọn lại ảnh TKB trước khi phân tích lại.";
            this._render();
            return;
          }
          this._ocrAborted = false;
          this._ocrDuplicateDraftId = null;
          this._ocrError = "";
          this._ocrSubmitting = true;
          this._ocrProgress = "Đang phân tích lại ảnh bằng OCR Engine mới...";
          this._render();
          const pTimer = setTimeout(() => {
            if (this._ocrSubmitting) {
              this._ocrProgress = "AI vẫn đang phân tích (đã chờ 30 giây), vui lòng đợi thêm...";
              this._render();
            }
          }, 30000);
          try {
            const b64 = await this._optimizeImageDataUrl(this._ocrPreviewUrl, this._ocrRotation);
            const form = this.shadowRoot.getElementById("ocr-upload-form");
            const fd = form ? new FormData(form) : null;
            const res = await Promise.race([
              this._callWS({
                type: "ha_family_ai/submit_ocr_timetable",
                image_b64: b64 || "",
                filename: this._ocrFileName || "timetable.jpg",
                student_id: fd ? (String(fd.get("student_id") || "") || null) : null,
                week_key: fd ? (String(fd.get("week_key") || "") || null) : null,
                reanalyze: true,
              }),
              new Promise((_, rej) => setTimeout(() => rej(new Error("Quá thời gian xử lý OCR (125 giây). Vui lòng thử lại.")), 125000)),
            ]);
            if (this._ocrAborted) return;
            const dr = res?.draft;
            if (dr?.status === "error") {
              this._ocrError = dr.error || "Phân tích lại thất bại; bản nháp trước đó vẫn được giữ nguyên.";
              this._ocrProgress = "";
            } else {
              this._ocrProgress = `Phân tích lại xong (${(dr?.school_classes || []).length} tiết trường, ${(dr?.extra_classes || []).length} buổi học thêm).`;
            }
            await this._loadOcrDrafts();
          } catch (err) {
            if (!this._ocrAborted) this._ocrError = err?.message || "Lỗi phân tích lại ảnh.";
            this._ocrProgress = "";
          } finally {
            clearTimeout(pTimer);
            this._ocrSubmitting = false;
            this._render();
          }
        } else if (action === "ocr-add-row") {
          const oid = target.getAttribute("data-id");
          const grp = target.getAttribute("data-grp");
          const d = (this._ocrDrafts || []).find((x) => x.ocr_id === oid);
          if (d) {
            if (grp === "extra") {
              d.extra_classes = d.extra_classes || [];
              d.extra_classes.push({ weekday: 0, session: "evening", start_time: "", end_time: "", subject: "Môn mới", teacher: "", address: "" });
            } else {
              d.school_classes = d.school_classes || d.items || [];
              d.school_classes.push({ weekday: 4, session: "morning", period: 5, start_time: "", end_time: "", subject: "SHL", teacher: "", room: "" });
            }
            this._render();
          }
        } else if (action === "ocr-del-row") {
          const oid = target.getAttribute("data-id");
          const grp = target.getAttribute("data-grp");
          const idx = Number(target.getAttribute("data-idx"));
          const d = (this._ocrDrafts || []).find((x) => x.ocr_id === oid);
          if (d) {
            const arr = grp === "extra" ? (d.extra_classes || []) : (d.school_classes || d.items || []);
            arr.splice(idx, 1);
            this._render();
          }
        } else if (action === "confirm-ocr") {
          const oid = target.getAttribute("data-id");
          const wk = target.getAttribute("data-week") || this._schoolData?.week_key || "";
          const stuSel = this.shadowRoot.getElementById(`ocr-stu-${oid}`);
          const stuId = stuSel ? stuSel.value : "student_1";
          const grp = target.getAttribute("data-group") || "all";
          const draft = (this._ocrDrafts || []).find((d) => d.ocr_id === oid);
          try {
            const res = await this._callWS({
              type: "ha_family_ai/confirm_ocr_timetable",
              ocr_id: oid,
              student_id: stuId,
              week_key: wk,
              mode: "merge",
              group: grp,
              ...(draft ? { school_items: draft.school_classes || draft.items || [], extra_items: draft.extra_classes || [] } : {}),
            });
            this._ocrError = "";
            this._ocrProgress = `Đã lưu ${res.saved_school_count ?? 0} tiết trường & ${res.saved_extra_count ?? 0} buổi học thêm vào tuần ${wk}.`;
            await Promise.all([this._loadOcrDrafts(), this._loadSchool(), this._loadCurrentView()]);
            this._render();
          } catch (err) {
            this._ocrError = err?.message || "Không thể xác nhận nhập TKB.";
            this._render();
          }
        } else if (action === "study-filter-stu") {
          this._studyStudentFilter = target.getAttribute("data-student") || "all";
          await this._loadStudyAI();
        } else if (action === "del-study") {
          await this._callWS({ type: "ha_family_ai/delete_study_submission", submission_id: target.getAttribute("data-id") });
          this._notice = "Đã xóa bài nộp.";
          await this._loadStudyAI();
        } else if (action === "clear-study") {
          await this._callWS({ type: "ha_family_ai/delete_study_submission", clear_student_id: this._studyStudentFilter || "all" });
          this._notice = "Đã xóa lịch sử học tập.";
          await this._loadStudyAI();
        } else if (action === "confirm-print") {
          const res = await this._callWS({ type: "ha_family_ai/confirm_print_job", job_id: target.getAttribute("data-id") });
          this._notice = res?.job?.status === "printed" ? "Đã gửi lệnh in thành công." : `Trạng thái in: ${res?.job?.status} (${res?.job?.error || ""})`;
          await this._loadPrintView();
        } else if (action === "cancel-print") {
          await this._callWS({ type: "ha_family_ai/cancel_print_job", job_id: target.getAttribute("data-id") });
          this._notice = "Đã hủy lệnh in.";
          await this._loadPrintView();
        } else if (action === "refresh-ai-health") {
          await this._loadAIControl(true);
        }
      });
    });

    const remSearchInp = this.shadowRoot.getElementById("rem-search-input");
    if (remSearchInp) {
      remSearchInp.addEventListener("input", (ev) => {
        this._remSearch = ev.currentTarget.value;
        this._render();
        const el = this.shadowRoot.getElementById("rem-search-input");
        if (el) { el.focus(); el.setSelectionRange(el.value.length, el.value.length); }
      });
    }
    const remSnoozeSel = this.shadowRoot.getElementById("rem-snooze-mins");
    if (remSnoozeSel) {
      remSnoozeSel.addEventListener("change", (ev) => {
        this._remSnoozeMins = Number(ev.currentTarget.value || 15);
        this._render();
      });
    }

    const searchInp = this.shadowRoot.getElementById("event-search-input");
    if (searchInp) {
      searchInp.addEventListener("input", (ev) => {
        this._eventSearch = ev.currentTarget.value;
        this._render();
        const el = this.shadowRoot.getElementById("event-search-input");
        if (el) { el.focus(); el.setSelectionRange(el.value.length, el.value.length); }
      });
    }
    const memberSel = this.shadowRoot.getElementById("filter-member-sel");
    if (memberSel) {
      memberSel.addEventListener("change", (ev) => {
        this._eventFilterMember = ev.currentTarget.value || "all";
        this._render();
      });
    }
    const calTypeSel = this.shadowRoot.getElementById("filter-caltype-sel");
    if (calTypeSel) {
      calTypeSel.addEventListener("change", (ev) => {
        this._eventFilterCalType = ev.currentTarget.value || "all";
        this._render();
      });
    }

    const crudForm = this.shadowRoot.getElementById("event-crud-form");
    if (crudForm) {
      crudForm.addEventListener("change", (ev) => {
        if (!this._eventDraft) return;
        const fd = new FormData(crudForm);
        const d = this._eventDraft;
        const nextCat = String(fd.get("category") || d.category);
        const catChanged = nextCat !== d.category;
        d.title = String(fd.get("title") || "");
        d.category = nextCat;
        if (catChanged && !d.id) {
          const meta = EVENT_TYPE_META[nextCat] || EVENT_TYPE_META.nhac_viec;
          d.frequency = this._defaultFreqForCategory(nextCat);
          d.color = meta.color;
          d.icon = meta.mdi;
          if (nextCat === "gio") d.calendar_type = "lunar";
        } else {
          d.frequency = String(fd.get("frequency") || d.frequency);
          if (fd.get("color")) d.color = String(fd.get("color"));
          if (fd.get("icon")) d.icon = String(fd.get("icon"));
        }
        d.family_members = fd.getAll("member_ids").map(String);
        d.all_day = fd.get("all_day") === "on";
        if (fd.has("start_time")) d.start_time = String(fd.get("start_time") || d.start_time);
        if (fd.has("end_time")) d.end_time = String(fd.get("end_time") || d.end_time);
        d.rem_enabled = fd.get("rem_enabled") === "on";
        if (d.rem_enabled) {
          d.offsets_days = fd.getAll("offset_days").map(Number);
          d.ch_ha = fd.get("ch_ha") === "on";
          d.ch_tts = fd.get("ch_tts") === "on";
          d.ch_telegram = fd.get("ch_telegram") === "on";
          d.ch_zalo = fd.get("ch_zalo") === "on";
          if (fd.has("notify_time")) d.notify_time = String(fd.get("notify_time") || d.notify_time);
          if (fd.has("tts_time")) d.tts_time = String(fd.get("tts_time") || d.tts_time);
        }
        if (d.calendar_type === "solar") {
          const prevStart = d.start_date;
          d.start_date = String(fd.get("start_date") || d.start_date);
          const rawEnd = String(fd.get("end_date") || d.start_date);
          d.end_date = rawEnd < d.start_date || d.end_date === prevStart ? d.start_date : rawEnd;
        } else {
          d.lunar_day = Number(fd.get("lunar_day") || d.lunar_day);
          d.lunar_month = Number(fd.get("lunar_month") || d.lunar_month);
          d.lunar_year = String(fd.get("lunar_year") || "").trim();
          d.is_leap_month = fd.get("is_leap_month") === "on";
        }
        d.description = String(fd.get("description") || "");
        const tName = ev.target?.getAttribute?.("name") || "";
        if (["category", "all_day", "rem_enabled", "ch_ha", "ch_tts", "ch_telegram", "ch_zalo", "start_date", "lunar_day", "lunar_month", "lunar_year", "is_leap_month"].includes(tName)) {
          this._render();
          if (["start_date", "lunar_day", "lunar_month", "lunar_year", "is_leap_month", "category"].includes(tName)) {
            this._refreshEventConvertPreview();
          }
        }
      });
      crudForm.addEventListener("submit", async (ev) => {
        ev.preventDefault();
        const fd = new FormData(crudForm);
        const d = this._eventDraft || {};
        const calType = String(fd.get("calendar_type") || d.calendar_type || "solar");
        const rawYear = String(fd.get("lunar_year") ?? d.lunar_year ?? "").trim();
        const allDay = fd.get("all_day") === "on";
        const remEnabled = fd.get("rem_enabled") === "on";
        const offsets = remEnabled ? fd.getAll("offset_days").map(Number) : (d.offsets_days || [7, 1, 0]);
        const members = fd.getAll("member_ids").map(String);
        const payload = {
          title: String(fd.get("title") || "").trim(),
          category: String(fd.get("category")),
          calendar_type: calType,
          date: {
            all_day: allDay,
            start_date: String(fd.get("start_date") || d.start_date || this._selectedIso),
            end_date: (() => {
              const sd = String(fd.get("start_date") || d.start_date || this._selectedIso);
              const ed = String(fd.get("end_date") || sd);
              return ed < sd ? sd : ed;
            })(),
            start_time: allDay ? null : (String(fd.get("start_time") || "") || null),
            end_time: allDay ? null : (String(fd.get("end_time") || "") || null),
            ...(calType === "lunar" ? {
              lunar: {
                day: Number(fd.get("lunar_day") || d.lunar_day || 1),
                month: Number(fd.get("lunar_month") || d.lunar_month || 1),
                year: rawYear ? Number(rawYear) : null,
                is_leap_month: fd.get("is_leap_month") === "on",
              },
            } : {}),
          },
          recurrence: { frequency: String(fd.get("frequency") || d.frequency || "yearly"), interval: Number(fd.get("interval") || d.interval || 1) },
          edge_policies: {
            lunar_day_30_policy: String(fd.get("lunar_day_30_policy") || d.lunar_day_30_policy || "move_to_29"),
            lunar_leap_month_policy: String(fd.get("lunar_leap_month_policy") || d.lunar_leap_month_policy || "regular_month_only"),
            feb_29_policy: String(fd.get("feb_29_policy") || d.feb_29_policy || "move_to_mar_01"),
          },
          appearance: { color: String(fd.get("color") || d.color), icon: String(fd.get("icon") || d.icon) },
          family_members: members.length ? members : ["family_all"],
          reminders: {
            enabled: remEnabled,
            offsets_days: offsets,
            notify_time: String(fd.get("notify_time") || d.notify_time || "09:00"),
            tts_time: String(fd.get("tts_time") || d.tts_time || "19:00"),
            channels: {
              ha_notify: (remEnabled ? fd.get("ch_ha") === "on" : Boolean(d.ch_ha))
                ? (this._settingsData?.notification_settings?.default_notify_targets?.length
                  ? this._settingsData.notification_settings.default_notify_targets
                  : ["notify.persistent_notification"])
                : [],
              tts: { enabled: remEnabled ? fd.get("ch_tts") === "on" : Boolean(d.ch_tts) },
              telegram: { enabled: remEnabled ? fd.get("ch_telegram") === "on" : Boolean(d.ch_telegram) },
              zalo: { enabled: remEnabled ? fd.get("ch_zalo") === "on" : Boolean(d.ch_zalo) },
            },
          },
          description: String(fd.get("description") || ""),
        };
        try {
          await this._callWS({
            type: "ha_family_ai/save_event",
            event: payload,
            ...(this._editingEvent?.id ? { event_id: this._editingEvent.id, scope: String(fd.get("scope") || "series"), ...(this._editOccurrenceDate ? { occurrence_date: this._editOccurrenceDate } : {}) } : {}),
          });
          this._showEventModal = false;
          this._editingEvent = null;
          this._eventDraft = null;
          this._notice = "Đã lưu sự kiện cục bộ.";
          await Promise.all([this._loadEvents(), this._loadRemindersSilent(), this._loadCurrentView()]);
        } catch (err) {
          this._error = err?.message || "Không thể lưu sự kiện.";
          this._render();
        }
      });
    }

    const settingsForm = this.shadowRoot.getElementById("settings-form");
    if (settingsForm) {
      settingsForm.addEventListener("submit", async (ev) => {
        ev.preventDefault();
        const fd = new FormData(settingsForm);
        const splitList = (v) => String(v || "").split(",").map((x) => x.trim()).filter(Boolean);
        try {
          await this._callWS({
            type: "ha_family_ai/update_settings",
            preferences: {
              lunar_day_30_policy: String(fd.get("lunar_day_30_policy")),
              lunar_leap_month_policy: String(fd.get("lunar_leap_month_policy")),
              feb_29_policy: String(fd.get("feb_29_policy")),
            },
            notification_settings: {
              quiet_hours: {
                enabled: fd.get("qh_enabled") === "on",
                start: String(fd.get("qh_start") || "22:00"),
                end: String(fd.get("qh_end") || "07:00"),
                allow_text: fd.get("qh_allow_text") === "on",
              },
              fallback_on_speaker_offline: fd.get("fallback_offline") === "on",
              default_notify_targets: splitList(fd.get("notify_targets")),
              default_tts_entity: String(fd.get("tts_entity") || "tts.wyoming_vietnamese"),
              default_media_players: splitList(fd.get("media_players")),
              default_telegram_chat_ids: splitList(fd.get("telegram_ids")),
              default_zalo_thread_ids: splitList(fd.get("zalo_ids")),
            },
          });
          this._notice = "Đã lưu cài đặt hệ thống.";
          await this._loadSettings();
        } catch (err) {
          this._error = err?.message || "Lỗi lưu cài đặt.";
          this._render();
        }
      });
    }

    const convForm = this.shadowRoot.getElementById("convert-form");
    if (convForm) {
      convForm.addEventListener("submit", async (ev) => {
        ev.preventDefault();
        const fd = new FormData(convForm);
        this._convertError = "";
        try {
          this._convertResult = await this._callWS({
            type: "ha_family_ai/convert_date",
            conversion_type: String(fd.get("conversion_type")),
            day: Number(fd.get("day")),
            month: Number(fd.get("month")),
            year: Number(fd.get("year")),
            is_leap_month: fd.get("is_leap_month") === "on",
          });
        } catch (err) {
          this._convertResult = null;
          this._convertError = err?.message || "Ngày nhập không hợp lệ.";
        }
        this._render();
      });
    }

    const goodForm = this.shadowRoot.getElementById("good-days-form");
    if (goodForm) {
      goodForm.addEventListener("submit", async (ev) => {
        ev.preventDefault();
        const fd = new FormData(goodForm);
        this._goodDaysError = "";
        try {
          this._goodDaysResult = await this._callWS({
            type: "ha_family_ai/search_good_days",
            start_date: String(fd.get("start_date")),
            end_date: String(fd.get("end_date")),
            purpose: String(fd.get("purpose")),
            limit: 15,
          });
        } catch (err) {
          this._goodDaysResult = null;
          this._goodDaysError = err?.message || "Không tra cứu được ngày tốt.";
        }
        this._render();
      });
    }

    const schoolForm = this.shadowRoot.getElementById("school-crud-form");
    if (schoolForm) {
      schoolForm.addEventListener("submit", async (ev) => {
        ev.preventDefault();
        const fd = new FormData(schoolForm);
        const studentId = String(fd.get("student_id"));
        const weekday = Number(fd.get("weekday"));
        const weekKey = String(fd.get("week_key")).trim();
        const notes = String(fd.get("notes") || "");
        const isEdit = Boolean(this._editingSchedule?.id);
        try {
          if (isEdit) {
            await this._callWS({
              type: "ha_family_ai/save_school_schedule",
              schedule_id: this._editingSchedule.id,
              schedule: {
                student_id: studentId,
                weekday,
                week_key: weekKey,
                subject: String(fd.get("subject_0") || "").trim(),
                period: Number(fd.get("period_0")),
                start_time: String(fd.get("start_time_0")),
                end_time: String(fd.get("end_time_0")),
                teacher: String(fd.get("teacher_0") || ""),
                room: String(fd.get("room_0") || ""),
                notes,
              },
            });
          } else {
            const count = this._schoolBatchRows || 1;
            const items = [];
            for (let i = 0; i < count; i++) {
              const subj = String(fd.get(`subject_${i}`) || "").trim();
              if (!subj) continue;
              items.push({
                subject: subj,
                period: Number(fd.get(`period_${i}`)),
                start_time: String(fd.get(`start_time_${i}`)),
                end_time: String(fd.get(`end_time_${i}`)),
                teacher: String(fd.get(`teacher_${i}`) || ""),
                room: String(fd.get(`room_${i}`) || ""),
                notes,
              });
            }
            if (items.length === 1) {
              await this._callWS({
                type: "ha_family_ai/save_school_schedule",
                schedule: { ...items[0], student_id: studentId, weekday, week_key: weekKey },
              });
            } else {
              await this._callWS({
                type: "ha_family_ai/save_school_schedule",
                batch: { student_id: studentId, weekday, week_key: weekKey, items },
              });
            }
          }
          this._showSchoolModal = false;
          this._editingSchedule = null;
          this._notice = "Đã lưu lịch học.";
          await Promise.all([this._loadSchool(), this._loadCurrentView()]);
        } catch (err) {
          this._error = err?.message || "Không thể lưu lịch học.";
          this._render();
        }
      });
    }

    const excForm = this.shadowRoot.getElementById("school-exc-form");
    if (excForm) {
      excForm.addEventListener("submit", async (ev) => {
        ev.preventDefault();
        const fd = new FormData(excForm);
        const scope = String(fd.get("scope"));
        try {
          await this._callWS({
            type: "ha_family_ai/save_school_exception",
            exception: {
              student_id: String(fd.get("student_id") || "all"),
              date: String(fd.get("date")),
              scope,
              ...(scope === "period" ? { period: Number(fd.get("period")) } : {}),
              reason: String(fd.get("reason") || "Nghỉ học"),
            },
          });
          this._showExceptionModal = false;
          this._notice = "Đã lưu ngày/tiết nghỉ.";
          await Promise.all([this._loadSchool(), this._loadCurrentView()]);
        } catch (err) {
          this._error = err?.message || "Không thể lưu ngày nghỉ.";
          this._render();
        }
      });
    }

    const memForm = this.shadowRoot.getElementById("member-crud-form");
    if (memForm) {
      memForm.addEventListener("submit", async (ev) => {
        ev.preventDefault();
        const fd = new FormData(memForm);
        try {
          await this._callWS({
            type: "ha_family_ai/save_family_member",
            ...(this._editingMember?.id ? { member_id: this._editingMember.id } : {}),
            member: {
              name: String(fd.get("name") || "").trim(),
              role: String(fd.get("role") || "student"),
              grade: String(fd.get("grade") || ""),
              school: String(fd.get("school") || ""),
              color: String(fd.get("color") || "#2563EB"),
              avatar: String(fd.get("avatar") || ""),
              speaker_entity: String(fd.get("speaker_entity") || "") || null,
              notify_target: String(fd.get("notify_target") || "") || null,
              telegram_chat_id: String(fd.get("telegram_chat_id") || "").trim() || null,
              zalo_thread_id: String(fd.get("zalo_thread_id") || "").trim() || null,
              pickup_dropoff_recipient: fd.get("pickup_dropoff_recipient") === "on",
              evening_study_enabled: fd.get("evening_study_enabled") === "on",
              bag_prep_enabled: fd.get("bag_prep_enabled") === "on",
              period_slots: Object.fromEntries(
                String(fd.get("period_slots") || "")
                  .split(",")
                  .map((p) => p.trim().split("="))
                  .filter((kv) => kv.length === 2 && kv[0].trim() && kv[1].trim())
                  .map(([k, v]) => [k.trim(), v.trim()])
              ),
              enabled: fd.get("enabled") === "on",
            },
          });
          this._showMemberModal = false;
          this._editingMember = null;
          this._notice = "Đã lưu thông tin thành viên.";
          await Promise.all([this._loadSettings(), this._loadSchoolSilent(), this._loadEventsSilent()]);
        } catch (err) {
          this._error = err?.message || "Không thể lưu thành viên.";
          this._render();
        }
      });
    }

    const extraForm = this.shadowRoot.getElementById("extra-crud-form");
    if (extraForm) {
      extraForm.addEventListener("submit", async (ev) => {
        ev.preventDefault();
        const fd = new FormData(extraForm);
        const isEdit = Boolean(this._editingExtra?.id);
        const scope = this._extraEditScope || "series";
        try {
          await this._callWS({
            type: "ha_family_ai/save_extra_class",
            ...(isEdit ? { extra_id: this._editingExtra.id, scope, ...(scope === "single" && this._extraOccDate ? { occurrence_date: this._extraOccDate } : {}) } : {}),
            extra: {
              student_id: String(fd.get("student_id")),
              subject: String(fd.get("subject") || "").trim(),
              teacher: String(fd.get("teacher") || "").trim(),
              address: String(fd.get("address") || "").trim(),
              weekday: Number(fd.get("weekday")),
              start_time: String(fd.get("start_time")),
              end_time: String(fd.get("end_time")),
              effective_from: String(fd.get("effective_from")),
              effective_to: String(fd.get("effective_to") || "") || null,
              recurrence: String(fd.get("recurrence") || "weekly"),
              interval_weeks: Number(fd.get("interval_weeks") || 1),
              notes: String(fd.get("notes") || "").trim(),
              enabled: fd.get("enabled") === "on",
            },
          });
          this._showExtraModal = false;
          this._editingExtra = null;
          this._notice = "Đã lưu lịch học thêm.";
          await Promise.all([this._loadSchool(), this._loadCurrentView(), this._loadRemindersSilent()]);
        } catch (err) {
          this._error = err?.message || "Không thể lưu lịch học thêm.";
          this._render();
        }
      });
    }

    const pdForm = this.shadowRoot.getElementById("pickup-dropoff-form");
    if (pdForm) {
      pdForm.addEventListener("submit", async (ev) => {
        ev.preventDefault();
        const fd = new FormData(pdForm);
        const splitList = (v) => String(v || "").split(",").map((x) => x.trim()).filter(Boolean);
        try {
          await this._callWS({
            type: "ha_family_ai/update_study_reminder_settings",
            study_reminder_settings: {
              pickup_dropoff: {
                enabled: fd.get("pd_enabled") === "on",
                dropoff_enabled: fd.get("pd_dropoff") === "on",
                pickup_enabled: fd.get("pd_pickup") === "on",
                minutes_before: Number(fd.get("pd_minutes") || 20),
                notify_targets: splitList(fd.get("pd_targets")),
                channels: {
                  ha_notify: fd.get("pd_ch_ha") === "on",
                  telegram: fd.get("pd_ch_tg") === "on",
                  zalo: fd.get("pd_ch_zl") === "on",
                },
              },
            },
          });
          this._notice = "Đã lưu cấu hình nhắc đưa đón.";
          await Promise.all([this._loadSettings(), this._loadRemindersSilent()]);
        } catch (err) {
          this._error = err?.message || "Không thể lưu nhắc đưa đón.";
          this._render();
        }
      });
    }

    const studyRemForm = this.shadowRoot.getElementById("study-rem-form");
    if (studyRemForm) {
      studyRemForm.addEventListener("submit", async (ev) => {
        ev.preventDefault();
        const fd = new FormData(studyRemForm);
        const count = Number(fd.get("slot_count") || 4);
        const slots = [];
        for (let i = 0; i < count; i++) {
          slots.push({
            id: String(fd.get(`slot_id_${i}`) || `slot_${i}`),
            label: String(fd.get(`slot_lbl_${i}`) || ""),
            time: String(fd.get(`slot_time_${i}`) || "19:00"),
            enabled: fd.get(`slot_en_${i}`) === "on",
          });
        }
        try {
          await this._callWS({
            type: "ha_family_ai/update_study_reminder_settings",
            study_reminder_settings: {
              evening_study: {
                enabled: fd.get("ev_enabled") === "on",
                tts_entity: String(fd.get("ev_tts") || "tts.wyoming_vietnamese"),
                slots,
              },
              bag_prep: {
                enabled: fd.get("bag_enabled") === "on",
                time: String(fd.get("bag_time") || "21:00"),
                tts_entity: String(fd.get("bag_tts") || "tts.wyoming_vietnamese"),
              },
            },
          });
          this._notice = "Đã lưu cấu hình nhắc học tập & sách vở.";
          await Promise.all([this._loadSettings(), this._loadRemindersSilent()]);
        } catch (err) {
          this._error = err?.message || "Không thể lưu nhắc học tập.";
          this._render();
        }
      });
    }

    const readFileB64 = (file) => new Promise((resolve, reject) => {
      if (!file || !file.size) { resolve(null); return; }
      const r = new FileReader();
      r.onload = () => resolve(String(r.result || "").split(",")[1] || "");
      r.onerror = () => reject(new Error("Không đọc được file."));
      r.readAsDataURL(file);
    });

    const ocrFileInp = this.shadowRoot.getElementById("ocr-file-input");
    if (ocrFileInp) {
      ocrFileInp.addEventListener("change", (ev) => {
        const f = ev.currentTarget.files?.[0];
        if (!f) return;
        this._ocrFileName = f.name || "timetable.jpg";
        this._ocrRotation = 0;
        this._ocrError = "";
        const fr = new FileReader();
        fr.onload = () => {
          this._ocrPreviewUrl = String(fr.result || "");
          this._render();
        };
        fr.readAsDataURL(f);
      });
    }

    const draftPicker = this.shadowRoot.getElementById("ocr-draft-picker");
    if (draftPicker) {
      draftPicker.addEventListener("change", (ev) => {
        this._ocrActiveDraftId = ev.currentTarget.value;
        this._ocrEditKey = null;
        this._render();
      });
    }

    this.shadowRoot.querySelectorAll("[data-ocr-edit]").forEach((inp) => {
      inp.addEventListener("change", (ev) => {
        const el = ev.currentTarget;
        const oid = el.getAttribute("data-ocr-edit");
        const grp = el.getAttribute("data-grp");
        const idx = Number(el.getAttribute("data-idx"));
        const fld = el.getAttribute("data-fld");
        const d = (this._ocrDrafts || []).find((x) => x.ocr_id === oid);
        if (!d) return;
        const arr = grp === "extra" ? (d.extra_classes || []) : (d.school_classes || d.items || []);
        if (arr[idx]) arr[idx][fld] = el.value;
      });
    });

    this._optimizeImageDataUrl = (dataUrl, rotationDeg) => new Promise((resolve) => {
      if (typeof Image === "undefined" || typeof document === "undefined") {
        resolve(String(dataUrl || "").split(",")[1] || "");
        return;
      }
      const img = new Image();
      img.onload = () => {
        const maxSide = 1400;
        let w = img.naturalWidth || img.width;
        let h = img.naturalHeight || img.height;
        if (Math.max(w, h) > maxSide) {
          const ratio = maxSide / Math.max(w, h);
          w = Math.round(w * ratio);
          h = Math.round(h * ratio);
        }
        const rot = ((Number(rotationDeg) || 0) % 360 + 360) % 360;
        const canvas = document.createElement("canvas");
        canvas.width = (rot === 90 || rot === 270) ? h : w;
        canvas.height = (rot === 90 || rot === 270) ? w : h;
        const ctx = canvas.getContext("2d");
        ctx.translate(canvas.width / 2, canvas.height / 2);
        ctx.rotate((rot * Math.PI) / 180);
        ctx.drawImage(img, -w / 2, -h / 2, w, h);
        const outUrl = canvas.toDataURL("image/jpeg", 0.86);
        resolve(outUrl.split(",")[1] || "");
      };
      img.onerror = () => resolve(String(dataUrl || "").split(",")[1] || "");
      img.src = dataUrl;
    });

    const ocrForm = this.shadowRoot.getElementById("ocr-upload-form");
    if (ocrForm) {
      ocrForm.addEventListener("submit", async (ev) => {
        ev.preventDefault();
        const fd = new FormData(ocrForm);
        const file = fd.get("ocr_file");
        this._ocrAborted = false;
        this._ocrError = "";
        this._ocrSubmitting = true;
        this._ocrProgress = "Đang tối ưu ảnh và gửi lên AI Vision...";
        this._render();
        const pTimer = setTimeout(() => {
          if (this._ocrSubmitting) {
            this._ocrProgress = "AI vẫn đang phân tích (đã chờ 30 giây), vui lòng đợi thêm...";
            this._render();
          }
        }, 30000);
        try {
          let b64 = "";
          if (this._ocrPreviewUrl) {
            b64 = await this._optimizeImageDataUrl(this._ocrPreviewUrl, this._ocrRotation);
          } else if (file && file.size) {
            b64 = (await readFileB64(file)) || "";
          }
          if (!b64) throw new Error("Vui lòng chọn ảnh thời khóa biểu hợp lệ.");
          const res = await Promise.race([
            this._callWS({
              type: "ha_family_ai/submit_ocr_timetable",
              image_b64: b64,
              filename: this._ocrFileName || file?.name || "timetable.jpg",
              student_id: String(fd.get("student_id") || "") || null,
              week_key: String(fd.get("week_key") || "") || null,
              rotation_deg: 0,
            }),
            new Promise((_, rej) => setTimeout(() => rej(new Error("Quá thời gian xử lý OCR (125 giây). Vui lòng thử lại.")), 125000)),
          ]);
          if (this._ocrAborted) return;
          const dr = res?.draft;
          if (dr?.status === "error") {
            this._ocrError = dr.error || "AI không phân tích được ảnh.";
            this._ocrProgress = "";
          } else if (dr?.duplicate_image) {
            this._ocrDuplicateDraftId = dr.ocr_id;
            this._ocrProgress = "Phát hiện ảnh/nội dung trùng với bản nháp hiện có.";
          } else {
            this._ocrDuplicateDraftId = null;
            this._ocrActiveDraftId = dr?.ocr_id || null;
            this._ocrTab = "drafts";
            this._ocrProgress = `Đã phân tích xong (${(dr?.school_classes || []).length} tiết trường, ${(dr?.extra_classes || []).length} buổi học thêm).`;
          }
          await this._loadOcrDrafts();
        } catch (err) {
          if (!this._ocrAborted) this._ocrError = err?.message || "Lỗi OCR thời khóa biểu.";
          this._ocrProgress = "";
        } finally {
          clearTimeout(pTimer);
          this._ocrSubmitting = false;
          this._render();
        }
      });
    }

    const studyAiForm = this.shadowRoot.getElementById("study-ai-form");
    if (studyAiForm) {
      studyAiForm.addEventListener("submit", async (ev) => {
        ev.preventDefault();
        const fd = new FormData(studyAiForm);
        try {
          const [probB64, workB64] = await Promise.all([readFileB64(fd.get("problem_file")), readFileB64(fd.get("work_file"))]);
          await this._callWS({
            type: "ha_family_ai/submit_study_work",
            student_id: String(fd.get("student_id")),
            subject: String(fd.get("subject") || "").trim(),
            problem_image_b64: probB64,
            work_image_b64: workB64,
            notes: String(fd.get("notes") || "").trim(),
          });
          this._notice = "Đã hoàn tất phân tích bài làm.";
          await this._loadStudyAI();
        } catch (err) {
          this._error = err?.message || "Không thể chấm bài AI.";
          this._render();
        }
      });
    }

    const printForm = this.shadowRoot.getElementById("print-submit-form");
    if (printForm) {
      printForm.addEventListener("submit", async (ev) => {
        ev.preventDefault();
        const fd = new FormData(printForm);
        const file = fd.get("print_file");
        try {
          const b64 = await readFileB64(file);
          await this._callWS({
            type: "ha_family_ai/submit_print_job",
            filename: file?.name || "document.pdf",
            mime_type: file?.type || "application/pdf",
            content_b64: b64 || "",
            copies: Number(fd.get("copies") || 1),
            page_range: String(fd.get("page_range") || "all"),
          });
          this._notice = "Đã thêm vào hàng đợi in (chờ xác nhận in thật).";
          await this._loadPrintView();
        } catch (err) {
          this._error = err?.message || "Không thể tạo lệnh in.";
          this._render();
        }
      });
    }

    const aiCtrlForm = this.shadowRoot.getElementById("ai-control-form");
    if (aiCtrlForm) {
      aiCtrlForm.addEventListener("submit", async (ev) => {
        ev.preventDefault();
        const fd = new FormData(aiCtrlForm);
        try {
          await this._callWS({
            type: "ha_family_ai/update_ai_settings",
            ai_settings: {
              preferred_provider: String(fd.get("preferred_provider")),
              ha_ai_task_entity: String(fd.get("ha_ai_task_entity") || "").trim(),
              gemini_web_url: String(fd.get("gemini_web_url") || "").trim(),
              ollama_url: String(fd.get("ollama_url") || "").trim(),
              timeout_seconds: Number(fd.get("timeout_seconds") || 45),
              max_retries: Number(fd.get("max_retries") || 1),
              auto_save_from_bot: fd.get("auto_save_from_bot") === "on",
            },
          });
          this._notice = "Đã lưu cấu hình AI Control.";
          await this._loadAIControl(true);
        } catch (err) {
          this._error = err?.message || "Không thể lưu cấu hình AI.";
          this._render();
        }
      });
    }

    const tearoffSheet = this.shadowRoot.querySelector?.('.tearoff-sheet[data-swipe-day="1"]');
    if (tearoffSheet) {
      let touchStartX = 0;
      let touchStartY = 0;
      tearoffSheet.addEventListener("touchstart", (ev) => {
        const touch = ev.changedTouches?.[0];
        if (!touch) return;
        touchStartX = touch.clientX;
        touchStartY = touch.clientY;
      }, { passive: true });
      tearoffSheet.addEventListener("touchend", async (ev) => {
        const touch = ev.changedTouches?.[0];
        if (!touch) return;
        const dx = touch.clientX - touchStartX;
        const dy = touch.clientY - touchStartY;
        if (Math.abs(dx) >= 48 && Math.abs(dx) > Math.abs(dy) * 1.4) {
          this._view = "day";
          await this._navigate(dx < 0 ? 1 : -1);
        }
      }, { passive: true });
    }
  }
}

if (typeof customElements !== "undefined" && !customElements.get("ha-family-ai-panel")) {
  customElements.define("ha-family-ai-panel", HaFamilyAIPanel);
}
export { HaFamilyAIPanel, EVENT_TYPE_META, escapeHtml, shiftSolarDay, formatWsError };
