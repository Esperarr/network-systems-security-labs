# Network Systems & Security Portfolio

Three connected tracks of systems work across network programming, applied
security, and offensive/defensive network analysis. The repository combines
executable Python and C++ projects with protocol analysis, attack
reproductions, mitigation comparisons, screenshots, and technical reports.

The goal is to show how low-level network behavior, application security, and
systems-level attack surfaces connect in practice.

> **Educational use only.** This repository contains intentionally vulnerable
> applications and proof-of-concept attack code for isolated laboratory
> environments. Do not deploy or run these materials against systems without
> explicit authorization.

## Three tracks

| Track | Focus | Representative work |
| --- | --- | --- |
| [`network-systems`](network-systems/) | Protocol implementation and packet analysis | TCP chat and file transfer, UDP protocol exercises, TCP handshake analysis, parity/CRC simulation, routing, and Wireshark analysis |
| [`security-labs`](security-labs/) | Applied cryptography and security engineering | Bellovin-Merritt password authentication, Spectre side channel, XSS/SQL injection/CSRF demonstrations and defenses |
| [`network-security-analysis`](network-security-analysis/) | Network attack and analysis reports | ARP/ICMP tracing, ARP and DNS cache poisoning, TLS/PKI, Ghidra analysis, Web SQL injection, and additional course reports |

## Technical highlights

- Built a concurrent TCP client/server system with multiple clients, automatic
  or manual replies, graceful shutdown, and binary file transfer.
- Modeled bit errors with parity and CRC-8, including configurable noisy
  channels and undetected-error accounting.
- Implemented link-state and distance-vector routing with processing, queuing,
  transmission, and propagation delays in the path cost.
- Implemented a password-authenticated key-exchange protocol using a
  password-derived key, RSA key transport, and DES-protected nonce exchange.
- Reproduced a cache-timing side channel around speculative execution and
  measured per-byte confidence while recovering a test string.
- Demonstrated reflected and stored XSS, SQL authentication bypass, and CSRF,
  then compared each vulnerable route with a mitigation-focused variant.
- Analyzed ARP/ICMP behavior across subnet boundaries and incorrect netmasks.
- Reproduced ARP cache poisoning, DNS cache poisoning, and Web SQL injection in
  isolated network setups.
- Built a certificate-authority-backed TLS service and inspected unknown
  binaries with Ghidra.

## Repository map

```text
.
├── network-systems/
│   ├── tcp-chat/
│   ├── error-detection/
│   ├── routing/
│   ├── packet-analysis/
│   └── course-projects/
├── security-labs/
│   ├── password-authentication/
│   ├── spectre-side-channel/
│   ├── web-vulnerability-lab/
│   └── demo/
└── network-security-analysis/
    ├── 01-packet-analysis-arp-icmp.pdf
    ├── 02-arp-cache-poisoning.pdf
    ├── 03-dns-cache-poisoning.pdf
    ├── 04-tls-vpn.pdf
    ├── 05-reverse-engineering-ghidra.pdf
    ├── 06-web-sql-injection.pdf
    ├── 07-network-security-lab-1.pdf
    ├── 08-network-security-report.pdf
    └── README.md
```

## Quick start

### TCP chat and file transfer

```bash
cd network-systems/tcp-chat

# Start the server in automatic-reply mode.
python my_server.py --auto_reply

# In another terminal:
python my_client.py
```

The client accepts normal messages, `file:<name>` for transfers from
`client_data/`, and `exit` for shutdown. The server supports `--manual_reply`.

### Error detection

```bash
cd network-systems/error-detection
python error_detection.py --error_rates 0.05,0.10,0.15
```

### Routing algorithms

```bash
cd network-systems/routing
g++ -std=c++17 LS.cpp -o ls
cp examples/LS.in LS.in
./ls

g++ -std=c++17 DV.cpp -o dv
cp examples/DV.in DV.in
./dv
```

### Password authentication

```bash
cd security-labs/password-authentication
python -m pip install -r requirements.txt

# Terminal 1
python server.py

# Terminal 2
python client.py
```

### Web vulnerabilities and mitigations

```bash
cd security-labs/web-vulnerability-lab
python -m pip install -r requirements.txt
python vulnerable-app/app.py
```

Run `defended-routes/app.py` in the same way to compare the mitigated paths.
Both examples intentionally contain local-only security demonstrations and are
not suitable for deployment.

### Spectre side channel

```bash
cd security-labs/spectre-side-channel
gcc -std=c99 -O0 main.c -o spectre
./spectre
```

Results vary with CPU microarchitecture, compiler, cache state, and system
load.

## Reports and evidence

Each implementation includes its original report or documentation. The
`network-security-analysis` track preserves the unique reports after removing
duplicate PDFs. A short screencast for the application-security experiments is
available under `security-labs/demo/`.

## Engineering scope

This is a portfolio of individual educational systems projects, not a
production security suite. Several exercises intentionally omit hardening
controls so the vulnerable behavior can be observed. The value of the
repository is in the progression from protocol implementation and packet-level
reasoning to concrete vulnerability reproduction and mitigation.

## Provenance and usage

The projects were developed with course specifications, public protocol
descriptions, and selected public references. Original reports retain their
attribution sections. No new repository-wide license is declared here; consult
the individual materials and their cited sources before redistribution.


