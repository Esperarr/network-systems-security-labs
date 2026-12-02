# UDP Request–Response Client and Server

A Windows Winsock UDP client/server exercise in C++. The client supports generated request identifiers or manually supplied messages; the server validates message structure, checks identifier format, and returns processed responses.

## Build

Build `udp_client.cpp` and `udp_server.cpp` with a Windows C++ toolchain and link against `ws2_32`. Start the server first on UDP port `12345`, then run the client locally.

Implementation details and captured results are in `assignment-report.pdf`.
