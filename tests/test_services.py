"""Тестирование ИС «Авиакасса».

Тест-кейсы (16 шт.):
    TC-01  Поиск рейсов по маршруту возвращает только подходящие рейсы
    TC-02  Поиск по несуществующему маршруту возвращает пустой список
    TC-03  Поиск по дате фильтрует рейсы по дню вылета
    TC-04  Начальное число свободных мест соответствует вместимости
    TC-05  Расчёт стоимости экономического класса (коэффициент 1.0)
    TC-06  Расчёт стоимости бизнес-класса (коэффициент 1.8)
    TC-07  Успешное бронирование создаёт бронь и билет
    TC-08  Бронирование занятого места отклоняется
    TC-09  Бронирование места несоответствующего класса отклоняется
    TC-10  Бронирование с пустым ФИО отклоняется
    TC-11  Бронирование на отменённый рейс отклоняется
    TC-12  Отмена брони освобождает место
    TC-13  Повторная отмена брони отклоняется
    TC-14  Отмена несуществующей брони отклоняется
    TC-15  Карта мест корректно помечает занятые места
    TC-16  Аутентификация: верный и неверный пароль
    TC-17  Групповое бронирование: несколько мест для разных пассажиров
    TC-18  Групповое бронирование: если место занято — ни одна бронь не создаётся
    TC-19  Групповое бронирование без данных пассажира отклоняется

Тестовые сценарии:
    TS-1   Полный цикл бронирования (поиск → выбор → бронь → проверка)
    TS-2   Бронирование и отмена (бронь → отмена → повторная бронь того же места)
    TS-3   Обработка ошибочных ситуаций (двойная бронь, отменённый рейс)

Запуск:  python -m unittest tests.test_services -v
"""

import os
import tempfile
import unittest
from datetime import date, timedelta

from aviakassa.database import ensure_database
from aviakassa.services import (
    AviakassaError,
    AviakassaService,
    BookingError,
    NotFoundError,
    ValidationError,
)


class AviakassaTestCase(unittest.TestCase):
    """Базовый класс: изолированная временная БД на каждый тест."""

    def setUp(self):
        fd, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        os.unlink(self.db_path)  # ensure_database создаст файл заново
        ensure_database(self.db_path)
        self.service = AviakassaService(self.db_path)

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def _first_flight(self, from_city="Москва", to_city="Санкт-Петербург"):
        flights = self.service.search_flights(from_city, to_city)
        self.assertTrue(flights, "В тестовых данных должен быть рейс")
        return flights[0]

    @staticmethod
    def _passenger(num=1):
        return {
            "full_name": f"Тестовый Пассажир {num}",
            "passport_number": f"9999 {num:06d}",
            "phone": "+7 900 000-00-00",
            "email": f"test{num}@example.com",
            "birth_date": "1990-01-01",
        }


class TestSearch(AviakassaTestCase):
    def test_tc01_search_by_route(self):
        """TC-01: поиск по маршруту возвращает только подходящие рейсы."""
        flights = self.service.search_flights("Москва", "Санкт-Петербург")
        self.assertGreater(len(flights), 0)
        for f in flights:
            self.assertEqual(f["from_city"], "Москва")
            self.assertEqual(f["to_city"], "Санкт-Петербург")

    def test_tc02_search_no_results(self):
        """TC-02: поиск по несуществующему маршруту — пустой список."""
        flights = self.service.search_flights("Москва", "Владивосток")
        self.assertEqual(flights, [])

    def test_tc03_search_by_date(self):
        """TC-03: фильтр по дате вылета."""
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        flights = self.service.search_flights("Москва", "Санкт-Петербург", tomorrow)
        self.assertGreater(len(flights), 0)
        for f in flights:
            self.assertTrue(f["departure_time"].startswith(tomorrow))
        other_day = (date.today() + timedelta(days=30)).isoformat()
        self.assertEqual(
            self.service.search_flights("Москва", "Санкт-Петербург", other_day), []
        )

    def test_tc04_initial_free_seats(self):
        """TC-04: свободные места = вместимости самолёта до бронирований."""
        flight = self._first_flight()
        self.assertEqual(
            self.service.count_free_seats(flight["flight_id"], "economy"),
            flight["seats_economy"],
        )
        self.assertEqual(
            self.service.count_free_seats(flight["flight_id"], "business"),
            flight["seats_business"],
        )


class TestPricing(AviakassaTestCase):
    def test_tc05_price_economy(self):
        """TC-05: цена эконома = базовая цена × 1.0."""
        flight = self._first_flight()
        price = self.service.calculate_price(flight["flight_id"], "economy")
        self.assertAlmostEqual(price, flight["base_price"] * 1.0)

    def test_tc06_price_business(self):
        """TC-06: цена бизнеса = базовая цена × 1.8."""
        flight = self._first_flight()
        price = self.service.calculate_price(flight["flight_id"], "business")
        self.assertAlmostEqual(price, flight["base_price"] * 1.8)


class TestBooking(AviakassaTestCase):
    def test_tc07_booking_success(self):
        """TC-07: бронирование создаёт бронь и билет с корректной ценой."""
        flight = self._first_flight()
        booking = self.service.create_booking(
            self._passenger(), flight["flight_id"], "5A", "economy"
        )
        self.assertEqual(booking["status"], "active")
        self.assertEqual(booking["seat_number"], "5A")
        self.assertEqual(booking["travel_class"], "economy")
        self.assertAlmostEqual(
            booking["ticket_price"],
            self.service.calculate_price(flight["flight_id"], "economy"),
        )
        self.assertAlmostEqual(booking["total_price"], booking["ticket_price"])

    def test_tc08_booking_occupied_seat(self):
        """TC-08: бронирование занятого места отклоняется."""
        flight = self._first_flight()
        self.service.create_booking(
            self._passenger(1), flight["flight_id"], "5A", "economy"
        )
        with self.assertRaises(BookingError):
            self.service.create_booking(
                self._passenger(2), flight["flight_id"], "5A", "economy"
            )

    def test_tc09_booking_wrong_class(self):
        """TC-09: место бизнес-класса нельзя забронировать как эконом."""
        flight = self._first_flight()
        with self.assertRaises(BookingError):
            self.service.create_booking(
                self._passenger(), flight["flight_id"], "1A", "economy"
            )

    def test_tc10_booking_invalid_passenger(self):
        """TC-10: бронирование с пустым ФИО отклоняется."""
        flight = self._first_flight()
        with self.assertRaises(ValidationError):
            self.service.create_booking(
                {"full_name": "", "passport_number": "9999 000099"},
                flight["flight_id"], "5A", "economy",
            )

    def test_tc11_booking_cancelled_flight(self):
        """TC-11: бронирование на отменённый рейс отклоняется."""
        flight = self._first_flight()
        self.service.cancel_flight(flight["flight_id"])
        with self.assertRaises(BookingError):
            self.service.create_booking(
                self._passenger(), flight["flight_id"], "5A", "economy"
            )

    def test_tc15_seat_map_marks_occupied(self):
        """TC-15: карта мест помечает занятые места после бронирования."""
        flight = self._first_flight()
        self.service.create_booking(
            self._passenger(), flight["flight_id"], "5A", "economy"
        )
        seat_map = {s["label"]: s for s in self.service.get_seat_map(flight["flight_id"])}
        self.assertTrue(seat_map["5A"]["occupied"])
        self.assertFalse(seat_map["5B"]["occupied"])
        self.assertEqual(seat_map["1A"]["travel_class"], "business")

    def test_tc17_group_booking_multiple_passengers(self):
        """TC-17: групповое бронирование — несколько мест для разных пассажиров."""
        flight = self._first_flight()
        assignments = [
            ("5A", "economy", self._passenger(1)),
            ("5B", "economy", self._passenger(2)),
            ("6C", "economy", self._passenger(3)),
        ]
        bookings = self.service.create_bookings(flight["flight_id"], assignments)
        self.assertEqual(len(bookings), 3)
        seats = {b["seat_number"] for b in bookings}
        self.assertEqual(seats, {"5A", "5B", "6C"})
        for b in bookings:
            self.assertEqual(b["status"], "active")
            self.assertAlmostEqual(
                b["total_price"], self.service.calculate_price(
                    flight["flight_id"], b["travel_class"]))
        # все три места заняты, четвёртое свободно
        seat_map = {s["label"]: s for s in self.service.get_seat_map(flight["flight_id"])}
        for label in ("5A", "5B", "6C"):
            self.assertTrue(seat_map[label]["occupied"])
        self.assertFalse(seat_map["5C"]["occupied"])

    def test_tc18_group_booking_all_or_nothing(self):
        """TC-18: если одно место занято — ни одна бронь не создаётся."""
        flight = self._first_flight()
        # Занимаем место 5A
        self.service.create_booking(
            self._passenger(1), flight["flight_id"], "5A", "economy"
        )
        before = len(self.service.list_bookings())
        assignments = [
            ("5B", "economy", self._passenger(2)),
            ("5A", "economy", self._passenger(3)),   # занятое место
        ]
        with self.assertRaises(BookingError):
            self.service.create_bookings(flight["flight_id"], assignments)
        # Ничто не создано — бронь на 5B тоже не возникла
        after = self.service.list_bookings()
        self.assertEqual(len(after), before)
        self.assertFalse(any(b["seat_number"] == "5B" for b in after))

    def test_tc19_group_booking_passenger_required(self):
        """TC-19: групповое бронирование без данных пассажира отклоняется."""
        flight = self._first_flight()
        assignments = [
            ("5A", "economy", {"full_name": "", "passport_number": "9999 000001"}),
            ("5B", "economy", self._passenger(2)),
        ]
        with self.assertRaises(ValidationError):
            self.service.create_bookings(flight["flight_id"], assignments)
        # Бронь на 5B тоже не создана
        self.assertFalse(any(b["seat_number"] == "5B"
                            for b in self.service.list_bookings()))


class TestCancellation(AviakassaTestCase):
    def test_tc12_cancel_frees_seat(self):
        """TC-12: отмена брони освобождает место."""
        flight = self._first_flight()
        before = self.service.count_free_seats(flight["flight_id"], "economy")
        booking = self.service.create_booking(
            self._passenger(), flight["flight_id"], "5A", "economy"
        )
        self.assertEqual(
            self.service.count_free_seats(flight["flight_id"], "economy"), before - 1
        )
        cancelled = self.service.cancel_booking(booking["booking_id"])
        self.assertEqual(cancelled["status"], "cancelled")
        self.assertEqual(
            self.service.count_free_seats(flight["flight_id"], "economy"), before
        )

    def test_tc13_cancel_twice(self):
        """TC-13: повторная отмена брони отклоняется."""
        flight = self._first_flight()
        booking = self.service.create_booking(
            self._passenger(), flight["flight_id"], "5A", "economy"
        )
        self.service.cancel_booking(booking["booking_id"])
        with self.assertRaises(BookingError):
            self.service.cancel_booking(booking["booking_id"])

    def test_tc14_cancel_nonexistent(self):
        """TC-14: отмена несуществующей брони отклоняется."""
        with self.assertRaises(NotFoundError):
            self.service.cancel_booking(999999)


class TestAuth(AviakassaTestCase):
    def test_tc16_authentication(self):
        """TC-16: аутентификация с верным и неверным паролем."""
        user = self.service.authenticate("admin", "admin")
        self.assertIsNotNone(user)
        self.assertEqual(user["role"], "admin")
        self.assertIsNone(self.service.authenticate("admin", "wrong"))
        self.assertIsNone(self.service.authenticate("nobody", "admin"))


class TestScenarios(AviakassaTestCase):
    def test_ts1_full_booking_cycle(self):
        """TS-1: поиск → выбор рейса → бронирование → проверка билета."""
        flights = self.service.search_flights("Москва", "Сочи")
        self.assertTrue(flights)
        flight = flights[0]
        self.assertGreater(
            self.service.count_free_seats(flight["flight_id"], "business"), 0
        )
        booking = self.service.create_booking(
            self._passenger(), flight["flight_id"], "2C", "business"
        )
        fetched = self.service.get_booking(booking["booking_id"])
        self.assertEqual(fetched["flight_number"], flight["flight_number"])
        self.assertEqual(fetched["seat_number"], "2C")
        self.assertEqual(fetched["travel_class"], "business")
        self.assertAlmostEqual(
            fetched["ticket_price"], flight["base_price"] * 1.8
        )

    def test_ts2_booking_and_cancellation(self):
        """TS-2: бронь → отмена → повторная бронь того же места."""
        flight = self._first_flight()
        first = self.service.create_booking(
            self._passenger(1), flight["flight_id"], "7D", "economy"
        )
        self.service.cancel_booking(first["booking_id"])
        second = self.service.create_booking(
            self._passenger(2), flight["flight_id"], "7D", "economy"
        )
        self.assertEqual(second["status"], "active")
        self.assertNotEqual(first["booking_id"], second["booking_id"])
        active = self.service.list_bookings(status="active")
        self.assertTrue(any(b["booking_id"] == second["booking_id"] for b in active))

    def test_ts3_error_handling(self):
        """TS-3: двойная бронь и бронь на отменённый рейс отклоняются."""
        flight = self._first_flight()
        self.service.create_booking(
            self._passenger(1), flight["flight_id"], "5A", "economy"
        )
        with self.assertRaises(AviakassaError):
            self.service.create_booking(
                self._passenger(2), flight["flight_id"], "5A", "economy"
            )
        cancelled_flight = self._first_flight("Москва", "Казань")
        self.service.cancel_flight(cancelled_flight["flight_id"])
        with self.assertRaises(AviakassaError):
            self.service.create_booking(
                self._passenger(3), cancelled_flight["flight_id"], "5A", "economy"
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
