"""A small loopback-only threaded HTTP server."""

from __future__ import annotations

import argparse
import socket
import threading
from pathlib import Path

MAX_HEADER = 16_384
MAX_BODY = 1_000_000


def parse_request(data: bytes) -> tuple[str, str, dict[str, str], bytes]:
    """Parse a bounded HTTP request buffer."""
    header, separator, body = data.partition(b"\r\n\r\n")
    if not separator or len(header) > MAX_HEADER:
        raise ValueError("Malformed or oversized HTTP headers.")
    lines = header.decode("iso-8859-1").split("\r\n")
    parts = lines[0].split()
    if len(parts) != 3 or not parts[2].startswith("HTTP/1."):
        raise ValueError("Malformed request line.")
    headers = {}
    for line in lines[1:]:
        if ":" not in line:
            raise ValueError("Malformed header.")
        name, value = line.split(":", 1)
        headers[name.strip().lower()] = value.strip()
    length = int(headers.get("content-length", "0"))
    if length < 0 or length > MAX_BODY:
        raise ValueError("Request body exceeds limit.")
    if len(body) < length:
        raise ValueError("Incomplete request body.")
    return parts[0].upper(), parts[1], headers, body[:length]


def response(status: str, body: bytes, content_type: str = "text/plain") -> bytes:
    """Format a close-after-response HTTP message."""
    headers = (
        f"HTTP/1.1 {status}\r\nContent-Type: {content_type}\r\n"
        f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n"
    )
    return headers.encode("ascii") + body


def handle_client(connection: socket.socket, root: Path) -> None:
    """Serve one request and close its connection."""
    with connection:
        try:
            data = connection.recv(MAX_HEADER + MAX_BODY + 4)
            method, target, _, body = parse_request(data)
            if method == "POST" and target == "/echo":
                result = response("200 OK", body, "application/octet-stream")
            elif method == "GET":
                relative = target.split("?", 1)[0].lstrip("/") or "index.html"
                candidate = (root / relative).resolve()
                if not candidate.is_relative_to(root.resolve()) or not candidate.is_file():
                    result = response("404 Not Found", b"Not found")
                else:
                    result = response("200 OK", candidate.read_bytes(), "text/html")
            else:
                result = response("405 Method Not Allowed", b"Method not allowed")
        except (OSError, ValueError):
            result = response("400 Bad Request", b"Bad request")
        connection.sendall(result)


def serve(root: Path, port: int = 8080) -> None:
    """Accept connections on loopback and handle them on worker threads."""
    root = root.resolve()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(("127.0.0.1", port))
        server.listen()
        while True:
            connection, _ = server.accept()
            threading.Thread(target=handle_client, args=(connection, root), daemon=True).start()


def main() -> None:
    """Run the local server."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    try:
        serve(args.root, args.port)
    except OSError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
