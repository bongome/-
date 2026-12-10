"""Бизнес-логика ИС «Авиакасса».

Класс AviakassaService инкапсулирует все операции предметной области:
поиск рейсов, построение карты мест, расчёт стоимости билета с учётом
класса обслуживания, бронирование и отмену брони.

Стоимость билета рассчитывается по формуле:

    price = base_price * class_coef,

где class_coef = 1.0 для экономического класса и 1.8 для
бизнес-класса. Базовая цена рейса зависит от маршрута
(расстояние, спрос) и задаётся при создании рейса.
"""

from __future__ import annotations

import re
import sqlite3
from datetime import datetime

from .database import DEFAULT_DB_PATH, get_connection, hash_password

# Коэффициенты класса обслуживания
CLASS_COEF = {"economy": 1.0, "business": 1.8}
CLASS_NAMES = {"economy": "Эконом", "business": "Бизнес"}

SEATS_PER_ROW = 4
ROW_LETTERS = "ABCD"


class AviakassaError(Exception):
    """Базовое исключение предметной области."""


class NotFoundError(AviakassaError):
    """Запрашиваемый объект не найден."""


class ValidationError(AviakassaError):
    """Некорректные входные данные."""


class BookingError(AviakassaError):
    """Ошибка бронирования (место занято, рейс отменён и т.д.)."""


def seat_label(seat_index: int) -> str:
    """Метка места по порядковому номеру: ряд + буква (1A, 1B, ...)."""
    row = (seat_index - 1) // SEATS_PER_ROW + 1
    letter = ROW_LETTERS[(seat_index - 1) % SEATS_PER_ROW]
    return f"{row}{letter}"


def seat_index_from_label(label: str) -> int:
    """Обратное преобразование метки места в порядковый номер."""
    match = re.fullmatch(r"(\d+)([A-D])", label.strip().upper())
    if not match:
        raise ValidationError(f"Некорректная метка места: {label!r}")
    row, letter = int(match.group(1)), match.group(2)
    return (row - 1) * SEATS_PER_ROW + ROW_LETTERS.index(letter) + 1


class AviakassaService:
    """Сервисный слой системы бронирования авиабилетов."""

    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        self.db_path = db_path

    # ------------------------------------------------------------------
    # Вспомогательные методы
    # ------------------------------------------------------------------
    def _connect(self) -> sqlite3.Connection:
        return get_connection(self.db_path)

    @staticmethod
    def _row_to_dict(row: sqlite3.Row) -> dict:
        return dict(row)

    # ------------------------------------------------------------------
    # Справочники
    # ------------------------------------------------------------------
    def list_cities(self) -> list[str]:
        """Список всех городов (пунктов отправления и прибытия)."""
        with self._connect() as conn:
            rows = conn.execute(
                """SELECT from_city AS city FROM routes
                   UNION SELECT to_city FROM routes ORDER BY city"""
            ).fetchall()
        return [r["city"] for r in rows]

    def list_routes(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM routes ORDER BY from_city, to_city"
            ).fetchall()
        return [self._row_to_dict(r) for r in rows]

    def list_aircraft(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM aircraft ORDER BY model").fetchall()
        return [self._row_to_dict(r) for r in rows]

    def list_passengers(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM passengers ORDER BY full_name"
            ).fetchall()
        return [self._row_to_dict(r) for r in rows]

    # ------------------------------------------------------------------
    # Поиск рейсов и свободные места
    # ------------------------------------------------------------------
    def search_flights(
        self,
        from_city: str | None = None,
        to_city: str | None = None,
        date: str | None = None,
    ) -> list[dict]:
        """Поиск рейсов по маршруту и дате вылета.

        Возвращает список рейсов с количеством свободных мест
        в каждом классе обслуживания.
        """
        query = """
            SELECT f.*, r.from_city, r.to_city, r.distance_km,
                   a.model AS aircraft_model,
                   a.seats_economy, a.seats_business
            FROM flights f
            JOIN routes r   ON r.route_id = f.route_id
            JOIN aircraft a ON a.aircraft_id = f.aircraft_id
            WHERE f.status = 'scheduled'
        """
        params: list = []
        if from_city:
            query += " AND r.from_city = ?"
            params.append(from_city)
        if to_city:
            query += " AND r.to_city = ?"
            params.append(to_city)
        if date:
            query += " AND date(f.departure_time) = date(?)"
            params.append(date)
        query += " ORDER BY f.departure_time"

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
            result = []
            for row in rows:
                flight = self._row_to_dict(row)
                flight["free_economy"] = self._free_seats_count(
                    conn, flight["flight_id"], "economy",
                    flight["seats_economy"], flight["seats_business"],
                )
                flight["free_business"] = self._free_seats_count(
                    conn, flight["flight_id"], "business",
                    flight["seats_economy"], flight["seats_business"],
                )
                flight["price_economy"] = self.calculate_price(
                    flight["flight_id"], "economy"
                )
                flight["price_business"] = self.calculate_price(
                    flight["flight_id"], "business"
                )
                result.append(flight)
        return result

    def get_flight(self, flight_id: int) -> dict:
        """Подробная информация о рейсе."""
        with self._connect() as conn:
            row = conn.execute(
                """SELECT f.*, r.from_city, r.to_city, r.distance_km,
                          a.model AS aircraft_model,
                          a.seats_economy, a.seats_business
                   FROM flights f
                   JOIN routes r   ON r.route_id = f.route_id
                   JOIN aircraft a ON a.aircraft_id = f.aircraft_id
                   WHERE f.flight_id = ?""",
                (flight_id,),
            ).fetchone()
        if row is None:
            raise NotFoundError(f"Рейс с ID {flight_id} не найден")
        return self._row_to_dict(row)

    @staticmethod
    def _occupied_seat_indexes(conn: sqlite3.Connection, flight_id: int) -> set[int]:
        """Множество порядковых номеров занятых мест на рейсе."""
        rows = conn.execute(
            """SELECT t.seat_number
               FROM tickets t
               JOIN bookings b ON b.booking_id = t.booking_id
               WHERE b.flight_id = ? AND b.status = 'active'""",
            (flight_id,),
        ).fetchall()
        return {seat_index_from_label(r["seat_number"]) for r in rows}

    @staticmethod
    def _free_seats_count(
        conn: sqlite3.Connection,
        flight_id: int,
        travel_class: str,
        seats_economy: int,
        seats_business: int,
    ) -> int:
        occupied = AviakassaService._occupied_seat_indexes(conn, flight_id)
        if travel_class == "business":
            total = seats_business
            taken = sum(1 for i in occupied if i <= seats_business)
        else:
            total = seats_economy
            taken = sum(1 for i in occupied if i > seats_business)
        return total - taken

    def count_free_seats(self, flight_id: int, travel_class: str) -> int:
        """Количество свободных мест заданного класса на рейсе."""
        flight = self.get_flight(flight_id)
        with self._connect() as conn:
            return self._free_seats_count(
                conn, flight_id, travel_class,
                flight["seats_economy"], flight["seats_business"],
            )

    def get_seat_map(self, flight_id: int) -> list[dict]:
        """Карта мест рейса: каждое место с меткой, классом и статусом."""
        flight = self.get_flight(flight_id)
        total = flight["seats_economy"] + flight["seats_business"]
        with self._connect() as conn:
            occupied = self._occupied_seat_indexes(conn, flight_id)
        seats = []
        for idx in range(1, total + 1):
            travel_class = (
                "business" if idx <= flight["seats_business"] else "economy"
            )
            seats.append(
                {
                    "index": idx,
                    "label": seat_label(idx),
                    "travel_class": travel_class,
                    "occupied": idx in occupied,
                    "price": self.calculate_price(flight_id, travel_class),
                }
            )
        return seats

    # ------------------------------------------------------------------
    # Расчёт стоимости
    # ------------------------------------------------------------------
    def calculate_price(self, flight_id: int, travel_class: str) -> float:
        """Стоимость билета: базовая цена рейса × коэффициент класса."""
        if travel_class not in CLASS_COEF:
            raise ValidationError(f"Неизвестный класс обслуживания: {travel_class}")
        flight = self.get_flight(flight_id)
        return round(flight["base_price"] * CLASS_COEF[travel_class], 2)

    # ------------------------------------------------------------------
    # Пассажиры
    # ------------------------------------------------------------------
    def add_passenger(
        self,
        full_name: str,
        passport_number: str,
        phone: str = "",
        email: str = "",
        birth_date: str = "",
    ) -> int:
        """Добавить пассажира, вернуть его ID."""
        full_name = (full_name or "").strip()
        passport_number = (passport_number or "").strip()
        if not full_name:
            raise ValidationError("Не указано ФИО пассажира")
        if not passport_number:
            raise ValidationError("Не указан номер паспорта")
        with self._connect() as conn:
            existing = conn.execute(
                "SELECT passenger_id FROM passengers WHERE passport_number = ?",
                (passport_number,),
            ).fetchone()
            if existing:
                return existing["passenger_id"]
            cur = conn.execute(
                """INSERT INTO passengers
                   (full_name, passport_number, phone, email, birth_date)
                   VALUES (?, ?, ?, ?, ?)""",
                (full_name, passport_number, phone, email, birth_date),
            )
            conn.commit()
            return cur.lastrowid

    # ------------------------------------------------------------------
    # Бронирование
    # ------------------------------------------------------------------
    def create_booking(
        self,
        passenger: dict,
        flight_id: int,
        seat_label_value: str,
        travel_class: str,
    ) -> dict:
        """Создать бронирование и билет.

        Проверки: рейс существует и не отменён; место существует,
        соответствует классу и свободно; данные пассажира корректны.
        Возвращает словарь с данными брони и билета.
        """
        flight = self.get_flight(flight_id)
        if flight["status"] != "scheduled":
            raise BookingError(
                f"Рейс {flight['flight_number']} недоступен для бронирования "
                f"(статус: {flight['status']})"
            )
        if travel_class not in CLASS_COEF:
            raise ValidationError(f"Неизвестный класс обслуживания: {travel_class}")

        seat_idx = seat_index_from_label(seat_label_value)
        total = flight["seats_economy"] + flight["seats_business"]
        if seat_idx < 1 or seat_idx > total:
            raise BookingError(f"Места {seat_label_value} нет на этом рейсе")

        seat_class = (
            "business" if seat_idx <= flight["seats_business"] else "economy"
        )
        if seat_class != travel_class:
            raise BookingError(
                f"Место {seat_label_value} относится к классу "
                f"«{CLASS_NAMES[seat_class]}», а выбран класс "
                f"«{CLASS_NAMES[travel_class]}»"
            )

        price = self.calculate_price(flight_id, travel_class)

        with self._connect() as conn:
            occupied = self._occupied_seat_indexes(conn, flight_id)
            if seat_idx in occupied:
                raise BookingError(f"Место {seat_label_value} уже занято")

            passenger_id = self.add_passenger(
                passenger.get("full_name", ""),
                passenger.get("passport_number", ""),
                passenger.get("phone", ""),
                passenger.get("email", ""),
                passenger.get("birth_date", ""),
            )

            try:
                cur = conn.execute(
                    """INSERT INTO bookings (passenger_id, flight_id, total_price)
                       VALUES (?, ?, ?)""",
                    (passenger_id, flight_id, price),
                )
                booking_id = cur.lastrowid
                conn.execute(
                    """INSERT INTO tickets
                       (booking_id, seat_number, travel_class, price)
                       VALUES (?, ?, ?, ?)""",
                    (booking_id, seat_label(seat_idx), travel_class, price),
                )
                conn.commit()
            except sqlite3.IntegrityError as exc:
                conn.rollback()
                raise BookingError(f"Ошибка бронирования: {exc}") from exc

        return self.get_booking(booking_id)

    def get_booking(self, booking_id: int) -> dict:
        """Данные бронирования вместе с билетом и рейсом."""
        with self._connect() as conn:
            row = conn.execute(
                """SELECT b.*, p.full_name, p.passport_number,
                          f.flight_number, f.departure_time, f.arrival_time,
                          r.from_city, r.to_city,
                          t.seat_number, t.travel_class, t.price AS ticket_price
                   FROM bookings b
                   JOIN passengers p ON p.passenger_id = b.passenger_id
                   JOIN flights f    ON f.flight_id = b.flight_id
                   JOIN routes r     ON r.route_id = f.route_id
                   JOIN tickets t    ON t.booking_id = b.booking_id
                   WHERE b.booking_id = ?""",
                (booking_id,),
            ).fetchone()
        if row is None:
            raise NotFoundError(f"Бронирование с ID {booking_id} не найдено")
        return self._row_to_dict(row)

    def list_bookings(
        self, status: str | None = None, passenger_id: int | None = None
    ) -> list[dict]:
        """Список бронирований (фильтр по статусу и/или пассажиру)."""
        query = """
            SELECT b.*, p.full_name, p.passport_number,
                   f.flight_number, f.departure_time,
                   r.from_city, r.to_city,
                   t.seat_number, t.travel_class
            FROM bookings b
            JOIN passengers p ON p.passenger_id = b.passenger_id
            JOIN flights f    ON f.flight_id = b.flight_id
            JOIN routes r     ON r.route_id = f.route_id
            JOIN tickets t    ON t.booking_id = b.booking_id
            WHERE 1 = 1
        """
        params: list = []
        if status:
            query += " AND b.status = ?"
            params.append(status)
        if passenger_id:
            query += " AND b.passenger_id = ?"
            params.append(passenger_id)
        query += " ORDER BY b.booking_date DESC"
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [self._row_to_dict(r) for r in rows]

    # ------------------------------------------------------------------
    # Отмена брони
    # ------------------------------------------------------------------
    def cancel_booking(self, booking_id: int) -> dict:
        """Отменить бронирование: статус → cancelled, место освобождается."""
        booking = self.get_booking(booking_id)
        if booking["status"] != "active":
            raise BookingError(
                f"Бронирование №{booking_id} уже отменено "
                f"(статус: {booking['status']})"
            )
        with self._connect() as conn:
            conn.execute(
                "UPDATE bookings SET status = 'cancelled' WHERE booking_id = ?",
                (booking_id,),
            )
            conn.commit()
        return self.get_booking(booking_id)

    # ------------------------------------------------------------------
    # Администрирование рейсов
    # ------------------------------------------------------------------
    def add_flight(
        self,
        route_id: int,
        aircraft_id: int,
        flight_number: str,
        departure_time: str,
        arrival_time: str,
        base_price: float,
    ) -> int:
        """Добавить новый рейс, вернуть его ID."""
        if not flight_number or not flight_number.strip():
            raise ValidationError("Не указан номер рейса")
        if base_price <= 0:
            raise ValidationError("Базовая цена должна быть положительной")
        try:
            dep = datetime.strptime(departure_time, "%Y-%m-%d %H:%M")
            arr = datetime.strptime(arrival_time, "%Y-%m-%d %H:%M")
        except ValueError as exc:
            raise ValidationError(
                "Дата и время должны быть в формате ГГГГ-ММ-ДД ЧЧ:ММ"
            ) from exc
        if arr <= dep:
            raise ValidationError("Время прибытия должно быть позже времени вылета")
        with self._connect() as conn:
            try:
                cur = conn.execute(
                    """INSERT INTO flights
                       (route_id, aircraft_id, flight_number, departure_time,
                        arrival_time, base_price)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (route_id, aircraft_id, flight_number.strip(),
                     departure_time, arrival_time, base_price),
                )
                conn.commit()
                return cur.lastrowid
            except sqlite3.IntegrityError as exc:
                raise ValidationError(f"Ошибка добавления рейса: {exc}") from exc

    def cancel_flight(self, flight_id: int) -> dict:
        """Отменить рейс (статус → cancelled)."""
        flight = self.get_flight(flight_id)
        with self._connect() as conn:
            conn.execute(
                "UPDATE flights SET status = 'cancelled' WHERE flight_id = ?",
                (flight_id,),
            )
            conn.commit()
        return self.get_flight(flight_id)

    def list_all_flights(self) -> list[dict]:
        """Все рейсы (для административного раздела)."""
        with self._connect() as conn:
            rows = conn.execute(
                """SELECT f.*, r.from_city, r.to_city, a.model AS aircraft_model
                   FROM flights f
                   JOIN routes r   ON r.route_id = f.route_id
                   JOIN aircraft a ON a.aircraft_id = f.aircraft_id
                   ORDER BY f.departure_time"""
            ).fetchall()
        return [self._row_to_dict(r) for r in rows]

    # ------------------------------------------------------------------
    # Аутентификация
    # ------------------------------------------------------------------
    def authenticate(self, username: str, password: str) -> dict | None:
        """Проверить учётные данные оператора. None — при неудаче."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE username = ?", (username,)
            ).fetchone()
        if row is None or row["password_hash"] != hash_password(password):
            return None
        return self._row_to_dict(row)
