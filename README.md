# HTTP Server from Scratch

A tiny threaded HTTP/1.1 server using sockets, with safe static-file serving and a JSON echo route.

## Features

- Parses one bounded HTTP request per connection
- `GET /` serves a local index file
- `POST /echo` returns the request body
- Binds only to loopback

## Tech stack

Python 3.10+ standard library (`socket`, `threading`, `pathlib`).

## Installation

```console
python -m pip install -r requirements.txt
```

## Usage

```console
python main.py ./public
```

The server listens on `127.0.0.1:8080` by default. Try `http://127.0.0.1:8080/` in a browser.

## How it works

A socket accepts connections and dispatches each to a thread. The parser enforces header/body size limits and static paths are resolved beneath the chosen document root.

## Project structure

```text
16-http-server-from-scratch/
├── main.py
├── public/
│   └── index.html
└── tests/
    └── test_http.py
```

## Running the tests

```console
python -m pytest
```

## Possible improvements

- Add keep-alive and chunked transfer support
- Add route registration and MIME types

## License (MIT)

See [LICENSE](LICENSE).
