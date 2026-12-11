"""Tests for bounded HTTP request parsing."""

import pytest

from main import parse_request


def test_parse_get_and_post_request():
    """Request method, target, headers, and body are decoded."""
    assert parse_request(b"GET / HTTP/1.1\r\nHost: localhost\r\n\r\n") == (
        "GET",
        "/",
        {"host": "localhost"},
        b"",
    )
    assert parse_request(b"POST /echo HTTP/1.1\r\nContent-Length: 2\r\n\r\nhi")[3] == b"hi"


def test_rejects_malformed_and_oversized_body():
    """Malformed requests and oversized declared bodies fail."""
    with pytest.raises(ValueError):
        parse_request(b"bad")
    with pytest.raises(ValueError):
        parse_request(b"POST / HTTP/1.1\r\nContent-Length: 1000001\r\n\r\n")
