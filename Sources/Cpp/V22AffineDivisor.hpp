#pragma once

#include <gmpxx.h>

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <utility>
#include <vector>

namespace v22affinedivisor {
inline constexpr std::uint64_t max_boxes = 100000, max_tests = 150000;
inline constexpr std::uint64_t max_work = 350000000, max_floor_steps = 8000000;
inline constexpr unsigned tiny = 24;

// One shared debit over all affine windows in a linear reserve census.
struct Work {
    std::uint64_t boxes = 0, tests = 0, bit_debit = 0, floor_steps = 0;
};

namespace detail {
inline mpz_class floor_div(const mpz_class& n, const mpz_class& d) {
    mpz_class q;
    mpz_fdiv_q(q.get_mpz_t(), n.get_mpz_t(), d.get_mpz_t());
    return q;
}

inline mpz_class mod(const mpz_class& n, const mpz_class& d) {
    mpz_class r;
    mpz_mod(r.get_mpz_t(), n.get_mpz_t(), d.get_mpz_t());
    return r;
}

inline std::size_t bits(const mpz_class& n) { return mpz_sizeinbase(n.get_mpz_t(), 2); }

inline bool coprime(const mpz_class& a, const mpz_class& b) {
    mpz_class g;
    mpz_gcd(g.get_mpz_t(), a.get_mpz_t(), b.get_mpz_t());
    return g == 1;
}

// Sum floor((a*i+b)/m), 0 <= i < n. GMP's floor division is essential
// for signed offsets/slopes; C++ truncating quotient and remainder are not enough.
template<class Stop>
bool floor_sum(mpz_class n, mpz_class m, mpz_class a, mpz_class b,
               Work& work, const Stop& stop, mpz_class& total) {
    total = 0;
    if (n < 0 || m <= 0) return false;
    mpz_class q, top;
    for (;;) {
        if (stop() || ++work.floor_steps > max_floor_steps) return false;
        mpz_fdiv_qr(q.get_mpz_t(), a.get_mpz_t(), a.get_mpz_t(), m.get_mpz_t());
        total += q * n * (n - 1) / 2;
        mpz_fdiv_qr(q.get_mpz_t(), b.get_mpz_t(), b.get_mpz_t(), m.get_mpz_t());
        total += q * n;
        top = a * n + b;
        if (top < m) return true;
        mpz_fdiv_qr(n.get_mpz_t(), b.get_mpz_t(), top.get_mpz_t(), m.get_mpz_t());
        std::swap(a, m);
    }
}

template<class Stop>
bool count(const mpz_class& xl, const mpz_class& xh, const mpz_class& yl,
           const mpz_class& yh, const mpz_class& a, const mpz_class& b,
           const mpz_class& m, Work& work, const Stop& stop, mpz_class& hits) {
    if (xl > xh || yl > yh) {
        hits = 0;
        return true;
    }
    const mpz_class n = xh - xl + 1, offset = a * xl + b - yl;
    mpz_class below;
    if (!floor_sum(n, m, a, offset, work, stop, hits) ||
        !floor_sum(n, m, a, offset - (yh - yl + 1), work, stop, below)) return false;
    hits -= below;
    return true;
}
} // namespace detail

// Visit all q | z in [lower,upper] with q == r mod m but q != deeper mod mp.
// False means unsupported/capped/cancelled, or an early stop requested by visit.
// True is reserved for an exhaustive enumeration with visit accepting every hit.
template<class Visit, class Stop>
bool scan(const mpz_class& z, const mpz_class& m, const mpz_class& r,
          const mpz_class& lower, const mpz_class& upper, const mpz_class& p,
          const mpz_class& deeper, Work& work, const Visit& visit, const Stop& stop) {
    using namespace detail;
    if (stop() || lower <= 1 || lower > upper || upper > z || r <= 0 || r >= m || p < 3 ||
        bits(z) > 8192 || bits(m) > 2048 || bits(p) > 2048) return false;
    const mpz_class deep_mod = m * p;
    if (bits(deep_mod) > 2048 || deeper <= 0 || deeper >= deep_mod || deeper % m != r ||
        !coprime(z, deep_mod)) return false;
    mpz_class inv, inv_deep;
    if (!mpz_invert(inv.get_mpz_t(), r.get_mpz_t(), m.get_mpz_t()) ||
        !mpz_invert(inv_deep.get_mpz_t(), deeper.get_mpz_t(), deep_mod.get_mpz_t())) return false;
    // q=r+mx and z/q=s+my imply y == a*x+b (mod m).
    const mpz_class s = mod(z * inv, m), a = mod(-s * inv, m);
    const mpz_class b = mod(((z - r * s) / m) * inv, m);
    const mpz_class xbad = mod((deeper - r) / m, p);
    const mpz_class ybad = mod((mod(z * inv_deep, deep_mod) - s) / m, p);
    const mpz_class shift = a * xbad + b - ybad;
    const bool subtract_deeper = m % p == 0 && shift % p == 0;
    const mpz_class xl = floor_div(lower - r + m - 1, m), xh = floor_div(upper - r, m);
    std::vector<std::pair<mpz_class, mpz_class>> tasks;
    for (mpz_class i = xl; i <= xh;) {
        if (stop()) return false;
        const mpz_class j = std::min(xh, mpz_class(2 * i + 1));  // i >= 0
        tasks.emplace_back(i, j);
        i = j + 1;
    }
    const auto unit = bits(z) + 2 * bits(m);
    while (!tasks.empty()) {
        if (stop()) return false;
        ++work.boxes;
        work.bit_debit += unit;
        if (work.boxes > max_boxes || work.bit_debit > max_work) return false;
        auto [i, j] = std::move(tasks.back());
        tasks.pop_back();
        const mpz_class l = r + m * i, h = r + m * j;
        const mpz_class yl = floor_div((z + h - 1) / h - s + m - 1, m);
        const mpz_class yh = floor_div(z / l - s, m);
        const mpz_class nx = j - i + 1, ny = yh - yl + 1;
        if (ny <= 0) continue;
        const auto& cost = std::min(nx, ny);
        if (cost > tiny) {
            mpz_class hits, deeper_hits;
            if (!count(i, j, yl, yh, a, b, m, work, stop, hits)) return false;
            if (hits != 0 && subtract_deeper) {
                // If m is divisible by p, subtract the sublattice of pairs
                // having both forbidden next-lift coordinates. When p ∤ m,
                // leave these as conservative box hits, then filter at probes.
                if (!count(floor_div(i - xbad + p - 1, p), floor_div(j - xbad, p),
                           floor_div(yl - ybad + p - 1, p), floor_div(yh - ybad, p),
                           a, shift / p, m / p, work, stop, deeper_hits)) return false;
                hits -= deeper_hits;
            }
            if (hits == 0) continue;
            const mpz_class mid = (i + j) / 2;
            tasks.emplace_back(i, mid);
            tasks.emplace_back(mid + 1, j);
            continue;
        }
        work.tests += cost.get_ui();
        if (work.tests > max_tests) return false;
        if (nx <= ny) {
            for (mpz_class x = i; x <= j; ++x) {
                if (stop()) return false;
                if (mod(x, p) == xbad) continue;
                const mpz_class q = r + m * x;
                if (z % q == 0 && !visit(q)) return false;
            }
        } else {
            for (mpz_class y = yl; y <= yh; ++y) {
                if (stop()) return false;
                if (mod(y, p) == ybad) continue;
                const mpz_class k = s + m * y;
                if (k <= 0 || z % k != 0) continue;
                const mpz_class q = z / k;
                if (l <= q && q <= h && q % m == r && q % deep_mod != deeper && !visit(q)) return false;
            }
        }
    }
    return !stop();
}
} // namespace v22affinedivisor
