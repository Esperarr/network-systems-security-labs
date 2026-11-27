# Link-Layer Error Detection

A Python simulation that combines per-byte odd parity with a CRC-8 remainder to
detect errors introduced by a configurable binary channel.

## Workflow

1. generate random binary data;
2. append an odd-parity bit to each 8-bit block;
3. compute the CRC-8 checksum;
4. flip bits according to an error probability;
5. verify parity and CRC and compare the received stream with the original.

## Run

```bash
python error_detection.py --error_rates 0.05,0.10,0.15
```

The polynomial is `x^8 + x^2 + x + 1` (`100000111`). The script also reports
when a corrupted stream still passes the receiver's checks.
