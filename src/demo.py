import tkinter as tk
from gpio_handler import GPIOHandler

root = tk.Tk()
root.title("SmartDesk — тест GPIO")
root.geometry("500x350")
root.configure(bg="#181a20")

tasks = [
    "13:20 — Сделать домашку",
    "14:00 — Беседа с башкой",
    "16:30 — Сходить в магазин"
]

completed = [False] * len(tasks)
selected = 0

title = tk.Label(
    root,
    text="Ближайшие задачи",
    font=("Arial", 22, "bold"),
    bg="#181a20",
    fg="white"
)
title.pack(pady=25)

labels = []

for task in tasks:
    label = tk.Label(
        root,
        text=task,
        font=("Arial", 16),
        anchor="w",
        padx=15,
        pady=10
    )
    label.pack(fill="x", padx=25, pady=4)
    labels.append(label)


def update_display():
    for i, label in enumerate(labels):
        color = "#777777" if completed[i] else "white"
        background = "#285c42" if i == selected else "#252830"
        style = "overstrike" if completed[i] else "normal"

        label.config(
            fg=color,
            bg=background,
            font=("Arial", 16, style)
        )


def complete_task():
    completed[selected] = True
    update_display()


def next_task():
    global selected
    selected = (selected + 1) % len(tasks)
    update_display()


gpio = GPIOHandler(
    on_short=complete_task,
    on_long=next_task
)


def check_gpio():
    gpio.poll()
    root.after(20, check_gpio)


def close():
    gpio.close()
    root.destroy()


root.protocol("WM_DELETE_WINDOW", close)

update_display()
check_gpio()
root.mainloop()
