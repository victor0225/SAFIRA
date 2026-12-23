#!/usr/bin/env python3
"""Minimal pyserial-compatible client backed by a local Unix socket."""

import select
import socket
import time


class SocketSerial:
    def __init__(
        self,
        port=None,
        baudrate=1_000_000,
        timeout=None,
        write_timeout=None,
        **_ignored,
    ):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.write_timeout = write_timeout
        self.dtr = True
        self.rts = True
        self._socket = None

    @property
    def is_open(self):
        return self._socket is not None

    @property
    def in_waiting(self):
        if self._socket is None:
            return 0
        readable, _writable, _errors = select.select(
            [self._socket],
            [],
            [],
            0.0,
        )
        if not readable:
            return 0
        flags = socket.MSG_PEEK | getattr(socket, "MSG_DONTWAIT", 0)
        try:
            return len(self._socket.recv(65_536, flags))
        except (BlockingIOError, InterruptedError):
            return 0

    def open(self):
        if self.is_open:
            return
        if not self.port:
            raise ValueError("port must be a Unix socket path")
        family = getattr(socket, "AF_UNIX", 1)
        connection = socket.socket(family, socket.SOCK_STREAM)
        try:
            if hasattr(connection, "settimeout"):
                connection.settimeout(self.write_timeout)
            connection.connect(str(self.port))
        except Exception:
            connection.close()
            raise
        self._socket = connection

    def close(self):
        connection, self._socket = self._socket, None
        if connection is not None:
            connection.close()

    def read(self, size=1):
        if size < 0:
            raise ValueError("size must be non-negative")
        if size == 0:
            return b""
        if self._socket is None:
            raise OSError("serial socket is not open")

        deadline = None if self.timeout is None else time.monotonic() + self.timeout
        chunks = bytearray()
        while len(chunks) < size:
            remaining = None
            if deadline is not None:
                remaining = max(0.0, deadline - time.monotonic())
            readable, _writable, _errors = select.select(
                [self._socket],
                [],
                [],
                remaining,
            )
            if not readable:
                break
            data = self._socket.recv(size - len(chunks))
            if not data:
                break
            chunks.extend(data)
            if self.timeout == 0:
                break
        return bytes(chunks)

    def write(self, data):
        if self._socket is None:
            raise OSError("serial socket is not open")
        payload = bytes(data)
        self._socket.sendall(payload)
        return len(payload)
