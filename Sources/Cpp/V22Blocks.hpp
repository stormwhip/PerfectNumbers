#pragma once

#include "V22Pricing.hpp"
#include "V22Rough.hpp"

#include <algorithm>
#include <vector>

namespace v22blocks {

inline constexpr std::size_t max_blocks = 128;

// Rebuild the ordered coprime partition directly from the exact rows.
template<class Exact, class Stop>
bool partition(const mpz_class& X, const mpz_class& D, const Exact& exact,
               std::vector<mpz_class>& blocks, Stop stop) {
    if (X < 1 || D < 1) return false;
    blocks.clear();
    const mpz_class excluded = 2 * X;
    std::size_t raw_blocks = 0;
    for (const auto& [p, e] : exact) {
        if (stop() || e == 0 || e > 6000 || p < 3) return false;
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
    return check == D;
}

// Caller has independently established primality and the exact-rows state.
// The blocks are not additional factors beyond D.
template<class Exact, class Stop>
bool exceeds_impl(const mpz_class& B, const mpz_class& X, const mpz_class& D,
                  bool euler_fixed, const Exact& exact, unsigned trial,
                  unsigned rough, v22rough::Completion* completion, Stop stop) {
    if (B < 1 || X < 1 || D <= 1 || trial < 2 || trial > v22pricing::max_rough ||
        (completion && (rough <= v22pricing::max_rough || rough > v22rough::max_rough))) return false;
    const mpz_class cap = B / X / D;
    std::vector<mpz_class> blocks;
    if (cap == 0 || !partition(X, D, exact, blocks, stop)) return false;
    mpz_class product = 1, refund = 1;
    unsigned scans_left = 2;
    for (const auto& c : blocks) {
        if (stop()) return false;
        if (mpz_perfect_square_p(c.get_mpz_t())) continue;
        const bool must_3 = mpz_fdiv_ui(c.get_mpz_t(), 4) == 3;
        const bool mandatory = euler_fixed || must_3;
        // Preserve the low-cutoff path. In the elevated path match replay's
        // native order and charge each of the first two nonsquares a slot,
        // even if the cheap prefix already determines its final multiplier.
        const bool any_prime = completion ? !must_3 : (!mandatory || euler_fixed);
        const unsigned prefix = completion && scans_left == 0 ? v22pricing::max_rough : trial;
        mpz_class cost = v22pricing::detail::anonymous_multiplier(c, any_prime, prefix);
        if (completion && scans_left != 0) {
            --scans_left;
            if (cost == prefix + 1) {
                const unsigned screened = completion->multiplier(c, any_prime, rough);
                if (screened == 0 || stop()) return false;
                cost = screened;
            }
        }
        product *= cost;
        if (!mandatory && cost > refund) refund = cost;
        if (product > cap * refund) return true;  // Subsequent costs cannot decrease product/refund.
    }
    return false;
}

template<class Exact>
bool exceeds(const mpz_class& B, const mpz_class& X, const mpz_class& D,
             bool euler_fixed, const Exact& exact, unsigned trial) {
    return exceeds_impl(B, X, D, euler_fixed, exact, trial, 0, nullptr, [] { return false; });
}

template<class Exact, class Stop>
bool rough_exceeds(const mpz_class& B, const mpz_class& X, const mpz_class& D,
                   bool euler_fixed, const Exact& exact, unsigned trial, unsigned rough,
                   v22rough::Completion& completion, Stop stop) {
    return exceeds_impl(B, X, D, euler_fixed, exact, trial, rough, &completion, stop);
}

} // namespace v22blocks
