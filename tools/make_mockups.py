"""Генерация макетов интерфейса ИС «Авиакасса» (раздел 2.3).

Создаёт PNG-макеты ключевых экранов веб-интерфейса:
    ui_mockup_search.png   — главная страница (поиск рейсов)
    ui_mockup_seatmap.png  — карта мест салона
    ui_mockup_booking.png  — форма бронирования
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "diagrams")
os.makedirs(OUT, exist_ok=True)

BLUE = "#1a4f8b"
LIGHT = "#d9ecff"
GOLD = "#fdeecd"
DARK = "#1c2733"
MUTED = "#6b7a8d"


def new_fig(w=12, h=7.5):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    return fig, ax


def rect(ax, x, y, w, h, fc="white", ec="#c9d4e2", lw=1.2, style="round,pad=0.02"):
    p = FancyBboxPatch((x, y), w, h, boxstyle=style, fc=fc, ec=ec, lw=lw)
    ax.add_patch(p)
    return p


def text(ax, x, y, s, fs=10, color=DARK, ha="left", va="center", bold=False):
    ax.text(x, y, s, fontsize=fs, color=color, ha=ha, va=va,
            fontweight="bold" if bold else "normal")


def browser_frame(ax, title):
    """Рамка окна браузера с шапкой приложения."""
    rect(ax, 2, 4, 96, 92, fc="white", ec=DARK, lw=1.6, style="square,pad=0")
    rect(ax, 2, 88, 96, 8, fc=BLUE, ec=BLUE, style="square,pad=0")
    text(ax, 5, 92, "✈ Авиакасса", fs=13, color="white", bold=True)
    for i, item in enumerate(["Поиск рейсов", "Бронирования", "Пассажиры", "Админка", "Вход"]):
        text(ax, 30 + i * 13, 92, item, fs=9.5, color="#dce8f5")
    text(ax, 50, 84, title, fs=15, bold=True)


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("created:", path)


# ----------------------------------------------------------------------
def mockup_search():
    fig, ax = new_fig()
    browser_frame(ax, "Бронирование авиабилетов")
    # форма поиска
    rect(ax, 6, 62, 88, 16)
    for i, (label, val) in enumerate([("Откуда", "Москва ▾"), ("Куда", "Санкт-Петербург ▾"),
                                      ("Дата вылета", "11.12.2026")]):
        x = 9 + i * 24
        text(ax, x, 74.5, label, fs=9, color=MUTED, bold=True)
        rect(ax, x, 65, 21, 7, fc="#f7f9fc")
        text(ax, x + 1, 68.5, val, fs=9.5)
    rect(ax, 81, 65, 11, 7, fc=BLUE, ec=BLUE)
    text(ax, 86.5, 68.5, "Найти", fs=10, color="white", ha="center", bold=True)
    # результаты
    text(ax, 6, 58, "Рейсы: Москва → Санкт-Петербург, 11.12.2026", fs=12, bold=True)
    rows = [
        ("SU-1001", "08:00 – 09:30", "Airbus A320", "4 500 ₽", "свободно: 132"),
        ("SU-1003", "19:00 – 20:30", "Boeing 737-800", "5 200 ₽", "свободно: 148"),
        ("SU-1005", "11:00 – 12:30", "Airbus A320", "4 800 ₽", "свободно: 97"),
    ]
    for i, (num, time, ac, price, free) in enumerate(rows):
        y = 46 - i * 11
        rect(ax, 6, y, 88, 9)
        text(ax, 9, y + 4.5, num, fs=11, bold=True)
        text(ax, 22, y + 4.5, time, fs=10)
        text(ax, 40, y + 4.5, ac, fs=10, color=MUTED)
        text(ax, 62, y + 4.5, price, fs=11, bold=True)
        text(ax, 72, y + 4.5, free, fs=9.5, color=MUTED)
        rect(ax, 84, y + 2, 8, 5, fc=BLUE, ec=BLUE)
        text(ax, 88, y + 4.5, "Выбрать", fs=8.5, color="white", ha="center", bold=True)
    save(fig, "ui_mockup_search.png")


def mockup_seatmap():
    fig, ax = new_fig()
    browser_frame(ax, "Рейс SU-1001: Москва → Санкт-Петербург")
    text(ax, 6, 80, "Вылет: 11.12.2026 08:00 · Airbus A320 · 633 км", fs=10.5, color=MUTED)
    text(ax, 6, 74, "Карта мест", fs=12, bold=True)
    # легенда
    rect(ax, 6, 68, 3, 3, fc=LIGHT, ec="#c9d4e2"); text(ax, 10, 69.5, "свободно (эконом)", fs=9)
    rect(ax, 26, 68, 3, 3, fc=GOLD, ec="#c9d4e2"); text(ax, 30, 69.5, "свободно (бизнес)", fs=9)
    rect(ax, 48, 68, 3, 3, fc="#e3e8ef", ec="#c9d4e2"); text(ax, 52, 69.5, "занято", fs=9)
    # карта салона: 10 рядов x 4 места
    occupied = {6, 9, 14, 22, 31}
    for row in range(10):
        y = 60 - row * 5.2
        text(ax, 8, y + 1.5, str(row + 1), fs=9, color=MUTED, ha="right")
        for col in range(4):
            idx = row * 4 + col + 1
            x = 12 + col * 8
            label = f"{row + 1}{'ABCD'[col]}"
            if idx in occupied:
                rect(ax, x, y, 6.5, 3.6, fc="#e3e8ef")
                text(ax, x + 3.25, y + 1.8, label, fs=7.5, ha="center", color=MUTED)
            elif idx <= 12:
                rect(ax, x, y, 6.5, 3.6, fc=GOLD)
                text(ax, x + 3.25, y + 1.8, label, fs=7.5, ha="center")
            else:
                rect(ax, x, y, 6.5, 3.6, fc=LIGHT)
                text(ax, x + 3.25, y + 1.8, label, fs=7.5, ha="center")
    text(ax, 12, 8, "Нажмите на свободное место, чтобы забронировать его.", fs=9.5, color=MUTED)
    save(fig, "ui_mockup_seatmap.png")


def mockup_booking():
    fig, ax = new_fig()
    browser_frame(ax, "Бронирование билета")
    # карточка рейса
    rect(ax, 6, 68, 88, 12)
    text(ax, 9, 76, "Рейс SU-1001: Москва → Санкт-Петербург", fs=11.5, bold=True)
    text(ax, 9, 71.5, "Вылет: 11.12.2026 08:00 · Airbus A320", fs=10, color=MUTED)
    text(ax, 60, 76, "Место: 5A", fs=11, bold=True)
    text(ax, 60, 71.5, "Класс: Эконом", fs=10, color=MUTED)
    text(ax, 82, 73.5, "4 500 ₽", fs=13, bold=True, color=BLUE)
    # форма пассажира
    text(ax, 6, 62, "Данные пассажира", fs=12, bold=True)
    fields = [("ФИО *", "Иванов Иван Петрович"), ("Номер паспорта *", "4501 234567"),
              ("Телефон", "+7 916 123-45-67"), ("E-mail", "ivanov@example.com"),
              ("Дата рождения", "14.05.1990")]
    for i, (label, val) in enumerate(fields):
        col = i % 2
        row = i // 2
        x = 6 + col * 45
        y = 52 - row * 11
        text(ax, x, y + 6, label, fs=9, color=MUTED, bold=True)
        rect(ax, x, y, 41, 5.5, fc="#f7f9fc")
        text(ax, x + 1, y + 2.75, val, fs=9.5)
    rect(ax, 6, 10, 88, 6, fc=BLUE, ec=BLUE)
    text(ax, 50, 13, "Забронировать за 4 500 ₽", fs=11, color="white", ha="center", bold=True)
    save(fig, "ui_mockup_booking.png")


if __name__ == "__main__":
    mockup_search()
    mockup_seatmap()
    mockup_booking()
    print("Макеты готовы.")
