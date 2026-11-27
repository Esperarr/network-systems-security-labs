# Spectre Cache Side Channel

An x86 user-space proof of concept demonstrating speculative out-of-bounds
access and cache-timing recovery of a test string.

## Technique

- train a conditional branch with valid array indices;
- issue a mistrained speculative access;
- use the secret byte to select a cache-line-sized channel;
- scan the channel with `rdtscp` and aggregate timing hits;
- choose the most frequent candidate for each recovered byte.

## Build

```bash
gcc -std=c99 -O0 main.c -o spectre
./spectre
```

The experiment is highly microarchitecture-dependent. It is included for
authorized security education and must not be used against systems without
permission.

The implementation follows the public Spectre proof-of-concept described in the
attached report; see that report for references and the detailed analysis.
