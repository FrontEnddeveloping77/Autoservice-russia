import os
from dataclasses import dataclass
from zoneinfo import ZoneInfo

from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    admin_login: str
    admin_password: str
    session_secret: str
    tz: ZoneInfo
    db_path: str
    host: str
    port: int
    upload_dir: str


def load_config() -> Config:
    load_dotenv()

    admin_login = os.getenv("ADMIN_LOGIN", "admin").strip()
    admin_password = os.getenv("ADMIN_PASSWORD", "").strip()
    if not admin_login or not admin_password:
        raise SystemExit("XATO: ADMIN_LOGIN va ADMIN_PASSWORD environment variable (yoki .env) ko'rsatilishi kerak.")

    session_secret = os.getenv("SESSION_SECRET", "").strip()
    if not session_secret:
        session_secret = f"{admin_login}:{admin_password}:ekonom-secret"

    tz_name = os.getenv("TIMEZONE", "Asia/Tashkent").strip() or "Asia/Tashkent"
    try:
        tz = ZoneInfo(tz_name)
    except Exception:
        raise SystemExit(f"XATO: noto'g'ri TIMEZONE: {tz_name}")

    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.getenv("DB_PATH", "data/autoservice.db").strip() or "data/autoservice.db"
    if not os.path.isabs(db_path):
        db_path = os.path.join(base_dir, db_path)

    upload_dir = os.path.join(base_dir, "uploads", "videos")
    os.makedirs(upload_dir, exist_ok=True)

    port = int(os.getenv("PORT", "8080"))
    host = os.getenv("HOST", "0.0.0.0").strip() or "0.0.0.0"

    return Config(
        admin_login=admin_login,
        admin_password=admin_password,
        session_secret=session_secret,
        tz=tz,
        db_path=db_path,
        host=host,
        port=port,
        upload_dir=upload_dir,
    )
