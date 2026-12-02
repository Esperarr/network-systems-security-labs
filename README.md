# Network Systems & Security

A collection of network programming, application security, and network analysis
projects. It includes Python and C++ implementations, protocol captures, attack
reproductions, mitigation comparisons, and technical reports.

The vulnerable applications and attack examples are for isolated lab
environments. Run them only against systems you own or are authorized to test.

## Projects

| Directory | Focus | Representative work |
| --- | --- | --- |
| [`network-systems`](network-systems/) | Protocol implementation and packet analysis | TCP chat and file transfer, UDP protocol exercises, TCP handshake analysis, parity/CRC simulation, routing, and Wireshark analysis |
| [`security-labs`](security-labs/) | Applied cryptography and security engineering | Bellovin-Merritt password authentication, Spectre side channel, XSS/SQL injection/CSRF demonstrations and defenses |
| [`network-security-analysis`](network-security-analysis/) | Network attack and analysis reports | ARP/ICMP tracing, ARP and DNS cache poisoning, TLS/PKI, Ghidra analysis, Web SQL injection, and network-security reports |

## Technical overview

The network implementations cover a concurrent TCP client/server with file
transfer, parity and CRC-8 error detection over a configurable noisy channel,
and link-state and distance-vector routing with queuing, transmission, and
propagation delays in the path cost.

The security labs include a Bellovin-Merritt password-authenticated key
exchange, a Spectre cache-timing demonstration, and vulnerable/mitigated pairs
for reflected and stored XSS, SQL authentication bypass, and CSRF.

The reports cover ARP/ICMP behavior across subnet boundaries, ARP and DNS cache
poisoning, a certificate-authority-backed TLS service, Web SQL injection, and
binary analysis with Ghidra.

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

The Python examples require Python 3. The routing examples require a C++17
compiler.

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

### Spectre side channel

```bash
cd security-labs/spectre-side-channel
gcc -std=c99 -O0 main.c -o spectre
./spectre
```

Results vary with CPU microarchitecture, compiler, cache state, and system
load.

## Reports and evidence

Implementation reports sit alongside their source code and supporting figures.
The full network-security reports are in
[`network-security-analysis/`](network-security-analysis/). A short demonstration
of the application-security experiments is available in
[`security-labs/demo/`](security-labs/demo/).
