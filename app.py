import asyncio
import hmac
import json
import logging
import os
import secrets
import sys
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit

import httpx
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
        proxy_client = None
        if cfg.is_vercel and cfg.contabo_api_url:
            proxy_client = httpx.AsyncClient(timeout=httpx.Timeout(30.0, connect=5.0))
            app_inst.state.contabo_client = proxy_client
        if not (
            cfg.is_vercel
            and (not cfg.database_url or cfg.contabo_api_url)
        ):
            await db.connect()
            seeded = await db.seed_default_services()
            if seeded:
                logging.info("Standart xizmatlar qo'shildi: %s", seeded)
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
            if proxy_client:
                await proxy_client.aclose()

    app = FastAPI(title="Эконом Автосервис", lifespan=lifespan)
    app.state.config = cfg
    app.state.db = db

    @app.middleware("http")
    async def proxy_api_to_contabo(request: Request, call_next):
        if not cfg.is_vercel or not (
            request.url.path == "/api" or request.url.path.startswith("/api/")
        ):
            return await call_next(request)

        try:
            upstream_url = urlsplit(cfg.contabo_api_url)
            valid_upstream_url = (
                upstream_url.scheme == "https"
                and bool(upstream_url.hostname)
                and not upstream_url.username
                and not upstream_url.password
                and not upstream_url.query
                and not upstream_url.fragment
            )
        except ValueError:
            valid_upstream_url = False
        if not valid_upstream_url:
            return JSONResponse(
                {"ok": False, "error": "contabo_api_not_configured"},
                status_code=503,
            )

        excluded_headers = {
            "connection",
            "content-encoding",
            "content-length",
            "accept-encoding",
            "host",
            "keep-alive",
            "proxy-authenticate",
            "proxy-authorization",
            "te",
            "trailer",
            "transfer-encoding",
            "upgrade",
        }
        request_headers = [
            (key.decode("latin-1"), value.decode("latin-1"))
            for key, value in request.scope["headers"]
            if key.decode("latin-1").lower() not in excluded_headers
        ]
        request_headers.append(("Accept-Encoding", "identity"))
        target_url = f"{cfg.contabo_api_url}{request.url.path}"
        if request.url.query:
            target_url = f"{target_url}?{request.url.query}"

        try:
            upstream = await request.app.state.contabo_client.request(
                request.method,
                target_url,
                content=await request.body(),
                headers=request_headers,
            )
        except httpx.RequestError:
            logging.exception("Contabo API so'roviga ulanib bo'lmadi")
            return JSONResponse(
                {"ok": False, "error": "contabo_api_unavailable"},
                status_code=502,
            )

        response = Response(content=upstream.content, status_code=upstream.status_code)
        response.raw_headers = [
            (key.lower().encode("latin-1"), value.encode("latin-1"))
            for key, value in upstream.headers.multi_items()
            if key.lower() not in excluded_headers
        ]
        return response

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
            secure=cfg.is_vercel or cfg.cookie_secure,
            max_age=86400 * 14,
            path="/",
        )

    # ============ Health & Cron ============
    @app.get("/api/health")
    async def api_health():
        return {
            "ok": True,
            "mode": "postgres" if cfg.database_url else ("needs_postgres_on_vercel" if cfg.is_vercel else "sqlite"),
            "vercel": cfg.is_vercel,
        }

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
            "expenses": await db.list_expenses(),
            "workers": workers,
            "services": services,
            "taxi_parks": taxi_parks,
            "debt_report": debt_report,
            "queue": queue,
            "repairing": repairing,
            "attendance": attendance,
        }

    @app.post("/api/admin/expenses")
    async def api_admin_add_expense(request: Request, sess=Depends(require_admin)):
        body = await _json_body(request)
        raw_name = body.get("name")
        name = " ".join(raw_name.split()) if isinstance(raw_name, str) else ""
        amount = parse_price(body.get("amount"))
        if not 2 <= len(name) <= 100:
            return json_err("bad_expense_name")
        if amount is None or amount <= 0:
            return json_err("bad_expense_amount")
        expense_id = await db.add_expense(name, amount)
        return {"ok": True, "expense_id": expense_id}

    @app.put("/api/admin/expenses/{expense_id}")
    async def api_admin_update_expense(expense_id: int, request: Request, sess=Depends(require_admin)):
        body = await _json_body(request)
        raw_name = body.get("name")
        name = " ".join(raw_name.split()) if isinstance(raw_name, str) else ""
        amount = parse_price(body.get("amount"))
        if not 2 <= len(name) <= 100:
            return json_err("bad_expense_name")
        if amount is None or amount <= 0:
            return json_err("bad_expense_amount")
        if not await db.update_expense(expense_id, name, amount):
            return json_err("not_found", status=404)
        return {"ok": True}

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
            cur = it.get("currency", "RUB")
            sid = int(it["service_id"]) if it.get("service_id") else None
            if not 2 <= len(name) <= 80 or cur != "RUB":
                return None
            validated.append({"service_id": sid, "name": name, "price": None, "currency": cur})
        return validated

    @app.post("/api/admin/orders/parse-custom")
    async def api_admin_parse_custom(request: Request, sess=Depends(require_admin)):
        body = await _json_body(request)
        parsed = parse_custom_services(body.get("text") or "", allow_unpriced=True)
        if not parsed or any(item["price"] is not None for item in parsed):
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

    @app.get("/api/admin/debtors/{debtor_id}")
    async def api_admin_debtor_details(debtor_id: int, sess=Depends(require_admin)):
        debtor = await db.get_debtor_details(debtor_id)
        if not debtor:
            return json_err("not_found", status=404)
        return {"ok": True, "debtor": debtor}

    @app.get("/api/admin/debtors/{debtor_id}/photo")
    async def api_admin_debtor_photo(debtor_id: int, sess=Depends(require_admin)):
        photo = await db.get_debtor_photo(debtor_id)
        if not photo:
            raise HTTPException(status_code=404, detail="not_found")
        return Response(
            content=photo["photo_data"],
            media_type=photo["photo_content_type"],
            headers={
                "Cache-Control": "private, no-store",
                "X-Content-Type-Options": "nosniff",
            },
        )

    @app.post("/api/admin/debtors/{debtor_id}/payments")
    async def api_admin_pay_debtor(debtor_id: int, request: Request, sess=Depends(require_admin)):
        body = await _json_body(request)
        if body.get("all") is True:
            amount = None
        else:
            amount = body.get("amount")
            if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
                return json_err("invalid_payment_amount")

        result = await db.apply_debtor_payment(debtor_id, amount)
        if result.get("error") == "not_found":
            return json_err("not_found", status=404)
        if result.get("error") == "no_open_debt":
            return json_err("no_open_debt", status=409)
        if result.get("error") == "amount_exceeds_balance":
            return json_err("amount_exceeds_balance", status=409)
        if result.get("error"):
            return json_err("invalid_payment_amount")
        return {"ok": True, **result}

    @app.post("/api/admin/orders/debt")
    async def api_admin_create_debt_order(
        payload: str = Form(...),
        photo: UploadFile = File(...),
        sess=Depends(require_admin),
    ):
        try:
            body = json.loads(payload)
        except json.JSONDecodeError:
            return json_err("invalid_json")
        if not isinstance(body, dict):
            return json_err("invalid_json")

        plate = " ".join((body.get("car_plate") or "").split()).upper()
        if not 3 <= len(normalize_plate_key(plate)) <= 30 or len(plate) > 50:
            return json_err("bad_plate")
        owner_phone_raw = (body.get("owner_phone") or "").strip()
        owner_phone = normalize_phone(owner_phone_raw) if owner_phone_raw else None
        if owner_phone_raw and owner_phone is None:
            return json_err("bad_phone")
        try:
            service_ids = [int(value) for value in (body.get("service_ids") or [])]
            custom_items = _validate_custom_items(body.get("custom_services") or [])
            park_id = int(body.get("taxi_park_id") or 0)
        except (TypeError, ValueError, AttributeError):
            return json_err("bad_custom_services")
        if custom_items is None:
            return json_err("bad_custom_services")
        if not service_ids and not custom_items:
            return json_err("no_services")

        park = await db.get_taxi_park(park_id)
        if not park:
            return json_err("taxi_park_required")
        full_name = " ".join((body.get("debtor_full_name") or "").split())
        phone = normalize_phone((body.get("debtor_phone") or "").strip())
        if not 3 <= len(full_name) <= 100:
            return json_err("bad_debt_name")
        if phone is None:
            return json_err("bad_phone")
        photo_content_type = (photo.content_type or "").split(";", 1)[0].strip().lower()
        if photo_content_type not in {"image/jpeg", "image/png", "image/webp", "image/gif"}:
            return json_err("photo_required")

        photo_bytes = await photo.read(8 * 1024 * 1024 + 1)
        if not photo_bytes:
            return json_err("photo_required")
        if len(photo_bytes) > 8 * 1024 * 1024:
            return json_err("photo_too_large", status=413)
        image_signatures = {
            "image/jpeg": photo_bytes.startswith(b"\xff\xd8\xff"),
            "image/png": photo_bytes.startswith(b"\x89PNG\r\n\x1a\n"),
            "image/webp": photo_bytes.startswith(b"RIFF") and photo_bytes[8:12] == b"WEBP",
            "image/gif": photo_bytes.startswith((b"GIF87a", b"GIF89a")),
        }
        if not image_signatures[photo_content_type]:
            return json_err("photo_required")

        for service_id in service_ids:
            service = await db.get_service(service_id)
            if not service:
                return json_err("not_found", status=404)
        for item in custom_items:
            if item.get("service_id"):
                service = await db.get_service(item["service_id"])
                if not service:
                    return json_err("not_found", status=404)
        debtor_id = await db.add_debtor(
            park_id,
            full_name,
            phone,
            photo_bytes,
            photo_content_type,
        )
        order = await db.create_car_order(
            plate,
            service_ids,
            custom_items,
            payment_type="debt",
            taxi_park_id=park_id,
            debtor_id=debtor_id,
            owner_phone=owner_phone,
        )
        if not order:
            return json_err("create_failed")
        return {"ok": True, "order": order}

    @app.post("/api/admin/orders")
    async def api_admin_create_order(request: Request, sess=Depends(require_admin)):
        body = await _json_body(request)
        plate = " ".join((body.get("car_plate") or "").split()).upper()
        if not 3 <= len(normalize_plate_key(plate)) <= 30 or len(plate) > 50:
            return json_err("bad_plate")

        try:
            service_ids = [int(x) for x in (body.get("service_ids") or [])]
            custom_items = _validate_custom_items(body.get("custom_services") or [])
        except (TypeError, ValueError, AttributeError):
            return json_err("bad_custom_services")
        if custom_items is None:
            return json_err("bad_custom_services")
        if not service_ids and not custom_items:
            return json_err("no_services")

        payment_type = body.get("payment_type", "cash")
        if payment_type == "debt":
            return json_err("photo_required")
        if payment_type != "cash":
            return json_err("invalid_payment_type")

        owner_phone_raw = (body.get("owner_phone") or "").strip()
        owner_phone = normalize_phone(owner_phone_raw) if owner_phone_raw else None
        if owner_phone_raw and owner_phone is None:
            return json_err("bad_phone")

        order = await db.create_car_order(plate, service_ids, custom_items, owner_phone=owner_phone)
        if not order:
            return json_err("create_failed")
        return {"ok": True, "order": order}

    @app.post("/api/admin/orders/{order_id}/assign")
    async def api_admin_assign_order(order_id: int, request: Request, sess=Depends(require_admin)):
        body = await _json_body(request)
        worker_id = int(body.get("worker_id") or 0)
        item_ids = [int(x) for x in (body.get("item_ids") or [])]
        if not worker_id or not item_ids:
            return json_err("missing_fields")
        if not await db.get_worker(worker_id):
            return json_err("worker_not_found", status=404)
        if not await db.is_worker_at_work(worker_id, cfg.tz):
            return json_err("worker_not_at_work")

        assigned = await db.assign_order_items_to_worker(order_id, worker_id, item_ids)
        if not assigned:
            return json_err("assign_failed")
        return {"ok": True, "assigned": assigned}

    @app.post("/api/admin/order-items/{item_id}/confirm-done")
    async def api_admin_confirm_item_done(item_id: int, request: Request, sess=Depends(require_admin)):
        body = await _json_body(request)
        price = parse_price(body.get("price"))
        if price is None:
            return json_err("bad_price")
        item = await db.confirm_order_item_done(item_id, price)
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
    async def api_worker_report_done(item_id: int, request: Request, sess=Depends(require_worker)):
        body = await _json_body(request)
        price = parse_price(body.get("price"))
        if price is None:
            return json_err("bad_price")
        wid = sess["worker_id"]
        item = await db.mark_item_worker_reported_done(item_id, wid, price)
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
