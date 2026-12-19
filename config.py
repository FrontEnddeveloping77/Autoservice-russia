import os
from dataclasses import dataclass
from zoneinfo import ZoneInfo

from dotenv import load_dotenv


def _normalize_pg_url(url: str) -> str:
    url = (url or "").strip()
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    return url


@dataclass(frozen=True)
class Config:
    admin_login: str
    admin_password: str
    session_secret: str
    tz: ZoneInfo
    database_url: str
    db_path: str
    host: str
    port: int
    upload_dir: str
    is_vercel: bool
    cron_secret: str
    telegram_bot_token: str = ""
    telegram_chat_ids: tuple[str, ...] = ()
    telegram_admin_login: str = "ekonom"
    telegram_admin_password: str = "ekonom"
    telegram_webhook_url: str = ""


def load_config() -> Config:
    load_dotenv()

    admin_login = os.getenv("ADMIN_LOGIN", "admin").strip() or "admin"
    admin_password = os.getenv("ADMIN_PASSWORD", "").strip()
    if not admin_password:
        # Vercel preview/health check yiqilmasligi uchun faqat ogohlantiramiz yoki env bo'lmasa default bermaymiz
        if os.getenv("VERCEL"):
            admin_password = ""
        else:
            raise SystemExit("XATO: ADMIN_LOGIN va ADMIN_PASSWORD environment variable (yoki .env) ko'rsatilishi kerak.")

    session_secret = os.getenv("SESSION_SECRET", "").strip()
    if not session_secret:
        session_secret = f"{admin_login}:{admin_password}:ekonom-secret"

    tz_name = os.getenv("TIMEZONE", "Asia/Tashkent").strip() or "Asia/Tashkent"
    try:
        tz = ZoneInfo(tz_name)
    except Exception:
        tz = ZoneInfo("Asia/Tashkent")

    is_vercel = bool(os.getenv("VERCEL"))
    raw_db_url = (
        os.getenv("DATABASE_URL")
        or os.getenv("POSTGRES_URL")
        or os.getenv("POSTGRES_PRISMA_URL")
        or ""
    )
    if not raw_db_url:
        for k, v in os.environ.items():
            if (k.endswith("_DATABASE_URL") or k.endswith("_POSTGRES_URL")) and v.strip().startswith(("postgres://", "postgresql://")):
                raw_db_url = v
                break
    database_url = _normalize_pg_url(raw_db_url)

    base_dir = os.path.dirname(os.path.abspath(__file__))
    if is_vercel:
        db_path = os.getenv("DB_PATH", "/tmp/autoservice.db").strip() or "/tmp/autoservice.db"
        upload_dir = "/tmp/autoservice_videos"
    else:
        db_path = os.getenv("DB_PATH", "data/autoservice.db").strip() or "data/autoservice.db"
        if not os.path.isabs(db_path):
            db_path = os.path.join(base_dir, db_path)
        upload_dir = os.path.join(base_dir, "uploads", "videos")

    if not database_url:
        os.makedirs(upload_dir, exist_ok=True)
        if os.path.dirname(db_path):
            os.makedirs(os.path.dirname(db_path), exist_ok=True)

    port = int(os.getenv("PORT", "8080"))
    host = os.getenv("HOST", "0.0.0.0").strip() or "0.0.0.0"
    cron_secret = os.getenv("CRON_SECRET", "").strip()
    telegram_bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    telegram_chat_ids = tuple(
        chat_id.strip()
        for chat_id in os.getenv("TELEGRAM_CHAT_IDS", "8803054020,5192250684").split(",")
        if chat_id.strip()
    )
    telegram_admin_login = os.getenv("TELEGRAM_ADMIN_LOGIN", "ekonom").strip() or "ekonom"
    telegram_admin_password = os.getenv("TELEGRAM_ADMIN_PASSWORD", "ekonom").strip() or "ekonom"
    telegram_webhook_url = os.getenv("TELEGRAM_WEBHOOK_URL", "").strip()
    if not telegram_webhook_url and os.getenv("VERCEL_URL"):
        telegram_webhook_url = f"https://{os.getenv('VERCEL_URL')}/api/telegram/webhook"

    return Config(
        admin_login=admin_login,
        admin_password=admin_password,
        session_secret=session_secret,
        tz=tz,
        database_url=database_url,
        db_path=db_path,
        host=host,
        port=port,
        upload_dir=upload_dir,
        is_vercel=is_vercel,
        cron_secret=cron_secret,
        telegram_bot_token=telegram_bot_token,
        telegram_chat_ids=telegram_chat_ids,
        telegram_admin_login=telegram_admin_login,
        telegram_admin_password=telegram_admin_password,
        telegram_webhook_url=telegram_webhook_url,
    )
