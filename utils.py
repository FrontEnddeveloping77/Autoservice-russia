import re
from datetime import datetime, timezone

PRESET_PRICES = (
    100, 200, 300, 400, 500,
    700, 800, 1000, 1500, 2000,
    2500, 3000, 4000, 5000, 7000,
    10000, 15000, 20000, 30000,
)


def clean_digits(raw: str) -> str:
    return re.sub(r"\D", "", raw or "")


def normalize_phone(raw: str):
    """Ixtiyoriy telefon raqamni yagona ko'rinishga keltiradi."""
    d = clean_digits(raw)
    if not d:
        return None
    if len(d) == 9:
        d = "998" + d
    elif len(d) == 10:
        d = "7" + d
    elif len(d) == 11 and d.startswith("8"):
        d = "7" + d[1:]
    if (len(d) == 12 and d.startswith("998")) or (len(d) == 11 and d.startswith("7")):
        return d
    return None


def parse_price(raw) -> int | None:
    s = re.sub(r"[\s_]", "", str(raw or ""))
    if not re.fullmatch(r"\d+", s, re.ASCII):
        return None
    value = int(s)
    return value if 0 < value <= 1_000_000_000 else None


_CYR_TO_LAT_PLATE = str.maketrans({
    "А": "A", "В": "B", "Е": "E", "Ё": "E", "К": "K",
    "М": "M", "Н": "H", "О": "O", "Р": "P", "С": "C",
    "Т": "T", "У": "Y", "Х": "X",
})


def normalize_plate_key(raw: str) -> str:
    cleaned = re.sub(r"[\s\-]+", "", raw or "").upper()
    return cleaned.translate(_CYR_TO_LAT_PLATE)


_CUSTOM_SVC_RE = re.compile(
    r"^(?P<name>.+?)\s*(?:[-–—:]\s*)?(?P<price>\d[\d\s_]*)"
    r"(?:\s*(?P<cur>rubl|rub|руб\.?|рублей|рубля|₽|so['ʻʼ’`]?m|som|sum|uzs|сум(?:ов|а)?|р\.?|r))?\.?$",
    re.IGNORECASE,
)

_UZS_CURS = ("so", "som", "sum", "uzs", "сум")


def parse_custom_services(raw: str, allow_unpriced: bool = True):
    """'svarkalash, kraskalash' yoki 'kraskalash 500 rubl' matnini ajratadi."""
    parts = [p.strip() for p in re.split(r"[,;\n]+", raw or "") if p.strip()]
    if not parts:
        return None
    items = []
    for part in parts:
        m = _CUSTOM_SVC_RE.match(part)
        if m:
            name = " ".join(m.group("name").rstrip("-–—: ").split())
            price = parse_price(m.group("price"))
            if not 2 <= len(name) <= 80 or price is None:
                return None
            items.append({"name": name, "price": price, "currency": "RUB"})
        elif allow_unpriced:
            name = " ".join(part.rstrip("-–—: ").split())
            if not 2 <= len(name) <= 80 or name.isdigit():
                return None
            items.append({"name": name, "price": None, "currency": "RUB"})
        else:
            return None
    return items


def format_duration_seconds(total_seconds: int, lang: str = "ru") -> str:
    total_seconds = max(0, int(total_seconds))
    hours, rem = divmod(total_seconds, 3600)
    minutes, seconds = divmod(rem, 60)
    if lang == "uz":
        return f"{hours} soat {minutes} daqiqa {seconds} soniya"
    return f"{hours} ч {minutes} мин {seconds} сек"


def utc_to_local_str(utc_str: str | None, tz) -> str | None:
    if not utc_str:
        return None
    dt = datetime.strptime(utc_str, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    return dt.astimezone(tz).strftime("%d.%m.%Y %H:%M:%S")
