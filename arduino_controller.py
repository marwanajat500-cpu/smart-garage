import threading
import time

import serial


VALID_COMMANDS = {str(command) for command in range(7)}


class ArduinoController:
    def __init__(self, port="COM8", baud_rate=9600):
        self.port = port
        self.baud_rate = baud_rate
        self.startup_delay = 2.0
        self.retry_delay = 1.0
        self.ack_timeout = 0.25

        self._lock = threading.Lock()
        self._command_changed = threading.Event()
        self._stop_event = threading.Event()
        self._connected = threading.Event()
        self._acknowledged = threading.Condition(self._lock)
        self._desired_command = None
        self._desired_generation = 0
        self._acknowledged_command = None
        self._acknowledged_generation = 0
        self._worker = None

    @property
    def is_connected(self):
        return self._connected.is_set()

    def is_command_confirmed(self, command):
        with self._lock:
            return (
                self._acknowledged_command == command
                and self._acknowledged_generation == self._desired_generation
            )

    def connect(self):
        if self._worker is not None and self._worker.is_alive():
            return True

        self._stop_event.clear()
        self._worker = threading.Thread(
            target=self._serial_worker,
            name="arduino-serial",
            daemon=True,
        )
        self._worker.start()
        return True

    def send(self, command, force=False):
        if command not in VALID_COMMANDS:
            print("Commande Arduino invalide : {!r}".format(command))
            return False

        self.connect()
        with self._lock:
            if command == self._desired_command and not force:
                return True
            self._desired_command = command
            self._desired_generation += 1
            self._command_changed.set()
        return True

    def wait_for_acknowledgement(self, command, generation=None, timeout=1.0):
        if generation is None:
            with self._lock:
                generation = self._desired_generation
        deadline = time.monotonic() + timeout
        with self._acknowledged:
            while not self._stop_event.is_set():
                if (
                    self._acknowledged_command == command
                    and self._acknowledged_generation == generation
                ):
                    return True
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    return False
                self._acknowledged.wait(remaining)
        return False

    def _set_acknowledged(self, command, generation):
        with self._acknowledged:
            self._acknowledged_command = command
            self._acknowledged_generation = generation
            self._acknowledged.notify_all()

    def _serial_worker(self):
        connection = None
        try:
            while not self._stop_event.is_set():
                if connection is None:
                    try:
                        connection = serial.Serial(
                            self.port,
                            self.baud_rate,
                            timeout=self.ack_timeout,
                            write_timeout=self.ack_timeout,
                        )
                        if self._stop_event.wait(self.startup_delay):
                            break
                        connection.reset_input_buffer()
                        self._connected.set()
                        self._set_acknowledged(None, 0)
                        print(
                            "Arduino connecte sur {} a {} bauds.".format(
                                self.port, self.baud_rate
                            )
                        )
                    except (serial.SerialException, OSError) as error:
                        self._connected.clear()
                        print(
                            "Impossible de se connecter a Arduino sur {}: {}"
                            .format(self.port, error)
                        )
                        if self._stop_event.wait(self.retry_delay):
                            break
                        continue

                with self._lock:
                    self._command_changed.clear()
                    command = self._desired_command
                    generation = self._desired_generation
                    acknowledged = (
                        self._acknowledged_command == command
                        and self._acknowledged_generation == generation
                    )

                if command is None or acknowledged:
                    self._command_changed.wait(0.1)
                    continue

                try:
                    connection.reset_input_buffer()
                    connection.write((command + "\n").encode("ascii"))
                    connection.flush()
                    response = connection.readline().decode(
                        "ascii", errors="replace"
                    ).strip()
                    if response not in {
                        "OK",
                        command,
                        "OK:" + command,
                    }:
                        print(
                            "Arduino n'a pas confirme {} (reponse: {}).".format(
                                command, response or "aucune"
                            )
                        )
                        self._command_changed.wait(self.retry_delay)
                        continue

                    self._set_acknowledged(command, generation)
                    print("Commande Arduino confirmee : {}".format(command))
                except (serial.SerialException, OSError) as error:
                    print("Connexion Arduino perdue : {}".format(error))
                    self._connected.clear()
                    try:
                        connection.close()
                    except (serial.SerialException, OSError):
                        pass
                    connection = None
                    self._set_acknowledged(None, 0)
                    if self._stop_event.wait(self.retry_delay):
                        break
        finally:
            self._connected.clear()
            if connection is not None:
                try:
                    connection.close()
                except (serial.SerialException, OSError) as error:
                    print("Erreur a la fermeture du port serie : {}".format(error))

    def close(self):
        if self._worker is None or not self._worker.is_alive():
            return

        for command in ("5", "6"):
            with self._lock:
                self._desired_command = command
                self._desired_generation += 1
                generation = self._desired_generation
                self._command_changed.set()
            timeout = 1.5
            if not self.is_connected:
                timeout += self.startup_delay + self.ack_timeout
            self.wait_for_acknowledgement(command, generation, timeout)

        self._stop_event.set()
        self._command_changed.set()
        self._worker.join(timeout=1.0)
