"""Модуль работы с базой данных ИС «Авиакасса».

Содержит DDL-схему (7 таблиц), функции подключения, инициализации
и наполнения демонстрационными данными.

Выбор SQLite обоснован в разделе 1.4 пояснительной записки:
встроенная реляционная СУБД, не требующая установки сервера,
полная поддержка транзакций, внешних ключей и нормализации до 3НФ.
"""

from __future__ import annotations

import hashlib
import os
import sqlite3
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "aviakassa.db")

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL DEFAULT 'operator'
                  CHECK (role IN ('operator', 'admin')),
    created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS aircraft (
    aircraft_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    model          TEXT NOT NULL UNIQUE,
    seats_economy  INTEGER NOT NULL CHECK (seats_economy > 0),
    seats_business INTEGER NOT NULL CHECK (seats_business >= 0)
);

CREATE TABLE IF NOT EXISTS routes (
    route_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    from_city  TEXT NOT NULL,
    to_city    TEXT NOT NULL,
    distance_km INTEGER NOT NULL CHECK (distance_km > 0),
    UNIQUE (from_city, to_city)
);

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

CREATE TABLE IF NOT EXISTS passengers (
    passenger_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name       TEXT NOT NULL,
    passport_number TEXT NOT NULL UNIQUE,
    phone           TEXT,
    email           TEXT,
    birth_date      TEXT
);

CREATE TABLE IF NOT EXISTS bookings (
    booking_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    passenger_id INTEGER NOT NULL REFERENCES passengers(passenger_id),
    flight_id    INTEGER NOT NULL REFERENCES flights(flight_id),
    booking_date TEXT NOT NULL DEFAULT (datetime('now')),
    status       TEXT NOT NULL DEFAULT 'active'
                 CHECK (status IN ('active', 'cancelled')),
    total_price  REAL NOT NULL CHECK (total_price >= 0)
);

CREATE TABLE IF NOT EXISTS tickets (
    ticket_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id   INTEGER NOT NULL UNIQUE REFERENCES bookings(booking_id),
    seat_number  TEXT NOT NULL,
    travel_class TEXT NOT NULL CHECK (travel_class IN ('economy', 'business')),
    price        REAL NOT NULL CHECK (price >= 0),
    issue_date   TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_flights_route_date
    ON flights (route_id, departure_time);
CREATE INDEX IF NOT EXISTS idx_bookings_flight_status
    ON bookings (flight_id, status);
CREATE INDEX IF NOT EXISTS idx_tickets_booking
    ON tickets (booking_id);
"""


def hash_password(password: str) -> str:
    """Хеширование пароля (учебная реализация: SHA-256 с солью)."""
    salt = "aviakassa_salt"
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


def get_connection(db_path: str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Открыть соединение с БД с включёнными внешними ключами."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path: str = DEFAULT_DB_PATH) -> None:
    """Создать все таблицы (идемпотентно)."""
    conn = get_connection(db_path)
    try:
        conn.executescript(SCHEMA)
        conn.commit()
    finally:
        conn.close()


def seed_db(conn: sqlite3.Connection) -> None:
    """Наполнить БД демонстрационными данными.

    Даты рейсов генерируются относительно текущей даты, чтобы данные
    всегда оставались актуальными при демонстрации.
    """
    cur = conn.cursor()
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    # --- Пользователи -------------------------------------------------------
    cur.executemany(
        "INSERT OR IGNORE INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        [
            ("admin", hash_password("admin"), "admin"),
            ("operator", hash_password("operator"), "operator"),
        ],
    )

    # --- Самолёты -----------------------------------------------------------
    aircraft = [
        ("Airbus A320", 132, 12),
        ("Boeing 737-800", 150, 12),
        ("Sukhoi Superjet 100", 75, 8),
    ]
    cur.executemany(
        "INSERT OR IGNORE INTO aircraft (model, seats_economy, seats_business) VALUES (?, ?, ?)",
        aircraft,
    )
    ac_ids = {
        row["model"]: row["aircraft_id"]
        for row in conn.execute("SELECT * FROM aircraft")
    }

    # --- Маршруты -----------------------------------------------------------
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
    route_ids = {
        (row["from_city"], row["to_city"]): row["route_id"]
        for row in conn.execute("SELECT * FROM routes")
    }

    # --- Рейсы --------------------------------------------------------------
    # (маршрут, самолёт, номер рейса, дни от сегодня, час вылета, базовая цена)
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
    for (route, model, number, days, hour, price) in flights:
        dep = today + timedelta(days=days, hours=hour)
        arr = dep + timedelta(hours=2, minutes=30)
        cur.execute(
            """INSERT OR IGNORE INTO flights
               (route_id, aircraft_id, flight_number, departure_time,
                arrival_time, base_price)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                route_ids[route],
                ac_ids[model],
                number,
                dep.strftime("%Y-%m-%d %H:%M"),
                arr.strftime("%Y-%m-%d %H:%M"),
                price,
            ),
        )

    # --- Пассажиры ----------------------------------------------------------
    passengers = [
        ("Иванов Иван Петрович", "4501 234567", "+7 916 123-45-67",
         "ivanov@example.com", "1990-05-14"),
        ("Петрова Анна Сергеевна", "4502 345678", "+7 921 234-56-78",
         "petrova@example.com", "1988-11-02"),
        ("Сидоров Дмитрий Олегович", "4503 456789", "+7 903 345-67-89",
         "sidorov@example.com", "1995-03-21"),
    ]
    cur.executemany(
        """INSERT OR IGNORE INTO passengers
           (full_name, passport_number, phone, email, birth_date)
           VALUES (?, ?, ?, ?, ?)""",
        passengers,
    )

    conn.commit()


def ensure_database(db_path: str = DEFAULT_DB_PATH) -> None:
    """Создать БД и наполнить её, если таблицы пусты."""
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        count = conn.execute("SELECT COUNT(*) AS c FROM flights").fetchone()["c"]
        if count == 0:
            seed_db(conn)
    finally:
        conn.close()
