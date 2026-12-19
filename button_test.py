import tkinter as tk
import time

from gpiozero import Device, Button
from gpiozero.pins.mock import MockFactory

Device.pin_factory = MockFactory()
button = Button(17)

root = tk.Tk()
root.title("SmartDesk — GPIO")
root.geometry("400x300")
root.configure(bg="#202124")

status = tk.Label(
    root, text="Ожидание нажатия",
    font=("Arial", 16),
    bg="#202124", fg="white"
)
status.pack(pady=25)

def press(event):
    button.pin.drive_low()
    global start
    start = time.monotonic()
    status.config(text="Кнопка нажата", fg="orange")

def release(event):
    button.pin.drive_high()
    duration = time.monotonic() - start

    if duration >= 1:
        status.config(text="Следующая задача", fg="cyan")
    else:
        status.config(text="Задача выполнена", fg="lightgreen")

btn = tk.Button(
    root, text="НАЖМИ",
    font=("Arial", 20, "bold"),
    width=12, height=3
)
btn.pack(pady=10)

btn.bind("<ButtonPress-1>", press)
btn.bind("<ButtonRelease-1>", release)

root.mainloop()
