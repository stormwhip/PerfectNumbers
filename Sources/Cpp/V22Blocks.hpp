#pragma once

#include "V22Pricing.hpp"

#include <algorithm>
#include <vector>

namespace v22blocks {

inline constexpr std::size_t max_blocks = 128;

// Caller has independently established primality and the exact-rows state.
// This relaxation prices only coprime anonymous blocks from the actual sigma
// product; the blocks are not additional factors beyond D.
template<class Exact>
bool exceeds(const mpz_class& B, const mpz_class& X, const mpz_class& D,
             bool euler_fixed, const Exact& exact, unsigned trial) {
    if (B < 1 || X < 1 || D <= 1 || trial < 2 || trial > v22pricing::max_rough)
        return false;
    const mpz_class cap = B / X / D;
    if (cap == 0) return false;  // Plain size already closes this state.

    const mpz_class excluded = 2 * X;
    std::vector<mpz_class> blocks;
    std::size_t raw_blocks = 0;
    for (const auto& [p, e] : exact) {
        if (e == 0 || e > 6000 || p < 3) return false;
        const unsigned n = static_cast<unsigned>(e + 1);
        std::vector<unsigned> divisors;
        for (unsigned d = 1; d <= n / d; ++d) {
            if (n % d != 0) continue;
            divisors.push_back(d);
            if (d != n / d) divisors.push_back(n / d);
        }
        std::sort(divisors.begin(), divisors.end());
        std::vector<mpz_class> phi;
        phi.reserve(divisors.size());
        for (std::size_t i = 0; i < divisors.size(); ++i) {
            const unsigned d = divisors[i];
            mpz_class v;
            mpz_pow_ui(v.get_mpz_t(), p.get_mpz_t(), d);
            --v;
            for (std::size_t j = 0; j < i; ++j) {
                if (d % divisors[j] == 0) {
                    if (!v22pricing::detail::divisible(v, phi[j])) return false;
                    mpz_divexact(v.get_mpz_t(), v.get_mpz_t(), phi[j].get_mpz_t());
                }
            }
            phi.push_back(v);
            if (d == 1) continue;
            mpz_class piece = v22pricing::detail::strip_support(std::move(v), excluded);
            if (piece == 1) continue;
            if (++raw_blocks > max_blocks) return false;
            // The existing list is pairwise coprime, so any block skipped
            // earlier remains coprime after merging a later one.
            for (std::size_t j = 0; j < blocks.size();) {
                mpz_class g;
                mpz_gcd(g.get_mpz_t(), piece.get_mpz_t(), blocks[j].get_mpz_t());
                if (g == 1) { ++j; continue; }
                piece *= blocks[j];
                blocks.erase(blocks.begin() + j);
            }
            blocks.push_back(std::move(piece));
        }
    }
    mpz_class check = 1;
    for (const auto& c : blocks) check *= c;
    if (check != D) return false;

    mpz_class product = 1, refund = 1;
    for (const auto& c : blocks) {
        if (mpz_perfect_square_p(c.get_mpz_t())) continue;
        const bool mandatory = euler_fixed || mpz_fdiv_ui(c.get_mpz_t(), 4) == 3;
        const mpz_class cost = v22pricing::detail::anonymous_multiplier(c, mandatory ? euler_fixed : true, trial);
        product *= cost;
        if (!mandatory && cost > refund) refund = cost;
        if (product > cap * refund) return true;  // Subsequent costs cannot decrease product/refund.
    }
    return false;
}

} // namespace v22blocks
