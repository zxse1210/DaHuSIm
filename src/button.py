import tkinter as tk
from pathlib import Path

PULL = Path(
    "/sys/devices/platform/gpio-sim.0/"
    "gpiochip0/sim_gpio17/pull"
)

root = tk.Tk()
root.title("DaHuSIm — эмулятор кнопки")
root.geometry("400x300")
root.configure(bg="#202124")

status = tk.Label(
    root,
    text="Кнопка отпущена",
    font=("Arial", 16),
    bg="#202124",
    fg="lightgreen"
)
status.pack(pady=25)


def press(event):
    PULL.write_text("pull-down\n")
    status.config(text="Кнопка нажата", fg="orange")


def release(event=None):
    PULL.write_text("pull-up\n")
    status.config(text="Кнопка отпущена", fg="lightgreen")


def close():
    release()
    root.destroy()


btn = tk.Button(
    root,
    text="НАЖМИ",
    font=("Arial", 20, "bold"),
    width=12,
    height=3
)
btn.pack(pady=10)

btn.bind("<ButtonPress-1>", press)
btn.bind("<ButtonRelease-1>", release)

root.protocol("WM_DELETE_WINDOW", close)
root.mainloop()
