# Схема базы данных ИС «Авиакасса»
# 7 таблиц: пользователи, самолёты, маршруты, рейсы, пассажиры, бронирования, билеты
# СУБД SQLite: файловая, не требует сервера (обоснование в пояснительной записке, п. 1.4)

import hashlib
import os
import sqlite3
from datetime import datetime, timedelta

# Путь к файлу базы данных (рядом с app.py)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "aviakassa.db")

# ---- Схема: каждая таблица — одна сущность предметной области ----
SCHEMA = """
PRAGMA foreign_keys = ON;

-- Пользователи системы: оператор и администратор
CREATE TABLE IF NOT EXISTS users (
    user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,        -- имя для входа
    password_hash TEXT NOT NULL,               -- хеш пароля, не сам пароль
    role          TEXT NOT NULL DEFAULT 'operator'
                  CHECK (role IN ('operator', 'admin')),
    created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Воздушные суда: модель и вместимость (экономический/бизнес)
CREATE TABLE IF NOT EXISTS aircraft (
    aircraft_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    model          TEXT NOT NULL UNIQUE,
    seats_economy  INTEGER NOT NULL CHECK (seats_economy > 0),
    seats_business INTEGER NOT NULL CHECK (seats_business >= 0)
);

-- Маршрут: откуда-куда и расстояние. Уникальна пара городов
CREATE TABLE IF NOT EXISTS routes (
    route_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    from_city    TEXT NOT NULL,
    to_city      TEXT NOT NULL,
    distance_km  INTEGER NOT NULL CHECK (distance_km > 0),
    UNIQUE (from_city, to_city)
);

-- Рейс: конкретный перелёт по маршруту. status: запланирован/отменён/выполнен
CREATE TABLE IF NOT EXISTS flights (
    flight_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    route_id       INTEGER NOT NULL REFERENCES routes(route_id),
    aircraft_id    INTEGER NOT NULL REFERENCES aircraft(aircraft_id),
    flight_number  TEXT NOT NULL UNIQUE,
    departure_time TEXT NOT NULL,
    arrival_time   TEXT NOT NULL,
    base_price     REAL NOT NULL CHECK (base_price > 0),
    status         TEXT NOT NULL DEFAULT 'scheduled'
                   CHECK (status IN ('scheduled', 'cancelled', 'completed'))
);

-- Пассажир: ФИО, паспорт (уникальный — БР-6), контакты
CREATE TABLE IF NOT EXISTS passengers (
    passenger_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name       TEXT NOT NULL,
    passport_number TEXT NOT NULL UNIQUE,
    phone           TEXT,
    email           TEXT,
    birth_date      TEXT
);

-- Бронирование: связь пассажира с рейсом. status: активна/отменена
CREATE TABLE IF NOT EXISTS bookings (
    booking_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    passenger_id INTEGER NOT NULL REFERENCES passengers(passenger_id),
    flight_id    INTEGER NOT NULL REFERENCES flights(flight_id),
    booking_date TEXT NOT NULL DEFAULT (datetime('now')),
    status       TEXT NOT NULL DEFAULT 'active'
                 CHECK (status IN ('active', 'cancelled')),
    total_price  REAL NOT NULL CHECK (total_price >= 0)
);

-- Билет: выдаётся по бронированию один к одному (UNIQUE)
CREATE TABLE IF NOT EXISTS tickets (
    ticket_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id   INTEGER NOT NULL UNIQUE REFERENCES bookings(booking_id),
    seat_number  TEXT NOT NULL,               -- метка места, например 12A
    travel_class TEXT NOT NULL CHECK (travel_class IN ('economy', 'business')),
    price        REAL NOT NULL CHECK (price >= 0),
    issue_date   TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Индексы: быстрый поиск рейсов по маршруту/дате и проверка занятости мест
CREATE INDEX IF NOT EXISTS idx_flights_route_date ON flights (route_id, departure_time);
CREATE INDEX IF NOT EXISTS idx_bookings_flight_status ON bookings (flight_id, status);
CREATE INDEX IF NOT EXISTS idx_tickets_booking ON tickets (booking_id);
"""


# ---- Вспомогательные функции ----

def hash_password(password: str) -> str:
    """Хеш пароля: SHA-256 со статической солью (учебная реализация)."""
    return hashlib.sha256(("aviakassa_salt" + password).encode()).hexdigest()


def get_connection(db_path: str = DB_PATH) -> sqlite3.Connection:
    """Открыть соединение с БД. Row — чтобы получать столбцы как ключи словаря."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")   # включаем проверку внешних ключей
    return conn


def init_db(db_path: str = DB_PATH) -> None:
    """Создать все таблицы (можно вызывать много раз — IF NOT EXISTS)."""
    conn = get_connection(db_path)
    try:
        conn.executescript(SCHEMA)
        conn.commit()
    finally:
        conn.close()


def seed_db(conn: sqlite3.Connection) -> None:
    """Заполнить таблицы тестовыми данными для демонстрации и тестирования."""
    cur = conn.cursor()
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    # Пользователи: admin/admin — админ, operator/operator — оператор
    cur.executemany(
        "INSERT OR IGNORE INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        [("admin", hash_password("admin"), "admin"),
         ("operator", hash_password("operator"), "operator")],
    )

    # Самолёты с количеством мест каждого класса
    aircraft = [
        ("Airbus A320", 132, 12),
        ("Boeing 737-800", 150, 12),
        ("Sukhoi Superjet 100", 75, 8),
    ]
    cur.executemany(
        "INSERT OR IGNORE INTO aircraft (model, seats_economy, seats_business) VALUES (?, ?, ?)",
        aircraft,
    )
    ac_ids = {r["model"]: r["aircraft_id"] for r in conn.execute("SELECT * FROM aircraft")}

    # Маршруты (откуда-куда и расстояние)
    routes = [
        ("Москва", "Санкт-Петербург", 633),
        ("Москва", "Сочи", 1360),
        ("Санкт-Петербург", "Казань", 1520),
        ("Москва", "Казань", 797),
        ("Новосибирск", "Москва", 2800),
        ("Екатеринбург", "Москва", 1800),
        ("Москва", "Екатеринбург", 1800),
        ("Казань", "Москва", 797),
    ]
    cur.executemany(
        "INSERT OR IGNORE INTO routes (from_city, to_city, distance_km) VALUES (?, ?, ?)",
        routes,
    )
    route_ids = {(r["from_city"], r["to_city"]): r["route_id"]
                 for r in conn.execute("SELECT * FROM routes")}

    # Рейсы. days — сколько дней от сегодня, hour — час вылета, price — базовая цена
    flights = [
        (("Москва", "Санкт-Петербург"), "Airbus A320", "SU-1001", 1, 8, 4500),
        (("Москва", "Санкт-Петербург"), "Boeing 737-800", "SU-1003", 1, 19, 5200),
        (("Москва", "Санкт-Петербург"), "Airbus A320", "SU-1005", 2, 11, 4800),
        (("Москва", "Сочи"), "Boeing 737-800", "SU-2001", 1, 9, 8900),
        (("Москва", "Сочи"), "Airbus A320", "SU-2003", 3, 14, 9400),
        (("Москва", "Казань"), "Sukhoi Superjet 100", "SU-3001", 1, 7, 6100),
        (("Казань", "Москва"), "Sukhoi Superjet 100", "SU-3002", 2, 18, 5900),
        (("Санкт-Петербург", "Казань"), "Airbus A320", "SU-4001", 2, 10, 7200),
        (("Новосибирск", "Москва"), "Boeing 737-800", "SU-5001", 1, 6, 12500),
        (("Екатеринбург", "Москва"), "Airbus A320", "SU-6001", 1, 12, 9800),
        (("Москва", "Екатеринбург"), "Airbus A320", "SU-6002", 2, 9, 10100),
    ]
    for route, model, number, days, hour, price in flights:
        dep = today + timedelta(days=days, hours=hour)
        arr = dep + timedelta(hours=2, minutes=30)   # простой ~2.5 ч
        cur.execute(
            "INSERT OR IGNORE INTO flights (route_id, aircraft_id, flight_number, "
            "departure_time, arrival_time, base_price) VALUES (?, ?, ?, ?, ?, ?)",
            (route_ids[route], ac_ids[model], number,
             dep.strftime("%Y-%m-%d %H:%M"), arr.strftime("%Y-%m-%d %H:%M"), price),
        )

    # Пассажиры-демонстраторы
    cur.executemany(
        "INSERT OR IGNORE INTO passengers (full_name, passport_number, phone, email, birth_date) "
        "VALUES (?, ?, ?, ?, ?)",
        [
            ("Иванов Иван Петрович", "4501 234567", "+7 916 123-45-67", "ivanov@example.com", "1990-05-14"),
            ("Петрова Анна Сергеевна", "4502 345678", "+7 921 234-56-78", "petrova@example.com", "1988-11-02"),
            ("Сидоров Дмитрий Олегович", "4503 456789", "+7 903 345-67-89", "sidorov@example.com", "1995-03-21"),
        ],
    )
    conn.commit()


def ensure_database(db_path: str = DB_PATH) -> None:
    """Готовит БД к работе: создаёт таблицы и заполняет их, если пусты."""
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        if conn.execute("SELECT COUNT(*) FROM flights").fetchone()[0] == 0:
            seed_db(conn)
    finally:
        conn.close()
