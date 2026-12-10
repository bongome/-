"""Веб-приложение ИС «Авиакасса» (Flask).

Точка входа:  python app.py
Приложение доступно по адресу http://localhost:5000

Маршруты:
    /                      — форма поиска рейсов
    /flights               — результаты поиска
    /flight/<id>           — рейс и карта мест
    /booking/<id>/<seat>   — форма бронирования
    /booking/confirm       — оформление брони (POST)
    /bookings              — список бронирований
    /booking/<id>/cancel   — отмена брони (POST)
    /passengers            — пассажиры
    /admin                 — администрирование рейсов
    /login, /logout        — вход/выход оператора
"""

from __future__ import annotations

from datetime import date, timedelta

from flask import Flask, flash, redirect, render_template, request, session, url_for

from aviakassa.database import ensure_database
from aviakassa.services import (
    CLASS_NAMES,
    AviakassaError,
    AviakassaService,
    seat_label,
)

app = Flask(__name__)
app.secret_key = "aviakassa-coursework-secret-key"
service = AviakassaService()


@app.context_processor
def inject_globals():
    user = session.get("user")
    return {"current_user": user, "CLASS_NAMES": CLASS_NAMES}


# ----------------------------------------------------------------------
# Поиск и просмотр рейсов
# ----------------------------------------------------------------------
@app.route("/")
def index():
    cities = service.list_cities()
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    return render_template("index.html", cities=cities, default_date=tomorrow)


@app.route("/flights")
def flights():
    from_city = request.args.get("from_city") or None
    to_city = request.args.get("to_city") or None
    travel_date = request.args.get("date") or None
    results = service.search_flights(from_city, to_city, travel_date)
    return render_template(
        "flights.html",
        flights=results,
        from_city=from_city,
        to_city=to_city,
        travel_date=travel_date,
    )


@app.route("/flight/<int:flight_id>")
def flight_detail(flight_id: int):
    try:
        flight = service.get_flight(flight_id)
        seats = service.get_seat_map(flight_id)
    except AviakassaError as exc:
        flash(str(exc), "error")
        return redirect(url_for("index"))
    # Группируем места по рядам для карты салона
    rows: dict[int, list[dict]] = {}
    for seat in seats:
        row_num = int(seat["label"][:-1])
        rows.setdefault(row_num, []).append(seat)
    return render_template(
        "flight.html", flight=flight, seat_rows=rows, seat_label=seat_label
    )


# ----------------------------------------------------------------------
# Бронирование
# ----------------------------------------------------------------------
@app.route("/booking/<int:flight_id>/<seat>")
def booking_form(flight_id: int, seat: str):
    try:
        flight = service.get_flight(flight_id)
        seats = {s["label"]: s for s in service.get_seat_map(flight_id)}
        seat_info = seats.get(seat.upper())
        if seat_info is None:
            raise AviakassaError(f"Места {seat} нет на этом рейсе")
        if seat_info["occupied"]:
            raise AviakassaError(f"Место {seat} уже занято")
    except AviakassaError as exc:
        flash(str(exc), "error")
        return redirect(url_for("flight_detail", flight_id=flight_id))
    return render_template(
        "booking.html", flight=flight, seat=seat_info
    )


@app.route("/booking/confirm", methods=["POST"])
def booking_confirm():
    flight_id = int(request.form["flight_id"])
    seat = request.form["seat"]
    travel_class = request.form["travel_class"]
    passenger = {
        "full_name": request.form.get("full_name", ""),
        "passport_number": request.form.get("passport_number", ""),
        "phone": request.form.get("phone", ""),
        "email": request.form.get("email", ""),
        "birth_date": request.form.get("birth_date", ""),
    }
    try:
        booking = service.create_booking(passenger, flight_id, seat, travel_class)
    except AviakassaError as exc:
        flash(str(exc), "error")
        return redirect(url_for("flight_detail", flight_id=flight_id))
    return render_template("confirmation.html", booking=booking)


@app.route("/bookings")
def bookings():
    status = request.args.get("status") or None
    all_bookings = service.list_bookings(status=status)
    return render_template("bookings.html", bookings=all_bookings, status=status)


@app.route("/booking/<int:booking_id>/cancel", methods=["POST"])
def booking_cancel(booking_id: int):
    try:
        service.cancel_booking(booking_id)
        flash(f"Бронирование №{booking_id} отменено, место освобождено.", "success")
    except AviakassaError as exc:
        flash(str(exc), "error")
    return redirect(url_for("bookings"))


# ----------------------------------------------------------------------
# Пассажиры
# ----------------------------------------------------------------------
@app.route("/passengers")
def passengers():
    return render_template("passengers.html", passengers=service.list_passengers())


@app.route("/passengers/add", methods=["POST"])
def passenger_add():
    try:
        service.add_passenger(
            request.form.get("full_name", ""),
            request.form.get("passport_number", ""),
            request.form.get("phone", ""),
            request.form.get("email", ""),
            request.form.get("birth_date", ""),
        )
        flash("Пассажир добавлен.", "success")
    except AviakassaError as exc:
        flash(str(exc), "error")
    return redirect(url_for("passengers"))


# ----------------------------------------------------------------------
# Администрирование
# ----------------------------------------------------------------------
@app.route("/admin")
def admin():
    if not session.get("user"):
        flash("Требуется вход оператора.", "error")
        return redirect(url_for("login"))
    return render_template(
        "admin.html",
        flights=service.list_all_flights(),
        routes=service.list_routes(),
        aircraft=service.list_aircraft(),
    )


@app.route("/admin/flight/add", methods=["POST"])
def admin_flight_add():
    try:
        service.add_flight(
            int(request.form["route_id"]),
            int(request.form["aircraft_id"]),
            request.form.get("flight_number", ""),
            request.form.get("departure_time", ""),
            request.form.get("arrival_time", ""),
            float(request.form.get("base_price", 0) or 0),
        )
        flash("Рейс добавлен.", "success")
    except (AviakassaError, ValueError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("admin"))


@app.route("/admin/flight/<int:flight_id>/cancel", methods=["POST"])
def admin_flight_cancel(flight_id: int):
    try:
        service.cancel_flight(flight_id)
        flash(f"Рейс №{flight_id} отменён.", "success")
    except AviakassaError as exc:
        flash(str(exc), "error")
    return redirect(url_for("admin"))


# ----------------------------------------------------------------------
# Аутентификация
# ----------------------------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = service.authenticate(
            request.form.get("username", ""), request.form.get("password", "")
        )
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
    ensure_database()
    app.run(host="0.0.0.0", port=5000, debug=False)
