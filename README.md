# Bitcoin Gold DNS seeder

This local BTG candidate integrates [sipa/bitcoin-seeder master](https://github.com/sipa/bitcoin-seeder/commit/92d2b464702ac952cde59a29301dfcd9c1f81eb5) at `92d2b464702ac952cde59a29301dfcd9c1f81eb5`. The historical v0.1.x tags predate this base. No BTG release or deployment is claimed.

## Build and check offline

Use Linux with a C++20 compiler, GNU Make, Boost, OpenSSL development headers, Python 3 and Perl. On Ubuntu 22.04 the packages are `build-essential libboost-dev libssl-dev python3 perl`. From this directory run

```sh
make -j4
./dnsseed --help
bash tests/check-btg.sh
```

The checks use a temporary working directory, numeric loopback peers and synthetic database entries. They cover CLI validation, negotiation on each network, the 70015/70016 boundary, the optional header request, seed eligibility and a database round trip. They do not qualify migration of an existing database, live bootstrap, authoritative DNS responses or BIND integration.

## Network selection

| Mode | Wire magic | P2P port | Minimum height |
| --- | --- | --- | --- |
| Mainnet (default) | `e1476d44` | 8338 | 491407 |
| `--testnet` | `e2486e45` | 18338 | 1 |

Both modes advertise protocol 70016 and require at least 70016 before collecting addresses or selecting peers for DNS. The seeder checks the advertised protocol, which cannot establish a software release.

BTG uses custom network parameters. Upstream Bitcoin block hashes do not apply. The known-block check defaults to off, so there is no independent chain-membership check. The optional `--knownblock` path expects an 80-byte header. Leave it unset for BTG pending a verified compatible anchor and header test.

## Running

Use a separate writable directory for each network. The crawler stores its database, dump and log in the current directory. Start with an empty directory and keep existing state backed up.

- For crawling only, run `/path/to/dnsseed --nodns`. Add `--testnet` for testnet. **This still contacts seeds and peers.** A numeric or named `-s` argument replaces the default seed list.
- For authoritative service, provide the host, nameserver and SOA mailbox, for example `/path/to/dnsseed -h dnsseed.example.com -n ns.example.com -m admin.example.com -p 15353`. This starts the crawler and a UDP listener. See [operating notes](README) for delegation and port choices.
- For zone export, see [upstream DNSSEC instructions](README-dnssec.md). The built-in server does not sign responses.

## Source backup scope

This source snapshot is based on reviewed candidate 889746300fc64dfbd61adc0043e4973586a04187. Host-specific settings, runtime files and internal review records are excluded. Apply your own verified seed settings from the example schema. No release or deployment is implied.
