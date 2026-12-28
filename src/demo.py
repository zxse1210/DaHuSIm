import tkinter as tk
from datetime import datetime
import requests
import json

from gpio_handler import GPIOHandler

# ---------- настройки ----------
CITY = ""  # пустая строка — wttr.in попробует определить город по IP
WEATHER_URL = f"https://wttr.in/{CITY}?format=j1&lang=ru"

BG = "#181a20"
CARD_BG = "#252830"
ACCENT = "#285c42"
MUTED = "#777777"
FG = "white"

# ---------- окно ----------
root = tk.Tk()
root.title("DaHuSIm")
root.geometry("600x300")
root.configure(bg=BG)

root.grid_rowconfigure(0, weight=0)   # верхняя панель
root.grid_rowconfigure(1, weight=1)   # основная часть
root.grid_columnconfigure(0, weight=3)
root.grid_columnconfigure(1, weight=2)

# ---------- верхняя панель: время / день / дата ----------
top_frame = tk.Frame(root, bg=BG)
top_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(18, 6))

time_label = tk.Label(
    top_frame, text="", font=("Arial", 32, "bold"),
    bg=BG, fg=FG
)
time_label.pack()

date_label = tk.Label(
    top_frame, text="", font=("Arial", 14),
    bg=BG, fg="#aaaaaa"
)
date_label.pack(pady=(2, 0))

WEEKDAYS = ["Понедельник", "Вторник", "Среда", "Четверг",
            "Пятница", "Суббота", "Воскресенье"]
MONTHS = ["января", "февраля", "марта", "апреля", "мая", "июня",
          "июля", "августа", "сентября", "октября", "ноября", "декабря"]


def update_clock():
    now = datetime.now()
    time_label.config(text=now.strftime("%H:%M"))
    weekday = WEEKDAYS[now.weekday()]
    date_label.config(
        text=f"{weekday}, {now.day} {MONTHS[now.month - 1]} {now.year}"
    )
    root.after(1000, update_clock)


# ---------- левая панель: задачи ----------
left_frame = tk.Frame(root, bg=BG)
left_frame.grid(row=1, column=0, sticky="nsew", padx=(20, 10), pady=(0, 18))

title = tk.Label(
    left_frame, text="Ближайшие задачи",
    font=("Arial", 18, "bold"), bg=BG, fg=FG, anchor="w"
)
title.pack(fill="x", pady=(0, 8))

tasks = [
    "13:20 — Сделать домашку",
    "14:00 — Беседа с башкой",
    "16:30 — Сходить в магазин"
]
completed = [False] * len(tasks)
selected = 0

labels = []
for task in tasks:
    label = tk.Label(
        left_frame, text=task, font=("Arial", 14),
        anchor="w", padx=12, pady=8
    )
    label.pack(fill="x", pady=3)
    labels.append(label)


def update_display():
    for i, label in enumerate(labels):
        color = MUTED if completed[i] else FG
        background = ACCENT if i == selected else CARD_BG
        style = "overstrike" if completed[i] else "normal"
        label.config(fg=color, bg=background, font=("Arial", 14, style))


def complete_task():
    completed[selected] = True
    update_display()


def next_task():
    global selected
    selected = (selected + 1) % len(tasks)
    update_display()


# ---------- правая панель: погода ----------
right_frame = tk.Frame(root, bg=BG)
right_frame.grid(row=1, column=1, sticky="nsew", padx=(10, 20), pady=(0, 18))

weather_title = tk.Label(
    right_frame, text="Погода",
    font=("Arial", 18, "bold"), bg=BG, fg=FG, anchor="w"
)
weather_title.pack(fill="x", pady=(0, 8))

weather_body = tk.Label(
    right_frame, text="Загрузка…", font=("Arial", 13),
    bg=BG, fg="#cccccc", justify="left", anchor="nw", wraplength=220
)
weather_body.pack(fill="both", expand=True)


def fetch_weather():
    try:
        resp = requests.get(WEATHER_URL, timeout=8)
        print(f"[weather] GET {WEATHER_URL} -> {resp.status_code}")
        resp.raise_for_status()
        data = resp.json()

        print("[weather] raw JSON:")
        print(json.dumps(data, ensure_ascii=False, indent=2))

        cc = data["current_condition"][0]
        print("[weather] current_condition:")
        print(json.dumps(cc, ensure_ascii=False, indent=2))

        temp_c = cc["temp_C"]
        feels = cc["FeelsLikeC"]
        desc = cc["lang_ru"][0]["value"]
        humidity = cc["humidity"]
        wind_kmh = cc["windspeedKmph"]

        text = (
            f"{desc}\n\n"
            f"Температура: {temp_c}°C\n"
            f"Ощущается: {feels}°C\n"
            f"Влажность: {humidity}%\n"
            f"Ветер: {wind_kmh} км/ч"
        )
        weather_body.config(text=text, fg="#dddddd")

    except Exception as e:
        print("[weather] ERROR:", repr(e))
        try:
            print("[weather] body[:500]:", resp.text[:500])
        except Exception:
            pass
        weather_body.config(text=f"Не удалось получить погоду:\n{e}", fg="#ff8888")

    root.after(10 * 60 * 1000, fetch_weather)


# ---------- GPIO ----------
gpio = GPIOHandler(on_short=complete_task, on_long=next_task)


def check_gpio():
    try:
        gpio.poll()
    except Exception as e:
        print("GPIO error:", e)
    root.after(20, check_gpio)


def close():
    try:
        gpio.close()
    except Exception:
        pass
    root.destroy()


# ---------- запуск ----------
root.protocol("WM_DELETE_WINDOW", close)

update_display()
update_clock()
fetch_weather()
check_gpio()

root.mainloop()
