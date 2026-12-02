#pragma once

#include <gmpxx.h>

#include <cstddef>
#include <limits>
#include <vector>

namespace v22supply {

inline constexpr unsigned max_cutoff = 200000;

struct Result {
    bool valid = false;
    mpz_class target = 0;
    unsigned long gap = 0;
    unsigned long known_upper = 0;
    unsigned long anonymous_upper = 0;
    unsigned long outside_upper = 0;

    // The reported component bounds are individually capped at gap. Subtract
    // instead of adding them so even a machine-width maximal gap is safe.
    bool forces_road() const {
        return valid && gap > known_upper && gap - known_upper > anonymous_upper &&
               gap - known_upper - anonymous_upper > outside_upper;
    }
};

namespace detail {

inline bool divides(const mpz_class& p, const mpz_class& n) {
    return mpz_divisible_p(n.get_mpz_t(), p.get_mpz_t()) != 0;
}

inline unsigned long strip(mpz_class& n, const mpz_class& p) {
    return mpz_remove(n.get_mpz_t(), n.get_mpz_t(), p.get_mpz_t());
}

inline mpz_class power(const mpz_class& p, unsigned long e) {
    mpz_class out;
    mpz_pow_ui(out.get_mpz_t(), p.get_mpz_t(), e);
    return out;
}

// Deterministic on [0, 2^64); never accept a larger probable prime.
inline bool prime64(const mpz_class& n) {
    if (n < 2 || mpz_sizeinbase(n.get_mpz_t(), 2) > 64) return false;
    for (unsigned long p : {2UL, 3UL, 5UL, 7UL, 11UL, 13UL, 17UL, 19UL, 23UL, 29UL, 31UL, 37UL})
        if (mpz_divisible_ui_p(n.get_mpz_t(), p)) return n == p;
    const mpz_class nm1 = n - 1;
    const auto s = mpz_scan1(nm1.get_mpz_t(), 0);
    const mpz_class d = nm1 >> s;
    for (unsigned long a : {2UL, 325UL, 9375UL, 28178UL, 450775UL, 9780504UL, 1795265022UL}) {
        const mpz_class base = mpz_class(a) % n;
        if (base == 0) continue;
        mpz_class x;
        mpz_powm(x.get_mpz_t(), base.get_mpz_t(), d.get_mpz_t(), n.get_mpz_t());
        if (x == 1 || x == nm1) continue;
        for (mp_bitcnt_t i = 1; i < s && x != nm1; ++i) {
            x *= x;
            x %= n;
        }
        if (x != nm1) return false;
    }
    return true;
}

inline const std::vector<unsigned>& trial_primes() {
    static const auto primes = [] {
        std::vector<bool> composite(max_cutoff + 1);
        std::vector<unsigned> out;
        for (unsigned n = 3; n <= max_cutoff; n += 2) {
            if (composite[n]) continue;
            out.push_back(n);
            if (n <= max_cutoff / n)
                for (unsigned j = n * n; j <= max_cutoff; j += 2 * n) composite[j] = true;
        }
        return out;
    }();
    return primes;
}

// Caller checks that all relevant bit lengths fit Count. n>=1, base>=2.
inline unsigned long floorlog(const mpz_class& n, const mpz_class& base) {
    if (n < base) return 0;
    unsigned long lo = 1, hi = static_cast<unsigned long>(
        (mpz_sizeinbase(n.get_mpz_t(), 2) - 1) / (mpz_sizeinbase(base.get_mpz_t(), 2) - 1));
    while (lo < hi) {
        const auto mid = lo + (hi - lo + 1) / 2;
        if (power(base, mid) <= n) lo = mid;
        else hi = mid - 1;
    }
    return lo;
}

// At most `rows` anonymous primes can contribute. Obtaining j reports from a
// row requires alpha >= p^j-1. Forget positivity for unused rows and charge
// cheapest marginal alpha first: (p-1), p(p-1), p^2(p-1), ... per row.
inline unsigned long anonymous_capacity(const mpz_class& p, unsigned long rows,
                                        unsigned long alpha_budget, unsigned long gap) {
    if (rows == 0 || alpha_budget == 0) return 0;
    unsigned long total = 0;
    for (mpz_class step = p - 1; step <= alpha_budget; step *= p) {
        const auto cost = step.get_ui();
        auto take = alpha_budget / cost;
        if (take > rows) take = rows;
        if (take >= gap - total) return gap;
        total += take;
        if (take != rows) break;
        alpha_budget -= take * cost;
    }
    return total;
}

struct Named { mpz_class q; unsigned long paid; };
struct Target { mpz_class p; unsigned long gap; };

} // namespace detail

// Proposition (fixed Euler slot only). Inputs use complete exact rows of X,
// S=odd(sigma(X)), D=S with the whole support of X removed, an inclusive bound
// B, and optional required/forbidden primes. Fixed, present and banned ranges
// hold certified 64-bit primes (checked here); a fixed row's exponent is an
// unsigned long. With requested_target != 0 replay only that fixed prime;
// otherwise return the first successful Fermat-type target in fixed order (or
// the first eligible target's diagnostic if none succeeds). No target or an
// unsupported/inconsistent premise yields no supply cut.
//
// For N extending the rows, M=X*D*prod(present primes not dividing D) divides
// N and N/M<=Q=floor(B/M). Take p with p-1 a power of 2, gap=e-v_p(S)>0.
// For each nonfixed row r^alpha (alpha positive even), if p divides sigma,
// r != p, and ord_p(r) divides both the odd alpha+1 and p-1 unless r=1 mod p.
// Therefore r=1 mod p, and odd-prime LTE gives j=v_p(sigma)=v_p(alpha+1).
//
// Named rows of D/present use alpha<=paid+floorlog_r(Q), where paid is a
// multiplicity in M, *not* the actual exponent. The anonymous block Delta of
// D has all roots >=trial+1, so it has at most floorlog_(trial+1)(Delta)
// distinct roots, and their **full** product divides Delta*(N/M), giving
// sum(alpha)<=floorlog_(trial+1)(Delta*Q). See anonymous_capacity for the
// separate aggregate exponent relaxation; no full cost is charged to Q alone.
//
// Negate the road conclusion, i.e. all roots outside M are >=b. For such a
// row alpha>=p^j-1>=(p-1)j, and their full product divides N/M. Thus their
// total supply is at most floorlog_b(Q)/(p-1). Bounds reuse Q as a relaxation
// per group, never summing separate claims on the same prime's cost. The sum
// bounds all supply under the negation; if strictly below gap, every solution
// must contain an odd prime <b outside supp(X*D) and present (and not banned).
// Branch over the first such prime, or close if the ordered set is empty.
// This is an independent rule: do not substitute a cap from forest pricing.
//
// The two input cutoffs are bounded to match the finite certificate grammar.
template<class Fixed, class Present, class Banned>
Result evaluate(const mpz_class& B, const mpz_class& X, const mpz_class& S,
                const mpz_class& D, const Fixed& fixed, const Present& present,
                const Banned& banned, unsigned trial, unsigned b,
                const mpz_class& requested_target = mpz_class(0)) {
    using namespace detail;
    if (B < 1 || X < 1 || S < 1 || D < 1 || !mpz_odd_p(X.get_mpz_t()) ||
        !mpz_odd_p(S.get_mpz_t()) || !mpz_odd_p(D.get_mpz_t()) || trial < 2 ||
        trial > max_cutoff || b < 3 || b > max_cutoff || requested_target < 0)
        return {};
    // Every later logarithm has argument <=B (except alpha+1, whose bit
    // length is tiny compared with this cap). Keep its exponent in GMP Count.
    if (mpz_sizeinbase(B.get_mpz_t(), 2) >= std::numeric_limits<unsigned long>::max()) return {};

    bool has_euler = false;
    for (const auto& row : fixed) if (row.second % 2 != 0) has_euler = true;
    if (!has_euler) return {};

    mpz_class x_rest = X, s_rest = S, reconstructed = 1;
    bool found_euler = false;
    std::vector<Target> targets;
    for (const auto& [p, e] : fixed) {
        if (p < 3 || e == 0 || e == std::numeric_limits<unsigned long>::max() ||
            !prime64(p) || strip(x_rest, p) != e) return {};
        if (e % 2 != 0) {
            if (found_euler || e % 4 != 1 || mpz_fdiv_ui(p.get_mpz_t(), 4) != 1) return {};
            found_euler = true;
        }
        reconstructed *= (power(p, e) * p - 1) / (p - 1);
        const auto used = strip(s_rest, p);
        if (used > e) return {};
        const mpz_class pm1 = p - 1;
        if ((requested_target == 0 || p == requested_target) && mpz_popcount(pm1.get_mpz_t()) == 1)
            targets.push_back({p, e - used});
    }
    if (x_rest != 1 || s_rest != D || reconstructed != 2 * S || targets.empty()) return {};

    mpz_class residual = D;
    mpz_class cap = B / X / D;
    std::vector<Named> named;
    for (const auto& q : present) {
        if (q < 3 || !prime64(q) || divides(q, X)) return {};
        for (const auto& row : named) if (row.q == q) return {};
        const auto c = strip(residual, q);
        if (c == 0) cap /= q;
        named.push_back({q, c == 0 ? 1 : c});
    }
    if (cap == 0) return {}; // Ordinary size checks, not this witness.
    for (const auto& p : banned) {
        if (p < 3 || !prime64(p) || divides(p, X) || divides(p, D)) return {};
        for (const auto& row : named) if (row.q == p) return {};
    }
    for (unsigned q : trial_primes()) {
        if (q > trial || residual == 1) break;
        if (mpz_divisible_ui_p(residual.get_mpz_t(), q)) {
            const mpz_class r(q);
            named.push_back({r, strip(residual, r)});
        }
    }
    if (residual > 1 && prime64(residual)) {
        named.push_back({residual, 1});
        residual = 1;
    }
    const mpz_class rough(trial + 1);
    const auto rows = floorlog(residual, rough);
    const auto alpha_budget = rows == 0 ? 0 : floorlog(residual * cap, rough);
    const auto outside_log = floorlog(cap, mpz_class(b));
    Result first;
    for (const auto& [p, gap] : targets) {
        Result r;
        r.valid = true;
        r.target = p;
        r.gap = gap;
        if (gap > 0) {
            for (const auto& [q, paid] : named) {
                if ((q - 1) % p != 0) continue;
                const mpz_class alpha_plus_one = mpz_class(paid) + floorlog(cap, q) + 1;
                const auto j = floorlog(alpha_plus_one, p);
                if (j >= gap - r.known_upper) {
                    r.known_upper = gap;
                    break;
                }
                r.known_upper += j;
            }
            r.anonymous_upper = anonymous_capacity(p, rows, alpha_budget, gap);
            const mpz_class rate = p - 1;
            if (rate <= outside_log) {
                const auto j = outside_log / rate.get_ui();
                r.outside_upper = j < gap ? j : gap;
            }
        }
        if (r.forces_road()) return r;
        if (!first.valid) first = r;
    }
    return first;
}

} // namespace v22supply
