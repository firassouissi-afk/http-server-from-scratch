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

## How it works

A socket accepts connections and dispatches each to a thread. The parser enforces header/body size limits and static paths are resolved beneath the chosen document root.

## Project structure

```text
main.py
public/
tests/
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
