#pragma once

#include "V22Pricing.hpp"

#include <algorithm>
#include <array>
#include <cstddef>
#include <limits>
#include <vector>

namespace v22rough {

inline constexpr unsigned max_rough = 100'000'000;
static_assert(max_rough + 1 < std::numeric_limits<unsigned>::max());

namespace detail {
// Enumerate distinct odd prime divisors up to `rough` in increasing order.
// False means interruption or that the visitor requested an early exit.
template<class Stop, class Visit>
bool visit_divisors(const mpz_class& block, bool any_prime, unsigned rough, Stop stop, Visit visit) {
    constexpr unsigned sieve_segment = 1u << 18; // number of odd candidates
    constexpr unsigned batch_size = 256;
    std::vector<unsigned char> composite(sieve_segment);
    std::array<unsigned, batch_size> primes{};
    unsigned count = 0;
    mpz_class product = 1, common;

    auto finish_batch = [&]() {
        mpz_gcd(common.get_mpz_t(), block.get_mpz_t(), product.get_mpz_t());
        if (common != 1) {
            for (unsigned i = 0; i < count; ++i) {
                const unsigned p = primes[i];
                if (mpz_divisible_ui_p(common.get_mpz_t(), p) && !visit(p)) return false;
            }
        }
        count = 0;
        product = 1;
        return true;
    };

    // For R <= 10^8, sqrt(R) <= 10^4, so the independently sieved old
    // prime list is sufficient for all strikes. Strike at max(p*p, first
    // odd multiple of p in the segment) so that p itself is never erased.
    const auto& strike_primes = v22pricing::detail::small_primes();
    for (unsigned low = 3; low <= rough;) {
        if (stop()) return false;
        const unsigned high = std::min(rough, low + 2u * (sieve_segment - 1));
        const unsigned n = (high - low) / 2u + 1u;
        std::fill_n(composite.begin(), n, static_cast<unsigned char>(0));
        for (unsigned p : strike_primes) {
            if (p > high / p) break;
            unsigned first = std::max(p * p, ((low + p - 1u) / p) * p);
            if (first % 2u == 0) first += p;
            if (first > high) continue;
            for (unsigned i = (first - low) / 2u; i < n; i += p) composite[i] = 1;
        }
        for (unsigned i = 0; i < n; ++i) {
            const unsigned p = low + 2u * i;
            if (composite[i] || (!any_prime && p % 4u != 3u)) continue;
            primes[count++] = p;
            mpz_mul_ui(product.get_mpz_t(), product.get_mpz_t(), p);
            if (count == batch_size && (stop() || !finish_batch())) return false;
        }
        low += 2u * n;
    }
    return !stop() && (count == 0 || finish_batch());
}
} // namespace detail

// Intended to be owned by one bounded search/replay, not shared across threads.
// Cache entries are arithmetic results, keyed by the full integer, never by
// a receipt digest. The cache is optional and bounded independently of R.
class Completion {
    static constexpr std::size_t cache_capacity = 64;
    static constexpr std::size_t max_cached_bits = 65'536;

    struct Entry {
        mpz_class block;
        bool any_prime;
        unsigned rough;
        unsigned multiplier;
    };
    std::vector<Entry> cache_;
    std::size_t replace_ = 0;

    template<class Stop>
    static unsigned scan(const mpz_class& block, bool any_prime, unsigned rough, Stop stop) {
        unsigned hit = 0;
        mpz_class rest;
        const bool complete = detail::visit_divisors(block, any_prime, rough, stop, [&](unsigned p) {
            // Divisibility alone doesn't determine the completion premium.
            const mpz_class prime = p;
            if (mpz_remove(rest.get_mpz_t(), block.get_mpz_t(), prime.get_mpz_t()) % 2 == 0) return true;
            hit = p;
            return false;
        });
        return complete ? rough + 1u : hit;
    }

public:
    // any_prime=true: for a nonsquare block, its least odd-valuation prime
    // (or R+1 when none <=R). false: same restricted to p=3 mod 4, which
    // requires a 3 mod 4 block. A block not needing this premium returns 1.
    // 0 means invalid/unsupported; callers must not accept a cut on this input.
    unsigned multiplier(const mpz_class& block, bool any_prime, unsigned rough) {
        return multiplier(block, any_prime, rough, [] { return false; });
    }

    template<class Stop>
    unsigned multiplier(const mpz_class& block, bool any_prime, unsigned rough, Stop stop) {
        if (block <= 0 || !mpz_odd_p(block.get_mpz_t()) || rough > max_rough || stop()) return 0;
        if (rough <= v22pricing::max_rough) {
            return static_cast<unsigned>(
                v22pricing::detail::anonymous_multiplier(block, any_prime, rough, stop).get_ui());
        }
        if (any_prime ? mpz_perfect_square_p(block.get_mpz_t()) != 0
                      : mpz_fdiv_ui(block.get_mpz_t(), 4) != 3) return 1;

        for (const auto& entry : cache_) {
            if (entry.any_prime != any_prime || entry.block != block) continue;
            // A genuine hit determines the answer for every R. A completed
            // no-hit prefix only determines the answer up to its own endpoint.
            if (entry.multiplier <= entry.rough || rough <= entry.rough)
                return std::min(entry.multiplier, rough + 1u);
        }
        const unsigned result = scan(block, any_prime, rough, stop);
        if (!result || stop()) return 0;  // Never cache an interrupted prefix.
        if (mpz_sizeinbase(block.get_mpz_t(), 2) <= max_cached_bits) {
            for (auto& entry : cache_) {
                if (entry.any_prime == any_prime && entry.block == block) {
                    entry.rough = rough;
                    entry.multiplier = result;
                    return result;
                }
            }
            if (cache_.size() < cache_capacity) cache_.push_back({block, any_prime, rough, result});
            else {
                cache_[replace_] = {block, any_prime, rough, result};
                replace_ = (replace_ + 1) % cache_capacity;
            }
        }
        return result;
    }
};

} // namespace v22rough
