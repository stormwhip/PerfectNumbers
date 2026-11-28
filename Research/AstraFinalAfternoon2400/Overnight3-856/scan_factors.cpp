// scan_factors.cpp -- discovery-only small-prime factor scan for Q_s = 2*3^s - 1.
// Reads s-values (680 <= s <= 856) on stdin, scans primes p < maxP, prints "s p"
// for the FIRST prime factor found for each s, then stops once all s are found.
// NOT part of the acceptance verifier; discovery only.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <cstring>
#include <cmath>
using u64 = unsigned long long;
using u128 = unsigned __int128;

static inline u64 mulmod(u64 a, u64 b, u64 m) { return (u64)((u128)a * b % m); }

static u64 powmod(u64 b, u64 e, u64 m) {
    u64 r = 1 % m; b %= m;
    while (e) { if (e & 1) r = mulmod(r, b, m); b = mulmod(b, b, m); e >>= 1; }
    return r;
}

static std::vector<int> base_primes(int N) {
    std::vector<char> c(N + 1, 1); c[0] = c[1] = 0;
    for (int i = 2; (long long)i * i <= N; ++i) if (c[i])
        for (long long j = (long long)i * i; j <= N; j += i) c[(size_t)j] = 0;
    std::vector<int> p; for (int i = 2; i <= N; ++i) if (c[i]) p.push_back(i);
    return p;
}

int main(int argc, char** argv) {
    u64 maxP = (argc > 1) ? strtoull(argv[1], nullptr, 10) : 1000000000ULL;
    int SLO = 680, SHI = 856, NS = SHI - SLO + 1;
    std::vector<char> need(NS, 0);
    std::vector<int> want;
    { char buf[64]; while (scanf("%63s", buf) == 1) { int s = atoi(buf); if (s >= SLO && s <= SHI) { need[s - SLO] = 1; want.push_back(s); } } }
    int remain = (int)want.size();
    fprintf(stderr, "need %d s-values, maxP=%llu\n", remain, maxP);
    if (!remain) return 0;
    // segmented sieve
    u64 lim = maxP;
    int baseN = (int)std::sqrt((long double)lim) + 2;
    std::vector<int> bp = base_primes(baseN);
    const u64 SEG = 20000000ULL;
    std::vector<char> seg(SEG);
    for (u64 lo = 2; lo < lim && remain > 0; lo += SEG) {
        u64 hi = lo + SEG; if (hi > lim) hi = lim;
        u64 len = hi - lo;
        memset(seg.data(), 1, (size_t)len);
        for (int p : bp) {
            u64 p2 = (u64)p * p; if (p2 >= hi) break;
            u64 st = (p2 > lo) ? p2 : ((lo + p - 1) / p) * p;
            for (u64 j = st; j < hi; j += p) seg[(size_t)(j - lo)] = 0;
        }
        for (u64 i = lo; i < hi; ++i) {
            if (!seg[(size_t)(i - lo)]) continue;
            u64 p = i; if (p < 5) continue;
            if (remain > 14) {
                // incremental: x = 3^SLO mod p, step by *3, cheap range reduction
                u64 x = powmod(3, (u64)SLO, p);
                for (int s = SLO; s <= SHI; ++s) {
                    if (need[s - SLO]) {
                        u64 y = x + x; if (y >= p) y -= p;
                        if (y == 1) { printf("%d %llu\n", s, p); need[s - SLO] = 0; --remain; }
                    }
                    u64 z = x + x + x; while (z >= p) z -= p; x = z;
                }
            } else {
                for (int s = SLO; s <= SHI; ++s) if (need[s - SLO]) {
                    u64 x = powmod(3, (u64)s, p);
                    u64 y = x + x; if (y >= p) y -= p;
                    if (y == 1) { printf("%d %llu\n", s, p); need[s - SLO] = 0; --remain; }
                }
            }
        }
        fprintf(stderr, "segment up to %llu, remain %d\n", hi, remain);
    }
    fprintf(stderr, "done, remain %d\n", remain);
    return 0;
}
