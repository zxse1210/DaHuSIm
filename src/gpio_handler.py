import gpiod
from gpiod.line import Direction, Edge
from gpiod.edge_event import EdgeEvent


class GPIOHandler:
    def __init__(self, on_short, on_long,
                 chip="/dev/gpiochip0", button=17,
                 hold_time=1.0):

        self.on_short = on_short
        self.on_long = on_long
        self.hold_time = hold_time
        self.start = None

        settings = gpiod.LineSettings(
            direction=Direction.INPUT,
            edge_detection=Edge.BOTH
        )

        self.request = gpiod.request_lines(
            chip,
            consumer="SmartDesk",
            config={button: settings}
        )

    def poll(self):
        if not self.request.wait_edge_events(timeout=0):
            return

        for event in self.request.read_edge_events():

            if event.event_type == EdgeEvent.Type.FALLING_EDGE:
                self.start = event.timestamp_ns

            elif event.event_type == EdgeEvent.Type.RISING_EDGE:
                if self.start is None:
                    continue

                duration = (event.timestamp_ns - self.start) / 1e9
                self.start = None

                if duration >= self.hold_time:
                    self.on_long()
                else:
                    self.on_short()

    def close(self):
        self.request.release()


if __name__ == "__main__":
    import time

    gpio = GPIOHandler(
        on_short=lambda: print("Задача выполнена"),
        on_long=lambda: print("Следующая задача")
    )

    print("Ожидание нажатия кнопки...")

    try:
        while True:
            gpio.poll()
            time.sleep(0.02)

    except KeyboardInterrupt:
        print("\nЗавершение работы")

    finally:
        gpio.close()
