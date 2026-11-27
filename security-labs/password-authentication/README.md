# Password-Authenticated Key Exchange

A two-process Python implementation of a Bellovin-Merritt-style authentication
protocol.

## Protocol flow

1. derive a symmetric key from a shared password;
2. encrypt an RSA public key with that key;
3. use RSA to transport a fresh session key;
4. exchange encrypted nonces with the session key;
5. verify both nonces before accepting the peer.

## Run

```bash
python -m pip install -r requirements.txt

# Terminal 1
python server.py

# Terminal 2
python client.py
```

The demo binds to localhost port 4000. Its fixed password and legacy DES step
are retained for protocol study and are not appropriate for production use.
