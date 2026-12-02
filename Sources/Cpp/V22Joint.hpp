#pragma once

#include "V22Knapsack.hpp"
#include "V22Supply.hpp"

#include <algorithm>
#include <cstdint>
#include <limits>
#include <utility>
#include <vector>

namespace v22joint {

inline constexpr unsigned long max_gap = 256;
inline constexpr unsigned long price_denominator = 1UL << 24;
inline constexpr std::int64_t max_eta = 10'000'000'000'000LL;

struct Result {
    bool valid = false;
    mpz_class target = 0;
    unsigned long gap = 0;
    mpz_class lhs = 0;
    mpz_class rhs = 0;

    bool forces_road() const { return valid && lhs > rhs; }
};

namespace detail {

inline mpz_class from_i64(std::int64_t value) {
    // Cast before taking the unsigned magnitude, including INT64_MIN.
    const auto bits = static_cast<std::uint64_t>(value);
    const auto magnitude = value < 0 ? std::uint64_t{0} - bits : bits;
    mpz_class out;
    mpz_import(out.get_mpz_t(), 1, 1, sizeof(magnitude), 0, 0, &magnitude);
    if (value < 0) out = -out;
    return out;
}

inline mpz_class log_lower(const mpz_class& n) {
    return v22::knapsack::detail::scaled_ln(n, 1).lower;
}

inline mpz_class gain_upper(const mpz_class& q) {
    return v22::knapsack::detail::scaled_ln(q, q - 1).upper;
}

// Minimum even a >= max(2,paid) subject to p^j | (a+1), for divisor=p^j.
// When exact_target is supplied, the quotient must also be prime to p.
inline mpz_class least_exponent(const mpz_class& paid, const mpz_class& divisor,
                                const mpz_class* exact_target = nullptr) {
    const mpz_class minimum_plus_one = paid < 2 ? mpz_class(3) : mpz_class(paid + 1);
    mpz_class n;
    mpz_cdiv_q(n.get_mpz_t(), minimum_plus_one.get_mpz_t(), divisor.get_mpz_t());
    if (mpz_even_p(n.get_mpz_t())) ++n;
    if (exact_target && v22supply::detail::divides(*exact_target, n)) n += 2;
    return divisor * n - 1;
}

// j>0 is possible only for odd r == 1 (mod p), hence r == 1 (mod 2p).
inline mpz_class supplier_proxy(const mpz_class& lower, const mpz_class& p) {
    const mpz_class step = 2 * p;
    const mpz_class n = lower - 1;
    mpz_class blocks;
    mpz_cdiv_q(blocks.get_mpz_t(), n.get_mpz_t(), step.get_mpz_t());
    return 1 + step * blocks;
}

struct Classes {
    std::vector<mpz_class> divisors;
    std::vector<mpz_class> bare_exponents;
    std::vector<mpz_class> rewards;

    Classes(const mpz_class& target, unsigned long gap, std::int64_t eta) {
        const mpz_class per_unit = from_i64(eta) * price_denominator;
        mpz_class divisor = 1, reward = 0;
        for (unsigned long j = 0; j <= gap; ++j, divisor *= target, reward += per_unit) {
            divisors.push_back(divisor);
            bare_exponents.push_back(divisor <= 3 ? mpz_class(2) : mpz_class(divisor - 1));
            rewards.push_back(reward);
        }
    }

    // All positive j share one base and their successive increments are
    // nonincreasing: eta is constant and (p^j-1) has increasing increments.
    mpz_class positive_max(const mpz_class& gain, const mpz_class& unit_cost) const {
        mpz_class best = gain + rewards[1] - unit_cost * bare_exponents[1];
        for (std::size_t j = 2; j < rewards.size(); ++j) {
            mpz_class score = gain + rewards[j] - unit_cost * bare_exponents[j];
            if (score <= best) break;
            best = std::move(score);
        }
        return best;
    }

    template<bool Exact>
    mpz_class proxy_max(const mpz_class& lower, const mpz_class& target,
                        const mpz_class& mass) const {
        const mpz_class supplier = supplier_proxy(lower, target);
        mpz_class nonsupplier = lower;
        if constexpr (Exact) {
            // Smallest odd integer >= lower not congruent to 1 mod p.
            if (mpz_even_p(nonsupplier.get_mpz_t())) ++nonsupplier;
            if (nonsupplier % target == 1) nonsupplier += 2;
        }
        const mpz_class no_supply = price_denominator * gain_upper(nonsupplier) -
                                    2 * mass * log_lower(nonsupplier);
        const mpz_class sgain = price_denominator * gain_upper(supplier);
        const mpz_class scost = mass * log_lower(supplier);
        mpz_class supply = positive_max(sgain, scost);
        if constexpr (Exact) {
            const mpz_class supplier_zero = sgain - scost * least_exponent(0, 1, &target);
            if (supply < supplier_zero) supply = supplier_zero;
        }
        return std::max(no_supply, supply);
    }
};

} // namespace detail

// Fixed-Euler joint road proof. full_sigma is sigma(X), not its odd part.
// p is a fixed Fermat prime with positive missing valuation; r >= b for every
// outside root is the negated road premise. All remaining rows have even a.
// For known roots the paid exponent is the full valuation in D, or 1 for an
// independently present root absent from D. Strip every named root from D
// before deriving the anonymous block Delta or bounding its number of rows.
//
// Write the actual remaining log-mass as K + A - ln(Delta) + O, with K the
// named top-ups, A the anonymous full rows, and O the outside full rows.
// A-ln(Delta) >= 0. Thus mu(K+O)+tau*A <= mu*ln(Q)+tau*ln(Delta) when
// 0 <= tau <= mu and Q=floor(B/M), M=X*D times extra present primes.
// The same inequality holds with directed log costs L and directed budgets U.
// Each actual row contributes its entire log-abundance and target valuation
// once on the same reduced score. Fermat LTE gives j=v_p(a+1) for r==1 mod p,
// zero otherwise. The total is exactly gap, so no actual row has j>gap.
//
// Every outside base beyond t is priced by a proxy no larger than that
// base. L(base) increases and U(base/(base-1)) decreases, including at the
// scaled-log reduction boundaries (as in V22Knapsack). Minimal exponent in
// each j class therefore bounds the entire unbounded base/exponent tail.
// Positivity of one tail score rejects this witness, not the road complement.
// mu,tau have denominator 2^24; eta is directly in scaled (10^12 ln) units.
template<bool Exact, class Fixed, class Present, class Banned>
Result evaluate_impl(const mpz_class& B, const mpz_class& X, const mpz_class& full_sigma,
                     const mpz_class& D, const Fixed& fixed, const Present& present,
                     const Banned& banned, unsigned trial, unsigned b, unsigned t,
                     const mpz_class& target, std::uint32_t mu, std::int64_t eta,
                     std::uint32_t tau) {
    using namespace detail;
    using namespace v22supply::detail;
    using v22::knapsack::detail::scaled_ln;
    if (B < 1 || X < 1 || X > B || D < 1 || full_sigma < 2 || full_sigma > 2 * X ||
        !mpz_odd_p(X.get_mpz_t()) || !mpz_odd_p(D.get_mpz_t()) || trial < 2 ||
        trial > v22supply::max_cutoff || b < 3 || b > t || t > v22supply::max_cutoff ||
        target < 3 || mu == 0 || (!Exact && eta <= 0) || eta < -max_eta || eta > max_eta || tau > mu ||
        mpz_sizeinbase(B.get_mpz_t(), 2) >= std::numeric_limits<unsigned long>::max())
        return {};
    const mpz_class pm1 = target - 1;
    if (mpz_popcount(pm1.get_mpz_t()) != 1) return {};

    mpz_class x_rest = X, s_rest = full_sigma, reconstructed = 1;
    if (strip(s_rest, mpz_class(2)) != 1) return {};
    bool euler = false;
    unsigned long gap = 0;
    for (const auto& [p, e] : fixed) {
        if (p < 3 || e == 0 || !prime64(p) || strip(x_rest, p) != e) return {};
        if (e % 2 != 0) {
            if (euler || e % 4 != 1 || mpz_fdiv_ui(p.get_mpz_t(), 4) != 1) return {};
            euler = true;
        }
        reconstructed *= (power(p, e) * p - 1) / (p - 1);
        const auto used = strip(s_rest, p);
        if (used > e) return {};
        if (p == target) gap = e - used;
    }
    if (!euler || x_rest != 1 || reconstructed != full_sigma || s_rest != D ||
        gap == 0 || gap > max_gap) return {};

    mpz_class delta = D, cap = B / X / D;
    std::vector<Named> named;
    for (const auto& q : present) {
        if (q < 3 || !prime64(q) || divides(q, X)) return {};
        for (const auto& row : named) if (row.q == q) return {};
        const auto c = strip(delta, q);
        if (c == 0) cap /= q;
        named.push_back({q, c == 0 ? 1 : c});
    }
    if (cap == 0) return {};
    for (const auto& q : banned) {
        if (q < 3 || !prime64(q) || divides(q, X) || divides(q, D)) return {};
        for (const auto& row : named) if (row.q == q) return {};
    }
    for (unsigned q : trial_primes()) {
        if (q > trial || delta == 1) break;
        if (mpz_divisible_ui_p(delta.get_mpz_t(), q)) {
            const mpz_class root(q);
            named.push_back({root, strip(delta, root)});
        }
    }
    if (delta > 1 && prime64(delta)) {
        named.push_back({delta, 1});
        delta = 1;
    }

    const mpz_class mass(static_cast<unsigned long>(mu)), anon_mass(static_cast<unsigned long>(tau));
    const Classes classes(target, gap, eta);
    if (classes.proxy_max<Exact>(mpz_class(t + 1), target, mass) > 0) return {};
    Result out;
    out.valid = true;
    out.target = target;
    out.gap = gap;
    out.lhs = price_denominator * scaled_ln(2 * X, full_sigma).lower + classes.rewards.back();
    out.rhs = mass * scaled_ln(cap, 1).upper + anon_mass * scaled_ln(delta, 1).upper;

    const mpz_class rough(trial + 1);
    if (delta != 1) {
        const mpz_class envelope = classes.proxy_max<Exact>(rough, target, anon_mass);
        if (envelope > 0) out.rhs += floorlog(delta, rough) * envelope;
    }
    for (const auto& [q, paid] : named) {
        const mpz_class base(paid), top_up(floorlog(cap, q));
        const mpz_class gain = price_denominator * gain_upper(q);
        const mpz_class unit_cost = mass * log_lower(q);
        const unsigned long last = q % target == 1 ? gap : 0;
        const mpz_class* exact_target = Exact && last != 0 ? &target : nullptr;
        bool has_option = false;
        mpz_class best;
        for (unsigned long j = 0; j <= last; ++j) {
            const mpz_class extra = least_exponent(base, classes.divisors[j], exact_target) - base;
            if (extra > top_up) {
                if constexpr (!Exact) break; // Relaxed classes are nested; exact classes are not.
                continue;
            }
            const mpz_class score = gain + classes.rewards[j] - unit_cost * extra;
            if (!has_option || best < score) best = score;
            has_option = true;
        }
        if (!has_option) return {}; // Use the independent size/valuation checks instead.
        out.rhs += best;
    }

    // All finite outside roots are used at most once, and are optional. A root
    // in anonymous Delta is excluded by testing all of D, not just named rows.
    std::vector<unsigned> excluded;
    for (const auto& q : present) if (b <= q && q <= t) excluded.push_back(q.get_ui());
    for (const auto& q : banned) if (b <= q && q <= t) excluded.push_back(q.get_ui());
    std::sort(excluded.begin(), excluded.end());
    auto skip = excluded.begin();
    const auto& primes = v22::knapsack::detail::primes();
    for (auto it = std::lower_bound(primes.begin(), primes.end(), b); it != primes.end() && *it <= t; ++it) {
        const unsigned q = *it;
        while (skip != excluded.end() && *skip < q) ++skip;
        if ((skip != excluded.end() && *skip == q) || mpz_divisible_ui_p(X.get_mpz_t(), q) ||
            mpz_divisible_ui_p(D.get_mpz_t(), q)) continue;
        const auto& price = v22::knapsack::detail::price(q);
        const mpz_class gain = price_denominator * price.value;
        mpz_class best = gain - mass * price.cost;
        if (target < q && mpz_class(q) % target == 1) {
            const mpz_class unit_cost = mass * (price.cost / 2);
            if constexpr (Exact) {
                // For paid=0, a=2 fails the supplier j=0 class exactly when p=3.
                if (target == 3) best -= 2 * unit_cost;
            }
            const mpz_class supply = classes.positive_max(gain, unit_cost);
            if (best < supply) best = supply;
        }
        if (best > 0) out.rhs += best;
    }
    return out;
}

template<class Fixed, class Present, class Banned>
Result evaluate(const mpz_class& B, const mpz_class& X, const mpz_class& full_sigma,
                const mpz_class& D, const Fixed& fixed, const Present& present,
                const Banned& banned, unsigned trial, unsigned b, unsigned t,
                const mpz_class& target, std::uint32_t mu, std::uint64_t eta,
                std::uint32_t tau) {
    if (eta > static_cast<std::uint64_t>(max_eta)) return {};
    return evaluate_impl<false>(B, X, full_sigma, D, fixed, present, banned, trial, b, t,
                                target, mu, static_cast<std::int64_t>(eta), tau);
}

// Signed eta prices the exact total valuation. It can penalize oversupply,
// so supplier classes, including j=0, use the exact v_p(a+1), not merely a
// divisibility lower bound. All prices and branch semantics are otherwise
// identical to evaluate; eta=0 is its shared-mass abundance-only endpoint.
template<class Fixed, class Present, class Banned>
Result evaluate_exact(const mpz_class& B, const mpz_class& X, const mpz_class& full_sigma,
                      const mpz_class& D, const Fixed& fixed, const Present& present,
                      const Banned& banned, unsigned trial, unsigned b, unsigned t,
                      const mpz_class& target, std::uint32_t mu, std::int64_t eta,
                      std::uint32_t tau) {
    return evaluate_impl<true>(B, X, full_sigma, D, fixed, present, banned, trial, b, t,
                               target, mu, eta, tau);
}

} // namespace v22joint
