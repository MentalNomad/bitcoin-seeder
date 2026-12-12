// Exercise the DNS selection path with synthetic records. No sockets are opened.
#include "db.h"
#include "streams.h"
#include <cassert>
#include <iostream>

bool fTestNet = false;
static time_t now = 1800000000;
extern "C" time_t __wrap_time(time_t* out)
{
    if (out) *out = now;
    return now;
}

static bool selected(CAddrDb& db)
{
    bool nets[NET_MAX]{};
    nets[NET_IPV4] = true;
    std::set<CNetAddr> result;
    db.GetIPs(result, NODE_NETWORK, 1, nets);
    return !result.empty();
}

static void check(bool testnet, int port, int height)
{
    fTestNet = testnet;
    assert(GetDefaultPort() == port);
    assert(GetRequireHeight() == height);
    CAddrDb db{};
    const CService peer("8.8.8.8", port, false);
    db.Add(peer);
    auto report = [&](int version, int blocks) {
        now += MIN_RETRY + 1;
        CServiceResult next{};
        int wait = 0;
        assert(db.Get(next, wait));
        db.Good(next.service, version, "/BTG/", blocks, NODE_NETWORK);
    };
    report(70015, height);
    assert(!selected(db));
    report(70016, height);
    assert(selected(db));
    DataStream saved;
    saved << db;
    CAddrDb restored{};
    saved >> restored;
    assert(selected(restored));
    report(70016, height - 1);
    assert(!selected(db));
    std::cout << "PASS: port " << port << ", height " << height
              << ", protocol floor, database round trip and recheck\n";
}

int main()
{
    check(false, 8338, 491407);
    check(true, 18338, 1);
}
