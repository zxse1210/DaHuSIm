import os
import signal
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
GPIO_SIM_PULL = Path(
    "/sys/devices/platform/gpio-sim.0/gpiochip0/sim_gpio17/pull"
)


def die(msg: str, code: int = 1) -> None:
    print(f"[run] {msg}", file=sys.stderr)
    sys.exit(code)


def check_env() -> None:
    if os.geteuid() != 0:
        die("Запустите с sudo: sudo python3 run.py")

    if not GPIO_SIM_PULL.parent.exists():
        die(
            f"Не найден gpio-sim: {GPIO_SIM_PULL.parent}\n"
            "  Проверьте: modprobe gpio-sim && gpioinfo /dev/gpiochip0"
        )

    for name in ("demo.py", "button.py"):
        if not (HERE / name).exists():
            die(f"{name} не найден рядом с run.py ({HERE})")


def stop_all(procs: list[tuple[str, subprocess.Popen]]) -> None:
    for _, p in procs:
        if p.poll() is None:
            p.terminate()
    for name, p in procs:
        try:
            p.wait(timeout=3)
        except subprocess.TimeoutExpired:
            print(f"[run] {name} не завершился — kill", file=sys.stderr)
            p.kill()
            p.wait()

    # вернуть линию в отпущенное состояние
    try:
        GPIO_SIM_PULL.write_text("pull-up\n")
    except Exception:
        pass


def main() -> None:
    check_env()

    procs: list[tuple[str, subprocess.Popen]] = []

    # Ctrl+C / SIGTERM → корректное завершение
    def on_signal(signum, frame):
        raise KeyboardInterrupt

    signal.signal(signal.SIGINT, on_signal)
    signal.signal(signal.SIGTERM, on_signal)

    try:
        print("[run] старт demo.py…")
        demo = subprocess.Popen(
            [sys.executable, "-u", str(HERE / "demo.py")],
            cwd=str(HERE),
        )
        procs.append(("demo.py", demo))

        # дать demo.py успеть занять линию 17
        time.sleep(0.5)

        print("[run] старт button.py…")
        btn = subprocess.Popen(
            [sys.executable, "-u", str(HERE / "button.py")],
            cwd=str(HERE),
        )
        procs.append(("button.py", btn))

        print("[run] оба окна запущены. Ctrl+C или закройте любое окно для выхода.")

        # ждём, пока оба живы; как только один умер — выходим
        while all(p.poll() is None for _, p in procs):
            time.sleep(0.3)

        for name, p in procs:
            if p.poll() is not None:
                print(f"[run] {name} завершился (код {p.returncode})")

    except KeyboardInterrupt:
        print("\n[run] прерывание пользователем…")
    finally:
        stop_all(procs)
        print("[run] готово.")


if __name__ == "__main__":
    main()
