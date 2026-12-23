import importlib.util
import socket
import unittest
from pathlib import Path
from unittest import mock


MODULE_PATH = Path(__file__).resolve().parents[1] / "socket_serial.py"


def load_module():
    if not MODULE_PATH.exists():
        raise AssertionError("socket_serial.py is missing")
    spec = importlib.util.spec_from_file_location("socket_serial", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FakeSocket:
    def __init__(self):
        self.connected_to = None
        self.incoming = bytearray()
        self.sent = bytearray()
        self.closed = False

    def connect(self, address):
        self.connected_to = address

    def recv(self, size, flags=0):
        data = bytes(self.incoming[:size])
        if not flags & socket.MSG_PEEK:
            del self.incoming[:size]
        return data

    def sendall(self, data):
        self.sent.extend(data)

    def close(self):
        self.closed = True


class SocketSerialTests(unittest.TestCase):
    def make_serial(self, incoming=b"", timeout=0.03):
        module = load_module()
        fake = FakeSocket()
        fake.incoming.extend(incoming)

        def readable(readers, _writers, _errors, _timeout):
            return (readers if fake.incoming else [], [], [])

        socket_factory = mock.Mock(return_value=fake)
        with mock.patch.object(module.socket, "socket", socket_factory), mock.patch.object(
            module.select, "select", side_effect=readable
        ):
            serial = module.SocketSerial(
                port="/run/user/1000/safira.sock",
                baudrate=1_000_000,
                timeout=timeout,
                write_timeout=0.03,
            )
            serial.dtr = False
            serial.rts = False
            serial.open()
            yield module, serial, fake, socket_factory

    def test_opens_reads_writes_and_closes_like_minimal_pyserial(self):
        for module, serial, fake, socket_factory in self.make_serial(b"abcdef"):
            self.assertTrue(serial.is_open)
            self.assertEqual(serial.port, "/run/user/1000/safira.sock")
            self.assertEqual(serial.baudrate, 1_000_000)
            self.assertFalse(serial.dtr)
            self.assertFalse(serial.rts)
            socket_factory.assert_called_once_with(
                getattr(module.socket, "AF_UNIX", 1),
                module.socket.SOCK_STREAM,
            )
            self.assertEqual(fake.connected_to, serial.port)
            self.assertEqual(serial.in_waiting, 6)
            self.assertEqual(serial.read(2), b"ab")
            self.assertEqual(serial.read(4), b"cdef")

            self.assertEqual(serial.write(b"xyz"), 3)
            self.assertEqual(fake.sent, b"xyz")

            serial.close()
            self.assertFalse(serial.is_open)
            self.assertTrue(fake.closed)

    def test_read_returns_partial_data_when_no_more_is_ready(self):
        for _module, serial, _fake, _factory in self.make_serial(b"xy"):
            self.assertEqual(serial.read(4), b"xy")

    def test_read_returns_empty_bytes_on_timeout(self):
        for _module, serial, _fake, _factory in self.make_serial():
            self.assertEqual(serial.read(1), b"")

    def test_open_requires_a_socket_path(self):
        module = load_module()
        serial = module.SocketSerial(port=None)

        with self.assertRaisesRegex(ValueError, "port"):
            serial.open()


if __name__ == "__main__":
    unittest.main()
