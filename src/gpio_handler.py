import time
import gpiod
from gpiod.line import Direction, Edge
from gpiod.edge_event import EdgeEvent


class GPIOHandler:
    def __init__(self, on_short, on_long,
                 chip="/dev/gpiochip0", button=17,
                 hold_time=0.5):
        self.on_short = on_short
        self.on_long = on_long
        self.hold_time = hold_time
        self.start = None

        settings = gpiod.LineSettings(
            direction=Direction.INPUT,
            edge_detection=Edge.BOTH
        )
        self.request = gpiod.request_lines(
            chip, consumer="SmartDesk", config={button: settings}
        )

    def _handle(self, event):
        if event.event_type == EdgeEvent.Type.FALLING_EDGE:
            self.start = time.monotonic()
        elif event.event_type == EdgeEvent.Type.RISING_EDGE:
            if self.start is None:
                return
            duration = time.monotonic() - self.start
            self.start = None
            if duration >= self.hold_time:
                self.on_long()
            else:
                self.on_short()

    def poll(self):
        while self.request.wait_edge_events(timeout=0):
            for event in self.request.read_edge_events(max_events=1):
                self._handle(event)

    def close(self):
        self.request.release()
