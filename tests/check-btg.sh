#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
make
perl -c combine.pl
perl -c test.pl
work=$(mktemp -d)
trap 'rm -f "$work/btg-db"; rmdir "$work"' EXIT
g++ -std=c++20 -pthread -I. -Ibitcoin_core tests/btg_db.cpp db.o \
    bitcoin_core/{netbase,protocol,util}.o -lcrypto -Wl,--wrap=time -o "$work/btg-db"
"$work/btg-db"
python3 tests/btg_cli.py
