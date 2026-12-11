# Бизнес-логика ИС «Авиакасса»
# Всё, что связано с бронированием: поиск рейсов, карты мест,
# расчёт цен, бронирование, отмена, администрирование, вход.

import re
import sqlite3
from datetime import datetime

from .database import DB_PATH, get_connection, hash_password

# Коэффициент класса для цены: эконом — как база, бизнес — на 1,8 больше
CLASS_COEF = {"economy": 1.0, "business": 1.8}
# Как эти классы называются на экране
CLASS_NAMES = {"economy": "Эконом", "business": "Бизнес"}

# Места в салоне: в каждом ряду 4 кресла A B C D
SEATS_PER_ROW = 4
ROW_LETTERS = "ABCD"


# Исключения: что-то пошло не так по правилам предметной области
class AviakassaError(Exception):
    """Базовая ошибка системы."""


class NotFoundError(AviakassaError):
    """Объект не найден (рейс, бронь)."""


class ValidationError(AviakassaError):
    """Некорректные входные данные."""


class BookingError(AviakassaError):
    """Нельзя забронировать (место занято, рейс отменён и т.п.)."""


# Работа со  seat-нотациями: метка места «12A» <-> порядковый номер 12*4+1=49
def seat_label(index: int) -> str:
    """С номера места получаем метку: 1 → 1A, 5 → 2A."""
    row = (index - 1) // SEATS_PER_ROW + 1
    letter = ROW_LETTERS[(index - 1) % SEATS_PER_ROW]
    return f"{row}{letter}"


def seat_index_from_label(label: str) -> int:
    """Обратно: из метки «12A» — номер места. Неправильная метка — ошибка."""
    m = re.fullmatch(r"(\d+)([A-D])", label.strip().upper())
    if not m:
        raise ValidationError(f"Некорректная метка места: {label!r}")
    return (int(m.group(1)) - 1) * SEATS_PER_ROW + ROW_LETTERS.index(m.group(2)) + 1


class AviakassaService:
    """Сервисный слой: все методы работают с одной БД, заданной в конструкторе."""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path

    def _connect(self) -> sqlite3.Connection:
        return get_connection(self.db_path)

    # ---------------- Справочники ----------------

    def list_cities(self) -> list:
        """Все города из маршрутов — для поля ввода «откуда/куда»."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT from_city AS city FROM routes "
                "UNION SELECT to_city FROM routes ORDER BY city"
            ).fetchall()
        return [r["city"] for r in rows]

    def list_routes(self) -> list:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM routes ORDER BY from_city, to_city").fetchall()
        return [dict(r) for r in rows]

    def list_aircraft(self) -> list:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM aircraft ORDER BY model").fetchall()
        return [dict(r) for r in rows]

    def list_passengers(self) -> list:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM passengers ORDER BY full_name").fetchall()
        return [dict(r) for r in rows]

    # ---------------- Поиск и свободные места ----------------

    def search_flights(self, from_city=None, to_city=None, date=None) -> list:
        """Поиск: рейсы по городу, городу и дате. Возвращает с свободными местами и ценами."""
        query = (
            "SELECT f.*, r.from_city, r.to_city, r.distance_km, "
            "a.model AS aircraft_model, a.seats_economy, a.seats_business "
            "FROM flights f "
            "JOIN routes r ON r.route_id = f.route_id "
            "JOIN aircraft a ON a.aircraft_id = f.aircraft_id "
            "WHERE f.status = 'scheduled'"   # видим только неотменённые рейсы
        )
        params = []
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
                f = dict(row)
                f["free_economy"] = self._free_count(
                    conn, f["flight_id"], "economy", f["seats_economy"], f["seats_business"])
                f["free_business"] = self._free_count(
                    conn, f["flight_id"], "business", f["seats_economy"], f["seats_business"])
                f["price_economy"] = self.calculate_price(f["flight_id"], "economy")
                f["price_business"] = self.calculate_price(f["flight_id"], "business")
                result.append(f)
        return result

    def get_flight(self, flight_id: int) -> dict:
        """Подробности рейса со связанными маршрутом и самолётом."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT f.*, r.from_city, r.to_city, r.distance_km, "
                "a.model AS aircraft_model, a.seats_economy, a.seats_business "
                "FROM flights f "
                "JOIN routes r ON r.route_id = f.route_id "
                "JOIN aircraft a ON a.aircraft_id = f.aircraft_id "
                "WHERE f.flight_id = ?", (flight_id,)
            ).fetchone()
        if row is None:
            raise NotFoundError(f"Рейс с ID {flight_id} не найден")
        return dict(row)

    @staticmethod
    def _occupied_seats(conn, flight_id: int) -> set:
        """Номера занятых мест рейса — из активных бронирований и билетов."""
        rows = conn.execute(
            "SELECT t.seat_number FROM tickets t "
            "JOIN bookings b ON b.booking_id = t.booking_id "
            "WHERE b.flight_id = ? AND b.status = 'active'", (flight_id,)
        ).fetchall()
        return {seat_index_from_label(r["seat_number"]) for r in rows}

    def _free_count(self, conn, flight_id, travel_class, seats_economy, seats_business) -> int:
        """Свободных мест рейса в заданном классе = вместимость − занятые."""
        taken = self._occupied_seats(conn, flight_id)
        if travel_class == "business":
            occupied = sum(1 for i in taken if i <= seats_business)
            return seats_business - occupied
        occupied = sum(1 for i in taken if i > seats_business)
        return seats_economy - occupied

    def count_free_seats(self, flight_id: int, travel_class: str) -> int:
        """Публичный вариант _free_count: считаем свободные места рейса."""
        f = self.get_flight(flight_id)
        with self._connect() as conn:
            return self._free_count(conn, flight_id, travel_class,
                                    f["seats_economy"], f["seats_business"])

    def get_seat_map(self, flight_id: int) -> list:
        """Карта мест рейса: для каждого места — метка, класс, занят/свободен, цена."""
        f = self.get_flight(flight_id)
        total = f["seats_economy"] + f["seats_business"]
        with self._connect() as conn:
            taken = self._occupied_seats(conn, flight_id)
        seats = []
        for i in range(1, total + 1):
            travel_class = "business" if i <= f["seats_business"] else "economy"
            seats.append({
                "index": i,
                "label": seat_label(i),
                "travel_class": travel_class,
                "occupied": i in taken,
                "price": self.calculate_price(flight_id, travel_class),
            })
        return seats

    # ---------------- Цена ----------------

    def calculate_price(self, flight_id: int, travel_class: str) -> float:
        """Цена билета = базовая цена рейса × коэффициент класса (БР-4)."""
        if travel_class not in CLASS_COEF:
            raise ValidationError(f"Неизвестный класс обслуживания: {travel_class}")
        f = self.get_flight(flight_id)
        return round(f["base_price"] * CLASS_COEF[travel_class], 2)

    # ---------------- Пассажиры ----------------

    def add_passenger(self, full_name, passport_number, phone="", email="", birth_date="") -> int:
        """Добавить пассажира. Если с таким паспортом уже есть — возвращаем старый ID (БР-6)."""
        with self._connect() as conn:
            passenger_id = self._add_passenger_row(
                conn, {"full_name": full_name, "passport_number": passport_number,
                       "phone": phone, "email": email, "birth_date": birth_date})
            conn.commit()
            return passenger_id

    # ---------------- Бронирование ----------------

    def _add_passenger_row(self, conn, passenger: dict) -> int:
        """Вставить пассажира в текущей транзакции (вспомогательная функция)."""
        full_name = (passenger.get("full_name", "") or "").strip()
        passport_number = (passenger.get("passport_number", "") or "").strip()
        if not full_name:
            raise ValidationError("Не указано ФИО пассажира")
        if not passport_number:
            raise ValidationError("Не указан номер паспорта")
        existing = conn.execute(
            "SELECT passenger_id FROM passengers WHERE passport_number = ?",
            (passport_number,)).fetchone()
        if existing:
            return existing["passenger_id"]
        cur = conn.execute(
            "INSERT INTO passengers (full_name, passport_number, phone, email, birth_date) "
            "VALUES (?, ?, ?, ?, ?)",
            (full_name, passport_number, passenger.get("phone", ""),
             passenger.get("email", ""), passenger.get("birth_date", ""))
        )
        return cur.lastrowid

    def create_bookings(self, flight_id: int, assignments: list) -> list:
        """Бронирование нескольких мест сразу для нескольких пассажиров.

        assignments — список (seat, travel_class, passenger):
        место, класс и данные пассажира. Все места проверяются
        предварительно, а все брони и билеты создаются в одной транзакции:
        либо все брони создаются, либо ни одной.
        """
        if not assignments:
            raise ValidationError("Не выбрано ни одного места")

        flight = self.get_flight(flight_id)
        if flight["status"] != "scheduled":
            raise BookingError(f"Рейс {flight['flight_number']} недоступен для бронирования")
        total = flight["seats_economy"] + flight["seats_business"]

        with self._connect() as conn:
            taken = self._occupied_seats(conn, flight_id)
            # Предварительная проверка всех мест и пассажиров
            plan = []
            for seat, travel_class, passenger in assignments:
                if travel_class not in CLASS_COEF:
                    raise ValidationError(f"Неизвестный класс обслуживания: {travel_class}")
                seat_idx = seat_index_from_label(seat)
                if seat_idx < 1 or seat_idx > total:
                    raise BookingError(f"Места {seat} нет на этом рейсе")
                if ("business" if seat_idx <= flight["seats_business"] else "economy") != travel_class:
                    raise BookingError(f"Место {seat} не соответствует классу")
                if seat_idx in taken:
                    raise BookingError(f"Место {seat} уже занято")
                plan.append((seat_idx, travel_class, passenger))
            # Проверка пассажиров
            plan = [
                (seat_idx, travel_class, self._add_passenger_row(conn, passenger))
                for seat_idx, travel_class, passenger in plan
            ]
            # Все проверки прошли — создаем брони и билеты одной транзакцией
            booking_ids = []
            for seat_idx, travel_class, passenger_id in plan:
                price = self.calculate_price(flight_id, travel_class)
                cur = conn.execute(
                    "INSERT INTO bookings (passenger_id, flight_id, total_price) "
                    "VALUES (?, ?, ?)",
                    (passenger_id, flight_id, price))
                booking_id = cur.lastrowid
                conn.execute(
                    "INSERT INTO tickets (booking_id, seat_number, travel_class, price) "
                    "VALUES (?, ?, ?, ?)",
                    (booking_id, seat_label(seat_idx), travel_class, price))
                booking_ids.append(booking_id)
            conn.commit()
        return [self.get_booking(bid) for bid in booking_ids]

    def create_booking(self, passenger: dict, flight_id: int, seat: str, travel_class: str) -> dict:
        """Основная функция: проверки, затем бронь + билет одной транзакцией."""
        f = self.get_flight(flight_id)
        # БР-2: бронируем только на запланированные рейсы
        if f["status"] != "scheduled":
            raise BookingError(f"Рейс {f['flight_number']} недоступен для бронирования")
        if travel_class not in CLASS_COEF:
            raise ValidationError(f"Неизвестный класс обслуживания: {travel_class}")

        seat_idx = seat_index_from_label(seat)
        total = f["seats_economy"] + f["seats_business"]
        # Место должно существовать на этом самолёте
        if seat_idx < 1 or seat_idx > total:
            raise BookingError(f"Места {seat} нет на этом рейсе")
        # БР-3: класс места задаётся его позицией в салоне
        if ("business" if seat_idx <= f["seats_business"] else "economy") != travel_class:
            raise BookingError(
                f"Место {seat} относится к классу "
                f"«{CLASS_NAMES['business' if seat_idx <= f['seats_business'] else 'economy']}»,"
                f" а выбран «{CLASS_NAMES[travel_class]}»")

        price = self.calculate_price(flight_id, travel_class)
        with self._connect() as conn:
            # БР-1: место не должно быть занято активной броью
            if seat_idx in self._occupied_seats(conn, flight_id):
                raise BookingError(f"Место {seat} уже занято")
            passenger_id = self.add_passenger(
                passenger.get("full_name", ""), passenger.get("passport_number", ""),
                passenger.get("phone", ""), passenger.get("email", ""),
                passenger.get("birth_date", ""))
            try:
                # Бронь и билет записываем в одной транзакции: либо оба, либо ни одного
                cur = conn.execute(
                    "INSERT INTO bookings (passenger_id, flight_id, total_price) VALUES (?, ?, ?)",
                    (passenger_id, flight_id, price))
                booking_id = cur.lastrowid
                conn.execute(
                    "INSERT INTO tickets (booking_id, seat_number, travel_class, price) "
                    "VALUES (?, ?, ?, ?)",
                    (booking_id, seat_label(seat_idx), travel_class, price))
                conn.commit()
            except sqlite3.IntegrityError as exc:
                conn.rollback()
                raise BookingError(f"Ошибка бронирования: {exc}") from exc
        return self.get_booking(booking_id)

    def get_booking(self, booking_id: int) -> dict:
        """Полные данные брони: пассажир, рейс, место, цена."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT b.*, p.full_name, p.passport_number, "
                "f.flight_number, f.departure_time, f.arrival_time, "
                "r.from_city, r.to_city, "
                "t.seat_number, t.travel_class, t.price AS ticket_price "
                "FROM bookings b "
                "JOIN passengers p ON p.passenger_id = b.passenger_id "
                "JOIN flights f ON f.flight_id = b.flight_id "
                "JOIN routes r ON r.route_id = f.route_id "
                "JOIN tickets t ON t.booking_id = b.booking_id "
                "WHERE b.booking_id = ?", (booking_id,)
            ).fetchone()
        if row is None:
            raise NotFoundError(f"Бронирование с ID {booking_id} не найдено")
        return dict(row)

    def list_bookings(self, status=None, passenger_id=None) -> list:
        """Список броней, можно фильтровать по статусу и пассажиру."""
        query = (
            "SELECT b.*, p.full_name, p.passport_number, "
            "f.flight_number, f.departure_time, "
            "r.from_city, r.to_city, t.seat_number, t.travel_class "
            "FROM bookings b "
            "JOIN passengers p ON p.passenger_id = b.passenger_id "
            "JOIN flights f ON f.flight_id = b.flight_id "
            "JOIN routes r ON r.route_id = f.route_id "
            "JOIN tickets t ON t.booking_id = b.booking_id "
            "WHERE 1 = 1"
        )
        params = []
        if status:
            query += " AND b.status = ?"
            params.append(status)
        if passenger_id:
            query += " AND b.passenger_id = ?"
            params.append(passenger_id)
        query += " ORDER BY b.booking_date DESC"
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]

    # ---------------- Отмена брони ----------------

    def cancel_booking(self, booking_id: int) -> dict:
        """Отменить бронь: статус active → cancelled, место освобождается (БР-5)."""
        booking = self.get_booking(booking_id)
        if booking["status"] != "active":
            raise BookingError(f"Бронирование №{booking_id} уже отменено")
        with self._connect() as conn:
            conn.execute("UPDATE bookings SET status = 'cancelled' WHERE booking_id = ?",
                         (booking_id,))
            conn.commit()
        return self.get_booking(booking_id)

    # ---------------- Администрирование рейсов ----------------

    def add_flight(self, route_id, aircraft_id, flight_number, departure_time, arrival_time, base_price) -> int:
        """Добавить рейс. Проверяем: номер, цена, формат времени, прибытие после вылета (БР-8)."""
        if not flight_number or not flight_number.strip():
            raise ValidationError("Не указан номер рейса")
        if base_price <= 0:
            raise ValidationError("Базовая цена должна быть положительной")
        try:
            dep = datetime.strptime(departure_time, "%Y-%m-%d %H:%M")
            arr = datetime.strptime(arrival_time, "%Y-%m-%d %H:%M")
        except ValueError as exc:
            raise ValidationError("Время должно быть в формате ГГГГ-ММ-ДД ЧЧ:ММ") from exc
        if arr <= dep:
            raise ValidationError("Время прибытия должно быть позже вылета")
        with self._connect() as conn:
            try:
                cur = conn.execute(
                    "INSERT INTO flights (route_id, aircraft_id, flight_number, "
                    "departure_time, arrival_time, base_price) VALUES (?, ?, ?, ?, ?, ?)",
                    (route_id, aircraft_id, flight_number.strip(),
                     departure_time, arrival_time, base_price))
                conn.commit()
                return cur.lastrowid
            except sqlite3.IntegrityError as exc:
                raise ValidationError(f"Ошибка добавления рейса: {exc}") from exc

    def cancel_flight(self, flight_id: int) -> dict:
        """Отменить рейс (статус → cancelled). Все активные брони на него остаются, но недоступны."""
        self.get_flight(flight_id)
        with self._connect() as conn:
            conn.execute("UPDATE flights SET status = 'cancelled' WHERE flight_id = ?",
                         (flight_id,))
            conn.commit()
        return self.get_flight(flight_id)

    def list_all_flights(self) -> list:
        """Все рейсы с маршрутом и самолётом — для страницы админа."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT f.*, r.from_city, r.to_city, a.model AS aircraft_model "
                "FROM flights f "
                "JOIN routes r ON r.route_id = f.route_id "
                "JOIN aircraft a ON a.aircraft_id = f.aircraft_id "
                "ORDER BY f.departure_time").fetchall()
        return [dict(r) for r in rows]

    # ---------------- Вход ----------------

    def authenticate(self, username: str, password: str):
        """Проверить пароль: сравниваем хеш. Неверные данные — None."""
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if row is None or row["password_hash"] != hash_password(password):
            return None
        return dict(row)
