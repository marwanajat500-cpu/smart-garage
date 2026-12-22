import queue
import threading
import time
import unittest
from unittest.mock import patch

from arduino_controller import ArduinoController


class FakeSerial:
    def __init__(self):
        self.is_open = True
        self.writes = []
        self.responses = queue.Queue()
        self.lock = threading.Lock()
        self.ack_enabled = True

    def write(self, data):
        command = data.decode("ascii").strip()
        with self.lock:
            self.writes.append(data)
            ack_enabled = self.ack_enabled
        if ack_enabled:
            self.responses.put(("OK:" + command + "\n").encode("ascii"))

    def flush(self):
        pass

    def reset_input_buffer(self):
        while True:
            try:
                self.responses.get_nowait()
            except queue.Empty:
                break

    def readline(self):
        try:
            return self.responses.get(timeout=0.02)
        except queue.Empty:
            return b""

    def close(self):
        self.is_open = False


class ArduinoControllerTests(unittest.TestCase):
    def create_controller(self, fake_serial):
        controller = ArduinoController()
        controller.startup_delay = 0
        controller.retry_delay = 0.05
        controller.ack_timeout = 0.02
        patcher = patch(
            "arduino_controller.serial.Serial", return_value=fake_serial
        )
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(controller.close)
        return controller

    def test_default_port_and_baud_rate(self):
        controller = ArduinoController()
        self.assertEqual(controller.port, "COM8")
        self.assertEqual(controller.baud_rate, 9600)

    def test_deduplicates_commands_and_sends_numeric_protocol(self):
        fake_serial = FakeSerial()
        controller = self.create_controller(fake_serial)

        self.assertTrue(controller.send("1"))
        self.assertTrue(controller.send("1"))
        self.assertTrue(controller.wait_for_acknowledgement("1", timeout=1))
        self.assertTrue(controller.send("6"))
        self.assertTrue(controller.wait_for_acknowledgement("6", timeout=1))

        with fake_serial.lock:
            self.assertEqual(fake_serial.writes, [b"1\n", b"6\n"])

    def test_retries_after_delay_without_blocking_calling_thread(self):
        fake_serial = FakeSerial()
        fake_serial.ack_enabled = False
        controller = self.create_controller(fake_serial)

        self.assertTrue(controller.send("6"))
        deadline = time.monotonic() + 1
        while time.monotonic() < deadline:
            with fake_serial.lock:
                if fake_serial.writes:
                    break
            time.sleep(0.005)
        with fake_serial.lock:
            self.assertEqual(fake_serial.writes, [b"6\n"])

        fake_serial.ack_enabled = True
        self.assertTrue(controller.wait_for_acknowledgement("6", timeout=1))
        with fake_serial.lock:
            self.assertGreaterEqual(len(fake_serial.writes), 2)


if __name__ == "__main__":
    unittest.main()
