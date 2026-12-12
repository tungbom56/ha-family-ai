"""Vietnamese Lịch Vạn Niên (Almanac) engine (100% local, zero AI).

Explicitly separates three knowledge layers:
1. Astronomical (`astronomical`): 24 Solar Terms from Sun ecliptic longitude (UTC+7).
2. Calendrical (`calendrical`): Can Chi (year/month/day/hour), Vietnamese holidays.
3. Traditional Folklore (`folklore`): Ngũ hành/Nạp âm, Hoàng đạo/Hắc đạo, 12 Giờ,
   Thập nhị trực, Nhị thập bát tú, Hướng xuất hành, Tuổi xung khắc, Việc nên/kiêng,
   following Ngọc Hạp Thông Thư / Hiệp Kỷ Biện Phương Thư conventions.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import datetime as dt
from typing import Any

from .converter import (
    VN_TIMEZONE_HOURS,
    LunarDateResult,
    solar_to_lunar,
    sun_longitude_degrees,
)
from .holidays import HolidayInfo, get_day_holidays

CAN: tuple[str, ...] = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
CHI: tuple[str, ...] = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
CHI_EMOJI: tuple[str, ...] = ("🐭", "🐂", "🐯", "🐱", "🐲", "🐍", "🐴", "🐐", "🐵", "🐔", "🐶", "🐷")
WEEKDAY_VI: tuple[str, ...] = ("Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật")

HOUR_RANGES: tuple[str, ...] = (
    "23:00-01:00",
    "01:00-03:00",
    "03:00-05:00",
    "05:00-07:00",
    "07:00-09:00",
    "09:00-11:00",
    "11:00-13:00",
    "13:00-15:00",
    "15:00-17:00",
    "17:00-19:00",
    "19:00-21:00",
    "21:00-23:00",
)

# Solar Terms ordered by ecliptic longitude every 15 degrees starting from Xuân Phân (0°)
SOLAR_TERMS_BY_INDEX: tuple[str, ...] = (
    "Xuân Phân",   # 0°
    "Thanh Minh",  # 15°
    "Cốc Vũ",      # 30°
    "Lập Hạ",      # 45°
    "Tiểu Mãn",    # 60°
    "Mang Chủng",  # 75°
    "Hạ Chí",      # 90°
    "Tiểu Thử",    # 105°
    "Đại Thử",     # 120°
    "Lập Thu",     # 135°
    "Xử Thử",      # 150°
    "Bạch Lộ",     # 165°
    "Thu Phân",    # 180°
    "Hàn Lộ",      # 195°
    "Sương Giáng", # 210°
    "Lập Đông",    # 225°
    "Tiểu Tuyết",  # 240°
    "Đại Tuyết",   # 255°
    "Đông Chí",    # 270°
    "Tiểu Hàn",    # 285°
    "Đại Hàn",     # 300°
    "Lập Xuân",    # 315°
    "Vũ Thủy",     # 330°
    "Kinh Trập",   # 345°
)

# Mapping from 24 solar-term index (0..23) to solar-term month Chi index (0=Tý .. 11=Hợi)
# Lập Xuân (21) & Vũ Thủy (22) -> Dần (2); Kinh Trập (23) & Xuân Phân (0) -> Mão (3); ...
SOLAR_TERM_TO_MONTH_CHI: tuple[int, ...] = (
    3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9,
    9, 10, 10, 11, 11, 0, 0, 1, 1, 2, 2, 3,
)

# 60 Sexagenary Nạp Âm (30 pairs in cycle order starting at Giáp Tý / Ất Sửu = 0)
NAP_AM_PAIRS: tuple[tuple[str, str], ...] = (
    ("Hải Trung Kim", "Kim"),
    ("Lư Trung Hỏa", "Hỏa"),
    ("Đại Lâm Mộc", "Mộc"),
    ("Lộ Bàng Thổ", "Thổ"),
    ("Kiếm Phong Kim", "Kim"),
    ("Sơn Đầu Hỏa", "Hỏa"),
    ("Giản Hạ Thủy", "Thủy"),
    ("Thành Đầu Thổ", "Thổ"),
    ("Bạch Lạp Kim", "Kim"),
    ("Dương Liễu Mộc", "Mộc"),
    ("Tuyền Trung Thủy", "Thủy"),
    ("Ốc Thượng Thổ", "Thổ"),
    ("Tích Lịch Hỏa", "Hỏa"),
    ("Tùng Bách Mộc", "Mộc"),
    ("Trường Lưu Thủy", "Thủy"),
    ("Sa Trung Kim", "Kim"),
    ("Sơn Hạ Hỏa", "Hỏa"),
    ("Bình Địa Mộc", "Mộc"),
    ("Bích Thượng Thổ", "Thổ"),
    ("Kim Bạch Kim", "Kim"),
    ("Phúc Đăng Hỏa", "Hỏa"),
    ("Thiên Hà Thủy", "Thủy"),
    ("Đại Trạch Thổ", "Thổ"),
    ("Thoa Xuyến Kim", "Kim"),
    ("Tang Đố Mộc", "Mộc"),
    ("Đại Khê Thủy", "Thủy"),
    ("Sa Trung Thổ", "Thổ"),
    ("Thiên Thượng Hỏa", "Hỏa"),
    ("Thạch Lựu Mộc", "Mộc"),
    ("Đại Hải Thủy", "Thủy"),
)

CAN_ELEMENT: tuple[str, ...] = ("Mộc", "Mộc", "Hỏa", "Hỏa", "Thổ", "Thổ", "Kim", "Kim", "Thủy", "Thủy")
CHI_ELEMENT: tuple[str, ...] = ("Thủy", "Thổ", "Mộc", "Mộc", "Thổ", "Hỏa", "Hỏa", "Thổ", "Kim", "Kim", "Thổ", "Thủy")

# 12 Kiến Tinh (Hoàng đạo / Hắc đạo ngày)
HOANG_DAO_STARS: tuple[tuple[str, bool], ...] = (
    ("Thanh Long", True),
    ("Minh Đường", True),
    ("Thiên Hình", False),
    ("Chu Tước", False),
    ("Kim Quỹ", True),
    ("Thiên Đức", True),
    ("Bạch Hổ", False),
    ("Ngọc Đường", True),
    ("Thiên Lao", False),
    ("Huyền Vũ", False),
    ("Tư Mệnh", True),
    ("Câu Trần", False),
)

# Starting Chi index of Thanh Long by lunar month (1..12)
_HOANG_DAO_START_BY_MONTH: dict[int, int] = {
    1: 0, 7: 0,   # Tý
    2: 2, 8: 2,   # Dần
    3: 4, 9: 4,   # Thìn
    4: 6, 10: 6,  # Ngọ
    5: 8, 11: 8,  # Thân
    6: 10, 12: 10,  # Tuất
}

# 6 auspicious Chi hours per day Chi index
_GIO_HOANG_DAO_BY_CHI: dict[int, tuple[int, ...]] = {
    0: (0, 1, 3, 6, 8, 9),    # Tý
    6: (0, 1, 3, 6, 8, 9),    # Ngọ
    1: (2, 3, 5, 8, 10, 11),  # Sửu
    7: (2, 3, 5, 8, 10, 11),  # Mùi
    2: (0, 1, 4, 5, 7, 10),   # Dần
    8: (0, 1, 4, 5, 7, 10),   # Thân
    3: (0, 2, 3, 6, 7, 9),    # Mão
    9: (0, 2, 3, 6, 7, 9),    # Dậu
    4: (2, 4, 5, 8, 9, 11),   # Thìn
    10: (2, 4, 5, 8, 9, 11),  # Tuất
    5: (1, 4, 6, 7, 10, 11),  # Tỵ
    11: (1, 4, 6, 7, 10, 11), # Hợi
}

# Thập Nhị Trực (12 Trực)
THAP_NHI_TRUC: tuple[tuple[str, str, tuple[str, ...], tuple[str, ...]], ...] = (
    ("Kiến", "Bình", ("Xuất hành", "Nhậm chức", "Cầu phúc", "Trồng cây"), ("Động thổ", "Đào giếng", "An táng")),
    ("Trừ", "Tốt", ("Giải trừ", "Chữa bệnh", "Dọn dẹp", "Tẩy uế"), ("Cưới hỏi lớn", "Khai trương", "Xuất hành xa")),
    ("Mãn", "Tốt", ("Khai trương", "Giao dịch", "Cầu tài", "Tế tự"), ("Kiện tụng", "An táng", "Uống thuốc")),
    ("Bình", "Bình", ("Tu sửa nhỏ", "Bình ổn công việc", "Cầu an"), ("Kiện tụng", "Khởi công lớn")),
    ("Định", "Tốt", ("Cưới hỏi", "Ký kết", "Giao dịch", "Nhập học"), ("Kiện tụng", "Xuất hành xa")),
    ("Chấp", "Bình", ("Khởi tạo", "Tu sửa", "Lập khế ước", "Thu nạp"), ("Xuất hành", "Khai trương", "Di chuyển nhà")),
    ("Phá", "Xấu", ("Phá dỡ công trình cũ", "Chữa bệnh", "Dọn dẹp"), ("Cưới hỏi", "Khai trương", "Ký kết", "Động thổ")),
    ("Nguy", "Xấu", ("Cúng lễ cầu an", "Nghỉ ngơi", "An vị"), ("Xuất hành xa", "Leo cao", "Đi sông nước", "Khởi công")),
    ("Thành", "Tốt", ("Khai trương", "Cưới hỏi", "Nhập trạch", "Ký kết", "Nhập học"), ("Kiện tụng", "Tranh chấp")),
    ("Thu", "Tốt", ("Thu hoạch", "Thu nợ", "Nhập kho", "Cầu phúc"), ("An táng", "Xuất hành xa", "Tang lễ")),
    ("Khai", "Tốt", ("Khai trương", "Xuất hành", "Cưới hỏi", "Động thổ", "Nhập học"), ("An táng",)),
    ("Bế", "Xấu", ("Tu bổ tường vây", "Lấp hố", "Nghỉ ngơi"), ("Khai trương", "Nhậm chức", "Nhập học", "Chữa mắt")),
)

# Nhị Thập Bát Tú (28 Stars) anchored at JDN 2461385 (2026-12-10) = Giác (index 0)
_BAT_TU_ANCHOR_JDN = 2461385
NHI_THAP_BAT_TU: tuple[tuple[str, str, str, str, str], ...] = (
    ("Giác", "Giác Mộc Giao", "Tốt (Bình Tú)", "Tạo tác, hôn nhân, công danh, học hành", "An táng, sửa mộ"),
    ("Cang", "Cang Kim Long", "Tốt (Bình Tú)", "Cắt may, cầu phúc", "An táng, cưới gả, kiện tụng"),
    ("Đê", "Đê Thổ Lạc", "Xấu (Hung Tú)", "Cúng lễ cầu an", "Khởi công, cưới gả, xuất hành, đi thuyền"),
    ("Phòng", "Phòng Nhật Thố", "Tốt (Kiết Tú)", "Mua bán, cưới gả, xuất hành, xây dựng", "Không kiêng kỵ lớn"),
    ("Tâm", "Tâm Nguyệt Hồ", "Xấu (Hung Tú)", "Nghỉ ngơi, việc nhỏ", "Cưới gả, khởi công, kiện tụng"),
    ("Vĩ", "Vĩ Hỏa Hổ", "Tốt (Kiết Tú)", "Khởi công, cưới gả, khai trương, xuất hành", "Chặt phá, săn bắn"),
    ("Cơ", "Cơ Thủy Báo", "Tốt (Kiết Tú)", "Xây dựng, thủy lợi, khai trương, cầu tài", "Cưới gả nhỏ lẻ, kiện tụng"),
    ("Đẩu", "Đẩu Mộc Giải", "Tốt (Kiết Tú)", "Xây dựng, khai trương, đào mương, tế tự", "Đi thuyền xa khi thời tiết xấu"),
    ("Ngưu", "Ngưu Kim Ngưu", "Xấu (Hung Tú)", "Việc thường ngày", "Cưới gả, xây cất, khởi công lớn"),
    ("Nữ", "Nữ Thổ Bức", "Xấu (Hung Tú)", "Việc nội bộ", "Kiện tụng, cưới gả, an táng"),
    ("Hư", "Hư Nhật Thử", "Xấu (Hung Tú)", "Nghỉ ngơi, đọc sách", "Xây dựng, cưới gả, khai trương"),
    ("Nguy", "Nguy Nguyệt Yến", "Xấu (Hung Tú)", "Tĩnh dưỡng", "Đi thuyền, leo cao, khởi công"),
    ("Thất", "Thất Hỏa Trư", "Tốt (Kiết Tú)", "Xây dựng, cưới gả, thủy lợi, nhập trạch", "Ít kiêng kỵ"),
    ("Bích", "Bích Thủy Du", "Tốt (Kiết Tú)", "Khai trương, xuất hành, cưới gả, nhập học", "Ít kiêng kỵ"),
    ("Khuê", "Khuê Mộc Lang", "Xấu (Hung Tú)", "Cắt may, học tập", "Khai trương, xuất hành xa"),
    ("Lâu", "Lâu Kim Cẩu", "Tốt (Kiết Tú)", "Cưới gả, xây dựng, khai trương, cầu phúc", "Tranh chấp"),
    ("Vị", "Vị Thổ Trĩ", "Tốt (Kiết Tú)", "Khởi công, cưới gả, giao dịch, trồng trọt", "Cầu danh vội vã"),
    ("Mão", "Mão Nhật Kê", "Xấu (Hung Tú)", "Bảo trì", "Cưới gả, mở cửa, kiện tụng"),
    ("Tất", "Tất Nguyệt Ô", "Tốt (Kiết Tú)", "Khởi công, cưới gả, khai trương, nhập học", "Đi thuyền xa"),
    ("Chủy", "Chủy Hỏa Hầu", "Xấu (Hung Tú)", "Việc thường nhật", "Cưới gả, an táng, khởi công"),
    ("Sâm", "Sâm Thủy Viên", "Tốt (Bình Tú)", "Xây dựng, nhập học, thủy lợi", "Cưới gả, an táng"),
    ("Tỉnh", "Tỉnh Mộc Hãn", "Tốt (Bình Tú)", "Thủy lợi, nhập học, nhậm chức", "An táng, sửa mộ"),
    ("Quỷ", "Quỷ Kim Dương", "Xấu (Hung Tú)", "Tế tự, sửa sang nhỏ", "Cưới gả, xuất hành xa"),
    ("Liễu", "Liễu Thổ Chương", "Xấu (Hung Tú)", "Nghỉ ngơi", "Khởi công, sửa cửa, thủy lợi, an táng"),
    ("Tinh", "Tinh Nhật Mã", "Xấu (Hung Tú)", "Việc nội bộ", "Cưới gả, an táng"),
    ("Trương", "Trương Nguyệt Lộc", "Tốt (Kiết Tú)", "Khởi công, cưới gả, cầu tài, giao dịch", "Kiện tụng"),
    ("Dực", "Dực Hỏa Xà", "Xấu (Hung Tú)", "Việc nhẹ nhàng", "Cưới gả, khởi công, đi thuyền"),
    ("Chẩn", "Chẩn Thủy Dẫn", "Tốt (Kiết Tú)", "Xuất hành, nhập học, giao dịch, cưới gả", "Đi sông nước nguy hiểm"),
)

# Directions by Day Can (Ngọc Hạp Thông Thư)
_HY_THAN_BY_CAN: tuple[str, ...] = (
    "Đông Bắc", "Tây Bắc", "Tây Nam", "Chính Nam", "Đông Nam",
    "Đông Bắc", "Tây Bắc", "Tây Nam", "Chính Nam", "Đông Nam",
)
_TAI_THAN_BY_CAN: tuple[str, ...] = (
    "Đông Nam", "Đông Nam", "Chính Đông", "Chính Đông", "Chính Bắc",
    "Chính Nam", "Tây Nam", "Tây Nam", "Chính Tây", "Tây Bắc",
)

# Lục xung, Tam hợp, Lục hợp, Hại
_XUNG_CHI: tuple[int, ...] = (6, 7, 8, 9, 10, 11, 0, 1, 2, 3, 4, 5)
_HOP_CHI: tuple[int, ...] = (1, 0, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2)
_HAI_CHI: tuple[int, ...] = (7, 6, 5, 4, 3, 2, 1, 0, 11, 10, 9, 8)
_TAM_HOP_BY_CHI: tuple[tuple[int, int, int, str], ...] = (
    (0, 4, 8, "Thủy cục"),
    (1, 5, 9, "Kim cục"),
    (2, 6, 10, "Hỏa cục"),
    (3, 7, 11, "Mộc cục"),
    (0, 4, 8, "Thủy cục"),
    (1, 5, 9, "Kim cục"),
    (2, 6, 10, "Hỏa cục"),
    (3, 7, 11, "Mộc cục"),
    (0, 4, 8, "Thủy cục"),
    (1, 5, 9, "Kim cục"),
    (2, 6, 10, "Hỏa cục"),
    (3, 7, 11, "Mộc cục"),
)

NGUYET_KY_DAYS = frozenset({5, 14, 23})
TAM_NUONG_DAYS = frozenset({3, 7, 13, 18, 22, 27})

SUPPORTED_PURPOSES: dict[str, str] = {
    "tong_quat": "Tổng quát (việc thường ngày)",
    "cuoi_hoi": "Cưới hỏi",
    "khai_truong": "Khai trương / Giao dịch",
    "xuat_hanh": "Xuất hành",
    "dong_tho": "Động thổ / Xây dựng",
    "nhap_trach": "Nhập trạch / Chuyển nhà",
    "cau_tu_hoc_tap": "Học tập / Khai bút / Nhập học",
}


@dataclass(frozen=True, slots=True)
class HourSlot:
    """One 2-hour Can Chi slot with Hoàng đạo / Hắc đạo indicator."""

    chi: str
    can_chi: str
    time_range: str
    emoji: str
    is_hoang_dao: bool


@dataclass(frozen=True, slots=True)
class AlmanacDayInfo:
    """Complete Lịch Vạn Niên record for a single solar date."""

    lunar: LunarDateResult
    weekday: str
    can_chi_year: str
    can_chi_month: str
    can_chi_day: str
    can_chi_hour_0: str
    ngu_hanh_can_day: str
    ngu_hanh_chi_day: str
    nap_am_day: str
    nap_am_element: str
    tiet_khi: str
    tiet_khi_transition: bool
    hoang_dao_star: str
    is_hoang_dao_day: bool
    gio_hoang_dao: tuple[HourSlot, ...]
    gio_hac_dao: tuple[HourSlot, ...]
    all_hours: tuple[HourSlot, ...]
    thap_nhi_truc: dict[str, Any]
    nhi_thap_bat_tu: dict[str, Any]
    hy_than: str
    tai_than: str
    tuoi_xung_khac: tuple[str, ...]
    tuoi_hop: dict[str, Any]
    viec_nen_lam: tuple[str, ...]
    viec_kieng_ky: tuple[str, ...]
    holidays: tuple[HolidayInfo, ...]
    is_ram: bool
    is_mung_1: bool
    is_nguyet_ky: bool
    is_tam_nuong: bool
    day_rating: str
    rule_system: str
    layers: dict[str, tuple[str, ...]]

    def to_dict(self) -> dict[str, Any]:
        """Serialize almanac record to JSON-compatible dictionary."""
        return {
            "solar_date": f"{self.lunar.solar_year:04d}-{self.lunar.solar_month:02d}-{self.lunar.solar_day:02d}",
            "solar_display": f"{self.lunar.solar_day:02d}/{self.lunar.solar_month:02d}/{self.lunar.solar_year}",
            "lunar_date": f"{self.lunar.lunar_day:02d}/{self.lunar.lunar_month:02d}/{self.lunar.lunar_year}",
            "lunar_day": self.lunar.lunar_day,
            "lunar_month": self.lunar.lunar_month,
            "lunar_year": self.lunar.lunar_year,
            "is_leap_month": self.lunar.is_leap_month,
            "is_leap_year": self.lunar.is_leap_year,
            "lunar_month_days": self.lunar.lunar_month_days,
            "lunar_month_type": self.lunar.lunar_month_type,
            "is_solar_leap_year": self.lunar.is_solar_leap_year,
            "julian_day": self.lunar.julian_day,
            "weekday": self.weekday,
            "can_chi": {
                "year": self.can_chi_year,
                "month": self.can_chi_month,
                "day": self.can_chi_day,
                "hour_0": self.can_chi_hour_0,
            },
            "ngu_hanh": {
                "can_day": self.ngu_hanh_can_day,
                "chi_day": self.ngu_hanh_chi_day,
                "nap_am": self.nap_am_day,
                "nap_am_element": self.nap_am_element,
            },
            "tiet_khi": self.tiet_khi,
            "tiet_khi_transition": self.tiet_khi_transition,
            "hoang_dao": {
                "star": self.hoang_dao_star,
                "is_hoang_dao": self.is_hoang_dao_day,
                "rating": self.day_rating,
            },
            "gio_hoang_dao": [asdict(h) for h in self.gio_hoang_dao],
            "gio_hac_dao": [asdict(h) for h in self.gio_hac_dao],
            "thap_nhi_truc": self.thap_nhi_truc,
            "nhi_thap_bat_tu": self.nhi_thap_bat_tu,
            "huong_xuat_hanh": {
                "hy_than": self.hy_than,
                "tai_than": self.tai_than,
            },
            "tuoi_xung_khac": list(self.tuoi_xung_khac),
            "tuoi_hop": self.tuoi_hop,
            "viec_nen_lam": list(self.viec_nen_lam),
            "viec_kieng_ky": list(self.viec_kieng_ky),
            "holidays": [asdict(h) for h in self.holidays],
            "is_ram": self.is_ram,
            "is_mung_1": self.is_mung_1,
            "is_nguyet_ky": self.is_nguyet_ky,
            "is_tam_nuong": self.is_tam_nuong,
            "rule_system": self.rule_system,
            "layers": {k: list(v) for k, v in self.layers.items()},
        }


def _sexagenary_pair(can_idx: int, chi_idx: int) -> tuple[str, str]:
    """Return (Nạp âm name, element) for any valid Can/Chi pair."""
    # Find sexagenary index 0..59 where idx % 10 == can_idx and idx % 12 == chi_idx
    for step in range(6):
        candidate = can_idx + 10 * step
        if candidate % 12 == chi_idx:
            return NAP_AM_PAIRS[candidate // 2]
    raise ValueError(f"Cặp Can Chi không hợp lệ: {can_idx}, {chi_idx}")


def _solar_term_index_for_jd(jd: int, time_zone: float = VN_TIMEZONE_HOURS) -> tuple[int, bool]:
    """Return (solar_term_index 0..23 at noon local, changed_during_day)."""
    jd_start = jd - 0.5 - time_zone / 24.0
    jd_noon = jd - time_zone / 24.0
    jd_end = jd + 0.5 - time_zone / 24.0
    seg_start = int(sun_longitude_degrees(jd_start) // 15.0) % 24
    seg_noon = int(sun_longitude_degrees(jd_noon) // 15.0) % 24
    seg_end = int(sun_longitude_degrees(jd_end) // 15.0) % 24
    return seg_noon, (seg_start != seg_end)


def _conflicting_ages(day_can_idx: int, day_chi_idx: int) -> tuple[str, ...]:
    """Compute conflicting Can Chi ages using Lục Xung + Can Khắc."""
    xung_chi = _XUNG_CHI[day_chi_idx]
    # Standard Ngọc Hạp conflict: two stems overcoming or countered by day stem on the opposing Chi
    # (day_can + 4) % 10 and (day_can + 6) % 10 produce the two primary conflicting years
    cand_a = f"{CAN[(day_can_idx + 4) % 10]} {CHI[xung_chi]}"
    cand_b = f"{CAN[(day_can_idx + 6) % 10]} {CHI[xung_chi]}"
    if cand_a == cand_b:
        return (cand_a,)
    return (cand_a, cand_b)


def get_almanac_day(
    day: int,
    month: int,
    year: int,
    time_zone: float = VN_TIMEZONE_HOURS,
) -> AlmanacDayInfo:
    """Compute full Lịch Vạn Niên details for a Gregorian date (1800-2199)."""
    lunar = solar_to_lunar(day, month, year, time_zone)
    jd = lunar.julian_day

    # Calendrical layer: Can Chi Year / Month / Day / Hour
    year_can_idx = (lunar.lunar_year + 6) % 10
    year_chi_idx = (lunar.lunar_year + 8) % 12
    can_chi_year = f"{CAN[year_can_idx]} {CHI[year_chi_idx]}"

    # Ngũ Hổ Độn for lunar month
    month_can_idx = (year_can_idx * 2 + lunar.lunar_month + 1) % 10
    month_chi_idx = (lunar.lunar_month + 1) % 12
    can_chi_month = f"{CAN[month_can_idx]} {CHI[month_chi_idx]}"

    day_can_idx = (jd + 9) % 10
    day_chi_idx = (jd + 1) % 12
    can_chi_day = f"{CAN[day_can_idx]} {CHI[day_chi_idx]}"

    # Ngũ Thử Độn for Hour Tý (index 0)
    hour0_can_idx = (day_can_idx * 2) % 10
    can_chi_hour_0 = f"{CAN[hour0_can_idx]} {CHI[0]}"

    nap_am_day, nap_am_element = _sexagenary_pair(day_can_idx, day_chi_idx)

    # Astronomical layer: 24 Solar Terms
    st_idx, st_transition = _solar_term_index_for_jd(jd, time_zone)
    tiet_khi = SOLAR_TERMS_BY_INDEX[st_idx]

    # Folklore layer: Hoàng Đạo / Hắc Đạo Day
    hd_offset = (day_chi_idx - _HOANG_DAO_START_BY_MONTH[lunar.lunar_month]) % 12
    hoang_dao_star, is_hoang_dao_day = HOANG_DAO_STARS[hd_offset]

    # 12 Hour slots
    good_hour_chis = set(_GIO_HOANG_DAO_BY_CHI[day_chi_idx])
    all_hours_list: list[HourSlot] = []
    good_hours_list: list[HourSlot] = []
    bad_hours_list: list[HourSlot] = []
    for h_idx in range(12):
        h_can = CAN[(hour0_can_idx + h_idx) % 10]
        slot = HourSlot(
            chi=CHI[h_idx],
            can_chi=f"{h_can} {CHI[h_idx]}",
            time_range=HOUR_RANGES[h_idx],
            emoji=CHI_EMOJI[h_idx],
            is_hoang_dao=h_idx in good_hour_chis,
        )
        all_hours_list.append(slot)
        if slot.is_hoang_dao:
            good_hours_list.append(slot)
        else:
            bad_hours_list.append(slot)

    # Thập Nhị Trực (using solar-term month Chi per Hiệp Kỷ Biện Phương Thư)
    st_month_chi_idx = SOLAR_TERM_TO_MONTH_CHI[st_idx]
    truc_idx = (day_chi_idx - st_month_chi_idx) % 12
    truc_name, truc_eval, truc_good, truc_bad = THAP_NHI_TRUC[truc_idx]
    thap_nhi_truc = {
        "name": truc_name,
        "rating": truc_eval,
        "good_for": list(truc_good),
        "avoid": list(truc_bad),
    }

    # Nhị Thập Bát Tú
    star_idx = (jd - _BAT_TU_ANCHOR_JDN) % 28
    s_short, s_full, s_rating, s_good, s_bad = NHI_THAP_BAT_TU[star_idx]
    nhi_thap_bat_tu = {
        "name": s_short,
        "full_name": s_full,
        "rating": s_rating,
        "good_for": s_good,
        "avoid": s_bad,
    }

    # Directions & Compatibility
    hy_than = _HY_THAN_BY_CAN[day_can_idx]
    tai_than = _TAI_THAN_BY_CAN[day_can_idx]
    tuoi_xung_khac = _conflicting_ages(day_can_idx, day_chi_idx)
    tam_hop = _TAM_HOP_BY_CHI[day_chi_idx]
    tuoi_hop = {
        "luc_hop": CHI[_HOP_CHI[day_chi_idx]],
        "tam_hop": [CHI[tam_hop[0]], CHI[tam_hop[1]], CHI[tam_hop[2]]],
        "tam_hop_cuc": tam_hop[3],
        "xung": CHI[_XUNG_CHI[day_chi_idx]],
        "hai": CHI[_HAI_CHI[day_chi_idx]],
    }

    # Combined recommended & avoided activities (no shared hardcoded output)
    nen_lam: list[str] = list(truc_good)
    if is_hoang_dao_day and "Việc đại sự" not in nen_lam:
        nen_lam.append("Việc đại sự phù hợp tuổi")
    if "Kiết Tú" in s_rating:
        nen_lam.append(f"Thuận theo sao {s_short}: {s_good}")

    kieng_ky: list[str] = list(truc_bad)
    is_nguyet_ky = lunar.lunar_day in NGUYET_KY_DAYS
    is_tam_nuong = lunar.lunar_day in TAM_NUONG_DAYS
    if is_nguyet_ky:
        kieng_ky.append("Ngày Nguyệt Kỵ (mùng 5, 14, 23 âm) theo dân gian nên hạn chế việc đại sự")
    if is_tam_nuong:
        kieng_ky.append("Ngày Tam Nương theo dân gian nên hạn chế khai trương, cưới hỏi lớn")
    if "Hung Tú" in s_rating:
        kieng_ky.append(f"Tránh theo sao {s_short}: {s_bad}")

    # Day rating summary
    score = 0
    score += 2 if is_hoang_dao_day else -1
    score += 2 if truc_eval == "Tốt" else (-2 if truc_eval == "Xấu" else 0)
    score += 1 if "Kiết Tú" in s_rating else (-1 if "Hung Tú" in s_rating else 0)
    if is_nguyet_ky or is_tam_nuong:
        score -= 1
    if score >= 3:
        day_rating = "Ngày Tốt"
    elif score >= 0:
        day_rating = "Ngày Trung Bình"
    else:
        day_rating = "Ngày Xấu (tham khảo)"

    weekday = WEEKDAY_VI[dt.date(year, month, day).weekday()]
    holidays = tuple(get_day_holidays(lunar))

    return AlmanacDayInfo(
        lunar=lunar,
        weekday=weekday,
        can_chi_year=can_chi_year,
        can_chi_month=can_chi_month,
        can_chi_day=can_chi_day,
        can_chi_hour_0=can_chi_hour_0,
        ngu_hanh_can_day=CAN_ELEMENT[day_can_idx],
        ngu_hanh_chi_day=CHI_ELEMENT[day_chi_idx],
        nap_am_day=nap_am_day,
        nap_am_element=nap_am_element,
        tiet_khi=tiet_khi,
        tiet_khi_transition=st_transition,
        hoang_dao_star=hoang_dao_star,
        is_hoang_dao_day=is_hoang_dao_day,
        gio_hoang_dao=tuple(good_hours_list),
        gio_hac_dao=tuple(bad_hours_list),
        all_hours=tuple(all_hours_list),
        thap_nhi_truc=thap_nhi_truc,
        nhi_thap_bat_tu=nhi_thap_bat_tu,
        hy_than=hy_than,
        tai_than=tai_than,
        tuoi_xung_khac=tuoi_xung_khac,
        tuoi_hop=tuoi_hop,
        viec_nen_lam=tuple(nen_lam),
        viec_kieng_ky=tuple(kieng_ky),
        holidays=holidays,
        is_ram=lunar.lunar_day == 15,
        is_mung_1=lunar.lunar_day == 1,
        is_nguyet_ky=is_nguyet_ky,
        is_tam_nuong=is_tam_nuong,
        day_rating=day_rating,
        rule_system="Ngọc Hạp Thông Thư / Hiệp Kỷ Biện Phương Thư (UTC+7)",
        layers={
            "astronomical": ("tiet_khi", "tiet_khi_transition", "lunar_phase"),
            "calendrical": ("can_chi", "holidays", "weekday"),
            "folklore": (
                "ngu_hanh",
                "hoang_dao",
                "gio_hoang_dao",
                "thap_nhi_truc",
                "nhi_thap_bat_tu",
                "huong_xuat_hanh",
                "tuoi_xung_khac",
                "viec_nen_lam",
                "viec_kieng_ky",
            ),
        },
    )


_PURPOSE_KEYWORDS: dict[str, tuple[str, ...]] = {
    "tong_quat": (),
    "cuoi_hoi": ("Cưới hỏi", "Hôn nhân", "cưới gả"),
    "khai_truong": ("Khai trương", "Giao dịch", "Cầu tài"),
    "xuat_hanh": ("Xuất hành",),
    "dong_tho": ("Động thổ", "Xây dựng", "Khởi tạo"),
    "nhap_trach": ("Nhập trạch", "Xây dựng"),
    "cau_tu_hoc_tap": ("Nhập học", "Học tập", "Cầu phúc"),
}


def search_good_days(
    start_date: dt.date,
    end_date: dt.date,
    purpose: str = "tong_quat",
    *,
    limit: int = 20,
    max_span_days: int = 366,
) -> list[dict[str, Any]]:
    """Search auspicious days within [start_date, end_date] for a given purpose."""
    if purpose not in SUPPORTED_PURPOSES:
        raise ValueError(f"Mục đích tra cứu không hợp lệ: {purpose}.")
    if end_date < start_date:
        raise ValueError("Ngày kết thúc phải lớn hơn hoặc bằng ngày bắt đầu.")
    span = (end_date - start_date).days + 1
    if span > max_span_days:
        raise ValueError(f"Khoảng tra cứu tối đa là {max_span_days} ngày.")

    keywords = _PURPOSE_KEYWORDS[purpose]
    results: list[dict[str, Any]] = []
    cur = start_date
    while cur <= end_date:
        info = get_almanac_day(cur.day, cur.month, cur.year)
        reasons: list[str] = []
        score = 0
        if info.is_hoang_dao_day:
            score += 3
            reasons.append(f"Ngày Hoàng đạo ({info.hoang_dao_star})")
        if info.thap_nhi_truc["rating"] == "Tốt":
            score += 2
            reasons.append(f"Trực {info.thap_nhi_truc['name']}")
        elif info.thap_nhi_truc["rating"] == "Xấu":
            score -= 3
        if "Kiết Tú" in info.nhi_thap_bat_tu["rating"]:
            score += 2
            reasons.append(f"Sao {info.nhi_thap_bat_tu['name']} ({info.nhi_thap_bat_tu['rating']})")
        elif "Hung Tú" in info.nhi_thap_bat_tu["rating"]:
            score -= 2
        if info.is_nguyet_ky:
            score -= 2
        if info.is_tam_nuong:
            score -= 2

        if keywords:
            joined_good = " | ".join(info.viec_nen_lam).lower()
            joined_avoid = " | ".join(info.viec_kieng_ky).lower()
            matched_good = [kw for kw in keywords if kw.lower() in joined_good]
            matched_avoid = [kw for kw in keywords if kw.lower() in joined_avoid]
            score += len(matched_good) * 2 - len(matched_avoid) * 3
            if matched_good:
                reasons.append(f"Hợp mục đích: {', '.join(matched_good)}")

        if score >= 3 and info.thap_nhi_truc["rating"] != "Xấu":
            results.append(
                {
                    "solar_date": f"{cur.year:04d}-{cur.month:02d}-{cur.day:02d}",
                    "solar_display": f"{cur.day:02d}/{cur.month:02d}/{cur.year}",
                    "lunar_display": f"{info.lunar.lunar_day:02d}/{info.lunar.lunar_month:02d}/{info.lunar.lunar_year}"
                    + (" (Nhuận)" if info.lunar.is_leap_month else ""),
                    "weekday": info.weekday,
                    "can_chi_day": info.can_chi_day,
                    "score": score,
                    "rating": info.day_rating,
                    "reasons": reasons,
                    "gio_hoang_dao": [f"{h.chi} ({h.time_range})" for h in info.gio_hoang_dao],
                    "disclaimer": "Kết quả tham khảo theo hệ quy tắc Ngọc Hạp Thông Thư / Hiệp Kỷ.",
                }
            )
        cur += dt.timedelta(days=1)

    results.sort(key=lambda item: (-int(item["score"]), str(item["solar_date"])))
    return results[:limit]
