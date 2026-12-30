"""Host-only policy model. No USB backend, allocation, waiting or console access."""
from enum import Enum, auto


class State(Enum):
    IDLE = auto()
    INTERFACE_ACQUIRED = auto()
    ENDPOINT_OPEN = auto()
    TRANSFER_PENDING = auto()
    TRANSFER_COMPLETED = auto()
    TRANSFER_ERROR = auto()
    DEVICE_DISCONNECTED = auto()
    CLEANUP = auto()
    CLOSED = auto()
    OWNER_LOST = auto()


class Trial:
    """One hypothetical read. Backend acknowledgments exist only in mocks."""
    size = 64

    def __init__(self, mock):
        self.mock = mock
        self.state = State.IDLE
        self.interface = self.endpoint = self.pending = False
        self.xfer = None
        self.data = None
        self.drain_used = False
        self.close_attempted = False

    def require(self, *allowed):
        if self.state not in allowed:
            raise RuntimeError(self.state.name)

    def acquire(self):
        self.require(State.IDLE)
        self.interface = self.mock.acquire()
        self.state = State.INTERFACE_ACQUIRED if self.interface else State.TRANSFER_ERROR

    def open(self):
        self.require(State.INTERFACE_ACQUIRED)
        self.endpoint = self.mock.open_in(0x81, 1, self.size)
        self.state = State.ENDPOINT_OPEN if self.endpoint else State.TRANSFER_ERROR

    def submit(self, token):
        self.require(State.ENDPOINT_OPEN)
        # Even an ambiguous dispatch error may leave a live request.
        self.pending = True
        self.state = State.TRANSFER_ERROR
        self.token = token
        self.xfer = self.mock.post_in(self.size, token)
        if self.xfer is not None:
            self.state = State.TRANSFER_PENDING

    def disconnect(self):
        self.require(State.INTERFACE_ACQUIRED, State.ENDPOINT_OPEN, State.TRANSFER_PENDING,
                     State.TRANSFER_COMPLETED, State.TRANSFER_ERROR)
        self.state = State.DEVICE_DISCONNECTED
        self.data = None

    def owner_lost(self):
        """External observer only. Lose control without inferring DMA retirement."""
        if self.state in (State.CLOSED, State.OWNER_LOST):
            raise RuntimeError(self.state.name)
        self.data = None
        self.state = State.OWNER_LOST

    def wait(self):
        """One wait, optionally followed by one bounded late drain."""
        self.require(State.TRANSFER_PENDING, State.TRANSFER_ERROR, State.DEVICE_DISCONNECTED)
        if not self.pending or self.drain_used or self.xfer is None:
            raise RuntimeError("no identifiable request or drain exhausted")
        late = self.state != State.TRANSFER_PENDING
        self.drain_used = late
        if not late:
            self.state = State.TRANSFER_ERROR
        event = self.mock.wait_ms(250)
        if event == "removed":
            self.disconnect()
            return
        if event != "signaled":
            return
        self.mock.clear_event()
        reports = self.mock.reports()
        if not reports or len(reports) != 1:
            return
        row = reports[0]
        if (len(row) != 5 or row[:3] != (self.xfer, self.token, self.size)
                or not 0 <= row[4] <= self.size):
            return
        if row[3] != 0:
            # Counterfactual mock contract only. No Horizon result code assumed.
            if row[3] == "service-timeout" and self.mock.retired(self.xfer, self.token) is True:
                self.pending = False
            return
        self.pending = False
        if not late and row[4]:
            # Private copy only. A short USB completion is not a decoded frame.
            data = self.mock.copy_in(row[4])
            if len(data) == row[4]:
                self.data = bytes(data)
                self.state = State.TRANSFER_COMPLETED

    def close(self):
        self.require(State.IDLE, State.INTERFACE_ACQUIRED, State.ENDPOINT_OPEN,
                     State.TRANSFER_COMPLETED, State.TRANSFER_ERROR, State.DEVICE_DISCONNECTED)
        if self.pending or self.close_attempted:
            raise RuntimeError("ownership unresolved")
        self.close_attempted = True
        self.state = State.CLEANUP
        if self.endpoint:
            if self.mock.close_endpoint() is not True:
                return
            self.endpoint = False
        if self.interface:
            if self.mock.close_interface() is not True:
                return
            self.interface = False
        self.mock.release_page()
        self.state = State.CLOSED
