# TCP Handshake Timeout Analysis

A Python and Scapy analysis that tracks TCP three-way handshakes in packet captures and identifies incomplete connections.

The script distinguishes:

- `SYN_TIMEOUT`: a SYN was sent without a matching SYN-ACK;
- `SYN_ACK_TIMEOUT`: a SYN-ACK was sent without the final ACK.

It also records retransmission counts and summarizes the observed connection patterns. The accompanying `report.pdf`, figures, and Markdown report document the experiment and findings.

## Run

```bash
python -m pip install scapy
python analyze_handshake_timeouts.py <capture.pcap>
```
