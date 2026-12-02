#pragma once

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <limits>
#include <mutex>
#include <vector>

#include <gmpxx.h>

namespace v22::knapsack {
namespace detail {

inline constexpr std::uint32_t max_limit = 200'000;
inline constexpr mp_bitcnt_t dyadic_bits = 64;
inline constexpr unsigned series_terms = 16;

struct LogBounds {
    mpz_class lower;
    mpz_class upper;
};

// Evaluate the first 16 terms of 2*atanh(z) at a dyadic endpoint.
// Round each scaled term independently in the requested direction.
inline mpz_class partial_series(const mpz_class& endpoint, bool round_up) {
    if (endpoint == 0) return 0;
    static const mpz_class double_scale("2000000000000");
    const mpz_class square = endpoint * endpoint;
    mpz_class power = double_scale * endpoint;
    mpz_class term;
    mpz_class sum;
    for (unsigned i = 0; i < series_terms; ++i) {
        const unsigned odd = 2 * i + 1;
        const mp_bitcnt_t shift = dyadic_bits * odd;
        // floor(power / (2^shift * odd)): first remove the dyadic shift.
        mpz_fdiv_q_2exp(term.get_mpz_t(), power.get_mpz_t(), shift);
        const unsigned long rem = mpz_fdiv_q_ui(term.get_mpz_t(), term.get_mpz_t(), odd);
        if (term == 0) {
            // This and every subsequent positive term is strictly below 1.
            if (round_up) sum += series_terms - i;
            break;
        }
        if (round_up && (rem != 0 || !mpz_divisible_2exp_p(power.get_mpz_t(), shift))) ++term;
        sum += term;
        if (i + 1 < series_terms) power *= square;
    }
    return sum;
}

// z = n/d in [0, 1/3]. Endpoints are in units of 2^-64; all outputs
// enclose S*2*atanh(z), S=10^12, with integer GMP arithmetic only.
inline LogBounds atanh_log_bounds(const mpz_class& n, const mpz_class& d) {
    if (n == 0) return {0, 0};
    mpz_class lo = n << dyadic_bits;
    mpz_class rem;
    mpz_fdiv_qr(lo.get_mpz_t(), rem.get_mpz_t(), lo.get_mpz_t(), d.get_mpz_t());
    const mpz_class hi = lo + (rem != 0 ? 1 : 0);
    // At the true argument z, the omitted tail is at most
    // 2*z^33/(33*(1-z^2)) <= 2*9/(33*8*3^33) < 1/S.
    return {partial_series(lo, false), partial_series(hi, true) + 1};
}

inline const LogBounds& ln_two() {
    static const LogBounds bounds = atanh_log_bounds(1, 3);
    return bounds;
}

// Precondition: n >= d > 0. Reduce n/d = 2^k*u, 1 <= u < 2, exactly.
inline LogBounds scaled_ln(const mpz_class& n, const mpz_class& d) {
    if (n == d) return {0, 0};
    std::size_t k = mpz_sizeinbase(n.get_mpz_t(), 2) - mpz_sizeinbase(d.get_mpz_t(), 2);
    mpz_class scaled_d = d;
    std::size_t shift = k;
    constexpr auto max_shift = std::numeric_limits<mp_bitcnt_t>::max();
    // In particular, avoid narrowing the bit count on targets with a
    // smaller mp_bitcnt_t than size_t.
    while (shift > max_shift) {
        scaled_d <<= max_shift;
        shift -= max_shift;
    }
    scaled_d <<= static_cast<mp_bitcnt_t>(shift);
    if (n < scaled_d) {
        --k;
        scaled_d >>= 1;
    }
    LogBounds bounds = atanh_log_bounds(n - scaled_d, n + scaled_d);
    if (k != 0) {
        mpz_class exponent;
        mpz_import(exponent.get_mpz_t(), 1, 1, sizeof(k), 0, 0, &k);
        bounds.lower += exponent * ln_two().lower;
        bounds.upper += exponent * ln_two().upper;
    }
    return bounds;
}

struct Price {
    mpz_class cost;
    mpz_class value;
};

inline const Price& price(std::uint32_t p) {
    struct Entry {
        std::once_flag initialized;
        Price price;
    };
    // Also cover composite arguments: Euler uses b and the tail uses t+1.
    static std::vector<Entry> cache(max_limit + 2);
    Entry& e = cache[p];
    std::call_once(e.initialized, [&e, p] {
        const mpz_class prime(static_cast<unsigned long>(p));
        e.price.cost = 2 * scaled_ln(prime, 1).lower;
        e.price.value = scaled_ln(prime, prime - 1).upper;
    });
    return e.price;
}

inline const std::vector<std::uint32_t>& primes() {
    static const auto table = [] {
        std::vector<bool> composite(max_limit + 1);
        std::vector<std::uint32_t> result;
        for (std::uint32_t p = 3; p <= max_limit; p += 2) {
            if (composite[p]) continue;
            result.push_back(p);
            if (p <= max_limit / p) {
                for (std::uint32_t q = p * p; q <= max_limit; q += 2 * p) composite[q] = true;
            }
        }
        return result;
    }();
    return table;
}

} // namespace detail

// Check whether the conservative upper bound on log(abundance) is strictly
// below the directed lower bound on log(2). M is the caller's known size
// factor; known_abundance_upper must already cover the known prime support.
// The caller guarantees unknown, unbanned primes are >= b and identifies
// any already-accounted-for or banned primes in excluded_primes.
inline bool strict_upper_below_two(const mpz_class& B, const mpz_class& M,
                                   const mpq_class& known_abundance_upper, bool has_euler,
                                   std::uint32_t b, std::uint32_t t,
                                   const std::vector<std::uint32_t>& excluded_primes) {
    using namespace detail;
    if (M <= 0 || B < M || b < 3 || b > t || t > max_limit) return false;
    const auto& n = known_abundance_upper.get_num();
    const auto& d = known_abundance_upper.get_den();
    if (d <= 0 || n < d) return false;

    mpz_class gain = scaled_ln(n, d).upper;
    // Make the possible Euler prime free, without removing any finite row.
    if (!has_euler) gain += price(b).value;
    const auto& target = ln_two().lower;
    if (gain >= target) return false;

    mpz_class budget = scaled_ln(B, M).upper;
    if (budget == 0) return true;

    std::vector<std::uint32_t> excluded;
    for (const std::uint32_t p : excluded_primes) {
        if (b <= p && p <= t) excluded.push_back(p);
    }
    std::sort(excluded.begin(), excluded.end());
    auto skip = excluded.begin();

    // These directed prices preserve ratio order: value(p) is nonincreasing
    // because p/(p-1) decreases, and cost(p) is nondecreasing. Across a
    // power of two, cost cannot fall: the reduced lower-log term is bounded
    // by the very same floor series at z=1/3 used for ln_two(). Thus the
    // ascending prime order is exact fractional-knapsack greedy order.
    const auto& finite = primes();
    for (auto it = std::lower_bound(finite.begin(), finite.end(), b);
         it != finite.end() && *it <= t; ++it) {
        const std::uint32_t p = *it;
        while (skip != excluded.end() && *skip < p) ++skip;
        if (skip != excluded.end() && *skip == p) continue;
        const auto& row = price(p);
        if (budget < row.cost) {
            // Compare gain + budget*(value/cost) exactly, with no division.
            return budget * row.value < (target - gain) * row.cost;
        }
        budget -= row.cost;
        gain += row.value;
        if (gain >= target) return false;
        if (budget == 0) return true;
    }

    // Every p > t has upper value/cost at most the proxy at t+1. Give that
    // last ratio infinite capacity, even when t+1 is composite or excluded.
    const auto& tail = price(t + 1);
    return budget * tail.value < (target - gain) * tail.cost;
}

} // namespace v22::knapsack
