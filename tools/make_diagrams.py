"""Генерация диаграмм для пояснительной записки.

Создаёт PNG-файлы в каталоге diagrams/:
    er_diagram.png        — ER-модель БД (7 таблиц)
    usecase_diagram.png   — диаграмма вариантов использования
    class_diagram.png     — диаграмма классов
    sequence_diagram.png  — диаграмма последовательности (бронирование)
    idef0_diagram.png     — контекстная диаграмма IDEF0 (A0)
    flowchart_search.png  — блок-схема алгоритма поиска рейсов
    flowchart_booking.png — блок-схема алгоритма бронирования
    flowchart_cancel.png  — блок-схема алгоритма отмены брони
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Ellipse, Polygon

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "diagrams")
os.makedirs(OUT, exist_ok=True)

BLUE = "#1a4f8b"
LIGHT = "#d9ecff"
GOLD = "#fdeecd"
GREY = "#eef1f5"
DARK = "#1c2733"


def new_fig(w=12, h=8):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text, fc="white", ec=BLUE, fs=10, bold=False, style="round,pad=0.02"):
    p = FancyBboxPatch((x, y), w, h, boxstyle=style, fc=fc, ec=ec, lw=1.4)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, color=DARK, fontweight="bold" if bold else "normal",
            linespacing=1.4)
    return p


def arrow(ax, x1, y1, x2, y2, text="", tx=None, ty=None, style="-|>", color=DARK, ls="-"):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=13,
                        color=color, lw=1.2, linestyle=ls, shrinkA=1, shrinkB=1)
    ax.add_patch(a)
    if text:
        ax.text(tx if tx is not None else (x1 + x2) / 2,
                ty if ty is not None else (y1 + y2) / 2,
                text, ha="center", va="center", fontsize=8.5, color=DARK,
                bbox=dict(fc="white", ec="none", pad=1.2))


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("created:", path)


# ======================================================================
# 1. ER-диаграмма
# ======================================================================
def er_diagram():
    fig, ax = new_fig(13, 9.5)

    def table(x, y, name, fields):
        w, fh = 21, 3.1
        h = fh + len(fields) * 3.4
        box(ax, x, y, w, h, "", fc="white", style="square,pad=0")
        box(ax, x, y + h - fh, w, fh, name, fc=BLUE, ec=BLUE, fs=10.5, bold=True,
            style="square,pad=0")
        ax.texts[-1].set_color("white")
        for i, f in enumerate(fields):
            ax.text(x + 1, y + h - fh - 2.2 - i * 3.4, f, fontsize=8.6, va="center")
        return x, y, w, h

    users = table(2, 74, "users", ["PK  user_id", "username UQ", "password_hash", "role", "created_at"])
    aircraft = table(39.5, 74, "aircraft", ["PK  aircraft_id", "model UQ", "seats_economy", "seats_business"])
    routes = table(77, 74, "routes", ["PK  route_id", "from_city", "to_city", "distance_km", "UQ(from_city,to_city)"])
    flights = table(39.5, 38, "flights", ["PK  flight_id", "FK  route_id", "FK  aircraft_id", "flight_number UQ",
                                          "departure_time", "arrival_time", "base_price", "status"])
    passengers = table(2, 2, "passengers", ["PK  passenger_id", "full_name", "passport_number UQ",
                                             "phone", "email", "birth_date"])
    bookings = table(39.5, 2, "bookings", ["PK  booking_id", "FK  passenger_id", "FK  flight_id",
                                            "booking_date", "status", "total_price"])
    tickets = table(77, 2, "tickets", ["PK  ticket_id", "FK  booking_id UQ", "seat_number",
                                       "travel_class", "price", "issue_date"])

    # связи: многие-к-одному (стрелка от дочерней таблицы к родительской)
    arrow(ax, 47, 65.2, 47, 74, "1:N", 43.5, 69.5)               # flights -> aircraft
    arrow(ax, 60.5, 63, 84, 74, "1:N", 76, 71)                   # flights -> routes
    arrow(ax, 47, 38, 47, 25.8, "1:N", 50.5, 31)                 # flights -> bookings
    arrow(ax, 23, 10, 39.5, 10, "1:N", 31, 12)                   # passengers -> bookings
    arrow(ax, 60.5, 10, 77, 10, "1:N", 68.5, 12)                 # bookings -> tickets

    ax.text(50, 97.5, "ER-модель базы данных ИС «Авиакасса» (7 таблиц, нормализация до 3НФ)",
            ha="center", fontsize=13, fontweight="bold", color=BLUE)
    save(fig, "er_diagram.png")


# ======================================================================
# 2. Диаграмма вариантов использования
# ======================================================================
def usecase_diagram():
    fig, ax = new_fig(13, 9)
    # граница системы
    box(ax, 22, 6, 62, 86, "", fc=GREY, ec=DARK, style="square,pad=0")
    ax.text(53, 89.5, "ИС «Авиакасса»", ha="center", fontsize=13, fontweight="bold")

    def actor(x, y, name):
        ax.plot([x], [y + 7], "o", color=DARK, ms=7)
        ax.plot([x, x], [y + 7, y + 2.5], color=DARK, lw=1.6)
        ax.plot([x - 3.5, x + 3.5], [y + 5.5, y + 5.5], color=DARK, lw=1.6)
        ax.plot([x, x - 3], [y + 2.5, y - 2], color=DARK, lw=1.6)
        ax.plot([x, x + 3], [y + 2.5, y - 2], color=DARK, lw=1.6)
        ax.text(x, y - 4.5, name, ha="center", fontsize=10.5, fontweight="bold")

    def uc(x, y, name, w=24):
        e = Ellipse((x, y), w, 8.5, fc="white", ec=BLUE, lw=1.4)
        ax.add_patch(e)
        ax.text(x, y, name, ha="center", va="center", fontsize=9.5)

    actor(10, 74, "Пассажир")
    actor(10, 40, "Оператор")
    actor(10, 12, "Администратор")

    uc(53, 80, "Поиск рейсов")
    uc(53, 69, "Просмотр карты мест")
    uc(53, 58, "Бронирование билета")
    uc(53, 47, "Отмена брони")
    uc(53, 36, "Просмотр бронирований")
    uc(53, 25, "Управление пассажирами")
    uc(53, 14, "Управление рейсами")

    for y in (80, 69, 58, 47, 36):
        arrow(ax, 13, 74, 41, y)
    for y in (58, 47, 36, 25):
        arrow(ax, 13, 40, 41, y)
    for y in (25, 14):
        arrow(ax, 13, 12, 41, y)

    save(fig, "usecase_diagram.png")


# ======================================================================
# 3. Диаграмма классов
# ======================================================================
def class_diagram():
    fig, ax = new_fig(13, 9)

    def cls(x, y, w, name, attrs, methods):
        h = 4 + len(attrs) * 3.2 + len(methods) * 3.2 + 1
        box(ax, x, y, w, h, "", fc="white", style="square,pad=0")
        box(ax, x, y + h - 4.5, w, 4.5, name, fc=BLUE, ec=BLUE, fs=10, bold=True,
            style="square,pad=0")
        ax.texts[-1].set_color("white")
        yy = y + h - 4.5
        for a in attrs:
            yy -= 3.2
            ax.text(x + 1, yy + 1.6, a, fontsize=8.2, va="center")
        ax.plot([x, x + w], [yy, yy], color=DARK, lw=0.8)
        for m in methods:
            yy -= 3.2
            ax.text(x + 1, yy + 1.6, m, fontsize=8.2, va="center")
        return y + h

    top = cls(36, 52, 28, "AviakassaService",
              ["- db_path: str"],
              ["+ search_flights()", "+ get_seat_map()", "+ calculate_price()",
               "+ create_booking()", "+ cancel_booking()", "+ add_passenger()",
               "+ add_flight() / cancel_flight()", "+ authenticate()"])
    cls(2, 52, 28, "Database (модуль)",
        ["- SCHEMA: str"],
        ["+ get_connection()", "+ init_db()", "+ seed_db()", "+ hash_password()"])
    cls(70, 52, 28, "WebApp (Flask)",
        ["- service: AviakassaService"],
        ["+ index() / flights()", "+ flight_detail()", "+ booking_form()",
         "+ booking_confirm()", "+ booking_cancel()", "+ admin()"])
    cls(2, 4, 28, "Flight (сущность)",
        ["- flight_id, flight_number", "- departure_time, arrival_time",
         "- base_price, status"],
        ["+ is_bookable()"])
    cls(36, 4, 28, "Booking + Ticket",
        ["- booking_id, status", "- seat_number, travel_class", "- total_price"],
        ["+ is_active()"])
    cls(70, 4, 28, "Passenger + User",
        ["- passenger_id, full_name", "- passport_number", "- username, role"],
        ["+ validate()"])

    arrow(ax, 50, 52, 50, 34, "", style="-|>", ls="--")
    arrow(ax, 30, 60, 36, 60, "использует", 33, 62.5)
    arrow(ax, 64, 60, 70, 60, "вызывает", 67, 62.5)
    arrow(ax, 50, 34, 50, 26, "управляет", 53.5, 30)
    arrow(ax, 36, 20, 30, 20, "", ls="--")
    arrow(ax, 64, 20, 70, 20, "", ls="--")

    ax.text(50, 96.5, "Диаграмма классов ИС «Авиакасса»", ha="center",
            fontsize=13, fontweight="bold", color=BLUE)
    save(fig, "class_diagram.png")


# ======================================================================
# 4. Диаграмма последовательности (бронирование)
# ======================================================================
def sequence_diagram():
    fig, ax = new_fig(12, 9)
    actors = [("Пассажир", 12), ("WebApp\n(контроллер)", 34), ("AviakassaService", 56), ("SQLite БД", 80)]
    top_y, bot_y = 88, 10
    for name, x in actors:
        box(ax, x - 9, top_y, 18, 8, name, fc=LIGHT, fs=9.5, bold=True)
        ax.plot([x, x], [top_y, bot_y], color=DARK, lw=1, ls=(0, (4, 3)))

    def msg(x1, x2, y, text):
        arrow(ax, x1, y, x2, y, "", style="-|>")
        ax.text((x1 + x2) / 2, y + 1.6, text, ha="center", fontsize=8.8,
                bbox=dict(fc="white", ec="none", pad=1))

    def ret(x1, x2, y, text=""):
        arrow(ax, x1, y, x2, y, "", style="->", ls="--", color=BLUE)
        if text:
            ax.text((x1 + x2) / 2, y + 1.6, text, ha="center", fontsize=8.8, color=BLUE)

    p, w, s, d = 12, 34, 56, 80
    msg(p, w, 80, "1. GET /flight/<id>")
    msg(w, s, 74, "2. get_seat_map(flight_id)")
    msg(s, d, 68, "3. SELECT занятых мест")
    ret(d, s, 62, "4. занятые места")
    ret(s, w, 56, "5. карта мест + цены")
    msg(w, p, 50, "6. карта салона")
    msg(p, w, 44, "7. POST /booking/confirm")
    msg(w, s, 38, "8. create_booking(...)")
    msg(s, d, 32, "9. INSERT booking + ticket")
    ret(d, s, 26, "10. booking_id")
    ret(s, w, 20, "11. данные брони")
    msg(w, p, 14, "12. подтверждение + билет")

    ax.text(50, 97, "Диаграмма последовательности: бронирование билета",
            ha="center", fontsize=13, fontweight="bold", color=BLUE)
    save(fig, "sequence_diagram.png")


# ======================================================================
# 5. IDEF0
# ======================================================================
def idef0_diagram():
    fig, ax = new_fig(12, 8)
    box(ax, 30, 30, 40, 34, "A0\nИС «Авиакасса»", fc=LIGHT, fs=13, bold=True)
    # входы слева
    arrow(ax, 2, 52, 30, 52, "Запросы на поиск\nрейсов", 16, 56)
    arrow(ax, 2, 42, 30, 42, "Данные пассажира\nи заявки на бронь", 16, 46)
    # выходы справа
    arrow(ax, 70, 52, 98, 52, "Результаты поиска,\nкарта мест", 84, 56)
    arrow(ax, 70, 42, 98, 42, "Билеты, подтверждения\nбронирования", 84, 46)
    # управление сверху
    arrow(ax, 42, 96, 42, 64, "Правила тарификации,\nрасписание рейсов", 42, 82)
    arrow(ax, 58, 96, 58, 64, "Регламенты авиакомпании", 58, 82)
    # механизмы снизу
    arrow(ax, 42, 30, 42, 4, "Оператор,\nадминистратор", 42, 16)
    arrow(ax, 58, 30, 58, 4, "СУБД SQLite,\nПО «Авиакасса»", 58, 16)

    ax.text(50, 99, "Контекстная диаграмма IDEF0 (A0)", ha="center",
            fontsize=13, fontweight="bold", color=BLUE)
    save(fig, "idef0_diagram.png")


# ======================================================================
# 6. Блок-схемы
# ======================================================================
def flowchart_box(ax, x, y, w, h, text, kind="process", fc="white"):
    if kind == "start":
        box(ax, x, y, w, h, text, fc=GOLD, fs=9.5, bold=True, style="round,pad=0.3")
    elif kind == "decision":
        cx, cy = x + w / 2, y + h / 2
        ax.add_patch(Polygon([(cx, y + h), (x + w, cy), (cx, y), (x, cy)],
                             closed=True, fc="#ffe1e1", ec="#c0392b", lw=1.3))
        ax.text(cx, cy, text, ha="center", va="center", fontsize=8.8)
    elif kind == "io":
        box(ax, x, y, w, h, text, fc=LIGHT, fs=9.5, style="square,pad=0")
    else:
        box(ax, x, y, w, h, text, fc="white", fs=9.5, style="square,pad=0")


def flowchart_search():
    fig, ax = new_fig(9, 11)
    flowchart_box(ax, 35, 92, 30, 5, "Начало", "start")
    flowchart_box(ax, 25, 84, 50, 6, "Ввод: город отправления,\nприбытия, дата", "io")
    flowchart_box(ax, 25, 75, 50, 6, "SELECT рейсов по маршруту\nи дате (status=scheduled)")
    flowchart_box(ax, 30, 66, 40, 8, "Рейсы найдены?", "decision")
    flowchart_box(ax, 25, 56, 50, 6, "Для каждого рейса:\nподсчёт свободных мест")
    flowchart_box(ax, 25, 47, 50, 6, "Расчёт цен эконом/бизнес")
    flowchart_box(ax, 35, 38, 30, 5, "Вывод списка рейсов", "io")
    flowchart_box(ax, 25, 28, 50, 6, "Вывод: «Рейсов не найдено»", "io")
    flowchart_box(ax, 35, 19, 30, 5, "Конец", "start")
    arrow(ax, 50, 92, 50, 90)
    arrow(ax, 50, 84, 50, 81)
    arrow(ax, 50, 75, 50, 74)
    arrow(ax, 50, 66, 50, 62)
    arrow(ax, 50, 56, 50, 53)
    arrow(ax, 50, 47, 50, 43)
    arrow(ax, 50, 38, 50, 24)
    arrow(ax, 30, 70, 30, 31)
    arrow(ax, 30, 31, 35, 31)
    ax.text(64, 70, "да", fontsize=9)
    ax.text(33, 50, "нет", fontsize=9)
    ax.text(50, 3, "Блок-схема алгоритма поиска рейсов", ha="center",
            fontsize=12, fontweight="bold", color=BLUE)
    save(fig, "flowchart_search.png")


def flowchart_booking():
    fig, ax = new_fig(9, 12)
    flowchart_box(ax, 35, 93, 30, 5, "Начало", "start")
    flowchart_box(ax, 25, 85, 50, 6, "Ввод: рейс, место, класс,\nданные пассажира", "io")
    flowchart_box(ax, 30, 76, 40, 8, "Рейс существует\nи не отменён?", "decision")
    flowchart_box(ax, 30, 66, 40, 8, "Место существует\nи соответствует классу?", "decision")
    flowchart_box(ax, 30, 56, 40, 8, "Место свободно?", "decision")
    flowchart_box(ax, 25, 46, 50, 6, "Расчёт цены:\nbase_price × class_coef")
    flowchart_box(ax, 25, 37, 50, 6, "INSERT бронирование и билет\n(транзакция)")
    flowchart_box(ax, 35, 28, 30, 5, "Вывод билета", "io")
    flowchart_box(ax, 2, 18, 25, 6, "Вывод сообщения\nоб ошибке", "io")
    flowchart_box(ax, 35, 9, 30, 5, "Конец", "start")
    arrow(ax, 50, 93, 50, 91)
    arrow(ax, 50, 85, 50, 84)
    arrow(ax, 50, 76, 50, 74)
    arrow(ax, 50, 66, 50, 64)
    arrow(ax, 50, 56, 50, 52)
    arrow(ax, 50, 46, 50, 43)
    arrow(ax, 50, 37, 50, 33)
    arrow(ax, 50, 28, 50, 14)
    arrow(ax, 70, 80, 88, 80); arrow(ax, 88, 80, 88, 21); arrow(ax, 88, 21, 27, 21)
    arrow(ax, 70, 70, 88, 70); arrow(ax, 88, 70, 88, 21)
    arrow(ax, 70, 60, 88, 60); arrow(ax, 88, 60, 88, 21)
    ax.text(72, 81.5, "нет", fontsize=9)
    ax.text(72, 71.5, "нет", fontsize=9)
    ax.text(72, 61.5, "нет", fontsize=9)
    ax.text(50, 2, "Блок-схема алгоритма бронирования", ha="center",
            fontsize=12, fontweight="bold", color=BLUE)
    save(fig, "flowchart_booking.png")


def flowchart_cancel():
    fig, ax = new_fig(9, 11)
    flowchart_box(ax, 35, 92, 30, 5, "Начало", "start")
    flowchart_box(ax, 25, 84, 50, 6, "Ввод: номер бронирования", "io")
    flowchart_box(ax, 30, 74, 40, 8, "Бронирование\nсуществует?", "decision")
    flowchart_box(ax, 30, 64, 40, 8, "Статус = active?", "decision")
    flowchart_box(ax, 25, 54, 50, 6, "UPDATE bookings\nSET status = 'cancelled'")
    flowchart_box(ax, 25, 45, 50, 6, "Место автоматически\nсвободно для продажи")
    flowchart_box(ax, 35, 36, 30, 5, "Вывод подтверждения", "io")
    flowchart_box(ax, 2, 26, 25, 6, "Вывод сообщения\nоб ошибке", "io")
    flowchart_box(ax, 35, 17, 30, 5, "Конец", "start")
    arrow(ax, 50, 92, 50, 90)
    arrow(ax, 50, 84, 50, 82)
    arrow(ax, 50, 74, 50, 72)
    arrow(ax, 50, 64, 50, 60)
    arrow(ax, 50, 54, 50, 51)
    arrow(ax, 50, 45, 50, 41)
    arrow(ax, 50, 36, 50, 22)
    arrow(ax, 70, 78, 88, 78); arrow(ax, 88, 78, 88, 29); arrow(ax, 88, 29, 27, 29)
    arrow(ax, 70, 68, 88, 68); arrow(ax, 88, 68, 88, 29)
    ax.text(72, 79.5, "нет", fontsize=9)
    ax.text(72, 69.5, "нет", fontsize=9)
    ax.text(50, 3, "Блок-схема алгоритма отмены брони", ha="center",
            fontsize=12, fontweight="bold", color=BLUE)
    save(fig, "flowchart_cancel.png")


# ======================================================================
# 7. Декомпозиция IDEF0 (A0 -> A1, A2, A3)
# ======================================================================
def idef0_decomp():
    fig, ax = new_fig(12, 8)
    box(ax, 32, 78, 36, 14, "A0\nИС «Авиакасса»", fc=LIGHT, fs=11, bold=True)
    box(ax, 4, 40, 28, 22, "A1\nПоиск рейсов", fc="white", fs=11, bold=True)
    box(ax, 36, 40, 28, 22, "A2\nБронирование билета", fc="white", fs=11, bold=True)
    box(ax, 68, 40, 28, 22, "A3\nОтмена брони", fc="white", fs=11, bold=True)
    box(ax, 4, 8, 28, 20, "БД: рейсы,\nместа, пассажиры", fc=GREY, fs=9.5)
    box(ax, 36, 8, 28, 20, "БД: бронирования,\nбилеты", fc=GREY, fs=9.5)
    box(ax, 68, 8, 28, 20, "БД: статусы\nбронирований", fc=GREY, fs=9.5)
    arrow(ax, 42, 78, 18, 62, "запрос", 26, 72)
    arrow(ax, 50, 78, 50, 62, "заявка", 54, 72)
    arrow(ax, 58, 78, 82, 62, "заявка", 74, 72)
    arrow(ax, 18, 40, 18, 28, "результат", 24, 34)
    arrow(ax, 50, 40, 50, 28, "билет", 55, 34)
    arrow(ax, 82, 40, 82, 28, "подтверждение", 88, 34)
    ax.text(50, 97, "Декомпозиция контекстной диаграммы IDEF0", ha="center",
            fontsize=13, fontweight="bold", color=BLUE)
    save(fig, "idef0_decomp.png")


# ======================================================================
# 8. Диаграмма развёртывания (deployment)
# ======================================================================
def deployment_diagram():
    fig, ax = new_fig(12, 8)
    box(ax, 4, 30, 26, 40, "Клиентский\nкомпьютер\n\nВеб-браузер\n(Chrome, Edge,\nFirefox)", fc=LIGHT, fs=10)
    box(ax, 40, 30, 26, 40, "Сервер\nприложения\n\nPython 3.11\nFlask\napp.py", fc="white", fs=10)
    box(ax, 74, 30, 22, 40, "Файловая\nсистема\n\naviakassa.db\n(SQLite)", fc=GOLD, fs=10)
    arrow(ax, 30, 55, 40, 55, "HTTP/HTTPS", 35, 58)
    arrow(ax, 66, 55, 74, 55, "SQL", 70, 58)
    ax.text(50, 97, "Диаграмма развёртывания системы", ha="center",
            fontsize=13, fontweight="bold", color=BLUE)
    save(fig, "deployment_diagram.png")


if __name__ == "__main__":
    er_diagram()
    usecase_diagram()
    class_diagram()
    sequence_diagram()
    idef0_diagram()
    idef0_decomp()
    deployment_diagram()
    flowchart_search()
    flowchart_booking()
    flowchart_cancel()
    print("Все диаграммы готовы.")
