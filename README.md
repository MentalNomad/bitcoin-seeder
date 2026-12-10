# Bitcoin Gold DNS seeder

This is the BTG adaptation of the Bitcoin DNS seed crawler. Build with make on Linux after installing Boost and OpenSSL development packages. The built DNS seeder discovers peers and publishes a selected set of reachable Bitcoin Gold nodes. See README for operational flags and build details.

Mainnet uses the BTG handshake magic and P2P port 8338; the testnet profile uses its own network magic and port 18338. Confirm current seed names and peer compatibility before operating. This snapshot is an engineering backup, not a release or deployment. Local settings, operator-specific seed names and crawler state were not published.
