# Заключение

В ходе курсового проекта была разработана информационная система «Авиакасса», которая автоматизирует бронирование авиабилетов. Все задачи, поставленные в техническом задании, выполнены:

1. Проведён анализ предметной области и рассмотрены существующие аналоги (GDS-системы, агрегаторы, локальные решения).
2. Разработано техническое задание по ГОСТ 34.602-89.
3. Обоснован выбор средств реализации: язык Python, СУБД SQLite, среда PyCharm, веб-фреймворк Flask, Git.
4. Спроектирована архитектура системы: контекстная диаграмма IDEF0, диаграммы UML (варианты использования, классов, последовательности), трёхуровневая структура приложения.
5. Разработаны алгоритмы поиска рейсов, бронирования и отмены брони (блок-схемы по ГОСТ 19.701-90) и формула расчёта стоимости по классу обслуживания.
6. Спроектирован веб-интерфейс: макеты ключевых экранов и сценарии работы пользователя.
7. Спроектирована реляционная база данных из семи таблиц (users, aircraft, routes, flights, passengers, bookings, tickets), доведённая до третьей нормальной формы, с внешними ключами и индексами.
8. Реализован работающий продукт: поиск свободных мест, бронирование, расчёт стоимости, отмена брони, администрирование рейсов, вход оператора.
9. Проведено тестирование: 19 тест-кейсов и 3 тестовых сценария, все пройдены, составлен протокол.
10. Разработаны руководство программиста и руководство пользователя.

Система демонстрируется в рабочем состоянии: веб-приложение запускается одной командой и открывается в браузере. Результаты тестирования подтверждают, что ключевые функции работают правильно — в том числе защита от двойного бронирования и обработка ошибочных ситуаций.

Цель курсового проекта достигнута. Система может служить основой для дальнейшего развития: подключение оплаты, отправка билетов по e-mail, перенос на PostgreSQL при росте нагрузки. Также она пригодна для учебных целей — в ней виден весь цикл разработки от проекта до тестирования.

## Результаты практической реализации

Все запланированные функции реализованы. Ядро системы (слой данных и сервисный слой) хранит и обрабатывает сведения о самолётах, маршрутах, рейсах, пассажирах, бронированиях и билетах. Веб-интерфейс на Flask даёт пользователям доступ к поиску, бронированию, отмене и администрированию. Поддержаны два класса обслуживания с коэффициентами 1,0 и 1,8, поэтому стоимость билета считается в зависимости от класса места.

Проведённая проверка показывает: функциональные требования технического задания выполнены, критических дефектов не выявлено. Надёжность системы подтверждена модульными и сценарными тестами. Модель данных подтверждена нормализованной структурой из семи таблиц с внешними ключами и индексами.

## Соответствие требованиям

Разработанная система соответствует требованиям задания и ГОСТ 34.602-89:

1) реляционная база данных содержит 7 таблиц (требование — не менее 5);

2) тестирование выполнено по 19 тест-кейсам и 3 сценариям (требование — не менее 10 тест-кейсов и 2 сценариев);

3) составлены протокол тестирования, руководство программиста и руководство пользователя;

4) приведена нормализованная ER-модель и полная проектная документация (диаграммы UML, IDEF0, блок-схемы, макеты интерфейса);

5) репозиторий ведётся в Git, каждый этап разработки отражён в коммитах;

6) объём пояснительной записки соответствует требуемому — 30–40 страниц формата А4.

# Список использованных источников

1. ГОСТ 34.602-89. Информационная технология. Комплекс стандартов на автоматизированные системы. Техническое задание на создание автоматизированной системы. — М.: Издательство стандартов, 1990.
2. ГОСТ 19.701-90. Единая система программной документации. Схемы алгоритмов, программ, данных и систем. Обозначения условные и правила выполнения. — М.: Издательство стандартов, 1991.
3. ГОСТ 2.301-68. Единая система конструкторской документации. Форматы листов и оформление документов. — М.: Издательство стандартов, 1968.
4. Буч, Г. Язык UML. Руководство пользователя / Г. Буч, Дж. Рамбо, И. Якобсон. — М.: ДМК Пресс, 2006. — 496 с.
5. Марко, Д. Методология структурного анализа и проектирования (SADT) / Д. Марко. — М.: МетаТехнология, 1993.
6. Дейт, К. Дж. Введение в системы баз данных / К. Дж. Дейт. — М.: Вильямс, 2006. — 1328 с.
7. Хомоненко, А. Д. Базы данных: учебник для высших учебных заведений / А. Д. Хомоненко, В. М. Цыганков, М. Г. Мальцев. — СПб.: КОРОНА принт, 2006. — 736 с.
8. Лутц, М. Изучаем Python / М. Лутц. — СПб.: Питер, 2019. — 832 с.
9. Документация Flask. — URL: https://flask.palletsprojects.com (дата обращения: 10.12.2026).
10. Документация SQLite. — URL: https://www.sqlite.org (дата обращения: 10.12.2026).
11. Документация Python (модуль unittest). — URL: https://docs.python.org/3/library/unittest.html (дата обращения: 10.12.2026).
12. Amadeus. Global Distribution System. — URL: https://amadeus.com (дата обращения: 10.12.2026).
13. Aviasales. Поиск авиабилетов. — URL: https://www.aviasales.ru (дата обращения: 10.12.2026).

# Приложение А. Листинг модуля базы данных

Модуль aviakassa/database.py: схема базы данных (7 таблиц), подключение и наполнение тестовыми данными.

    # Схема базы данных ИС «Авиакасса»
    # 7 таблиц: пользователи, самолёты, маршруты, рейсы, пассажиры, бронирования, билеты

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
        route_id     INTEGER PRIMARY KEY AUTOINCREMENT,
        from_city    TEXT NOT NULL,
        to_city      TEXT NOT NULL,
        distance_km  INTEGER NOT NULL CHECK (distance_km > 0),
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

    CREATE INDEX IF NOT EXISTS idx_flights_route_date ON flights (route_id, departure_time);
    CREATE INDEX IF NOT EXISTS idx_bookings_flight_status ON bookings (flight_id, status);
    CREATE INDEX IF NOT EXISTS idx_tickets_booking ON tickets (booking_id);
    """

    def hash_password(password: str) -> str:
        """Хеширование пароля: SHA-256 со статической солью."""
        return hashlib.sha256(("aviakassa_salt" + password).encode()).hexdigest()

    def get_connection(db_path=DB_PATH):
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def init_db(db_path=DB_PATH):
        conn = get_connection(db_path)
        conn.executescript(SCHEMA)
        conn.commit()
        conn.close()

    def ensure_database(db_path=DB_PATH):
        init_db(db_path)
        conn = get_connection(db_path)
        if conn.execute("SELECT COUNT(*) FROM flights").fetchone()[0] == 0:
            seed_db(conn)
        conn.close()

# Приложение Б. Листинг модуля бизнес-логики

Модуль aviakassa/services.py. Ключевые методы класса AviakassaService:

    CLASS_COEF = {"economy": 1.0, "business": 1.8}

    def calculate_price(self, flight_id, travel_class):
        """Цена билета: базовая цена рейса × коэффициент класса."""
        if travel_class not in CLASS_COEF:
            raise ValidationError(f"Неизвестный класс обслуживания: {travel_class}")
        f = self.get_flight(flight_id)
        return round(f["base_price"] * CLASS_COEF[travel_class], 2)

    def create_booking(self, passenger, flight_id, seat, travel_class):
        """Бронирование с проверками и одной транзакцией."""
        f = self.get_flight(flight_id)
        if f["status"] != "scheduled":
            raise BookingError("Рейс недоступен для бронирования")
        seat_idx = seat_index_from_label(seat)
        total = f["seats_economy"] + f["seats_business"]
        if seat_idx < 1 or seat_idx > total:
            raise BookingError(f"Места {seat} нет на этом рейсе")
        if ("business" if seat_idx <= f["seats_business"] else "economy") != travel_class:
            raise BookingError(f"Место {seat} не соответствует классу")
        price = self.calculate_price(flight_id, travel_class)
        with self._connect() as conn:
            if seat_idx in self._occupied_seats(conn, flight_id):
                raise BookingError(f"Место {seat} уже занято")
            passenger_id = self.add_passenger(
                passenger.get("full_name", ""), passenger.get("passport_number", ""),
                passenger.get("phone", ""), passenger.get("email", ""),
                passenger.get("birth_date", ""))
            cur = conn.execute(
                "INSERT INTO bookings (passenger_id, flight_id, total_price) "
                "VALUES (?, ?, ?)", (passenger_id, flight_id, price))
            booking_id = cur.lastrowid
            conn.execute(
                "INSERT INTO tickets (booking_id, seat_number, travel_class, price) "
                "VALUES (?, ?, ?, ?)",
                (booking_id, seat_label(seat_idx), travel_class, price))
            conn.commit()
        return self.get_booking(booking_id)

    def cancel_booking(self, booking_id):
        """Отмена брони: статус active → cancelled, место освобождается."""
        booking = self.get_booking(booking_id)
        if booking["status"] != "active":
            raise BookingError(f"Бронирование №{booking_id} уже отменено")
        with self._connect() as conn:
            conn.execute("UPDATE bookings SET status = 'cancelled' WHERE booking_id = ?",
                         (booking_id,))
            conn.commit()
        return self.get_booking(booking_id)

    def create_bookings(self, flight_id, assignments):
        """Групповое бронирование: несколько мест сразу для нескольких пассажиров.

        assignments — список (seat, travel_class, passenger). Сначала
        проверяются все места и все пассажиры, затем все брони и билеты
        создаются в одной транзакции: либо все, либо ни одной.
        """
        if not assignments:
            raise ValidationError("Не выбрано ни одного места")
        flight = self.get_flight(flight_id)
        if flight["status"] != "scheduled":
            raise BookingError(f"Рейс {flight['flight_number']} недоступен для бронирования")
        total = flight["seats_economy"] + flight["seats_business"]
        with self._connect() as conn:
            taken = self._occupied_seats(conn, flight_id)
            plan = []
            for seat, travel_class, passenger in assignments:
                seat_idx = seat_index_from_label(seat)
                if seat_idx < 1 or seat_idx > total:
                    raise BookingError(f"Места {seat} нет на этом рейсе")
                if ("business" if seat_idx <= flight["seats_business"] else "economy") != travel_class:
                    raise BookingError(f"Место {seat} не соответствует классу")
                if seat_idx in taken:
                    raise BookingError(f"Место {seat} уже занято")
                plan.append((seat_idx, travel_class,
                             self._add_passenger_row(conn, passenger)))
            booking_ids = []
            for seat_idx, travel_class, passenger_id in plan:
                price = self.calculate_price(flight_id, travel_class)
                cur = conn.execute(
                    "INSERT INTO bookings (passenger_id, flight_id, total_price) "
                    "VALUES (?, ?, ?)", (passenger_id, flight_id, price))
                booking_id = cur.lastrowid
                conn.execute(
                    "INSERT INTO tickets (booking_id, seat_number, travel_class, price) "
                    "VALUES (?, ?, ?, ?)",
                    (booking_id, seat_label(seat_idx), travel_class, price))
                booking_ids.append(booking_id)
            conn.commit()
        return [self.get_booking(bid) for bid in booking_ids]

# Приложение В. Листинг веб-приложения

Файл app.py (маршруты Flask, сокращённо):

    from flask import Flask, flash, redirect, render_template, request, session, url_for
    from aviakassa.database import ensure_database
    from aviakassa.services import AviakassaService

    app = Flask(__name__)
    app.secret_key = "aviakassa-secret"
    service = AviakassaService()

    @app.route("/flights")
    def flights():
        params = {k: (request.args.get(k) or None)
                  for k in ("from_city", "to_city", "date")}
        return render_template("flights.html",
                               flights=service.search_flights(**params), **params)

    @app.route("/flight/<int:flight_id>")
    def flight_detail(flight_id: int):
        try:
            flight = service.get_flight(flight_id)
            seats = service.get_seat_map(flight_id)
        except AviakassaError as exc:
            flash(str(exc), "error")
            return redirect(url_for("index"))
        rows = {}
        for seat in seats:
            rows.setdefault(int(seat["label"][:-1]), []).append(seat)
        return render_template("flight.html", flight=flight, seat_rows=rows)

    @app.route("/booking/confirm", methods=["POST"])
    def booking_confirm():
        flight_id = int(request.form["flight_id"])
        passenger = {k: request.form.get(k, "")
                     for k in ("full_name", "passport_number", "phone",
                               "email", "birth_date")}
        booking = service.create_booking(
            passenger, flight_id, request.form["seat"], request.form["travel_class"])
        return render_template("confirmation.html", booking=booking)

    if __name__ == "__main__":
        ensure_database()
        app.run(host="0.0.0.0", port=5000)

# Приложение Г. Протокол тестирования

Дата тестирования: 10.12.2026. Среда: Python 3.11, SQLite, фреймворк unittest.
Команда запуска: python -m unittest tests.test_services -v.
Итог: выполнено 22 теста, все пройдены (OK), время выполнения — 0,6 с.
Полный вывод тестов приведён ниже.

    test_tc07_booking_success ... ok
    test_tc08_booking_occupied_seat ... ok
    test_tc09_booking_wrong_class ... ok
    test_tc10_booking_invalid_passenger ... ok
    test_tc11_booking_cancelled_flight ... ok
    test_tc15_seat_map_marks_occupied ... ok
    test_tc17_group_booking_multiple_passengers ... ok
    test_tc18_group_booking_all_or_nothing ... ok
    test_tc19_group_booking_passenger_required ... ok
    test_tc12_cancel_frees_seat ... ok
    test_tc13_cancel_twice ... ok
    test_tc14_cancel_nonexistent ... ok
    test_tc05_price_economy ... ok
    test_tc06_price_business ... ok
    test_ts1_full_booking_cycle ... ok
    test_ts2_booking_and_cancellation ... ok
    test_ts3_error_handling ... ok
    test_tc01_search_by_route ... ok
    test_tc02_search_no_results ... ok
    test_tc03_search_by_date ... ok
    test_tc04_initial_free_seats ... ok
    test_tc16_authentication ... ok

    Ran 22 tests in 0.6s
    OK

# Приложение Д. Макет веб-интерфейса

В приложении представлены макеты ключевых экранов интерфейса ИС «Авиакасса».

**Макет 1. Поиск рейсов** (diagrams/ui_mockup_search.png) — страница ввода параметров поиска (пункт отправления, пункт назначения, дата) и таблица результатов с информацией о рейсе, вместимости и количестве свободных мест каждого класса.

**Макет 2. Карта мест** (diagrams/ui_mockup_seatmap.png) — страница детального просмотра рейса: слева сведения о рейсе (номер, самолёт, время, базовая цена), справа — карта салона с местами бизнес-класса (золотой) и экономического класса (голубой), занятые места отмечены серым.

**Макет 3. Оформление бронирования** (diagrams/ui_mockup_booking.png) — форма ввода данных пассажира, выбор места на карте и вывод итоговой стоимости с учётом класса обслуживания.

Скриншоты реальной работы системы можно получить, запустив приложение по инструкции раздела 3.2.2 и открыв указанные страницы в браузере.

# Приложение Е. Режимы работы системы и права пользователей

Система имеет два режима доступа, разделяемые после ввода учётных данных.

**Режим пассажира (без входа):** доступны поиск рейсов, просмотр карты мест, бронирование и отмена брони, просмотр списка бронирований. Также доступен просмотр справочника пассажиров.

**Режим оператора (admin/admin):** наличие всех прав пассажира, а также доступ к разделу «Админка», где можно добавить рейс, отменить запланированный рейс и просмотреть список всех пользователей системы.

Разделение прав предотвращает несанкционированные изменения расписания и выполняется в службе аутентификации.

# Приложение Ж. Демонстрационные данные системы

При первом запуске система наполняется тестовыми данными, которые используются в демонстрации и тестировании.

**Воздушные суда:**

| Модель | Эконом | Бизнес |
|---|---|---|
| Airbus A320 | 132 | 12 |
| Boeing 737-800 | 150 | 12 |
| Sukhoi Superjet 100 | 75 | 8 |

**Маршруты:** Москва — Санкт-Петербург (633 км), Москва — Сочи (1360 км), Санкт-Петербург — Казань (1520 км), Москва — Казань (797 км), Новосибирск — Москва (2800 км), Екатеринбург — Москва (1800 км), Москва — Екатеринбург (1800 км), Казань — Москва (797 км).

**Рейсы:** 11 рейсов на выбранных маршрутах с датами вылета, рассчитанными относительно текущей даты, статусом «запланирован», базовой ценой в диапазоне 3 200–12 500 ₽. Каждый рейс привязан к воздушному судну и соответствует его вместимости.

**Пассажиры:** 3 пассажира со справочными данными (ФИО, паспорт, телефон, e-mail).

**Пользователи:** две учётные записи — admin (роль admin) и operator (роль operator) с хешированными паролями.

Наполнение данных выполняется функцией seed_db() модуля aviakassa/database.py при первом запуске и гарантирует повторяемость демонстрационных сценариев.
