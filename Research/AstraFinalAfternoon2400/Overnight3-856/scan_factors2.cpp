// scan_factors2.cpp -- discovery-only small-prime factor scan for q_{m,s} = 2*m*3^s - 1.
// Reads s-values on stdin, scans primes p < maxP, prints "s p" for the FIRST prime
// factor of q_{m,s}, then stops once all requested s are found.
// Usage: scan_factors2.exe <m> <maxP>   (m odd, gcd(m,6)=1)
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

// inverse of small a modulo odd prime p
static u64 inv_small(u64 a, u64 p) {
    // extended Euclid
    long long t = 0, newt = 1;
    long long r = (long long)p, newr = (long long)a;
    while (newr != 0) {
        long long q = r / newr;
        long long tmp = t - q * newt; t = newt; newt = tmp;
        tmp = r - q * newr; r = newr; newr = tmp;
    }
    if (t < 0) t += (long long)p;
    return (u64)t;
}

static std::vector<int> base_primes(int N) {
    std::vector<char> c(N + 1, 1); c[0] = c[1] = 0;
    for (int i = 2; (long long)i * i <= N; ++i) if (c[i])
        for (long long j = (long long)i * i; j <= N; j += i) c[(size_t)j] = 0;
    std::vector<int> p; for (int i = 2; i <= N; ++i) if (c[i]) p.push_back(i);
    return p;
}

int main(int argc, char** argv) {
    if (argc < 3) { fprintf(stderr, "usage: %s m maxP\n", argv[0]); return 2; }
    u64 m = strtoull(argv[1], nullptr, 10);
    u64 maxP = strtoull(argv[2], nullptr, 10);
    const int SLO = 680, SHI = 856, NS = SHI - SLO + 1;
    std::vector<char> need(NS, 0);
    int remain = 0;
    { char buf[64]; while (scanf("%63s", buf) == 1) { int s = atoi(buf); if (s >= SLO && s <= SHI && !need[s-SLO]) { need[s-SLO] = 1; ++remain; } } }
    fprintf(stderr, "m=%llu need %d s-values, maxP=%llu\n", m, remain, maxP);
    if (!remain) return 0;
    int baseN = (int)std::sqrt((long double)maxP) + 2;
    std::vector<int> bp = base_primes(baseN);
    const u64 SEG = 20000000ULL;
    std::vector<char> seg(SEG);
    for (u64 lo = 2; lo < maxP && remain > 0; lo += SEG) {
        u64 hi = lo + SEG; if (hi > maxP) hi = maxP;
        u64 len = hi - lo;
        memset(seg.data(), 1, (size_t)len);
        for (int p : bp) {
            u64 p2 = (u64)p * p; if (p2 >= hi) break;
            u64 st = (p2 > lo) ? p2 : ((lo + p - 1) / p) * p;
            for (u64 j = st; j < hi; j += p) seg[(size_t)(j - lo)] = 0;
        }
        for (u64 i = lo; i < hi; ++i) {
            if (!seg[(size_t)(i - lo)]) continue;
            u64 p = i;
            if (p == 2 || p == 3) continue;
            if ((2 * m) % p == 0) continue;
            u64 cm = (2 * m) % p;
            u64 target = inv_small(cm, p);       // x == target  <=>  2m*3^s == 1 (mod p)
            u64 x = powmod(3, (u64)SLO, p);
            for (int s = SLO; s <= SHI; ++s) {
                if (need[s - SLO] && x == target) {
                    printf("%d %llu\n", s, p);
                    need[s - SLO] = 0; --remain;
                }
                u64 z = x + x + x; while (z >= p) z -= p; x = z;
            }
        }
        fprintf(stderr, "segment up to %llu, remain %d\n", hi, remain);
    }
    fprintf(stderr, "done, remain %d\n", remain);
    return 0;
}
