# Link-State and Distance-Vector Routing

Two C++17 implementations of routing-table computation for an undirected
network. Edge weights include all modeled router delays plus propagation delay.

## Algorithms

- `LS.cpp`: Dijkstra-style shortest-path search from one source router.
- `DV.cpp`: iterative Bellman-Ford-style distance-vector updates between one
  source and destination.

## Input

Both programs read their input from the current directory:

- `LS.in`
- `DV.in`

See [`examples/`](examples/) for the exact format and sample graphs.

```bash
g++ -std=c++17 LS.cpp -o ls
cp examples/LS.in LS.in
./ls

g++ -std=c++17 DV.cpp -o dv
cp examples/DV.in DV.in
./dv
```
