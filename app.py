import asyncio
import hmac
import logging
import os
import secrets
import sys
import json
import urllib.request
import urllib.error
from urllib.parse import urlencode
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone

from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from auth import create_session_token, verify_session_token
from config import Config, load_config
from db import Database
from utils import (
    PRESET_PRICES,
    normalize_phone,
    normalize_plate_key,
    parse_custom_services,
    utc_to_local_str,
    parse_price,
)

COOKIE_NAME = "ekonom_session"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PUBLIC_DIR = os.path.join(BASE_DIR, "public")
STATIC_DIR = os.path.join(PUBLIC_DIR, "static")


def setup_logging() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(line_buffering=True, write_through=True)
            except Exception:
                pass
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        stream=sys.stdout,
        force=True,
    )


def json_err(message: str, status: int = 400) -> JSONResponse:
    return JSONResponse({"ok": False, "error": message}, status_code=status)


def _check_storage_configured(config: Config) -> None:
    if config.is_vercel and not config.database_url:
        raise HTTPException(
            status_code=503,
            detail="database_not_configured",
        )


async def nightly_cleanup_loop(db: Database, config: Config) -> None:
    last_cleanup_date = datetime.now(config.tz).date()
    tick = 0
    while True:
        try:
            now = datetime.now(config.tz)
            if now.hour == 0 and now.minute >= 1 and last_cleanup_date != now.date():
                cleaned = await db.cleanup_old_data(config.tz)
                logging.info("Tungi tozalash bajarildi: %s", cleaned)
                last_cleanup_date = now.date()
            elif tick % 20 == 19:
                vid_cleaned = await db.cleanup_expired_videos(max_age_days=2)
                if vid_cleaned["events_deleted"] or vid_cleaned["videos_removed"]:
                    logging.info("Muddati o'tgan (2 kun) videolar tozalandi: %s", vid_cleaned)
            tick += 1
        except asyncio.CancelledError:
            raise
        except Exception:
            logging.exception("Tungi tozalashda xato yuz berdi")
        await asyncio.sleep(30)


def create_app(config: Config | None = None) -> FastAPI:
    cfg = config or load_config()
    db = Database(cfg.db_path, cfg.upload_dir, database_url=cfg.database_url)

    @asynccontextmanager
    async def lifespan(app_inst: FastAPI):
        cleanup_task = None
        if not (cfg.is_vercel and not cfg.database_url):
            await db.connect()
            seeded = await db.seed_default_services()
            if seeded:
                logging.info("Standart xizmatlar qo'shildi: %s", seeded)
            if cfg.telegram_bot_token and cfg.telegram_webhook_url:
                try:
                    await asyncio.to_thread(
                        _telegram_api,
                        "setWebhook",
                        {"url": cfg.telegram_webhook_url},
                    )
                except Exception:
                    logging.exception("Telegram webhook sozlanmadi")
            try:
                await db.maybe_run_periodic_cleanup(cfg.tz)
            except Exception:
                logging.exception("Boshlang'ich tozalashda xato")
            if not cfg.is_vercel:
                cleanup_task = asyncio.create_task(nightly_cleanup_loop(db, cfg))
        try:
            yield
        finally:
            if cleanup_task:
                cleanup_task.cancel()
            await db.close()

    app = FastAPI(title="Эконом Автосервис", lifespan=lifespan)
    app.state.config = cfg
    app.state.db = db

    @app.exception_handler(HTTPException)
    async def _http_exc_handler(request: Request, exc: HTTPException):
        return JSONResponse({"ok": False, "error": str(exc.detail)}, status_code=exc.status_code)

    async def get_session(request: Request):
        token = request.cookies.get(COOKIE_NAME)
        if not token:
            return None
        data = verify_session_token(token, cfg.session_secret)
        if not data:
            return None
        role = data.get("role")
        if role == "admin":
            return {"role": "admin", "login": cfg.admin_login, "full_name": "Администратор"}
        if role == "worker":
            _check_storage_configured(cfg)
            worker = await db.get_worker(int(data.get("worker_id", 0)))
            if not worker:
                return None
            return {
                "role": "worker",
                "worker_id": worker["id"],
                "full_name": worker["full_name"],
                "specialty": worker["specialty"],
                "login": worker["login"],
            }
        return None

    async def require_admin(request: Request):
        _check_storage_configured(cfg)
        sess = await get_session(request)
        if not sess:
            raise HTTPException(status_code=401, detail="auth_required")
        if sess["role"] != "admin":
            raise HTTPException(status_code=403, detail="admin_only")
        return sess

    async def require_worker(request: Request):
        _check_storage_configured(cfg)
        sess = await get_session(request)
        if not sess:
            raise HTTPException(status_code=401, detail="auth_required")
        if sess["role"] != "worker":
            raise HTTPException(status_code=403, detail="worker_only")
        return sess

    async def _json_body(request: Request) -> dict:
        try:
            data = await request.json()
            return data if isinstance(data, dict) else {}
        except Exception:
            raise HTTPException(status_code=400, detail="invalid_json")

    def _set_auth_cookie(resp: JSONResponse, token: str) -> None:
        resp.set_cookie(
            key=COOKIE_NAME,
            value=token,
            httponly=True,
            samesite="lax",
            secure=cfg.is_vercel,
            max_age=86400 * 14,
            path="/",
        )

    telegram_bot_states: dict[str, str] = {}
    telegram_authorized_chats = set(cfg.telegram_chat_ids)

    def _telegram_api(method: str, payload: dict) -> dict:
        if not cfg.telegram_bot_token:
            return {"ok": False, "description": "Telegram token not configured"}
        url = f"https://api.telegram.org/bot{cfg.telegram_bot_token}/{method}"
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as res:
                return json.loads(res.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            logging.warning("Telegram API yuborishda xato: %s", exc)
            return {"ok": False, "description": str(exc)}

    def _telegram_send_text(chat_id: str, text: str) -> dict:
        return _telegram_api("sendMessage", {"chat_id": chat_id, "text": text})

    async def _telegram_send_photo(
        chat_id: str,
        photo_bytes: bytes,
        filename: str,
        caption: str,
    ) -> dict:
        if not cfg.telegram_bot_token:
            return {"ok": False, "description": "Telegram token not configured"}

        def send() -> dict:
            boundary = secrets.token_hex(16)
            fields = (
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="chat_id"\r\n\r\n'
                f"{chat_id}\r\n"
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="caption"\r\n\r\n'
                f"{caption}\r\n"
            ).encode("utf-8")
            fields += (
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="photo"; filename="{filename}"\r\n'
                "Content-Type: image/jpeg\r\n\r\n"
            ).encode("utf-8")
            fields += photo_bytes
            fields += f"\r\n--{boundary}--\r\n".encode("utf-8")
            url = f"https://api.telegram.org/bot{cfg.telegram_bot_token}/sendPhoto"
            req = urllib.request.Request(
                url,
                data=fields,
                headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=30) as res:
                    return json.loads(res.read().decode("utf-8"))
            except urllib.error.URLError as exc:
                logging.warning("Telegram rasm yuborishda xato: %s", exc)
                return {"ok": False, "description": str(exc)}

        return await asyncio.to_thread(send)

    # ============ Health & Cron ============
    @app.get("/api/health")
    async def api_health():
        return {
            "ok": True,
            "mode": "postgres" if cfg.database_url else ("needs_postgres_on_vercel" if cfg.is_vercel else "sqlite"),
            "vercel": cfg.is_vercel,
        }

    @app.post("/api/telegram/webhook")
    async def api_telegram_webhook(request: Request):
        try:
            update = await request.json()
        except Exception:
            return {"ok": True}
        message = update.get("message") or update.get("edited_message") or {}
        chat = message.get("chat") or {}
        chat_id = str(chat.get("id") or "")
        text = (message.get("text") or "").strip()
        if not chat_id or not text:
            return {"ok": True}

        if text == "/start":
            telegram_bot_states[chat_id] = "login"
            _telegram_send_text(chat_id, "Войдите в систему.\nВведите логин:")
            return {"ok": True}

        state = telegram_bot_states.get(chat_id)
        if state == "login":
            if text == cfg.telegram_admin_login:
                telegram_bot_states[chat_id] = "password"
                _telegram_send_text(chat_id, "Введите пароль:")
            else:
                _telegram_send_text(chat_id, "Неверный логин. Введите логин:")
            return {"ok": True}
        if state == "password":
            if text == cfg.telegram_admin_password:
                telegram_bot_states.pop(chat_id, None)
                telegram_authorized_chats.add(chat_id)
                _telegram_send_text(
                    chat_id,
                    "✅ Администратор авторизован.\n"
                    "Команды:\n"
                    "/qarz — все открытые долги\n"
                    "/parks — список таксопарков",
                )
            else:
                telegram_bot_states[chat_id] = "login"
                _telegram_send_text(chat_id, "Неверный пароль. Введите логин:")
            return {"ok": True}

        if chat_id not in telegram_authorized_chats:
            _telegram_send_text(chat_id, "Доступ запрещён. Нажмите /start и авторизуйтесь.")
            return {"ok": True}

        if text in ("/qarz", "/долги", "/debtors"):
            report = await db.debtor_report()
            summary = report["summary"]
            def fmt_telegram_amount(value):
                return f"{int(value or 0):,}".replace(",", " ")
            lines = [
                "📊 Общие долги",
                f"Количество должников: {summary['debtor_count']}",
                f"Сумма долга: {fmt_amount(summary['debt_total'])} сум",
            ]
            for debtor in report["debtors"]:
                lines.append(
                    f"• {debtor['full_name']} — {debtor['taxi_park_name']} — "
                    f"{fmt_amount(debtor['debt_total'])} сум"
                )
            _telegram_send_text(chat_id, "\n".join(lines))
        elif text in ("/parks", "/таксопарки"):
            parks = await db.list_taxi_parks()
            if parks:
                _telegram_send_text(
                    chat_id,
                    "🚕 Таксопарки:\n" + "\n".join(f"• {park['name']}" for park in parks),
                )
            else:
                _telegram_send_text(chat_id, "Таксопарков пока нет.")
        else:
            _telegram_send_text(chat_id, "Доступные команды: /qarz, /parks")
        return {"ok": True}

    @app.get("/api/cron/cleanup")
    @app.post("/api/cron/cleanup")
    async def api_cron_cleanup(request: Request):
        _check_storage_configured(cfg)
        if cfg.cron_secret:
            auth = request.headers.get("authorization", "")
            if not hmac.compare_digest(auth, f"Bearer {cfg.cron_secret}"):
                return json_err("unauthorized", status=401)
        cleaned = await db.cleanup_old_data(cfg.tz)
        return {"ok": True, "cleaned": cleaned}

    # ============ Auth API ============
    @app.post("/api/login")
    async def api_login(request: Request):
        _check_storage_configured(cfg)
        if not cfg.admin_password:
            return json_err("admin_password_not_configured", status=503)
        body = await _json_body(request)
        login = (body.get("login") or "").strip()
        password = body.get("password") or ""
        if not login or not password:
            return json_err("login_password_required")

        if hmac.compare_digest(login.casefold(), cfg.admin_login.casefold()) and hmac.compare_digest(
            password, cfg.admin_password
        ):
            token = create_session_token({"role": "admin"}, cfg.session_secret)
            resp = JSONResponse({"ok": True, "user": {"role": "admin", "login": cfg.admin_login}})
            _set_auth_cookie(resp, token)
            return resp

        worker = await db.authenticate_worker(login, password)
        if not worker:
            return json_err("invalid_credentials", status=401)

        token = create_session_token({"role": "worker", "worker_id": worker["id"]}, cfg.session_secret)
        resp = JSONResponse({
            "ok": True,
            "user": {
                "role": "worker",
                "worker_id": worker["id"],
                "full_name": worker["full_name"],
                "specialty": worker["specialty"],
                "login": worker["login"],
            },
        })
        _set_auth_cookie(resp, token)
        return resp

    @app.post("/api/logout")
    async def api_logout():
        resp = JSONResponse({"ok": True})
        resp.delete_cookie(COOKIE_NAME, path="/")
        return resp

    @app.get("/api/me")
    async def api_me(request: Request):
        if cfg.is_vercel and not cfg.database_url:
            return {
                "ok": True,
                "user": None,
                "preset_prices": list(PRESET_PRICES),
                "setup_error": "database_not_configured",
            }
        sess = await get_session(request)
        return {"ok": True, "user": sess, "preset_prices": list(PRESET_PRICES)}

    # ============ Admin API ============
    @app.get("/api/admin/dashboard")
    async def api_admin_dashboard(sess=Depends(require_admin)):
        await db.maybe_run_periodic_cleanup(cfg.tz)
        now_local = datetime.now(cfg.tz)
        fmt = "%Y-%m-%d %H:%M:%S"
        today_start = now_local.replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)
        month_start = now_local.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        month_end = (month_start + timedelta(days=32)).replace(day=1)

        rep_today = await db.report(
            today_start.astimezone(timezone.utc).strftime(fmt),
            today_end.astimezone(timezone.utc).strftime(fmt),
            tz=cfg.tz,
        )
        rep_month = await db.report(
            month_start.astimezone(timezone.utc).strftime(fmt),
            month_end.astimezone(timezone.utc).strftime(fmt),
            tz=cfg.tz,
        )
        rep_all = await db.report("1970-01-01 00:00:00", "2999-12-31 23:59:59", tz=cfg.tz)

        workers = await db.list_workers(tz=cfg.tz)
        services = await db.list_services()
        taxi_parks = await db.list_taxi_parks()
        debt_report = await db.debtor_report()
        queue = await db.list_queued_cars()
        repairing = await db.list_repairing_orders_with_items()
        attendance = await db.list_today_attendance_events(cfg.tz)
        for ev in attendance:
            ev["event_time_local"] = utc_to_local_str(ev["event_at"], cfg.tz)

        return {
            "ok": True,
            "today_label": now_local.strftime("%d.%m.%Y"),
            "month_label": now_local.strftime("%m.%Y"),
            "reports": {"today": rep_today, "month": rep_month, "all": rep_all},
            "workers": workers,
            "services": services,
            "taxi_parks": taxi_parks,
            "debt_report": debt_report,
            "queue": queue,
            "repairing": repairing,
            "attendance": attendance,
        }

    @app.post("/api/admin/workers")
    async def api_admin_add_worker(request: Request, sess=Depends(require_admin)):
        body = await _json_body(request)
        full_name = " ".join((body.get("full_name") or "").split())
        specialty = " ".join((body.get("specialty") or "").split())
        login = (body.get("login") or "").strip()
        password = body.get("password") or ""
        raw_phone = (body.get("phone") or "").strip()

        if not 3 <= len(full_name) <= 100:
            return json_err("bad_name")
        if not 2 <= len(specialty) <= 60:
            return json_err("bad_specialty")
        if not 2 <= len(login) <= 40 or " " in login:
            return json_err("bad_login")
        if len(password) < 4 or len(password) > 64:
            return json_err("bad_password")

        phone = None
        if raw_phone:
            phone = normalize_phone(raw_phone)
            if phone is None:
                return json_err("bad_phone")

        worker_id = await db.add_worker(full_name, specialty, login, password, phone=phone)
        if worker_id is None:
            return json_err("duplicate_login")
        return {"ok": True, "worker_id": worker_id}

    @app.put("/api/admin/workers/{worker_id}")
    async def api_admin_update_worker(worker_id: int, request: Request, sess=Depends(require_admin)):
        body = await _json_body(request)
        fields = {}
        if "full_name" in body and body["full_name"] is not None:
            name = " ".join(body["full_name"].split())
            if not 3 <= len(name) <= 100:
                return json_err("bad_name")
            fields["full_name"] = name
        if "specialty" in body and body["specialty"] is not None:
            spec = " ".join(body["specialty"].split())
            if not 2 <= len(spec) <= 60:
                return json_err("bad_specialty")
            fields["specialty"] = spec
        if "phone" in body:
            raw_phone = (body.get("phone") or "").strip()
            if raw_phone:
                phone = normalize_phone(raw_phone)
                if phone is None:
                    return json_err("bad_phone")
                fields["phone"] = phone
            else:
                fields["phone"] = None
        if "login" in body and body["login"]:
            login = body["login"].strip()
            if not 2 <= len(login) <= 40 or " " in login:
                return json_err("bad_login")
            fields["login"] = login
        if "password" in body and body["password"]:
            pw = body["password"]
            if len(pw) < 4 or len(pw) > 64:
                return json_err("bad_password")
            fields["password"] = pw

        if not await db.update_worker(worker_id, **fields):
            return json_err("edit_failed")
        return {"ok": True}

    @app.delete("/api/admin/workers/{worker_id}")
    async def api_admin_delete_worker(worker_id: int, sess=Depends(require_admin)):
        if not await db.deactivate_worker(worker_id):
            return json_err("not_found", status=404)
        return {"ok": True}

    @app.get("/api/admin/workers/{worker_id}/stats")
    async def api_admin_worker_stats(worker_id: int, sess=Depends(require_admin)):
        worker = await db.get_worker(worker_id)
        if not worker:
            return json_err("not_found", status=404)

        now_local = datetime.now(cfg.tz)
        start_local = now_local.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        end_local = (start_local + timedelta(days=32)).replace(day=1)
        fmt = "%Y-%m-%d %H:%M:%S"
        stats = await db.worker_month_stats(
            worker_id,
            start_local.astimezone(timezone.utc).strftime(fmt),
            end_local.astimezone(timezone.utc).strftime(fmt),
            cfg.tz,
        )
        return {
            "ok": True,
            "month": now_local.strftime("%m.%Y"),
            "worker": {
                "id": worker["id"],
                "full_name": worker["full_name"],
                "specialty": worker["specialty"],
            },
            "stats": stats,
        }

    @app.post("/api/admin/services")
    async def api_admin_add_service(request: Request, sess=Depends(require_admin)):
        body = await _json_body(request)
        name_ru = " ".join((body.get("name_ru") or "").split())
        price = parse_price(body.get("price")) if body.get("price") is not None else 1
        currency = body.get("currency", "RUB")

        if not 2 <= len(name_ru) <= 80:
            return json_err("bad_service_name")
        if price is None:
            return json_err("bad_price")
        if currency != "RUB":
            return json_err("bad_currency")

        service_id = await db.add_service(name_ru, price, currency)
        if service_id is None:
            return json_err("duplicate_service")
        return {"ok": True, "service_id": service_id}

    @app.put("/api/admin/services/{service_id}")
    async def api_admin_update_service(service_id: int, request: Request, sess=Depends(require_admin)):
        body = await _json_body(request)
        fields = {}
        if "name_ru" in body:
            name_ru = " ".join((body.get("name_ru") or "").split())
            if not 2 <= len(name_ru) <= 80:
                return json_err("bad_service_name")
            fields["name"] = name_ru
            fields["name_key"] = name_ru.casefold()
            fields["name_uz"] = name_ru
            fields["name_ru"] = name_ru
        if "price" in body and body["price"] is not None:
            price = parse_price(body["price"])
            if price is None:
                return json_err("bad_price")
            fields["price"] = price
        if "currency" in body and body["currency"]:
            if body["currency"] != "RUB":
                return json_err("bad_currency")
            fields["currency"] = body["currency"]

        if not await db.update_service(service_id, **fields):
            return json_err("edit_failed")
        return {"ok": True}

    @app.delete("/api/admin/services/{service_id}")
    async def api_admin_delete_service(service_id: int, sess=Depends(require_admin)):
        if not await db.deactivate_service(service_id):
            return json_err("not_found", status=404)
        return {"ok": True}

    def _validate_custom_items(raw_items) -> list | None:
        if not isinstance(raw_items, list):
            return None
        validated = []
        for it in raw_items:
            name = " ".join((it.get("name") or "").split())
            price = parse_price(it.get("price"))
            cur = it.get("currency", "RUB")
            sid = int(it["service_id"]) if it.get("service_id") else None
            if not 2 <= len(name) <= 80 or price is None or cur != "RUB":
                return None
            validated.append({"service_id": sid, "name": name, "price": price, "currency": cur})
        return validated

    @app.post("/api/admin/orders/parse-custom")
    async def api_admin_parse_custom(request: Request, sess=Depends(require_admin)):
        body = await _json_body(request)
        parsed = parse_custom_services(body.get("text") or "", allow_unpriced=True)
        if not parsed:
            return json_err("bad_custom_services")
        return {"ok": True, "items": parsed}

    @app.get("/api/admin/taxi-parks")
    async def api_admin_list_taxi_parks(sess=Depends(require_admin)):
        return {"ok": True, "taxi_parks": await db.list_taxi_parks()}

    @app.post("/api/admin/taxi-parks")
    async def api_admin_add_taxi_park(request: Request, sess=Depends(require_admin)):
        body = await _json_body(request)
        name = " ".join((body.get("name") or "").split())
        if not 2 <= len(name) <= 80:
            return json_err("bad_taxi_park_name")
        park_id = await db.add_taxi_park(name)
        if park_id is None:
            return json_err("duplicate_taxi_park")
        return {"ok": True, "taxi_park": await db.get_taxi_park(park_id)}

    @app.delete("/api/admin/taxi-parks/{park_id}")
    async def api_admin_delete_taxi_park(park_id: int, sess=Depends(require_admin)):
        if not await db.deactivate_taxi_park(park_id):
            return json_err("not_found", status=404)
        return {"ok": True}

    @app.get("/api/admin/debtors")
    async def api_admin_debtors(park_id: int | None = None, sess=Depends(require_admin)):
        return {"ok": True, "report": await db.debtor_report(park_id)}

    @app.post("/api/admin/debtors/photo")
    async def api_admin_debtor_photo(
        debtor_id: int = Form(...),
        order_id: int = Form(...),
        car_plate: str = Form(...),
        services: str = Form(...),
        photo: UploadFile = File(...),
        sess=Depends(require_admin),
    ):
        debtor = await db.get_debtor(debtor_id)
        if not debtor:
            return json_err("not_found", status=404)
        if not photo.content_type or not photo.content_type.startswith("image/"):
            return json_err("photo_required")
        photo_bytes = await photo.read()
        if len(photo_bytes) > 8 * 1024 * 1024:
            return json_err("photo_too_large")
        caption = (
            "🚗 Новый таксопарк-долг\n"
            f"ФИО: {debtor['full_name']}\n"
            f"Телефон: +{debtor['phone']}\n"
            f"Таксопарк: {debtor['taxi_park_name']}\n"
            f"Номер машины: {car_plate}\n"
            f"Услуги: {services}\n"
            f"Заказ №{order_id}"
        )
        results = []
        for chat_id in cfg.telegram_chat_ids:
            result = await _telegram_send_photo(
                chat_id,
                photo_bytes,
                "debtor.jpg",
                caption,
            )
            results.append(result)
        telegram_file_id = ""
        for result in results:
            if result.get("ok"):
                photo_data = result.get("result", {}).get("photo", [])
                if photo_data:
                    telegram_file_id = photo_data[-1].get("file_id", "")
                break
        if telegram_file_id:
            await db.set_debtor_photo_file_id(debtor_id, telegram_file_id)
        if not any(result.get("ok") for result in results):
            return json_err("telegram_send_failed", status=502)
        return {"ok": True}

    @app.post("/api/admin/orders")
    async def api_admin_create_order(request: Request, sess=Depends(require_admin)):
        body = await _json_body(request)
        plate = " ".join((body.get("car_plate") or "").split()).upper()
        if not 3 <= len(normalize_plate_key(plate)) <= 30 or len(plate) > 50:
            return json_err("bad_plate")

        service_ids = [int(x) for x in (body.get("service_ids") or [])]
        custom_items = _validate_custom_items(body.get("custom_services") or [])
        if custom_items is None:
            return json_err("bad_custom_services")
        if not service_ids and not custom_items:
            return json_err("no_services")

        payment_type = body.get("payment_type", "cash")
        taxi_park_id = None
        debtor_id = None
        if payment_type == "debt":
            taxi_park_id = int(body.get("taxi_park_id") or 0)
            if not await db.get_taxi_park(taxi_park_id):
                return json_err("taxi_park_required")
            full_name = " ".join((body.get("debtor_full_name") or "").split())
            raw_phone = (body.get("debtor_phone") or "").strip()
            phone = normalize_phone(raw_phone)
            if not 3 <= len(full_name) <= 100:
                return json_err("bad_debt_name")
            if phone is None:
                return json_err("bad_phone")
            debtor_id = await db.add_debtor(taxi_park_id, full_name, phone)
        elif payment_type not in ("cash", "debt"):
            return json_err("invalid_payment_type")

        order = await db.create_car_order(
            plate,
            service_ids,
            custom_items,
            payment_type=payment_type,
            taxi_park_id=taxi_park_id,
            debtor_id=debtor_id,
        )
        if not order:
            return json_err("create_failed")
        return {"ok": True, "order": order, "debtor_id": debtor_id}

    @app.post("/api/admin/orders/{order_id}/assign")
    async def api_admin_assign_order(order_id: int, request: Request, sess=Depends(require_admin)):
        body = await _json_body(request)
        worker_id = int(body.get("worker_id") or 0)
        item_ids = [int(x) for x in (body.get("item_ids") or [])]
        if not worker_id or not item_ids:
            return json_err("missing_fields")
        if not await db.get_worker(worker_id):
            return json_err("worker_not_found", status=404)

        assigned = await db.assign_order_items_to_worker(order_id, worker_id, item_ids)
        if not assigned:
            return json_err("assign_failed")
        return {"ok": True, "assigned": assigned}

    @app.post("/api/admin/order-items/{item_id}/confirm-done")
    async def api_admin_confirm_item_done(item_id: int, sess=Depends(require_admin)):
        item = await db.confirm_order_item_done(item_id)
        if not item:
            return json_err("not_found", status=404)
        return {"ok": True, "item": item}

    @app.put("/api/admin/orders/{order_id}/plate")
    async def api_admin_update_order_plate(order_id: int, request: Request, sess=Depends(require_admin)):
        body = await _json_body(request)
        plate = " ".join((body.get("car_plate") or "").split()).upper()
        if not 3 <= len(normalize_plate_key(plate)) <= 30 or len(plate) > 50:
            return json_err("bad_plate")
        if not await db.update_order_plate(order_id, plate):
            return json_err("not_found", status=404)
        return {"ok": True}

    @app.post("/api/admin/orders/{order_id}/items")
    async def api_admin_add_items_to_order(order_id: int, request: Request, sess=Depends(require_admin)):
        body = await _json_body(request)
        service_ids = [int(x) for x in (body.get("service_ids") or [])]
        custom_items = _validate_custom_items(body.get("custom_services") or [])
        if custom_items is None:
            return json_err("bad_custom_services")
        if not service_ids and not custom_items:
            return json_err("no_services")
        added = await db.add_items_to_order(order_id, service_ids, custom_items)
        if not added:
            return json_err("not_found", status=404)
        return {"ok": True, "added": added}

    @app.delete("/api/admin/orders/{order_id}")
    async def api_admin_delete_order(order_id: int, sess=Depends(require_admin)):
        if not await db.delete_order(order_id):
            return json_err("not_found", status=404)
        return {"ok": True}

    @app.put("/api/admin/orders/{order_id}/items/{item_id}/price")
    async def api_admin_update_item_price(order_id: int, item_id: int, request: Request, sess=Depends(require_admin)):
        body = await _json_body(request)
        price = parse_price(body.get("price"))
        currency = body.get("currency", "RUB")
        if price is None or currency != "RUB":
            return json_err("bad_price")
        if not await db.update_order_item_price(item_id, order_id, price, currency):
            return json_err("not_found", status=404)
        return {"ok": True}

    @app.delete("/api/admin/orders/{order_id}/items/{item_id}")
    async def api_admin_delete_order_item(order_id: int, item_id: int, sess=Depends(require_admin)):
        res = await db.delete_order_item(item_id, order_id)
        if res == "last":
            return json_err("cannot_delete_last_item")
        if res != "ok":
            return json_err("not_found", status=404)
        return {"ok": True}

    @app.get("/api/admin/videos/{filename}")
    async def api_get_video(filename: str, sess=Depends(require_admin)):
        res = await db.read_video(filename)
        if not res:
            raise HTTPException(status_code=404, detail="not_found")
        data, content_type = res
        return Response(content=data, media_type=content_type)

    # ============ Worker API ============
    @app.get("/api/worker/dashboard")
    async def api_worker_dashboard(sess=Depends(require_worker)):
        await db.maybe_run_periodic_cleanup(cfg.tz)
        wid = sess["worker_id"]

        at_work = await db.is_worker_at_work(wid, cfg.tz)
        assigned_items = await db.list_worker_assigned_items(wid)

        now_local = datetime.now(cfg.tz)
        m_start = now_local.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        m_end = (m_start + timedelta(days=32)).replace(day=1)
        fmt = "%Y-%m-%d %H:%M:%S"
        month_stats = await db.worker_month_stats(
            wid,
            m_start.astimezone(timezone.utc).strftime(fmt),
            m_end.astimezone(timezone.utc).strftime(fmt),
            cfg.tz,
        )

        return {
            "ok": True,
            "at_work": at_work,
            "assigned_items": assigned_items,
            "month_stats": month_stats,
        }

    async def _save_uploaded_video(video: UploadFile | None, prefix: str) -> str | None:
        if video is None:
            return None
        data = await video.read()
        if not data:
            return None
        max_bytes = 4_200_000 if cfg.is_vercel else 25 * 1024 * 1024
        if len(data) > max_bytes:
            raise HTTPException(status_code=413, detail="video_too_large")

        ext = ".webm"
        if video.filename and "." in video.filename:
            cand = "." + video.filename.rsplit(".", 1)[-1].lower()
            if cand in (".webm", ".mp4", ".mov", ".m4v"):
                ext = cand
        ctype = video.content_type or ("video/mp4" if ext in (".mp4", ".m4v", ".mov") else "video/webm")
        fname = f"{prefix}_{int(datetime.now(timezone.utc).timestamp())}_{secrets.token_hex(4)}{ext}"
        await db.save_video(fname, ctype, data)
        return fname

    @app.post("/api/worker/arrive")
    async def api_worker_arrive(video: UploadFile = File(None), sess=Depends(require_worker)):
        wid = sess["worker_id"]
        if await db.is_worker_at_work(wid, cfg.tz):
            return json_err("already_checked_in")

        video_file = await _save_uploaded_video(video, f"arr_{wid}")
        if not video_file:
            return json_err("video_required")

        arrived_utc = await db.record_worker_arrival(wid, video_file=video_file)
        return {"ok": True, "arrived_at": utc_to_local_str(arrived_utc, cfg.tz)}

    @app.post("/api/worker/leave")
    async def api_worker_leave(video: UploadFile = File(None), sess=Depends(require_worker)):
        wid = sess["worker_id"]
        if not await db.is_worker_at_work(wid, cfg.tz):
            return json_err("must_check_in")

        video_file = await _save_uploaded_video(video, f"left_{wid}")
        if not video_file:
            return json_err("video_required")

        info = await db.record_worker_leave(wid, video_file=video_file)
        return {
            "ok": True,
            "left_at": utc_to_local_str(info["left_at"], cfg.tz),
            "arrived_at": utc_to_local_str(info["arrived_at"], cfg.tz),
            "duration_sec": info["duration_sec"],
            "done_count": info["done_count"],
            "active_count": info["active_count"],
        }

    @app.post("/api/worker/items/{item_id}/report-done")
    async def api_worker_report_done(item_id: int, sess=Depends(require_worker)):
        wid = sess["worker_id"]
        item = await db.mark_item_worker_reported_done(item_id, wid)
        if not item:
            return json_err("not_found", status=404)
        if item.get("already_reported"):
            return json_err("already_reported")
        return {"ok": True, "item": item}

    # ============ Static Frontend (lokal va fallback uchun) ============
    if os.path.isdir(STATIC_DIR):
        app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    @app.get("/")
    async def index_page():
        return FileResponse(os.path.join(PUBLIC_DIR, "index.html"))

    @app.get("/favicon.ico")
    async def favicon():
        logo = os.path.join(STATIC_DIR, "logo.jpg")
        if os.path.isfile(logo):
            return FileResponse(logo, media_type="image/jpeg")
        return Response(status_code=204)

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    setup_logging()
    cfg = app.state.config
    logging.info("Sayt ishga tushmoqda: http://%s:%s", cfg.host, cfg.port)
    uvicorn.run(app, host=cfg.host, port=cfg.port)
