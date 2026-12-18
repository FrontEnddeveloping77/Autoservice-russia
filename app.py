import asyncio
import hmac
import logging
import os
import secrets
import sys
from datetime import datetime, timedelta, timezone

from aiohttp import web

from auth import create_session_token, verify_session_token
from config import Config, load_config
from db import Database
from utils import (
    PRESET_PRICES,
    normalize_phone,
    normalize_plate_key,
    parse_custom_services,
    parse_price,
    utc_to_local_str,
)

COOKIE_NAME = "ekonom_session"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")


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


def json_err(message: str, status: int = 400) -> web.Response:
    return web.json_response({"ok": False, "error": message}, status=status)


async def get_session(request: web.Request):
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        return None
    config: Config = request.app["config"]
    db: Database = request.app["db"]
    data = verify_session_token(token, config.session_secret)
    if not data:
        return None
    role = data.get("role")
    if role == "admin":
        return {"role": "admin", "login": config.admin_login, "full_name": "Администратор"}
    if role == "worker":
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


async def require_admin(request: web.Request):
    sess = await get_session(request)
    if not sess:
        raise web.HTTPUnauthorized(text='{"ok":false,"error":"auth_required"}', content_type="application/json")
    if sess["role"] != "admin":
        raise web.HTTPForbidden(text='{"ok":false,"error":"admin_only"}', content_type="application/json")
    return sess


async def require_worker(request: web.Request):
    sess = await get_session(request)
    if not sess:
        raise web.HTTPUnauthorized(text='{"ok":false,"error":"auth_required"}', content_type="application/json")
    if sess["role"] != "worker":
        raise web.HTTPForbidden(text='{"ok":false,"error":"worker_only"}', content_type="application/json")
    return sess


# ============ Auth API ============
async def api_login(request: web.Request) -> web.Response:
    config: Config = request.app["config"]
    db: Database = request.app["db"]
    try:
        body = await request.json()
    except Exception:
        return json_err("invalid_json")

    login = (body.get("login") or "").strip()
    password = body.get("password") or ""
    if not login or not password:
        return json_err("login_password_required")

    if hmac.compare_digest(login.casefold(), config.admin_login.casefold()) and hmac.compare_digest(
        password, config.admin_password
    ):
        token = create_session_token({"role": "admin"}, config.session_secret)
        resp = web.json_response({"ok": True, "user": {"role": "admin", "login": config.admin_login}})
        resp.set_cookie(COOKIE_NAME, token, httponly=True, samesite="Lax", max_age=86400 * 14, path="/")
        return resp

    worker = await db.authenticate_worker(login, password)
    if not worker:
        return json_err("invalid_credentials", status=401)

    token = create_session_token({"role": "worker", "worker_id": worker["id"]}, config.session_secret)
    resp = web.json_response({
        "ok": True,
        "user": {
            "role": "worker",
            "worker_id": worker["id"],
            "full_name": worker["full_name"],
            "specialty": worker["specialty"],
            "login": worker["login"],
        },
    })
    resp.set_cookie(COOKIE_NAME, token, httponly=True, samesite="Lax", max_age=86400 * 14, path="/")
    return resp


async def api_logout(request: web.Request) -> web.Response:
    resp = web.json_response({"ok": True})
    resp.del_cookie(COOKIE_NAME, path="/")
    return resp


async def api_me(request: web.Request) -> web.Response:
    sess = await get_session(request)
    if not sess:
        return web.json_response({"ok": True, "user": None, "preset_prices": list(PRESET_PRICES)})
    return web.json_response({"ok": True, "user": sess, "preset_prices": list(PRESET_PRICES)})


# ============ Admin API ============
async def api_admin_dashboard(request: web.Request) -> web.Response:
    await require_admin(request)
    config: Config = request.app["config"]
    db: Database = request.app["db"]

    now_local = datetime.now(config.tz)
    fmt = "%Y-%m-%d %H:%M:%S"
    today_start = now_local.replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)
    month_start = now_local.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    month_end = (month_start + timedelta(days=32)).replace(day=1)

    rep_today = await db.report(
        today_start.astimezone(timezone.utc).strftime(fmt),
        today_end.astimezone(timezone.utc).strftime(fmt),
        tz=config.tz,
    )
    rep_month = await db.report(
        month_start.astimezone(timezone.utc).strftime(fmt),
        month_end.astimezone(timezone.utc).strftime(fmt),
        tz=config.tz,
    )
    rep_all = await db.report("1970-01-01 00:00:00", "2999-12-31 23:59:59", tz=config.tz)

    workers = await db.list_workers(tz=config.tz)
    services = await db.list_services()
    queue = await db.list_queued_cars()
    repairing = await db.list_repairing_orders_with_items()
    attendance = await db.list_today_attendance_events(config.tz)
    for ev in attendance:
        ev["event_time_local"] = utc_to_local_str(ev["event_at"], config.tz)

    return web.json_response({
        "ok": True,
        "today_label": now_local.strftime("%d.%m.%Y"),
        "month_label": now_local.strftime("%m.%Y"),
        "reports": {"today": rep_today, "month": rep_month, "all": rep_all},
        "workers": workers,
        "services": services,
        "queue": queue,
        "repairing": repairing,
        "attendance": attendance,
    })


async def api_admin_add_worker(request: web.Request) -> web.Response:
    await require_admin(request)
    db: Database = request.app["db"]
    body = await request.json()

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
    return web.json_response({"ok": True, "worker_id": worker_id})


async def api_admin_update_worker(request: web.Request) -> web.Response:
    await require_admin(request)
    db: Database = request.app["db"]
    worker_id = int(request.match_info["id"])
    body = await request.json()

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
    return web.json_response({"ok": True})


async def api_admin_delete_worker(request: web.Request) -> web.Response:
    await require_admin(request)
    db: Database = request.app["db"]
    worker_id = int(request.match_info["id"])
    if not await db.deactivate_worker(worker_id):
        return json_err("not_found", status=404)
    return web.json_response({"ok": True})


async def api_admin_worker_stats(request: web.Request) -> web.Response:
    await require_admin(request)
    config: Config = request.app["config"]
    db: Database = request.app["db"]
    worker_id = int(request.match_info["id"])
    worker = await db.get_worker(worker_id)
    if not worker:
        return json_err("not_found", status=404)

    now_local = datetime.now(config.tz)
    start_local = now_local.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    end_local = (start_local + timedelta(days=32)).replace(day=1)
    fmt = "%Y-%m-%d %H:%M:%S"
    stats = await db.worker_month_stats(
        worker_id,
        start_local.astimezone(timezone.utc).strftime(fmt),
        end_local.astimezone(timezone.utc).strftime(fmt),
        config.tz,
    )
    return web.json_response({
        "ok": True,
        "month": now_local.strftime("%m.%Y"),
        "worker": {
            "id": worker["id"],
            "full_name": worker["full_name"],
            "specialty": worker["specialty"],
        },
        "stats": stats,
    })


async def api_admin_add_service(request: web.Request) -> web.Response:
    await require_admin(request)
    db: Database = request.app["db"]
    body = await request.json()
    name_uz = " ".join((body.get("name_uz") or "").split())
    name_ru = " ".join((body.get("name_ru") or name_uz).split())
    price = parse_price(body.get("price"))
    currency = body.get("currency", "RUB")

    if not 2 <= len(name_uz) <= 80 or not 2 <= len(name_ru) <= 80:
        return json_err("bad_service_name")
    if price is None:
        return json_err("bad_price")
    if currency != "RUB":
        return json_err("bad_currency")

    service_id = await db.add_service(name_uz, name_ru, price, currency)
    if service_id is None:
        return json_err("duplicate_service")
    return web.json_response({"ok": True, "service_id": service_id})


async def api_admin_update_service(request: web.Request) -> web.Response:
    await require_admin(request)
    db: Database = request.app["db"]
    service_id = int(request.match_info["id"])
    body = await request.json()
    fields = {}
    if "name_uz" in body and body["name_uz"]:
        name_uz = " ".join(body["name_uz"].split())
        if not 2 <= len(name_uz) <= 80:
            return json_err("bad_service_name")
        fields["name"] = name_uz
        fields["name_key"] = name_uz.casefold()
        fields["name_uz"] = name_uz
    if "name_ru" in body and body["name_ru"]:
        name_ru = " ".join(body["name_ru"].split())
        if not 2 <= len(name_ru) <= 80:
            return json_err("bad_service_name")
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
    return web.json_response({"ok": True})


async def api_admin_delete_service(request: web.Request) -> web.Response:
    await require_admin(request)
    db: Database = request.app["db"]
    service_id = int(request.match_info["id"])
    if not await db.deactivate_service(service_id):
        return json_err("not_found", status=404)
    return web.json_response({"ok": True})


def _validate_custom_items(raw_items) -> list | None:
    if not isinstance(raw_items, list):
        return None
    validated = []
    for it in raw_items:
        name = " ".join((it.get("name") or "").split())
        price = parse_price(it.get("price"))
        cur = it.get("currency", "RUB")
        if not 2 <= len(name) <= 80 or price is None or cur != "RUB":
            return None
        validated.append({"name": name, "price": price, "currency": cur})
    return validated


async def api_admin_parse_custom(request: web.Request) -> web.Response:
    await require_admin(request)
    body = await request.json()
    parsed = parse_custom_services(body.get("text") or "", allow_unpriced=True)
    if not parsed:
        return json_err("bad_custom_services")
    return web.json_response({"ok": True, "items": parsed})


async def api_admin_create_order(request: web.Request) -> web.Response:
    await require_admin(request)
    db: Database = request.app["db"]
    body = await request.json()

    plate = " ".join((body.get("car_plate") or "").split()).upper()
    if not 3 <= len(normalize_plate_key(plate)) <= 30 or len(plate) > 50:
        return json_err("bad_plate")

    service_ids = [int(x) for x in (body.get("service_ids") or [])]
    custom_items = _validate_custom_items(body.get("custom_services") or [])
    if custom_items is None:
        return json_err("bad_custom_services")
    if not service_ids and not custom_items:
        return json_err("no_services")

    order = await db.create_car_order(plate, service_ids, custom_items)
    if not order:
        return json_err("create_failed")
    return web.json_response({"ok": True, "order": order})


async def api_admin_assign_order(request: web.Request) -> web.Response:
    await require_admin(request)
    db: Database = request.app["db"]
    order_id = int(request.match_info["id"])
    body = await request.json()

    worker_id = int(body.get("worker_id") or 0)
    item_ids = [int(x) for x in (body.get("item_ids") or [])]
    if not worker_id or not item_ids:
        return json_err("missing_fields")
    if not await db.get_worker(worker_id):
        return json_err("worker_not_found", status=404)

    assigned = await db.assign_order_items_to_worker(order_id, worker_id, item_ids)
    if not assigned:
        return json_err("assign_failed")
    return web.json_response({"ok": True, "assigned": assigned})


async def api_admin_confirm_item_done(request: web.Request) -> web.Response:
    await require_admin(request)
    db: Database = request.app["db"]
    item_id = int(request.match_info["id"])
    item = await db.confirm_order_item_done(item_id)
    if not item:
        return json_err("not_found", status=404)
    return web.json_response({"ok": True, "item": item})


async def api_admin_update_order_plate(request: web.Request) -> web.Response:
    await require_admin(request)
    db: Database = request.app["db"]
    order_id = int(request.match_info["id"])
    body = await request.json()
    plate = " ".join((body.get("car_plate") or "").split()).upper()
    if not 3 <= len(normalize_plate_key(plate)) <= 30 or len(plate) > 50:
        return json_err("bad_plate")
    if not await db.update_order_plate(order_id, plate):
        return json_err("not_found", status=404)
    return web.json_response({"ok": True})


async def api_admin_add_items_to_order(request: web.Request) -> web.Response:
    await require_admin(request)
    db: Database = request.app["db"]
    order_id = int(request.match_info["id"])
    body = await request.json()
    service_ids = [int(x) for x in (body.get("service_ids") or [])]
    custom_items = _validate_custom_items(body.get("custom_services") or [])
    if custom_items is None:
        return json_err("bad_custom_services")
    if not service_ids and not custom_items:
        return json_err("no_services")
    added = await db.add_items_to_order(order_id, service_ids, custom_items)
    if not added:
        return json_err("not_found", status=404)
    return web.json_response({"ok": True, "added": added})


async def api_admin_delete_order(request: web.Request) -> web.Response:
    await require_admin(request)
    db: Database = request.app["db"]
    order_id = int(request.match_info["id"])
    if not await db.delete_order(order_id):
        return json_err("not_found", status=404)
    return web.json_response({"ok": True})


async def api_admin_update_item_price(request: web.Request) -> web.Response:
    await require_admin(request)
    db: Database = request.app["db"]
    order_id = int(request.match_info["order_id"])
    item_id = int(request.match_info["item_id"])
    body = await request.json()
    price = parse_price(body.get("price"))
    currency = body.get("currency", "RUB")
    if price is None or currency != "RUB":
        return json_err("bad_price")
    if not await db.update_order_item_price(item_id, order_id, price, currency):
        return json_err("not_found", status=404)
    return web.json_response({"ok": True})


async def api_admin_delete_order_item(request: web.Request) -> web.Response:
    await require_admin(request)
    db: Database = request.app["db"]
    order_id = int(request.match_info["order_id"])
    item_id = int(request.match_info["item_id"])
    res = await db.delete_order_item(item_id, order_id)
    if res == "last":
        return json_err("cannot_delete_last_item")
    if res != "ok":
        return json_err("not_found", status=404)
    return web.json_response({"ok": True})


# ============ Worker API ============
async def api_worker_dashboard(request: web.Request) -> web.Response:
    sess = await require_worker(request)
    config: Config = request.app["config"]
    db: Database = request.app["db"]
    wid = sess["worker_id"]

    at_work = await db.is_worker_at_work(wid, config.tz)
    assigned_items = await db.list_worker_assigned_items(wid)

    now_local = datetime.now(config.tz)
    m_start = now_local.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    m_end = (m_start + timedelta(days=32)).replace(day=1)
    fmt = "%Y-%m-%d %H:%M:%S"
    month_stats = await db.worker_month_stats(
        wid,
        m_start.astimezone(timezone.utc).strftime(fmt),
        m_end.astimezone(timezone.utc).strftime(fmt),
        config.tz,
    )

    return web.json_response({
        "ok": True,
        "at_work": at_work,
        "assigned_items": assigned_items,
        "month_stats": month_stats,
    })


async def _save_uploaded_video(request: web.Request, config: Config, prefix: str) -> str | None:
    if not request.content_type or "multipart/" not in request.content_type:
        return None
    reader = await request.multipart()
    field = await reader.next()
    while field is not None and field.name != "video":
        field = await reader.next()
    if field is None:
        return None

    ext = ".webm"
    if field.filename and "." in field.filename:
        cand = "." + field.filename.rsplit(".", 1)[-1].lower()
        if cand in (".webm", ".mp4", ".mov", ".m4v"):
            ext = cand

    fname = f"{prefix}_{int(datetime.now(timezone.utc).timestamp())}_{secrets.token_hex(4)}{ext}"
    os.makedirs(config.upload_dir, exist_ok=True)
    fpath = os.path.join(config.upload_dir, fname)
    total = 0
    max_bytes = 25 * 1024 * 1024
    with open(fpath, "wb") as f:
        while True:
            chunk = await field.read_chunk(65536)
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                f.close()
                os.remove(fpath)
                raise web.HTTPRequestEntityTooLarge(text="video_too_large")
            f.write(chunk)
    if total == 0:
        os.remove(fpath)
        return None
    return fname


async def api_worker_arrive(request: web.Request) -> web.Response:
    sess = await require_worker(request)
    config: Config = request.app["config"]
    db: Database = request.app["db"]
    wid = sess["worker_id"]

    if await db.is_worker_at_work(wid, config.tz):
        return json_err("already_checked_in")

    video_file = await _save_uploaded_video(request, config, f"arr_{wid}")
    if not video_file:
        return json_err("video_required")

    arrived_utc = await db.record_worker_arrival(wid, video_file=video_file)
    return web.json_response({"ok": True, "arrived_at": utc_to_local_str(arrived_utc, config.tz)})


async def api_worker_leave(request: web.Request) -> web.Response:
    sess = await require_worker(request)
    config: Config = request.app["config"]
    db: Database = request.app["db"]
    wid = sess["worker_id"]

    if not await db.is_worker_at_work(wid, config.tz):
        return json_err("must_check_in")

    video_file = await _save_uploaded_video(request, config, f"left_{wid}")
    if not video_file:
        return json_err("video_required")

    info = await db.record_worker_leave(wid, video_file=video_file)
    return web.json_response({
        "ok": True,
        "left_at": utc_to_local_str(info["left_at"], config.tz),
        "arrived_at": utc_to_local_str(info["arrived_at"], config.tz),
        "duration_sec": info["duration_sec"],
        "done_count": info["done_count"],
        "active_count": info["active_count"],
    })


async def api_worker_report_done(request: web.Request) -> web.Response:
    sess = await require_worker(request)
    db: Database = request.app["db"]
    wid = sess["worker_id"]
    item_id = int(request.match_info["id"])

    item = await db.mark_item_worker_reported_done(item_id, wid)
    if not item:
        return json_err("not_found", status=404)
    if item.get("already_reported"):
        return json_err("already_reported")
    return web.json_response({"ok": True, "item": item})


async def api_get_video(request: web.Request) -> web.Response:
    await require_admin(request)
    config: Config = request.app["config"]
    fname = os.path.basename(request.match_info["filename"])
    fpath = os.path.join(config.upload_dir, fname)
    if not os.path.isfile(fpath):
        raise web.HTTPNotFound()
    return web.FileResponse(fpath)


async def index_page(request: web.Request) -> web.Response:
    return web.FileResponse(os.path.join(STATIC_DIR, "index.html"))


# ============ Fon vazifasi: tungi tozalash ============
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


async def create_app(config: Config | None = None) -> web.Application:
    config = config or load_config()
    if os.path.dirname(config.db_path):
        os.makedirs(os.path.dirname(config.db_path), exist_ok=True)
    os.makedirs(config.upload_dir, exist_ok=True)
    db = Database(config.db_path, config.upload_dir)
    await db.connect()
    cleaned = await db.cleanup_old_data(config.tz)
    logging.info("Baza ulandi (%s). Eski ma'lumotlar tozalandi: %s", config.db_path, cleaned)

    app = web.Application(client_max_size=30 * 1024 * 1024)
    app["config"] = config
    app["db"] = db

    app.router.add_get("/", index_page)
    app.router.add_static("/static", STATIC_DIR)

    app.router.add_post("/api/login", api_login)
    app.router.add_post("/api/logout", api_logout)
    app.router.add_get("/api/me", api_me)

    app.router.add_get("/api/admin/dashboard", api_admin_dashboard)
    app.router.add_post("/api/admin/workers", api_admin_add_worker)
    app.router.add_put("/api/admin/workers/{id}", api_admin_update_worker)
    app.router.add_delete("/api/admin/workers/{id}", api_admin_delete_worker)
    app.router.add_get("/api/admin/workers/{id}/stats", api_admin_worker_stats)

    app.router.add_post("/api/admin/services", api_admin_add_service)
    app.router.add_put("/api/admin/services/{id}", api_admin_update_service)
    app.router.add_delete("/api/admin/services/{id}", api_admin_delete_service)

    app.router.add_post("/api/admin/orders/parse-custom", api_admin_parse_custom)
    app.router.add_post("/api/admin/orders", api_admin_create_order)
    app.router.add_post("/api/admin/orders/{id}/assign", api_admin_assign_order)
    app.router.add_post("/api/admin/order-items/{id}/confirm-done", api_admin_confirm_item_done)
    app.router.add_put("/api/admin/orders/{id}/plate", api_admin_update_order_plate)
    app.router.add_post("/api/admin/orders/{id}/items", api_admin_add_items_to_order)
    app.router.add_delete("/api/admin/orders/{id}", api_admin_delete_order)
    app.router.add_put("/api/admin/orders/{order_id}/items/{item_id}/price", api_admin_update_item_price)
    app.router.add_delete("/api/admin/orders/{order_id}/items/{item_id}", api_admin_delete_order_item)
    app.router.add_get("/api/admin/videos/{filename}", api_get_video)

    app.router.add_get("/api/worker/dashboard", api_worker_dashboard)
    app.router.add_post("/api/worker/arrive", api_worker_arrive)
    app.router.add_post("/api/worker/leave", api_worker_leave)
    app.router.add_post("/api/worker/items/{id}/report-done", api_worker_report_done)

    async def start_bg(app_inst: web.Application):
        app_inst["cleanup_task"] = asyncio.create_task(nightly_cleanup_loop(db, config))

    async def stop_bg(app_inst: web.Application):
        task = app_inst.get("cleanup_task")
        if task:
            task.cancel()
        await db.close()

    app.on_startup.append(start_bg)
    app.on_cleanup.append(stop_bg)
    return app


if __name__ == "__main__":
    setup_logging()
    cfg = load_config()
    logging.info("Sayt ishga tushmoqda: http://%s:%s", cfg.host, cfg.port)
    web.run_app(create_app(cfg), host=cfg.host, port=cfg.port)
