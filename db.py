import asyncio
import os
import sqlite3
import time
from datetime import datetime, timedelta, timezone

import aiosqlite

try:
    import asyncpg
    PG_UNIQUE_EXC = (asyncpg.UniqueViolationError,)
except Exception:
    asyncpg = None
    PG_UNIQUE_EXC = ()

from auth import hash_password, verify_password


DEFAULT_SERVICES = (
    "Комплексная диагностика",
    "Компьютерная диагностика",
    "Диагностика двигателя",
    "Замена ГРМ",
    "Замена масла в двигателе",
    "Замена поршневой группы",
    "Промывка двигателя",
    "Промывка форсунок",
    "Ремонт блока цилиндра",
    "Ремонт головки блока цилиндра",
    "Ремонт бензинового двигателя",
    "Ремонт системы охлаждения двигателя",
    "Замена бензинового двигателя",
    "Замена форсунок",
    "Замена антифриза",
    "Замена бензонасоса",
    "Замена водяного насоса",
    "Замена прокладки клапанной крышки",
    "Замена ролика приводного ремня",
    "Замена свечей зажигания",
    "Замена термостата",
    "Замена топливного фильтра",
    "Чистка дроссельной заслонки",
    "Ремонт дизельного двигателя",
    "Диагностика подвески",
    "Замена опорного подшипника",
    "Замена опоры амортизатора",
    "Замена поворотного кулака",
    "Замена сайлентблоков",
    "Замена стоек стабилизатора",
    "Замена ступицы",
    "Ремонт подвески",
    "Сход-развал",
    "Диагностика выхлопной системы",
    "Замена выпускного коллектора",
    "Замена приёмной трубы глушителя",
    "Замена прокладки приёмной трубки",
    "Ремонт выхлопной системы",
    "Замена гофры глушителя",
    "Замена резонатора",
    "Замена глушителя",
    "Диагностика автокондиционера",
    "Заправка автокондиционера",
    "Замена радиатора",
    "Замена салонного фильтра",
    "Ремонт АКПП",
)


def _schema_sql(is_pg: bool) -> str:
    pk = "SERIAL PRIMARY KEY" if is_pg else "INTEGER PRIMARY KEY AUTOINCREMENT"
    blob_type = "BYTEA" if is_pg else "BLOB"
    return f"""
CREATE TABLE IF NOT EXISTS workers (
    id            {pk},
    full_name     TEXT NOT NULL,
    specialty     TEXT NOT NULL,
    phone         TEXT,
    login         TEXT NOT NULL,
    login_key     TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    is_active     INTEGER NOT NULL DEFAULT 1,
    created_at    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS services (
    id          {pk},
    name        TEXT NOT NULL,
    name_key    TEXT NOT NULL,
    name_uz     TEXT,
    name_ru     TEXT,
    price       INTEGER NOT NULL CHECK (price > 0),
    currency    TEXT NOT NULL CHECK (currency IN ('RUB', 'UZS')),
    is_active   INTEGER NOT NULL DEFAULT 1,
    created_at  TEXT NOT NULL,
    UNIQUE (name_key, currency)
);

CREATE TABLE IF NOT EXISTS orders (
    id          {pk},
    car_plate   TEXT NOT NULL,
    owner_phone TEXT,
    status      TEXT NOT NULL DEFAULT 'new'
                CHECK (status IN ('new', 'in_progress', 'done', 'cancelled')),
    created_at  TEXT NOT NULL,
    finished_at TEXT
);

CREATE TABLE IF NOT EXISTS order_items (
    id                   {pk},
    order_id             INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    service_id           INTEGER REFERENCES services(id),
    worker_id            INTEGER REFERENCES workers(id),
    service_name         TEXT NOT NULL,
    price                INTEGER NOT NULL CHECK (price > 0),
    price_confirmed      INTEGER NOT NULL DEFAULT 1,
    currency             TEXT NOT NULL CHECK (currency IN ('RUB', 'UZS')),
    status               TEXT NOT NULL DEFAULT 'in_progress'
                         CHECK (status IN ('in_progress', 'done')),
    worker_reported_done INTEGER NOT NULL DEFAULT 0,
    finished_at          TEXT
);

CREATE TABLE IF NOT EXISTS payments (
    id          {pk},
    order_id    INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    amount      INTEGER NOT NULL CHECK (amount > 0),
    currency    TEXT NOT NULL CHECK (currency IN ('RUB', 'UZS')),
    created_at  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS expenses (
    id         {pk},
    name       TEXT NOT NULL,
    amount     INTEGER NOT NULL CHECK (amount > 0),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS worker_shifts (
    id            {pk},
    worker_id     INTEGER NOT NULL REFERENCES workers(id) ON DELETE CASCADE,
    arrived_at    TEXT NOT NULL,
    left_at       TEXT,
    arrived_video TEXT,
    left_video    TEXT
);

CREATE TABLE IF NOT EXISTS daily_stats (
    stat_date   TEXT PRIMARY KEY,
    arrived     INTEGER NOT NULL DEFAULT 0,
    done        INTEGER NOT NULL DEFAULT 0,
    rub_total   INTEGER NOT NULL DEFAULT 0,
    uzs_total   INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS worker_daily_stats (
    worker_id      INTEGER NOT NULL REFERENCES workers(id) ON DELETE CASCADE,
    stat_date      TEXT NOT NULL,
    came           INTEGER NOT NULL DEFAULT 0,
    worked_seconds INTEGER NOT NULL DEFAULT 0,
    cars_done      INTEGER NOT NULL DEFAULT 0,
    rub_total      INTEGER NOT NULL DEFAULT 0,
    uzs_total      INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (worker_id, stat_date)
);

CREATE TABLE IF NOT EXISTS attendance_events (
    id           {pk},
    worker_id    INTEGER NOT NULL REFERENCES workers(id) ON DELETE CASCADE,
    event_type   TEXT NOT NULL CHECK (event_type IN ('arrived', 'left')),
    event_at     TEXT NOT NULL,
    duration_sec INTEGER,
    done_count   INTEGER,
    active_count INTEGER,
    video_file   TEXT
);

CREATE TABLE IF NOT EXISTS video_blobs (
    filename     TEXT PRIMARY KEY,
    content_type TEXT NOT NULL,
    data         {blob_type} NOT NULL,
    created_at   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS app_meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS taxi_parks (
    id         {pk},
    name       TEXT NOT NULL,
    name_key   TEXT NOT NULL UNIQUE,
    is_active  INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS debtors (
    id            {pk},
    taxi_park_id  INTEGER NOT NULL REFERENCES taxi_parks(id),
    full_name     TEXT NOT NULL,
    phone         TEXT NOT NULL,
    photo_data    {blob_type},
    photo_content_type TEXT,
    is_active     INTEGER NOT NULL DEFAULT 1,
    created_at    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS debts (
    id         {pk},
    order_id   INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    debtor_id  INTEGER NOT NULL REFERENCES debtors(id),
    taxi_park_id INTEGER NOT NULL REFERENCES taxi_parks(id),
    amount     INTEGER NOT NULL CHECK (amount > 0),
    paid_amount INTEGER NOT NULL DEFAULT 0,
    status     TEXT NOT NULL DEFAULT 'open'
               CHECK (status IN ('open', 'partial', 'paid')),
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_orders_created   ON orders(created_at);
CREATE INDEX IF NOT EXISTS idx_orders_finished  ON orders(finished_at);
CREATE INDEX IF NOT EXISTS idx_payments_created ON payments(created_at);
CREATE INDEX IF NOT EXISTS idx_worker_shifts_worker ON worker_shifts(worker_id, left_at);
CREATE INDEX IF NOT EXISTS idx_att_events_at ON attendance_events(event_at);
"""


def utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def _pg_sql(sql: str) -> str:
    out = []
    idx = 0
    in_quote = False
    for ch in sql:
        if ch == "'":
            in_quote = not in_quote
            out.append(ch)
        elif ch == "?" and not in_quote:
            idx += 1
            out.append(f"${idx}")
        else:
            out.append(ch)
    return "".join(out)


def _parse_pg_rowcount(status: str) -> int:
    if not status:
        return 0
    parts = status.rsplit(" ", 1)
    if len(parts) == 2 and parts[1].isdigit():
        return int(parts[1])
    return 0


class Database:
    def __init__(self, path: str, upload_dir: str, database_url: str = ""):
        self.path = path
        self.upload_dir = upload_dir
        self.database_url = (database_url or "").strip()
        self._is_pg = bool(self.database_url)
        self._conn = None
        self._pool = None
        self._pool_loop = None
        self._pg_schema_ready = False

    async def connect(self) -> None:
        if self._is_pg:
            await self._ensure_pg_pool()
            return
        db_dir = os.path.dirname(self.path)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)
        os.makedirs(self.upload_dir, exist_ok=True)
        self._conn = await aiosqlite.connect(self.path)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.execute("PRAGMA foreign_keys = ON")
        await self._conn.execute("PRAGMA journal_mode = WAL")
        await self._conn.executescript(_schema_sql(False))
        cur = await self._conn.execute("PRAGMA table_info(orders)")
        order_columns = {row[1] for row in await cur.fetchall()}
        await cur.close()
        if "payment_type" not in order_columns:
            await self._conn.execute(
                "ALTER TABLE orders ADD COLUMN payment_type TEXT NOT NULL DEFAULT 'cash'"
            )
        if "taxi_park_id" not in order_columns:
            await self._conn.execute("ALTER TABLE orders ADD COLUMN taxi_park_id INTEGER")
        if "debtor_id" not in order_columns:
            await self._conn.execute("ALTER TABLE orders ADD COLUMN debtor_id INTEGER")
        if "owner_phone" not in order_columns:
            await self._conn.execute("ALTER TABLE orders ADD COLUMN owner_phone TEXT")
        cur = await self._conn.execute("PRAGMA table_info(order_items)")
        item_columns = {row[1] for row in await cur.fetchall()}
        await cur.close()
        if "price_confirmed" not in item_columns:
            await self._conn.execute(
                "ALTER TABLE order_items ADD COLUMN price_confirmed INTEGER NOT NULL DEFAULT 1"
            )
        cur = await self._conn.execute("PRAGMA table_info(debtors)")
        debtor_columns = {row[1] for row in await cur.fetchall()}
        await cur.close()
        if "photo_data" not in debtor_columns:
            await self._conn.execute("ALTER TABLE debtors ADD COLUMN photo_data BLOB")
        if "photo_content_type" not in debtor_columns:
            await self._conn.execute("ALTER TABLE debtors ADD COLUMN photo_content_type TEXT")
        await self._conn.commit()

    async def _ensure_pg_pool(self):
        if asyncpg is None:
            raise RuntimeError("asyncpg kutubxonasi o'rnatilmagan")
        loop = asyncio.get_running_loop()
        if self._pool is not None and self._pool_loop is loop:
            return self._pool
        if self._pool is not None:
            try:
                await self._pool.close()
            except Exception:
                pass
            self._pool = None
        self._pool = await asyncpg.create_pool(
            dsn=self.database_url,
            min_size=1,
            max_size=5,
            statement_cache_size=0,
        )
        self._pool_loop = loop
        if not self._pg_schema_ready:
            schema = _schema_sql(True)
            async with self._pool.acquire() as conn:
                for stmt in (s.strip() for s in schema.split(";") if s.strip()):
                    await conn.execute(stmt)
                await conn.execute(
                    "ALTER TABLE orders ADD COLUMN IF NOT EXISTS payment_type TEXT NOT NULL DEFAULT 'cash'"
                )
                await conn.execute(
                    "ALTER TABLE orders ADD COLUMN IF NOT EXISTS taxi_park_id INTEGER"
                )
                await conn.execute(
                    "ALTER TABLE orders ADD COLUMN IF NOT EXISTS debtor_id INTEGER"
                )
                await conn.execute(
                    "ALTER TABLE orders ADD COLUMN IF NOT EXISTS owner_phone TEXT"
                )
                await conn.execute(
                    "ALTER TABLE order_items ADD COLUMN IF NOT EXISTS price_confirmed INTEGER NOT NULL DEFAULT 1"
                )
                await conn.execute(
                    "ALTER TABLE debtors ADD COLUMN IF NOT EXISTS photo_data BYTEA"
                )
                await conn.execute(
                    "ALTER TABLE debtors ADD COLUMN IF NOT EXISTS photo_content_type TEXT"
                )
            self._pg_schema_ready = True
        return self._pool

    async def ensure_ready(self) -> None:
        if self._is_pg:
            await self._ensure_pg_pool()
        elif self._conn is None:
            await self.connect()

    async def close(self) -> None:
        if self._is_pg and self._pool is not None:
            await self._pool.close()
            self._pool = None
            self._pool_loop = None
        elif self._conn is not None:
            await self._conn.close()
            self._conn = None

    async def _one(self, sql: str, params=()):
        await self.ensure_ready()
        if self._is_pg:
            async with self._pool.acquire() as conn:
                row = await conn.fetchrow(_pg_sql(sql), *params)
                return dict(row) if row else None
        cur = await self._conn.execute(sql, params)
        row = await cur.fetchone()
        await cur.close()
        return dict(row) if row else None

    async def _all(self, sql: str, params=()):
        await self.ensure_ready()
        if self._is_pg:
            async with self._pool.acquire() as conn:
                rows = await conn.fetch(_pg_sql(sql), *params)
                return [dict(r) for r in rows]
        cur = await self._conn.execute(sql, params)
        rows = await cur.fetchall()
        await cur.close()
        return [dict(r) for r in rows]

    async def _exec(self, sql: str, params=(), commit: bool = True) -> int:
        await self.ensure_ready()
        if self._is_pg:
            async with self._pool.acquire() as conn:
                status = await conn.execute(_pg_sql(sql), *params)
                return _parse_pg_rowcount(status)
        cur = await self._conn.execute(sql, params)
        if commit:
            await self._conn.commit()
        return cur.rowcount

    async def _insert_id(self, sql: str, params=(), commit: bool = True) -> int:
        await self.ensure_ready()
        if self._is_pg:
            async with self._pool.acquire() as conn:
                return int(await conn.fetchval(_pg_sql(sql + " RETURNING id"), *params))
        cur = await self._conn.execute(sql, params)
        if commit:
            await self._conn.commit()
        return int(cur.lastrowid)

    async def _commit(self) -> None:
        if not self._is_pg and self._conn is not None:
            await self._conn.commit()

    # ---------- videolar (disk yoki PostgreSQL video_blobs) ----------
    async def save_video(self, filename: str, content_type: str, data: bytes) -> None:
        base = os.path.basename(filename)
        if self._is_pg:
            await self._exec(
                "INSERT INTO video_blobs (filename, content_type, data, created_at) "
                "VALUES (?, ?, ?, ?) "
                "ON CONFLICT (filename) DO UPDATE SET content_type = excluded.content_type, data = excluded.data",
                (base, content_type or "video/webm", data, utcnow()),
            )
            return
        os.makedirs(self.upload_dir, exist_ok=True)
        fpath = os.path.join(self.upload_dir, base)
        with open(fpath, "wb") as f:
            f.write(data)

    async def read_video(self, filename: str):
        base = os.path.basename(filename)
        if self._is_pg:
            row = await self._one(
                "SELECT content_type, data FROM video_blobs WHERE filename = ?",
                (base,),
            )
            if not row:
                return None
            return bytes(row["data"]), row["content_type"] or "video/webm"
        fpath = os.path.join(self.upload_dir, base)
        if not os.path.isfile(fpath):
            return None
        ext = os.path.splitext(base)[1].lower()
        ctype = "video/mp4" if ext in (".mp4", ".m4v", ".mov") else "video/webm"
        with open(fpath, "rb") as f:
            return f.read(), ctype

    # ---------- ishchilar (login/parol bilan) ----------
    async def add_worker(self, full_name: str, specialty: str, login: str, password: str, phone: str | None = None):
        login_clean = login.strip()
        login_key = login_clean.casefold()
        pw_hash = hash_password(password)
        existing = await self._one("SELECT * FROM workers WHERE login_key = ?", (login_key,))
        if existing:
            if existing["is_active"]:
                return None
            await self._exec(
                "UPDATE workers SET full_name = ?, specialty = ?, phone = ?, login = ?, password_hash = ?, is_active = 1 "
                "WHERE id = ?",
                (full_name, specialty, phone, login_clean, pw_hash, existing["id"]),
            )
            return existing["id"]

        try:
            return await self._insert_id(
                "INSERT INTO workers (full_name, specialty, phone, login, login_key, password_hash, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (full_name, specialty, phone, login_clean, login_key, pw_hash, utcnow()),
            )
        except (sqlite3.IntegrityError, *PG_UNIQUE_EXC):
            return None

    async def authenticate_worker(self, login: str, password: str):
        login_key = (login or "").strip().casefold()
        if not login_key or not password:
            return None
        worker = await self._one(
            "SELECT * FROM workers WHERE login_key = ? AND is_active = 1",
            (login_key,),
        )
        if not worker or not verify_password(password, worker["password_hash"]):
            return None
        return worker

    async def get_worker(self, worker_id: int):
        return await self._one("SELECT * FROM workers WHERE id = ? AND is_active = 1", (worker_id,))

    async def list_workers(self, tz=None):
        workers = await self._all(
            "SELECT id, full_name, specialty, phone, login, created_at "
            "FROM workers WHERE is_active = 1 ORDER BY full_name"
        )
        if tz is not None:
            today_start_utc = (
                datetime.now(tz)
                .replace(hour=0, minute=0, second=0, microsecond=0)
                .astimezone(timezone.utc)
                .strftime("%Y-%m-%d %H:%M:%S")
            )
            open_shifts = await self._all(
                "SELECT DISTINCT worker_id FROM worker_shifts WHERE arrived_at >= ? AND left_at IS NULL",
                (today_start_utc,),
            )
            at_work_ids = {r["worker_id"] for r in open_shifts}
            for w in workers:
                w["at_work"] = w["id"] in at_work_ids
        return workers

    async def update_worker(self, worker_id: int, **fields) -> bool:
        updates = {}
        if "full_name" in fields and fields["full_name"]:
            updates["full_name"] = fields["full_name"]
        if "specialty" in fields and fields["specialty"]:
            updates["specialty"] = fields["specialty"]
        if "phone" in fields:
            updates["phone"] = fields["phone"]
        if "login" in fields and fields["login"]:
            login_clean = fields["login"].strip()
            updates["login"] = login_clean
            updates["login_key"] = login_clean.casefold()
        if "password" in fields and fields["password"]:
            updates["password_hash"] = hash_password(fields["password"])
        if not updates:
            return False
        try:
            set_clause = ", ".join(f"{k} = ?" for k in updates)
            rc = await self._exec(
                f"UPDATE workers SET {set_clause} WHERE id = ? AND is_active = 1",
                (*updates.values(), worker_id),
            )
            return rc > 0
        except (sqlite3.IntegrityError, *PG_UNIQUE_EXC):
            return False

    async def deactivate_worker(self, worker_id: int) -> bool:
        rc = await self._exec(
            "UPDATE workers SET is_active = 0 WHERE id = ? AND is_active = 1",
            (worker_id,),
        )
        return rc > 0

    # ---------- taksoparklar va qarzdorlar ----------
    async def add_taxi_park(self, name: str) -> int | None:
        name = " ".join(name.split())
        try:
            return await self._insert_id(
                "INSERT INTO taxi_parks (name, name_key, is_active, created_at) "
                "VALUES (?, ?, 1, ?)",
                (name, name.casefold(), utcnow()),
            )
        except (sqlite3.IntegrityError, *PG_UNIQUE_EXC):
            return None

    async def list_taxi_parks(self):
        return await self._all(
            "SELECT * FROM taxi_parks WHERE is_active = 1 ORDER BY name"
        )

    async def deactivate_taxi_park(self, park_id: int) -> bool:
        rc = await self._exec(
            "UPDATE taxi_parks SET is_active = 0 WHERE id = ? AND is_active = 1",
            (park_id,),
        )
        return rc > 0

    async def get_taxi_park(self, park_id: int):
        return await self._one(
            "SELECT * FROM taxi_parks WHERE id = ? AND is_active = 1",
            (park_id,),
        )

    async def add_expense(self, name: str, amount: int) -> int:
        return await self._insert_id(
            "INSERT INTO expenses (name, amount, created_at) VALUES (?, ?, ?)",
            (name, amount, utcnow()),
        )

    async def list_expenses(self):
        return await self._all(
            "SELECT id, name, amount, created_at FROM expenses ORDER BY created_at DESC, id DESC"
        )

    async def update_expense(self, expense_id: int, name: str, amount: int) -> bool:
        rc = await self._exec(
            "UPDATE expenses SET name = ?, amount = ? WHERE id = ?",
            (name, amount, expense_id),
        )
        return rc > 0

    async def add_debtor(
        self,
        taxi_park_id: int,
        full_name: str,
        phone: str,
        photo_data: bytes,
        photo_content_type: str,
    ) -> int:
        return await self._insert_id(
            "INSERT INTO debtors "
            "(taxi_park_id, full_name, phone, photo_data, photo_content_type, is_active, created_at) "
            "VALUES (?, ?, ?, ?, ?, 1, ?)",
            (taxi_park_id, full_name, phone, photo_data, photo_content_type, utcnow()),
        )

    async def get_debtor(self, debtor_id: int):
        return await self._one(
            "SELECT d.id, d.taxi_park_id, d.full_name, d.phone, d.is_active, d.created_at, "
            "(d.photo_data IS NOT NULL) AS has_photo, "
            "tp.name AS taxi_park_name "
            "FROM debtors d "
            "JOIN taxi_parks tp ON tp.id = d.taxi_park_id "
            "WHERE d.id = ? AND d.is_active = 1",
            (debtor_id,),
        )

    async def get_debtor_photo(self, debtor_id: int):
        return await self._one(
            "SELECT photo_data, photo_content_type FROM debtors "
            "WHERE id = ? AND is_active = 1 AND photo_data IS NOT NULL",
            (debtor_id,),
        )

    async def get_debtor_details(self, debtor_id: int):
        debtor = await self.get_debtor(debtor_id)
        if not debtor:
            return None
        debtor["has_photo"] = bool(debtor["has_photo"])

        debts = await self._all(
            "SELECT debt.id, debt.order_id, debt.amount, debt.paid_amount, debt.status, debt.created_at, "
            "o.car_plate, o.created_at AS order_created_at "
            "FROM debts debt "
            "JOIN orders o ON o.id = debt.order_id "
            "WHERE debt.debtor_id = ? "
            "ORDER BY debt.created_at DESC, debt.id DESC",
            (debtor_id,),
        )
        for debt in debts:
            debt["services"] = await self._all(
                "SELECT service_name, price, currency, status FROM order_items "
                "WHERE order_id = ? ORDER BY id",
                (debt["order_id"],),
            )
        debtor["debts"] = debts
        return debtor

    async def add_debt(
        self,
        order_id: int,
        debtor_id: int,
        taxi_park_id: int,
        amount: int,
    ) -> int:
        return await self._insert_id(
            "INSERT INTO debts "
            "(order_id, debtor_id, taxi_park_id, amount, paid_amount, status, created_at) "
            "VALUES (?, ?, ?, ?, 0, 'open', ?)",
            (order_id, debtor_id, taxi_park_id, amount, utcnow()),
        )

    async def debtor_report(self, park_id: int | None = None):
        if park_id:
            park_filter = " AND d.taxi_park_id = ?"
            params = (park_id,)
        else:
            park_filter = ""
            params = ()

        summary = await self._one(
            "SELECT COUNT(DISTINCT d.id) AS debtor_count, "
            "COALESCE(SUM(debt.amount - debt.paid_amount), 0) AS debt_total "
            "FROM debtors d "
            "JOIN debts debt ON debt.debtor_id = d.id "
            "WHERE d.is_active = 1 AND debt.status IN ('open', 'partial')" + park_filter,
            params,
        )
        rows = await self._all(
            "SELECT d.id, d.full_name, d.phone, "
            "tp.id AS taxi_park_id, tp.name AS taxi_park_name, "
            "COUNT(debt.id) AS debt_count, "
            "SUM(debt.amount - debt.paid_amount) AS debt_total "
            "FROM debtors d "
            "JOIN taxi_parks tp ON tp.id = d.taxi_park_id "
            "JOIN debts debt ON debt.debtor_id = d.id "
            "WHERE d.is_active = 1 AND debt.status IN ('open', 'partial')" + park_filter +
            " GROUP BY d.id, d.full_name, d.phone, "
            "tp.id, tp.name "
            "ORDER BY debt_total DESC, d.full_name",
            params,
        )
        return {"summary": summary or {"debtor_count": 0, "debt_total": 0}, "debtors": rows}

    async def mark_debt_paid(self, debt_id: int) -> bool:
        rc = await self._exec(
            "UPDATE debts SET paid_amount = amount, status = 'paid' WHERE id = ?",
            (debt_id,),
        )
        return rc > 0

    async def apply_debtor_payment(self, debtor_id: int, amount: int | None):
        await self.ensure_ready()

        async def apply_payment(fetch_debts, debtor_exists, update_debt):
            debts = await fetch_debts()
            if not debts:
                exists = await debtor_exists()
                return {"error": "no_open_debt" if exists else "not_found"}

            balance = sum(int(debt["amount"]) - int(debt["paid_amount"]) for debt in debts)
            payment_amount = balance if amount is None else amount
            if payment_amount <= 0:
                return {"error": "invalid_amount"}
            if payment_amount > balance:
                return {"error": "amount_exceeds_balance"}

            remaining_payment = payment_amount
            for debt in debts:
                outstanding = int(debt["amount"]) - int(debt["paid_amount"])
                applied = min(outstanding, remaining_payment)
                if applied:
                    paid_amount = int(debt["paid_amount"]) + applied
                    status = "paid" if paid_amount >= int(debt["amount"]) else "partial"
                    await update_debt(debt["id"], paid_amount, status)
                    remaining_payment -= applied
                if remaining_payment == 0:
                    break

            return {
                "paid_amount": payment_amount,
                "remaining_amount": balance - payment_amount,
            }

        if self._is_pg:
            async with self._pool.acquire() as conn:
                async with conn.transaction():
                    async def fetch_debts():
                        rows = await conn.fetch(
                            _pg_sql(
                                "SELECT debt.id, debt.amount, debt.paid_amount FROM debts debt "
                                "JOIN debtors debtor ON debtor.id = debt.debtor_id "
                                "WHERE debt.debtor_id = ? AND debtor.is_active = 1 "
                                "AND debt.status IN ('open', 'partial') "
                                "ORDER BY debt.created_at, debt.id FOR UPDATE OF debt"
                            ),
                            debtor_id,
                        )
                        return [dict(row) for row in rows]

                    async def debtor_exists():
                        return await conn.fetchval(
                            _pg_sql("SELECT id FROM debtors WHERE id = ? AND is_active = 1"),
                            debtor_id,
                        )

                    async def update_debt(debt_id, paid_amount, status):
                        await conn.execute(
                            _pg_sql(
                                "UPDATE debts SET paid_amount = ?, status = ? WHERE id = ?"
                            ),
                            paid_amount,
                            status,
                            debt_id,
                        )

                    return await apply_payment(fetch_debts, debtor_exists, update_debt)

        await self._conn.execute("BEGIN IMMEDIATE")
        try:
            async def fetch_debts():
                cur = await self._conn.execute(
                    "SELECT debt.id, debt.amount, debt.paid_amount FROM debts debt "
                    "JOIN debtors debtor ON debtor.id = debt.debtor_id "
                    "WHERE debt.debtor_id = ? AND debtor.is_active = 1 "
                    "AND debt.status IN ('open', 'partial') "
                    "ORDER BY debt.created_at, debt.id",
                    (debtor_id,),
                )
                rows = await cur.fetchall()
                await cur.close()
                return [dict(row) for row in rows]

            async def debtor_exists():
                cur = await self._conn.execute(
                    "SELECT id FROM debtors WHERE id = ? AND is_active = 1",
                    (debtor_id,),
                )
                row = await cur.fetchone()
                await cur.close()
                return row

            async def update_debt(debt_id, paid_amount, status):
                await self._conn.execute(
                    "UPDATE debts SET paid_amount = ?, status = ? WHERE id = ?",
                    (paid_amount, status, debt_id),
                )

            result = await apply_payment(fetch_debts, debtor_exists, update_debt)
            await self._conn.commit()
            return result
        except Exception:
            await self._conn.rollback()
            raise

    # ---------- xizmatlar ----------
    async def add_service(self, name_ru: str, price: int, currency: str):
        try:
            return await self._insert_id(
                "INSERT INTO services (name, name_key, name_uz, name_ru, price, currency, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (name_ru, name_ru.casefold(), name_ru, name_ru, price, currency, utcnow()),
            )
        except (sqlite3.IntegrityError, *PG_UNIQUE_EXC):
            return None

    async def seed_default_services(self) -> int:
        existing = await self._all(
            "SELECT name, name_uz, name_ru FROM services WHERE currency = ?",
            ("RUB",),
        )
        existing_names = {
            value.casefold()
            for service in existing
            for value in (service["name"], service["name_uz"], service["name_ru"])
            if value
        }
        services = [name for name in DEFAULT_SERVICES if name.casefold() not in existing_names]
        if not services:
            return 0

        now = utcnow()
        values = []
        for name in services:
            values.extend((name, name.casefold(), name, name, 1, "RUB", now))
        rows = ", ".join(["(?, ?, ?, ?, ?, ?, ?)"] * len(services))
        return await self._exec(
            "INSERT INTO services (name, name_key, name_uz, name_ru, price, currency, created_at) "
            f"VALUES {rows} ON CONFLICT (name_key, currency) DO NOTHING",
            tuple(values),
        )

    async def list_services(self):
        return await self._all(
            "SELECT * FROM services WHERE is_active = 1 AND currency = 'RUB' "
            "ORDER BY name_key"
        )

    async def get_service(self, service_id: int):
        return await self._one(
            "SELECT * FROM services WHERE id = ? AND is_active = 1 AND currency = 'RUB'",
            (service_id,),
        )

    async def update_service(self, service_id: int, **fields) -> bool:
        allowed = {"name", "name_key", "name_uz", "name_ru", "price", "currency"}
        updates = {k: v for k, v in fields.items() if k in allowed}
        if not updates:
            return False
        try:
            set_clause = ", ".join(f"{k} = ?" for k in updates)
            rc = await self._exec(
                f"UPDATE services SET {set_clause} WHERE id = ? AND is_active = 1",
                (*updates.values(), service_id),
            )
            return rc > 0
        except (sqlite3.IntegrityError, *PG_UNIQUE_EXC):
            return False

    async def deactivate_service(self, service_id: int) -> bool:
        rc = await self._exec(
            "UPDATE services SET is_active = 0 WHERE id = ? AND is_active = 1",
            (service_id,),
        )
        return rc > 0

    # ---------- mashinalar, navbat va biriktirish ----------
    async def create_car_order(
        self,
        car_plate: str,
        service_ids: list,
        custom_services: list,
        payment_type: str = "cash",
        taxi_park_id: int | None = None,
        debtor_id: int | None = None,
        owner_phone: str | None = None,
    ):
        items_to_insert = []
        for service_id in service_ids:
            service = await self.get_service(service_id)
            if service:
                items_to_insert.append((
                    service_id,
                    service.get("name_ru") or service["name"],
                    1,
                    service["currency"],
                ))
        for custom in custom_services:
            items_to_insert.append((custom.get("service_id"), custom["name"], 1, "RUB"))

        if not items_to_insert:
            return None

        order_id = await self._insert_id(
            "INSERT INTO orders "
            "(car_plate, owner_phone, status, payment_type, taxi_park_id, debtor_id, created_at) "
            "VALUES (?, ?, 'new', ?, ?, ?, ?)",
            (car_plate, owner_phone, payment_type, taxi_park_id, debtor_id, utcnow()),
            commit=False,
        )
        for service_id, service_name, price, currency in items_to_insert:
            await self._exec(
                "INSERT INTO order_items "
                "(order_id, service_id, worker_id, service_name, price, price_confirmed, currency, status) "
                "VALUES (?, ?, NULL, ?, ?, 0, ?, 'in_progress')",
                (order_id, service_id, service_name, price, currency),
                commit=False,
            )
        await self._commit()
        return await self.get_order_full(order_id)

    async def get_order(self, order_id: int):
        return await self._one("SELECT * FROM orders WHERE id = ?", (order_id,))

    async def get_order_full(self, order_id: int):
        order = await self.get_order(order_id)
        if not order:
            return None
        order["items"] = await self._all(
            "SELECT oi.*, w.full_name AS worker_name, w.specialty AS worker_specialty, "
            "s.name_uz AS service_name_uz, s.name_ru AS service_name_ru "
            "FROM order_items oi "
            "LEFT JOIN workers w ON w.id = oi.worker_id "
            "LEFT JOIN services s ON s.id = oi.service_id "
            "WHERE oi.order_id = ? ORDER BY oi.id",
            (order_id,),
        )
        return order

    async def list_queued_cars(self):
        orders = await self._all(
            "SELECT o.*, "
            "EXISTS ("
            "  SELECT 1 FROM order_items oi "
            "  WHERE oi.order_id = o.id AND oi.worker_id IS NOT NULL AND oi.status = 'in_progress'"
            ") AS is_repairing, "
            "(SELECT COUNT(*) FROM order_items oi WHERE oi.order_id = o.id AND oi.worker_id IS NULL AND oi.status = 'in_progress') AS unassigned_count "
            "FROM orders o "
            "WHERE o.status IN ('new', 'in_progress') "
            "ORDER BY o.created_at ASC, o.id ASC"
        )
        for order in orders:
            order["is_repairing"] = bool(order["is_repairing"])
            order["items"] = await self._all(
                "SELECT oi.*, w.full_name AS worker_name, s.name_uz AS service_name_uz, s.name_ru AS service_name_ru "
                "FROM order_items oi "
                "LEFT JOIN workers w ON w.id = oi.worker_id "
                "LEFT JOIN services s ON s.id = oi.service_id "
                "WHERE oi.order_id = ? ORDER BY oi.id",
                (order["id"],),
            )
        return orders

    async def assign_order_items_to_worker(self, order_id: int, worker_id: int, item_ids: list) -> list:
        assigned = []
        for item_id in item_ids:
            rc = await self._exec(
                "UPDATE order_items SET worker_id = ?, worker_reported_done = 0 "
                "WHERE id = ? AND order_id = ? AND worker_id IS NULL AND status = 'in_progress'",
                (worker_id, item_id, order_id),
                commit=False,
            )
            if rc > 0:
                row = await self._one(
                    "SELECT oi.*, s.name_uz AS service_name_uz, s.name_ru AS service_name_ru "
                    "FROM order_items oi LEFT JOIN services s ON s.id = oi.service_id "
                    "WHERE oi.id = ?",
                    (item_id,),
                )
                if row:
                    assigned.append(row)
        if assigned:
            await self._exec(
                "UPDATE orders SET status = 'in_progress' WHERE id = ? AND status = 'new'",
                (order_id,),
                commit=False,
            )
        await self._commit()
        return assigned

    async def list_repairing_orders_with_items(self):
        orders = await self._all(
            "SELECT o.* FROM orders o "
            "WHERE o.status IN ('new', 'in_progress') "
            "AND EXISTS ("
            "  SELECT 1 FROM order_items oi "
            "  WHERE oi.order_id = o.id AND oi.worker_id IS NOT NULL AND oi.status = 'in_progress'"
            ") "
            "ORDER BY o.created_at ASC, o.id ASC"
        )
        for order in orders:
            order["repairing_items"] = await self._all(
                "SELECT oi.*, w.full_name AS worker_name, w.specialty AS worker_specialty, "
                "s.name_uz AS service_name_uz, s.name_ru AS service_name_ru "
                "FROM order_items oi "
                "JOIN workers w ON w.id = oi.worker_id "
                "LEFT JOIN services s ON s.id = oi.service_id "
                "WHERE oi.order_id = ? AND oi.worker_id IS NOT NULL AND oi.status = 'in_progress' "
                "ORDER BY oi.id",
                (order["id"],),
            )
        return orders

    async def list_worker_assigned_items(self, worker_id: int):
        return await self._all(
            "SELECT oi.*, o.car_plate, o.owner_phone, s.name_uz AS service_name_uz, s.name_ru AS service_name_ru "
            "FROM order_items oi "
            "JOIN orders o ON o.id = oi.order_id "
            "LEFT JOIN services s ON s.id = oi.service_id "
            "WHERE oi.worker_id = ? AND oi.status = 'in_progress' AND o.status IN ('new', 'in_progress') "
            "ORDER BY o.created_at ASC, oi.id ASC",
            (worker_id,),
        )

    async def mark_item_worker_reported_done(self, item_id: int, worker_id: int, price: int):
        item = await self._one(
            "SELECT oi.*, o.car_plate FROM order_items oi "
            "JOIN orders o ON o.id = oi.order_id "
            "WHERE oi.id = ? AND oi.worker_id = ? AND oi.status = 'in_progress'",
            (item_id, worker_id),
        )
        if not item:
            return None
        if item.get("worker_reported_done"):
            return {**item, "already_reported": True}
        await self._exec(
            "UPDATE order_items SET price = ?, price_confirmed = 1, worker_reported_done = 1 "
            "WHERE id = ?",
            (price, item_id),
        )
        return {
            **item,
            "price": price,
            "price_confirmed": 1,
            "worker_reported_done": 1,
            "already_reported": False,
        }

    async def confirm_order_item_done(self, item_id: int, price: int):
        item = await self._one(
            "SELECT oi.*, o.car_plate, w.full_name AS worker_name "
            "FROM order_items oi "
            "JOIN orders o ON o.id = oi.order_id "
            "LEFT JOIN workers w ON w.id = oi.worker_id "
            "WHERE oi.id = ? AND oi.status = 'in_progress'",
            (item_id,),
        )
        if not item:
            return None
        now = utcnow()
        await self._exec(
            "UPDATE order_items SET price = ?, price_confirmed = 1, status = 'done', finished_at = ? "
            "WHERE id = ?",
            (price, now, item_id),
            commit=False,
        )
        completed_order = await self._finalize_order_if_all_done(item["order_id"], now)
        await self._commit()
        item["price"] = price
        item["price_confirmed"] = 1
        item["status"] = "done"
        item["completed_order"] = completed_order
        return item

    async def _finalize_order_if_all_done(self, order_id: int, now: str) -> bool:
        pending = await self._one(
            "SELECT COUNT(*) AS c FROM order_items WHERE order_id = ? AND status = 'in_progress'",
            (order_id,),
        )
        if not pending or pending["c"] > 0:
            return False
        await self._exec(
            "UPDATE orders SET status = 'done', finished_at = ? WHERE id = ?",
            (now, order_id),
            commit=False,
        )
        existing = await self._one("SELECT id FROM payments WHERE order_id = ? LIMIT 1", (order_id,))
        if not existing:
            totals = await self._all(
                "SELECT currency, SUM(price) AS total FROM order_items WHERE order_id = ? GROUP BY currency",
                (order_id,),
            )
            for total in totals:
                await self._exec(
                    "INSERT INTO payments (order_id, amount, currency, created_at) VALUES (?, ?, ?, ?)",
                    (order_id, total["total"], total["currency"], now),
                    commit=False,
                )
        order = await self._one(
            "SELECT payment_type, taxi_park_id, debtor_id FROM orders WHERE id = ?",
            (order_id,),
        )
        if order and order["payment_type"] == "debt" and order["taxi_park_id"] and order["debtor_id"]:
            existing_debt = await self._one(
                "SELECT id FROM debts WHERE order_id = ? LIMIT 1",
                (order_id,),
            )
            if not existing_debt:
                total = await self._one(
                    "SELECT SUM(price) AS amount FROM order_items WHERE order_id = ?",
                    (order_id,),
                )
                await self._exec(
                    "INSERT INTO debts "
                    "(order_id, debtor_id, taxi_park_id, amount, paid_amount, status, created_at) "
                    "VALUES (?, ?, ?, ?, 0, 'open', ?)",
                    (
                        order_id,
                        order["debtor_id"],
                        order["taxi_park_id"],
                        total["amount"],
                        now,
                    ),
                    commit=False,
                )
        return True

    async def update_order_plate(self, order_id: int, car_plate: str) -> bool:
        rc = await self._exec(
            "UPDATE orders SET car_plate = ? WHERE id = ? AND status IN ('new', 'in_progress')",
            (car_plate, order_id),
        )
        return rc > 0

    async def delete_order_item(self, item_id: int, order_id: int) -> str:
        item = await self._one(
            "SELECT id FROM order_items WHERE id = ? AND order_id = ? AND status = 'in_progress'",
            (item_id, order_id),
        )
        if not item:
            return "not_found"
        cnt = await self._one("SELECT COUNT(*) AS c FROM order_items WHERE order_id = ?", (order_id,))
        if cnt and cnt["c"] <= 1:
            return "last"
        await self._exec("DELETE FROM order_items WHERE id = ?", (item_id,), commit=False)
        await self._finalize_order_if_all_done(order_id, utcnow())
        await self._commit()
        return "ok"

    async def add_items_to_order(self, order_id: int, service_ids: list, custom_services: list) -> int:
        order = await self._one(
            "SELECT * FROM orders WHERE id = ? AND status IN ('new', 'in_progress')",
            (order_id,),
        )
        if not order:
            return 0
        items_to_insert = []
        for service_id in service_ids:
            service = await self.get_service(service_id)
            if service:
                items_to_insert.append((
                    service_id,
                    service.get("name_ru") or service["name"],
                    1,
                    service["currency"],
                ))
        for custom in custom_services:
            items_to_insert.append((custom.get("service_id"), custom["name"], 1, "RUB"))
        if not items_to_insert:
            return 0
        for service_id, service_name, price, currency in items_to_insert:
            await self._exec(
                "INSERT INTO order_items "
                "(order_id, service_id, worker_id, service_name, price, price_confirmed, currency, status) "
                "VALUES (?, ?, NULL, ?, ?, 0, ?, 'in_progress')",
                (order_id, service_id, service_name, price, currency),
                commit=False,
            )
        await self._commit()
        return len(items_to_insert)

    async def delete_order(self, order_id: int) -> bool:
        rc = await self._exec(
            "DELETE FROM orders WHERE id = ? AND status IN ('new', 'in_progress')",
            (order_id,),
        )
        return rc > 0

    # ---------- ishchi keldi-ketdi (video bilan) ----------
    async def is_worker_at_work(self, worker_id: int, tz) -> bool:
        today_start_utc = (
            datetime.now(tz)
            .replace(hour=0, minute=0, second=0, microsecond=0)
            .astimezone(timezone.utc)
            .strftime("%Y-%m-%d %H:%M:%S")
        )
        row = await self._one(
            "SELECT 1 FROM worker_shifts WHERE worker_id = ? AND arrived_at >= ? AND left_at IS NULL LIMIT 1",
            (worker_id, today_start_utc),
        )
        return row is not None

    async def record_worker_arrival(self, worker_id: int, video_file: str | None = None) -> str:
        now = utcnow()
        await self._exec(
            "INSERT INTO worker_shifts (worker_id, arrived_at, arrived_video) VALUES (?, ?, ?)",
            (worker_id, now, video_file),
            commit=False,
        )
        await self._exec(
            "INSERT INTO attendance_events (worker_id, event_type, event_at, video_file) VALUES (?, 'arrived', ?, ?)",
            (worker_id, now, video_file),
            commit=False,
        )
        await self._commit()
        return now

    async def record_worker_leave(self, worker_id: int, video_file: str | None = None) -> dict:
        now = utcnow()
        shift = await self._one(
            "SELECT * FROM worker_shifts WHERE worker_id = ? AND left_at IS NULL ORDER BY id DESC LIMIT 1",
            (worker_id,),
        )
        duration_sec = 0
        if shift:
            await self._exec(
                "UPDATE worker_shifts SET left_at = ?, left_video = ? WHERE worker_id = ? AND left_at IS NULL",
                (now, video_file, worker_id),
                commit=False,
            )
            a_dt = datetime.strptime(shift["arrived_at"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
            l_dt = datetime.strptime(now, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
            duration_sec = max(0, int((l_dt - a_dt).total_seconds()))
            done_row = await self._one(
                "SELECT COUNT(*) AS c FROM order_items "
                "WHERE worker_id = ? AND status = 'done' AND finished_at >= ? AND finished_at <= ?",
                (worker_id, shift["arrived_at"], now),
            )
        else:
            done_row = await self._one(
                "SELECT COUNT(*) AS c FROM order_items WHERE worker_id = ? AND status = 'done'",
                (worker_id,),
            )
        active_row = await self._one(
            "SELECT COUNT(*) AS c FROM order_items WHERE worker_id = ? AND status = 'in_progress'",
            (worker_id,),
        )
        done_count = done_row["c"] if done_row else 0
        active_count = active_row["c"] if active_row else 0
        await self._exec(
            "INSERT INTO attendance_events (worker_id, event_type, event_at, duration_sec, done_count, active_count, video_file) "
            "VALUES (?, 'left', ?, ?, ?, ?, ?)",
            (worker_id, now, duration_sec, done_count, active_count, video_file),
            commit=False,
        )
        await self._commit()
        return {
            "arrived_at": shift["arrived_at"] if shift else None,
            "left_at": now,
            "duration_sec": duration_sec,
            "done_count": done_count,
            "active_count": active_count,
        }

    async def list_today_attendance_events(self, tz):
        cutoff_2d_utc = (datetime.now(timezone.utc) - timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S")
        return await self._all(
            "SELECT ae.*, w.full_name AS worker_name, w.specialty AS worker_specialty, w.phone AS worker_phone "
            "FROM attendance_events ae "
            "JOIN workers w ON w.id = ae.worker_id "
            "WHERE ae.event_at >= ? "
            "ORDER BY ae.id DESC LIMIT 50",
            (cutoff_2d_utc,),
        )

    async def cleanup_expired_videos(self, max_age_days: int = 2) -> dict:
        """Ikki kundan oshgan keldi-ketdi yozuvlari va video fayllarini DB hamda diskdan to'liq o'chiradi."""
        cutoff_utc = (datetime.now(timezone.utc) - timedelta(days=max_age_days)).strftime("%Y-%m-%d %H:%M:%S")
        expired_events = await self._all(
            "SELECT id, video_file FROM attendance_events WHERE event_at < ?",
            (cutoff_utc,),
        )
        expired_files = {os.path.basename(ev["video_file"]) for ev in expired_events if ev.get("video_file")}
        events_deleted = await self._exec("DELETE FROM attendance_events WHERE event_at < ?", (cutoff_utc,))
        if not self._is_pg and events_deleted > 0:
            await self._conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")

        active_event_rows = await self._all("SELECT video_file FROM attendance_events WHERE video_file IS NOT NULL")
        active_shift_rows = await self._all(
            "SELECT arrived_video, left_video FROM worker_shifts WHERE arrived_video IS NOT NULL OR left_video IS NOT NULL"
        )
        still_needed = set()
        for row in active_event_rows:
            if row.get("video_file"):
                still_needed.add(os.path.basename(row["video_file"]))
        for row in active_shift_rows:
            if row.get("arrived_video"):
                still_needed.add(os.path.basename(row["arrived_video"]))
            if row.get("left_video"):
                still_needed.add(os.path.basename(row["left_video"]))

        videos_removed = 0
        if self._is_pg:
            videos_removed += await self._exec(
                "DELETE FROM video_blobs WHERE created_at < ?",
                (cutoff_utc,),
            )
            for fname in expired_files:
                if fname not in still_needed:
                    videos_removed += await self._exec(
                        "DELETE FROM video_blobs WHERE filename = ?",
                        (fname,),
                    )
        else:
            for base in expired_files:
                if base in still_needed:
                    continue
                fpath = os.path.join(self.upload_dir, base)
                if os.path.isfile(fpath):
                    try:
                        os.remove(fpath)
                        videos_removed += 1
                    except OSError:
                        pass

            if os.path.isdir(self.upload_dir):
                now_ts = time.time()
                for entry in os.scandir(self.upload_dir):
                    if not entry.is_file() or entry.name in still_needed:
                        continue
                    try:
                        if now_ts - entry.stat().st_mtime >= 3600:
                            os.remove(entry.path)
                            videos_removed += 1
                    except OSError:
                        pass

        return {"events_deleted": events_deleted, "videos_removed": videos_removed}

    async def _get_meta(self, key: str) -> str | None:
        row = await self._one("SELECT value FROM app_meta WHERE key = ?", (key,))
        return row["value"] if row else None

    async def _set_meta(self, key: str, value: str) -> None:
        await self._exec(
            "INSERT INTO app_meta (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )

    async def maybe_run_periodic_cleanup(self, tz) -> None:
        """Serverless muhitda ham har kuni tungi va 1 soatlik 2-kunlik video tozalashni ta'minlaydi."""
        today_str = datetime.now(tz).strftime("%Y-%m-%d")
        last_day = await self._get_meta("last_cleanup_date")
        now_ts = time.time()
        if last_day != today_str:
            await self.cleanup_old_data(tz)
            await self._set_meta("last_cleanup_date", today_str)
            await self._set_meta("last_video_cleanup_ts", str(int(now_ts)))
            return
        last_vid_raw = await self._get_meta("last_video_cleanup_ts")
        if not last_vid_raw or (now_ts - int(last_vid_raw)) >= 3600:
            await self.cleanup_expired_videos(max_age_days=2)
            await self._set_meta("last_video_cleanup_ts", str(int(now_ts)))

    # ---------- tozalash va hisobotlar ----------
    async def cleanup_old_data(self, tz) -> dict:
        now_local = datetime.now(tz)
        today_start_local = now_local.replace(hour=0, minute=0, second=0, microsecond=0)
        today_start_utc = today_start_local.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

        def to_local_date(utc_str: str) -> str:
            dt = datetime.strptime(utc_str, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
            return dt.astimezone(tz).strftime("%Y-%m-%d")

        old_shifts = await self._all(
            "SELECT * FROM worker_shifts WHERE arrived_at < ?",
            (today_start_utc,),
        )

        worker_delta = {}

        def add_worker_stat(worker_id: int, date_str: str, came: int = 0, worked_seconds: int = 0, cars_done: int = 0, rub: int = 0, uzs: int = 0):
            entry = worker_delta.setdefault((worker_id, date_str), [0, 0, 0, 0, 0])
            entry[0] = max(entry[0], came)
            entry[1] += worked_seconds
            entry[2] += cars_done
            entry[3] += rub
            entry[4] += uzs

        for shift in old_shifts:
            secs = 0
            if shift["left_at"]:
                a_dt = datetime.strptime(shift["arrived_at"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
                l_dt = datetime.strptime(shift["left_at"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
                secs = max(0, int((l_dt - a_dt).total_seconds()))
            add_worker_stat(shift["worker_id"], to_local_date(shift["arrived_at"]), came=1, worked_seconds=secs)

        shifts_deleted = await self._exec(
            "DELETE FROM worker_shifts WHERE arrived_at < ?",
            (today_start_utc,),
            commit=False,
        )

        old_orders = await self._all(
            "SELECT * FROM orders "
            "WHERE status IN ('done', 'cancelled') "
            "AND created_at < ? "
            "AND (finished_at IS NULL OR finished_at < ?)",
            (today_start_utc, today_start_utc),
        )

        stats_delta = {}

        def add_stat(date_str: str, arrived: int = 0, done: int = 0, rub: int = 0, uzs: int = 0):
            entry = stats_delta.setdefault(date_str, [0, 0, 0, 0])
            entry[0] += arrived
            entry[1] += done
            entry[2] += rub
            entry[3] += uzs

        old_order_ids = []
        for order in old_orders:
            old_order_ids.append(order["id"])
            if order["status"] != "cancelled" and order["car_plate"]:
                add_stat(to_local_date(order["created_at"]), arrived=1)
            if order["status"] == "done" and order["finished_at"]:
                add_stat(to_local_date(order["finished_at"]), done=1)
                done_items = await self._all(
                    "SELECT worker_id, price, currency, finished_at FROM order_items "
                    "WHERE order_id = ? AND worker_id IS NOT NULL AND status = 'done'",
                    (order["id"],),
                )
                per_worker = {}
                for it in done_items:
                    w_entry = per_worker.setdefault(it["worker_id"], [order["finished_at"], 0, 0])
                    if it["finished_at"] and it["finished_at"] > w_entry[0]:
                        w_entry[0] = it["finished_at"]
                    if it["currency"] == "RUB":
                        w_entry[1] += it["price"]
                    elif it["currency"] == "UZS":
                        w_entry[2] += it["price"]
                for wid, (w_fin, w_rub, w_uzs) in per_worker.items():
                    add_worker_stat(wid, to_local_date(w_fin), cars_done=1, rub=w_rub, uzs=w_uzs)

            order_payments = await self._all(
                "SELECT amount, currency, created_at FROM payments WHERE order_id = ?",
                (order["id"],),
            )
            for pay in order_payments:
                p_date = to_local_date(pay["created_at"])
                if pay["currency"] == "RUB":
                    add_stat(p_date, rub=pay["amount"])
                elif pay["currency"] == "UZS":
                    add_stat(p_date, uzs=pay["amount"])

        for date_str, (arrived, done, rub, uzs) in stats_delta.items():
            await self._exec(
                "INSERT INTO daily_stats (stat_date, arrived, done, rub_total, uzs_total) "
                "VALUES (?, ?, ?, ?, ?) "
                "ON CONFLICT(stat_date) DO UPDATE SET "
                "arrived = daily_stats.arrived + excluded.arrived, "
                "done = daily_stats.done + excluded.done, "
                "rub_total = daily_stats.rub_total + excluded.rub_total, "
                "uzs_total = daily_stats.uzs_total + excluded.uzs_total",
                (date_str, arrived, done, rub, uzs),
                commit=False,
            )

        month_start_date = today_start_local.strftime("%Y-%m-01")
        max_fn = "GREATEST" if self._is_pg else "MAX"
        for (wid, date_str), (came, worked_seconds, cars_done, rub, uzs) in worker_delta.items():
            if date_str < month_start_date:
                continue
            await self._exec(
                f"INSERT INTO worker_daily_stats "
                f"(worker_id, stat_date, came, worked_seconds, cars_done, rub_total, uzs_total) "
                f"VALUES (?, ?, ?, ?, ?, ?, ?) "
                f"ON CONFLICT(worker_id, stat_date) DO UPDATE SET "
                f"came = {max_fn}(worker_daily_stats.came, excluded.came), "
                f"worked_seconds = worker_daily_stats.worked_seconds + excluded.worked_seconds, "
                f"cars_done = worker_daily_stats.cars_done + excluded.cars_done, "
                f"rub_total = worker_daily_stats.rub_total + excluded.rub_total, "
                f"uzs_total = worker_daily_stats.uzs_total + excluded.uzs_total",
                (wid, date_str, came, worked_seconds, cars_done, rub, uzs),
                commit=False,
            )

        wds_deleted = await self._exec(
            "DELETE FROM worker_daily_stats WHERE stat_date < ?",
            (month_start_date,),
            commit=False,
        )
        for order_id in old_order_ids:
            await self._exec("DELETE FROM orders WHERE id = ?", (order_id,), commit=False)

        await self._commit()
        if not self._is_pg and (shifts_deleted > 0 or old_order_ids or wds_deleted > 0):
            await self._conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")

        vid_res = await self.cleanup_expired_videos(max_age_days=2)

        return {
            "shifts_deleted": shifts_deleted,
            "orders_archived": len(old_order_ids),
            "worker_stats_cleared": wds_deleted,
            "events_deleted": vid_res["events_deleted"],
            "videos_removed": vid_res["videos_removed"],
        }

    async def worker_month_stats(self, worker_id: int, start_utc: str, end_utc: str, tz) -> dict:
        def to_local_date(utc_str: str) -> str:
            dt = datetime.strptime(utc_str, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
            return dt.astimezone(tz).strftime("%Y-%m-%d")

        start_date = to_local_date(start_utc)
        end_date = to_local_date(end_utc)
        now_dt = datetime.now(timezone.utc)
        today_start_utc = (
            datetime.now(tz)
            .replace(hour=0, minute=0, second=0, microsecond=0)
            .astimezone(timezone.utc)
            .strftime("%Y-%m-%d %H:%M:%S")
        )

        came_dates = set()
        worked_seconds = 0
        cars_done = 0
        income_map = {"RUB": 0, "UZS": 0}

        archived_rows = await self._all(
            "SELECT * FROM worker_daily_stats WHERE worker_id = ? AND stat_date >= ? AND stat_date < ?",
            (worker_id, start_date, end_date),
        )
        for row in archived_rows:
            if row["came"]:
                came_dates.add(row["stat_date"])
            worked_seconds += row["worked_seconds"]
            cars_done += row["cars_done"]
            income_map["RUB"] += row["rub_total"]
            income_map["UZS"] += row["uzs_total"]

        live_shifts = await self._all(
            "SELECT * FROM worker_shifts WHERE worker_id = ? AND arrived_at >= ? AND arrived_at < ?",
            (worker_id, start_utc, end_utc),
        )
        for shift in live_shifts:
            came_dates.add(to_local_date(shift["arrived_at"]))
            a_dt = datetime.strptime(shift["arrived_at"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
            if shift["left_at"]:
                l_dt = datetime.strptime(shift["left_at"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
                worked_seconds += max(0, int((l_dt - a_dt).total_seconds()))
            elif shift["arrived_at"] >= today_start_utc:
                worked_seconds += max(0, int((now_dt - a_dt).total_seconds()))

        live_items = await self._all(
            "SELECT order_id, price, currency FROM order_items "
            "WHERE worker_id = ? AND status = 'done' AND finished_at >= ? AND finished_at < ?",
            (worker_id, start_utc, end_utc),
        )
        live_order_ids = set()
        for item in live_items:
            live_order_ids.add(item["order_id"])
            if item["currency"] in income_map:
                income_map[item["currency"]] += item["price"]
        cars_done += len(live_order_ids)

        income_list = [{"currency": c, "total": t} for c, t in sorted(income_map.items()) if t > 0]
        return {
            "days_came": len(came_dates),
            "worked_seconds": worked_seconds,
            "cars_done": cars_done,
            "income": income_list,
        }

    async def report(self, start_utc: str, end_utc: str, tz=None) -> dict:
        arrived = await self._one(
            "SELECT COUNT(*) AS c FROM orders "
            "WHERE car_plate IS NOT NULL AND created_at >= ? AND created_at < ? AND status != 'cancelled'",
            (start_utc, end_utc),
        )
        done = await self._one(
            "SELECT COUNT(*) AS c FROM orders WHERE status = 'done' AND finished_at >= ? AND finished_at < ?",
            (start_utc, end_utc),
        )
        income = await self._all(
            "SELECT currency, SUM(amount) AS total FROM payments "
            "WHERE created_at >= ? AND created_at < ? GROUP BY currency ORDER BY currency",
            (start_utc, end_utc),
        )
        arrived_total = int(arrived["c"]) if arrived else 0
        done_total = int(done["c"]) if done else 0
        income_map = {r["currency"]: int(r["total"]) for r in income}

        if start_utc <= "1970-01-02" and end_utc >= "2999-01-01":
            archived = await self._one(
                "SELECT COALESCE(SUM(arrived), 0) AS a, COALESCE(SUM(done), 0) AS d, "
                "COALESCE(SUM(rub_total), 0) AS rub, COALESCE(SUM(uzs_total), 0) AS uzs FROM daily_stats"
            )
        else:
            ref_tz = tz or timezone.utc
            start_date = datetime.strptime(start_utc, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).astimezone(ref_tz).strftime("%Y-%m-%d")
            end_date = datetime.strptime(end_utc, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).astimezone(ref_tz).strftime("%Y-%m-%d")
            archived = await self._one(
                "SELECT COALESCE(SUM(arrived), 0) AS a, COALESCE(SUM(done), 0) AS d, "
                "COALESCE(SUM(rub_total), 0) AS rub, COALESCE(SUM(uzs_total), 0) AS uzs "
                "FROM daily_stats WHERE stat_date >= ? AND stat_date < ?",
                (start_date, end_date),
            )

        if archived:
            arrived_total += int(archived["a"])
            done_total += int(archived["d"])
            if archived["rub"]:
                income_map["RUB"] = income_map.get("RUB", 0) + int(archived["rub"])
            if archived["uzs"]:
                income_map["UZS"] = income_map.get("UZS", 0) + int(archived["uzs"])

        income_list = [{"currency": c, "total": t} for c, t in sorted(income_map.items()) if t > 0]
        expenses = await self._one(
            "SELECT COALESCE(SUM(amount), 0) AS total FROM expenses "
            "WHERE created_at >= ? AND created_at < ?",
            (start_utc, end_utc),
        )
        expense_total = int(expenses["total"]) if expenses else 0
        rub_income = income_map.get("RUB", 0)
        return {
            "arrived": arrived_total,
            "done": done_total,
            "income": income_list,
            "expenses": expense_total,
            "profit": rub_income - expense_total,
        }
