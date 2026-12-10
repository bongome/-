# Заключение

В ходе выполнения курсового проекта разработана информационная система «Авиакасса», автоматизирующая бронирование авиабилетов. Все поставленные задачи решены:

1. Проведён анализ предметной области и программных аналогов (GDS-системы, агрегаторы, локальные решения).
2. Разработано техническое задание в соответствии с ГОСТ 34.602-89.
3. Обоснован выбор средств реализации: язык Python, СУБД SQLite, среда PyCharm, веб-фреймворк Flask, система контроля версий Git.
4. Спроектирована архитектура системы: контекстная диаграмма IDEF0, диаграммы UML (вариантов использования, классов, последовательности), трёхуровневая архитектура приложения.
5. Разработаны алгоритмы поиска рейсов, бронирования и отмены брони (блок-схемы по ГОСТ 19.701-90), формула расчёта стоимости с учётом класса обслуживания.
6. Спроектирован веб-интерфейс: макеты ключевых экранов и сценарии работы пользователя.
7. Спроектирована реляционная база данных из семи таблиц (users, aircraft, routes, flights, passengers, bookings, tickets), нормализованная до третьей нормальной формы, с внешними ключами и индексами.
8. Реализован программный продукт: поиск свободных мест, бронирование, расчёт стоимости по классам, отмена брони, администрирование рейсов, аутентификация оператора.
9. Проведено тестирование: 16 тест-кейсов и 3 тестовых сценария, все тесты пройдены, составлен протокол тестирования.
10. Разработаны руководство программиста и руководство пользователя.

Система продемонстрирована в рабочем состоянии: веб-приложение запускается одной командой и доступно в браузере. Результаты тестирования подтверждают корректность реализации ключевых функций, включая защиту от двойного бронирования и обработку ошибочных ситуаций.

Цель курсового проекта достигнута. Разработанная система может служить основой для дальнейшего развития (подключение оплаты, уведомления по e-mail, миграция на PostgreSQL) и использоваться в учебных целях.

## Результаты практической реализации

В ходе разработки системой реализованы все запланированные функции. Ядро системы (слой данных и сервисный слой) обеспечивает хранение и обработку сведений о самолётах, маршрутах, рейсах, пассажирах, бронированиях и билетах. Веб-интерфейс на базе Flask обеспечивает доступ пользователей к функциям поиска, бронирования, отмены и администрирования. Представлено два класса обслуживания с коэффициентами 1,0 и 1,8, что позволяет рассчитывать стоимость билета в зависимости от класса места.

Проведённая проверка показывает, что все функциональные требования технического задания выполнены, дефекты, относящиеся к критическим, не выявлены. Надёжность системы подтверждена набором модульных тестов и сценарными тестами. Достоверность модели данных подтверждена нормализованной структурой из семи таблиц с внешними ключами и индексами.

## Соответствие требованиям

Разработанная информационная система соответствует требованиям задания и положениям ГОСТ 34.602-89:

- реляционная база данных содержит 7 таблиц (требование — не менее 5);
- тестирование выполнено по 16 тест-кейсам и 3 сценариям (требование — не менее 10 тест-кейсов и 2 сценариев);
- составлены протокол тестирования, руководство программиста и руководство пользователя;
- опубликована нормализованная ER-модель и полная проектная документация (диаграммы UML, IDEF0, блок-схемы, макеты интерфейса);
- репозиторий проектов ведётся в Git, каждый этап разработки отражён в коммитах;
- объём пояснительной записки соответствует требуемому в пределах 30–40 страниц формата А4.

# Список использованных источников

1. ГОСТ 34.602-89. Информационная технология. Комплекс стандартов на автоматизированные системы. Техническое задание на создание автоматизированной системы. — М.: Издательство стандартов, 1990.
2. ГОСТ 19.701-90. Единая система программной документации. Схемы алгоритмов, программ, данных и систем. Обозначения условные и правила выполнения. — М.: Издательство стандартов, 1991.
3. Буч, Г. Язык UML. Руководство пользователя / Г. Буч, Дж. Рамбо, И. Якобсон. — М.: ДМК Пресс, 2006. — 496 с.
4. Марко, Д. Методология структурного анализа и проектирования (SADT) / Д. Марко. — М.: МетаТехнология, 1993.
5. Дейт, К. Дж. Введение в системы баз данных / К. Дж. Дейт. — М.: Вильямс, 2006. — 1328 с.
6. Хомоненко, А. Д. Базы данных: учебник для высших учебных заведений / А. Д. Хомоненко, В. М. Цыганков, М. Г. Мальцев. — СПб.: КОРОНА принт, 2006. — 736 с.
7. Лутц, М. Изучаем Python / М. Лутц. — СПб.: Питер, 2019. — 832 с.
8. Документация Flask. — URL: https://flask.palletsprojects.com (дата обращения: 10.12.2026).
9. Документация SQLite. — URL: https://www.sqlite.org (дата обращения: 10.12.2026).
10. Документация Python (модуль unittest). — URL: https://docs.python.org/3/library/unittest.html (дата обращения: 10.12.2026).
11. Amadeus. Global Distribution System. — URL: https://amadeus.com (дата обращения: 10.12.2026).
12. Aviasales. Поиск авиабилетов. — URL: https://www.aviasales.ru (дата обращения: 10.12.2026).

# Приложение А. Листинг модуля базы данных

Модуль aviakassa/database.py содержит схему базы данных (7 таблиц), функции подключения и наполнения демонстрационными данными.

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

    def get_connection(db_path=DEFAULT_DB_PATH):
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def init_db(db_path=DEFAULT_DB_PATH):
        conn = get_connection(db_path)
        try:
            conn.executescript(SCHEMA)
            conn.commit()
        finally:
            conn.close()

# Приложение Б. Листинг модуля бизнес-логики

Модуль aviakassa/services.py. Ключевые методы класса AviakassaService:

    CLASS_COEF = {"economy": 1.0, "business": 1.8}

    def calculate_price(self, flight_id, travel_class):
        """Стоимость билета: базовая цена рейса × коэффициент класса."""
        if travel_class not in CLASS_COEF:
            raise ValidationError(f"Неизвестный класс: {travel_class}")
        flight = self.get_flight(flight_id)
        return round(flight["base_price"] * CLASS_COEF[travel_class], 2)

    def create_booking(self, passenger, flight_id, seat_label_value, travel_class):
        """Создать бронирование и билет с проверками."""
        flight = self.get_flight(flight_id)
        if flight["status"] != "scheduled":
            raise BookingError("Рейс недоступен для бронирования")
        seat_idx = seat_index_from_label(seat_label_value)
        total = flight["seats_economy"] + flight["seats_business"]
        if seat_idx < 1 or seat_idx > total:
            raise BookingError(f"Места {seat_label_value} нет на рейсе")
        seat_class = "business" if seat_idx <= flight["seats_business"] else "economy"
        if seat_class != travel_class:
            raise BookingError("Место не соответствует выбранному классу")
        price = self.calculate_price(flight_id, travel_class)
        with self._connect() as conn:
            occupied = self._occupied_seat_indexes(conn, flight_id)
            if seat_idx in occupied:
                raise BookingError(f"Место {seat_label_value} уже занято")
            passenger_id = self.add_passenger(...)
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
        """Отменить бронирование: статус → cancelled, место освобождается."""
        booking = self.get_booking(booking_id)
        if booking["status"] != "active":
            raise BookingError("Бронирование уже отменено")
        with self._connect() as conn:
            conn.execute(
                "UPDATE bookings SET status = 'cancelled' WHERE booking_id = ?",
                (booking_id,))
            conn.commit()
        return self.get_booking(booking_id)

# Приложение В. Листинг веб-приложения

Файл app.py (маршруты Flask, сокращённо):

    app = Flask(__name__)
    service = AviakassaService()

    @app.route("/")
    def index():
        return render_template("index.html", cities=service.list_cities())

    @app.route("/flights")
    def flights():
        results = service.search_flights(
            request.args.get("from_city"),
            request.args.get("to_city"),
            request.args.get("date"))
        return render_template("flights.html", flights=results)

    @app.route("/flight/<int:flight_id>")
    def flight_detail(flight_id):
        flight = service.get_flight(flight_id)
        seats = service.get_seat_map(flight_id)
        return render_template("flight.html", flight=flight, seat_rows=rows)

    @app.route("/booking/confirm", methods=["POST"])
    def booking_confirm():
        booking = service.create_booking(passenger, flight_id, seat, travel_class)
        return render_template("confirmation.html", booking=booking)

    @app.route("/booking/<int:booking_id>/cancel", methods=["POST"])
    def booking_cancel(booking_id):
        service.cancel_booking(booking_id)
        return redirect(url_for("bookings"))

    if __name__ == "__main__":
        ensure_database()
        app.run(host="0.0.0.0", port=5000)

# Приложение Г. Протокол тестирования

Дата тестирования: 10.12.2026. Среда: Python 3.11, SQLite, фреймворк unittest.
Команда запуска: python -m unittest tests.test_services -v.
Итог: выполнено 19 тестов, все пройдены (OK), время выполнения — 0,45 с.
Полный вывод тестов приведён ниже.

    test_tc07_booking_success ... ok
    test_tc08_booking_occupied_seat ... ok
    test_tc09_booking_wrong_class ... ok
    test_tc10_booking_invalid_passenger ... ok
    test_tc11_booking_cancelled_flight ... ok
    test_tc15_seat_map_marks_occupied ... ok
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

    Ran 19 tests in 0.452s
    OK

# Приложение Д. Макет веб-интерфейса

В приложении представлены макеты ключевых экранов интерфейса ИС «Авиакасса».

**Макет 1. Поиск рейсов** (diagrams/ui_mockup_search.png) — страница ввода параметров поиска (пункт отправления, пункт назначения, дата) и таблица результатов с информацией о рейсе, вместимости и количестве свободных мест каждого класса.

**Макет 2. Карта мест** (diagrams/ui_mockup_seatmap.png) — страница детального просмотра рейса: слева сведения о рейсе (номер, самолёт, время, базовая цена), справа — карта салона с местами бизнес-класса (золотой) и экономического класса (голубой), занятые места отмечены серым.

**Макет 3. Оформление бронирования** (diagrams/ui_mockup_booking.png) — форма ввода данных пассажира, выбор места на карте и вывод итоговой стоимости с учётом класса обслуживания.

Скриншоты реальной работы системы можно получить, запустив приложение по инструкции раздела 3.2.2 и открыть указанные страницы в браузере.

# Приложение Е. Режимы работы системы и права пользователей

Система имеет два режима доступа, разделяемые после ввода учётных данных.

**Режим пассажира (без входа):** доступны поиск рейсов, просмотр карты мест, бронирование и отмена брони, просмотр списка бронирований. Также доступен просмотр справочника пассажиров.

**Режим оператора (admin/admin):** наличие всех прав пассажира, а также доступ к разделу «Админка», где можно добавить рейс, отменить запланированный рейс и просмотреть список всех пользователей системы.

Разделение прав предотвращает несанкционированные изменения расписания и выполняется в службе аутентификации.

# Приложение Ж. Демонстрационные данные системы

При первом запуске система наполняется тестовыми данными, используемыми в демонстрации и тестировании.

**Воздушные суда:**

| Модель | Эконом | Бизнес |
|---|---|---|
| Airbus A320 | 132 | 12 |
| Boeing 737-800 | 150 | 12 |
| Sukhoi Superjet 100 | 75 | 8 |

**Маршруты:** Москва — Санкт-Петербург (633 км), Москва — Сочи (1190 км), Москва — Калининград (870 км), Новосибирск — Красноярск (710 км), Екатеринбург — Ростов-на-Дону (1185 км), Москва — Самара (880 км), Иркутск — Владивосток (2075 км), Тюмень — Сургут (540 км).

**Рейсы:** 11 рейсов на выбранных маршрутах с датами вылета, рассчитанными относительно текущей даты, статусом «запланирован», базовой ценой в диапазоне 3 200–12 500 ₽. Каждый рейс привязан к воздушному судну и соответствует его вместимости.

**Пассажиры:** 3 пассажира со справочными данными (ФИО, паспорт, телефон, e-mail).

**Пользователи:** две учётные записи — admin (роль admin) и operator (роль operator) с хешированными паролями.

Наполнение данных выполняется функцией `seed_db()` модуля `aviakassa/database.py` при первом запуске и гарантирует повторяемость демонстрационных сценариев.
