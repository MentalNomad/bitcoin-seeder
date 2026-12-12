"""Exercise the actual binary with one numeric loopback seed and no DNS listener."""
import hashlib
from pathlib import Path
import socket
import struct
import subprocess
import tempfile
import time
import unittest

BINARY = Path(__file__).resolve().parents[1] / "dnsseed"


def checksum(payload):
    return hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]


def read_bytes(connection, size):
    data = bytearray()
    while len(data) < size:
        part = connection.recv(size - len(data))
        if not part:
            raise EOFError("peer closed connection")
        data.extend(part)
    return bytes(data)


class SeederTests(unittest.TestCase):
    def test_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            for args, code, expected in [
                (["--help"], 0, "Bitcoin Gold seeder"),
                (["--testnet", "--nodns", "--zonefile", "test.zone"], 1, "requires -h"),
                (["--knownblock", "invalid"], 1, "Invalid block hash"),
                (["-h", "seed.example.org", "-n", "ns.example.org"], 1, "Please use -m"),
            ]:
                result = subprocess.run([BINARY, *args], cwd=directory, text=True,
                                        capture_output=True, timeout=5)
                self.assertEqual(result.returncode, code)
                self.assertIn(expected, result.stdout + result.stderr)

    def check_peer(self, network, magic, height, protocol, anchor=None):
        def message(command, payload=b""):
            return (magic + command.ljust(12, b"\0") + struct.pack("<I", len(payload))
                    + checksum(payload) + payload)

        def receive(connection):
            header = read_bytes(connection, 24)
            self.assertEqual(header[:4], magic)
            payload = read_bytes(connection, struct.unpack_from("<I", header, 16)[0])
            self.assertEqual(checksum(payload), header[20:])
            return header[4:16].rstrip(b"\0"), payload

        with tempfile.TemporaryDirectory() as directory, socket.socket() as server:
            server.bind(("127.0.0.1", 0))
            server.listen(1)
            server.settimeout(12)
            port = server.getsockname()[1]
            args = [BINARY, "--nodns", "-t", "1", "-s", "127.0.0.1", "--p2port", str(port)]
            if network == "testnet":
                args.append("--testnet")
            if anchor:
                args.extend(["--knownblock", anchor])
            with subprocess.Popen(args, cwd=directory, stdout=subprocess.DEVNULL) as crawler:
                try:
                    peer, _ = server.accept()
                    with peer:
                        peer.settimeout(5)
                        command, payload = receive(peer)
                        self.assertEqual(command, b"version")
                        self.assertEqual(struct.unpack_from("<i", payload)[0], 70016)
                        self.assertIn(b"/btg-seeder:", payload)
                        self.assertEqual(struct.unpack_from("<i", payload, -5)[0], height)
                        endpoint = (struct.pack("<Q", 9) + bytes(10) + b"\xff\xff"
                                    + socket.inet_aton("127.0.0.1") + struct.pack(">H", port))
                        version = (struct.pack("<iQq", protocol, 9, int(time.time()))
                                   + endpoint * 2 + struct.pack("<Q", 1)
                                   + b"\x05/BTG/" + struct.pack("<i", height))
                        peer.sendall(message(b"version", version) + message(b"verack"))
                        if protocol < 70016:
                            self.assertEqual(peer.recv(1), b"")
                            return
                        self.assertEqual(receive(peer), (b"verack", b""))
                        if anchor:
                            cmd, request = receive(peer)
                            self.assertEqual(cmd, b"getheaders")
                            self.assertEqual(request[-32:], bytes.fromhex(anchor)[::-1])
                        self.assertEqual(receive(peer), (b"getaddr", b""))
                finally:
                    crawler.terminate()

    def test_peer_policy(self):
        for name, magic, height in (("mainnet", "e1476d44", 491407), ("testnet", "e2486e45", 1)):
            for version in (70015, 70016):
                with self.subTest(network=name, protocol=version):
                    self.check_peer(name, bytes.fromhex(magic), height, version)

    def test_explicit_anchor(self):
        self.check_peer("mainnet", bytes.fromhex("e1476d44"), 491407, 70016, "12" * 32)


if __name__ == "__main__":
    unittest.main(verbosity=2)
