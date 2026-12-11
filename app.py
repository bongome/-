# Веб-сервер ИС «Авиакасса» на Flask.
# Запуск:  python app.py   →   http://localhost:5000

from datetime import date, timedelta

from flask import Flask, flash, redirect, render_template, request, session, url_for

from aviakassa.database import ensure_database
from aviakassa.services import CLASS_NAMES, AviakassaError, AviakassaService, seat_label

app = Flask(__name__)
app.secret_key = "aviakassa-secret"   # нужен для флекса-сообщений и сессии
service = AviakassaService()


# Перед каждым шаблоном передаем имя текущего пользователя и переводчики классов
@app.context_processor
def inject_globals():
    return {"current_user": session.get("user"), "CLASS_NAMES": CLASS_NAMES}


# ---------- Поиск и просмотр рейсов ----------

@app.route("/")
def index():
    # Главная страница: список городов + поле даты по умолчанию — завтра
    return render_template(
        "index.html",
        cities=service.list_cities(),
        default_date=(date.today() + timedelta(days=1)).isoformat(),
    )


@app.route("/flights")
def flights():
    # Страница результатов поиска: берем параметры из строки запроса
    params = {k: (request.args.get(k) or None) for k in ("from_city", "to_city", "date")}
    return render_template(
        "flights.html",
        flights=service.search_flights(**params),
        **params,
    )


@app.route("/flight/<int:flight_id>")
def flight_detail(flight_id: int):
    # Страница рейса: подробности и карта мест, сгруппированная по рядам
    try:
        flight = service.get_flight(flight_id)
        seats = service.get_seat_map(flight_id)
    except AviakassaError as exc:
        flash(str(exc), "error")
        return redirect(url_for("index"))
    rows = {}
    for seat in seats:
        rows.setdefault(int(seat["label"][:-1]), []).append(seat)   # «12A» → ряд 12
    return render_template("flight.html", flight=flight, seat_rows=rows, seat_label=seat_label)


# ---------- Бронирование ----------

@app.route("/booking/<int:flight_id>")
def booking_form(flight_id: int):
    # Форма бронирования: выбранные места (чекбоксы на карте). Места должны быть на рейсе и свободными
    try:
        flight = service.get_flight(flight_id)
        seat_map = {s["label"]: s for s in service.get_seat_map(flight_id)}
        seats = []
        for seat in request.args.getlist("seat"):
            seat_info = seat_map.get(seat.upper())
            if seat_info is None:
                raise AviakassaError(f"Места {seat} нет на этом рейсе")
            if seat_info["occupied"]:
                raise AviakassaError(f"Место {seat} уже занято")
            seats.append(seat_info)
        if not seats:
            raise AviakassaError("Не выбрано ни одного места")
    except AviakassaError as exc:
        flash(str(exc), "error")
        return redirect(url_for("flight_detail", flight_id=flight_id))
    return render_template("booking.html", flight=flight, seats=seats)


@app.route("/booking/confirm", methods=["POST"])
def booking_confirm():
    # Бронирование: для каждого выбранного места — пассажир. Все брони создаются одной транзакцией
    flight_id = int(request.form["flight_id"])
    seats = request.form.getlist("seat")
    classes = request.form.getlist("travel_class")
    names = request.form.getlist("full_name")
    passports = request.form.getlist("passport_number")
    phones = request.form.getlist("phone")
    emails = request.form.getlist("email")
    births = request.form.getlist("birth_date")
    assignments = []
    for i, (seat, travel_class) in enumerate(zip(seats, classes)):
        passenger = {
            "full_name": names[i] if i < len(names) else "",
            "passport_number": passports[i] if i < len(passports) else "",
            "phone": phones[i] if i < len(phones) else "",
            "email": emails[i] if i < len(emails) else "",
            "birth_date": births[i] if i < len(births) else "",
        }
        assignments.append((seat, travel_class, passenger))
    try:
        bookings = service.create_bookings(flight_id, assignments)
    except AviakassaError as exc:
        flash(str(exc), "error")
        return redirect(url_for("flight_detail", flight_id=flight_id))
    return render_template("confirmation.html", bookings=bookings)


@app.route("/bookings")
def bookings():
    # Список всех броней, с фильтром по статусу из строки запроса
    status = request.args.get("status") or None
    return render_template("bookings.html", bookings=service.list_bookings(status=status),
                           status=status)


@app.route("/booking/<int:booking_id>/cancel", methods=["POST"])
def booking_cancel(booking_id: int):
    # Отмена брони. Ошибку (например, уже отменена) показываем флексом
    try:
        service.cancel_booking(booking_id)
        flash(f"Бронирование №{booking_id} отменено, место освобождено.", "success")
    except AviakassaError as exc:
        flash(str(exc), "error")
    return redirect(url_for("bookings"))


# ---------- Пассажиры ----------

@app.route("/passengers")
def passengers():
    return render_template("passengers.html", passengers=service.list_passengers())


@app.route("/passengers/add", methods=["POST"])
def passenger_add():
    # Добавление пассажира в справочник
    try:
        service.add_passenger(
            request.form.get("full_name", ""), request.form.get("passport_number", ""),
            request.form.get("phone", ""), request.form.get("email", ""),
            request.form.get("birth_date", ""))
        flash("Пассажир добавлен.", "success")
    except AviakassaError as exc:
        flash(str(exc), "error")
    return redirect(url_for("passengers"))


# ---------- Администрирование (только после входа) ----------

@app.route("/admin")
def admin():
    if not session.get("user"):
        flash("Требуется вход оператора.", "error")
        return redirect(url_for("login"))
    return render_template("admin.html", flights=service.list_all_flights(),
                           routes=service.list_routes(), aircraft=service.list_aircraft())


@app.route("/admin/flight/add", methods=["POST"])
def admin_flight_add():
    # Добавление рейса из формы админ-страницы
    try:
        service.add_flight(
            int(request.form["route_id"]), int(request.form["aircraft_id"]),
            request.form.get("flight_number", ""), request.form.get("departure_time", ""),
            request.form.get("arrival_time", ""), float(request.form.get("base_price", 0) or 0))
        flash("Рейс добавлен.", "success")
    except (AviakassaError, ValueError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("admin"))


@app.route("/admin/flight/<int:flight_id>/cancel", methods=["POST"])
def admin_flight_cancel(flight_id: int):
    # Отмена рейса
    try:
        service.cancel_flight(flight_id)
        flash(f"Рейс №{flight_id} отменён.", "success")
    except AviakassaError as exc:
        flash(str(exc), "error")
    return redirect(url_for("admin"))


# ---------- Вход и выход ----------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = service.authenticate(
            request.form.get("username", ""), request.form.get("password", ""))
        if user:
            session["user"] = {"username": user["username"], "role": user["role"]}
            flash(f"Добро пожаловать, {user['username']}!", "success")
            return redirect(url_for("admin"))
        flash("Неверное имя пользователя или пароль.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("Вы вышли из системы.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    ensure_database()   # БД создается и заполняется при первом запуске
    app.run(host="0.0.0.0", port=5000)
