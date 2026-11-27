# Concurrent TCP Chat

A Python TCP server and client supporting multiple simultaneous clients,
message exchange, file transfer, and graceful shutdown.

## Features

- thread-per-client server architecture;
- automatic echo replies or operator-controlled replies selected by port;
- UTF-8 text messaging;
- chunked binary file transfer terminated by an explicit marker;
- safe server-side filename normalization;
- configurable host, port, listen backlog, and receive buffer size.

## Run

```bash
python my_server.py --auto_reply
python my_client.py
```

For manual replies:

```bash
python my_server.py --manual_reply
```

Then enter `<client-port> <message>` in the server terminal.

## Scope

This is a networking exercise, not a production messaging protocol. It does not
provide authentication, transport encryption, framing for arbitrarily
interleaved messages, or resumable file transfer.
