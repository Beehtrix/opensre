"""The wizard network guard blocks outbound connects but keeps loopback working."""

from __future__ import annotations

import socket
from collections.abc import Iterator

import pytest

from tests.cli.wizard.conftest import LiveNetworkCallBlocked

_EXTERNAL_ADDRESS = ("203.0.113.10", 443)


@pytest.fixture
def loopback_listener() -> Iterator[tuple[str, int]]:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        yield listener.getsockname()


def test_connect_to_loopback_succeeds(loopback_listener: tuple[str, int]) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
        client.connect(loopback_listener)


def test_connect_ex_to_loopback_succeeds(loopback_listener: tuple[str, int]) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
        assert client.connect_ex(loopback_listener) == 0


def test_create_connection_to_localhost_succeeds(loopback_listener: tuple[str, int]) -> None:
    _, port = loopback_listener
    with socket.create_connection(("localhost", port)):
        pass


def test_connect_to_external_host_is_blocked() -> None:
    with (
        socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client,
        pytest.raises(LiveNetworkCallBlocked),
    ):
        client.connect(_EXTERNAL_ADDRESS)


def test_connect_ex_to_external_host_is_blocked() -> None:
    with (
        socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client,
        pytest.raises(LiveNetworkCallBlocked),
    ):
        client.connect_ex(_EXTERNAL_ADDRESS)


def test_create_connection_to_external_host_is_blocked() -> None:
    with pytest.raises(LiveNetworkCallBlocked):
        socket.create_connection(_EXTERNAL_ADDRESS)


def test_socketpair_still_works() -> None:
    left, right = socket.socketpair()
    with left, right:
        left.sendall(b"ping")
        assert right.recv(4) == b"ping"
