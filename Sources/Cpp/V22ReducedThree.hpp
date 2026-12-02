#pragma once

#include "V22CycloSupply.hpp"
#include "V22Joint.hpp"

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <set>
#include <utility>
#include <vector>

namespace v22reducedthree {
inline constexpr unsigned target = 398581, saturated = 797161, horizon = 20000;
inline constexpr unsigned gap = 107, want = 12;
inline constexpr unsigned long mu = 1352;
inline constexpr std::int64_t eta = -938020961;

namespace detail {
using v22cyclosupply::detail::affordable;
using v22cyclosupply::detail::divisors;
using v22cyclosupply::detail::modular;
using v22cyclosupply::detail::power;
using v22supply::detail::floorlog;
using v22::knapsack::detail::scaled_ln;

inline bool odd_power_is_one(const mpz_class& q, unsigned long d, const mpz_class& modulus) {
    mpz_class r;
    mpz_powm_ui(r.get_mpz_t(), q.get_mpz_t(), d, modulus.get_mpz_t());
    return r == 1;
}

// For n=a+1 odd, z | sigma(q^a) iff n is divisible by this index.
// The sentinel 2 cannot divide n; q==1 mod z uses the LTE index z.
inline unsigned index(const mpz_class& q, unsigned z, const std::vector<unsigned>& orders) {
    const auto r = mpz_fdiv_ui(q.get_mpz_t(), z);
    if (r == 1) return z;
    if (r != 0)
        for (unsigned d : orders)
            if (d > 1 && d % 2 && modular(r, d, z) == 1) return d;
    return 2;
}

inline unsigned long valuation(const mpz_class& n, const mpz_class& p) {
    mpz_class rest;
    return mpz_remove(rest.get_mpz_t(), n.get_mpz_t(), p.get_mpz_t());
}
} // namespace detail

struct Result {
    bool valid = false;
    mpz_class margin = 0;
    bool rejects() const { return valid && margin > 0; }
};

// X, full_sigma and D are the exact arithmetic of the supplied nonconflicting
// state, not any trial-factor estimate. Do not construct sigma for menu rows.
template<class Fixed, class Present, class Banned>
bool applicable(const mpz_class& B, bool euler, const Fixed& fixed,
                const Present& present, const Banned& banned) {
    using detail::power;
    static const mpz_class pinned_bound = power(mpz_class(10), 2400);
    if (!euler || B != pinned_bound || fixed.size() != 3 || present.size() > 32 || banned.size() > 32)
        return false;
    for (const auto& [p, e] : fixed)
        if (!((p == 3 && e == 12) || (p == target && e == 108) || (p == saturated && e == 1))) return false;
    for (unsigned p : {7, 11, 13, 19, 31}) if (!banned.count(mpz_class(p))) return false;
    for (const auto& p : banned) if (p < 5 || p > horizon || present.count(p)) return false;
    for (const auto& p : present) if (p < 5 || p > horizon) return false;
    return true;
}

template<class Fixed, class Present, class Banned, class Stop>
Result evaluate(const mpz_class& B, const mpz_class& X, const mpz_class& full_sigma,
                const mpz_class& D, bool euler, const Fixed& fixed, const Present& present,
                const Banned& banned, Stop stop) {
    using namespace detail;
    using v22joint::price_denominator;
    const mpz_class p(target), three(3), euler_prime(saturated);
    if (stop() || !applicable(B, euler, fixed, present, banned) || X < 1 || X > B ||
        full_sigma < 1 || full_sigma > 2 * X || D < 1 || X * D > B ||
        valuation(full_sigma, p) != 108 - gap || valuation(full_sigma, three) != 12 - want ||
        valuation(full_sigma, euler_prime) != 1 || D % p == 0 || D % three == 0)
        return {};
    const mpz_class cap = B / X, headroom = cap / D;
    // Every outside q>=5, so a+1<p: d>1 is unramified, with no index
    // valuation at p. If q==1 mod p, a+1<p also precludes supply by LTE.
    if (floorlog(cap, mpz_class(5)) + 1 >= target) return {};
    for (const auto& q : banned)
        if (!v22supply::detail::prime64(q) || mpz_divisible_p(D.get_mpz_t(), q.get_mpz_t())) return {};
    for (const auto& q : present) if (!v22supply::detail::prime64(q)) return {};

    std::vector<mpz_class> square_powers{1};
    for (unsigned j = 1; j <= gap; ++j) square_powers.push_back(square_powers.back() * p * p);
    if (cap < square_powers.back()) return {}; // The directed budget below only needs ratios >=1.
    const auto excluded = [&](const mpz_class& q) { return fixed.count(q) || banned.count(q); };
    struct Zero { unsigned prime; std::vector<unsigned> orders; };
    std::vector<Zero> zero;
    for (const auto& q : banned) {
        const auto z = static_cast<unsigned>(q.get_ui());
        zero.push_back({z, divisors(z - 1)});
    }
    zero.push_back({saturated, divisors(saturated - 1)});
    const auto orders = divisors(target - 1);

    // A tail row with adjusted cost log(q^a/p^(2j)) >= log(2) has
    // nonpositive reduced gain, even with no penalty at 3. For any other
    // tail row, j>0, d=ord_p(q)>1 is odd, d|a+1, and q^(d-1)<2*p^(2j).
    static_assert(mu > 0 && eta <= 0);
    if (price_denominator * v22joint::detail::gain_upper(mpz_class(horizon + 1)) >
        mu * v22::knapsack::detail::ln_two().lower) return {};
    std::set<mpz_class> retained;
    v22cyclosupply::LiftCache lifts;
    unsigned probes = 0, root_work = 0;
    const mpz_class global_ceiling = std::min(cap, mpz_class(2 * square_powers.back() - 1));
    for (const auto d : orders) {
        if (stop()) return {};
        if (d == 1 || d % 2 == 0 || !affordable(mpz_class(5), d - 1, global_ceiling)) continue;
        for (unsigned j = 1; j <= gap; ++j) {
            if (stop()) return {};
            const auto* stage = lifts.lifted_stage(target, d, j, stop);
            if (!stage || stage->roots.empty() || stage->roots.size() > 200000 - root_work) return {};
            root_work += static_cast<unsigned>(stage->roots.size());
            const mpz_class& m = stage->modulus;
            const mpz_class upper = std::min(cap, mpz_class(2 * square_powers[j] - 1));
            const auto least = std::min_element(stage->roots.begin(), stage->roots.end());
            if (!affordable(*least, d - 1, cap)) break; // Every lifted representative is nondecreasing.
            mpz_class hi;
            mpz_root(hi.get_mpz_t(), upper.get_mpz_t(), d - 1);
            if (hi <= horizon || *least > hi) continue;
            for (const auto& r : stage->roots) {
                if (stop()) return {};
                mpz_class q = r;
                if (q <= horizon) q += ((horizon - q) / m + 1) * m;
                for (; q <= hi; q += m) {
                    if (++probes > 50000 || stop()) return {};
                    if (mpz_even_p(q.get_mpz_t()) || excluded(q) || v22cyclosupply::small_composite(q)) continue;
                    // d|a+1, so a zero-target emission already at d is fatal.
                    bool blocked = false;
                    for (const auto& [z, ds] : zero)
                        if (d % index(q, z, ds) == 0) { blocked = true; break; }
                    if (blocked) continue;
                    const mpz_class two(2), qm1 = q - 1;
                    mpz_class residue;
                    mpz_powm(residue.get_mpz_t(), two.get_mpz_t(), qm1.get_mpz_t(), q.get_mpz_t());
                    if (residue == 1) retained.insert(q); // Necessary test, not primality certification.
                }
            }
        }
    }

    const mpz_class up = scaled_ln(p, 1).upper;
    const mpz_class eta_z = v22joint::detail::from_i64(eta);
    const mpz_class need = scaled_ln(2 * X, full_sigma).lower;
    const mpz_class budget = scaled_ln(cap, square_powers.back()).upper;
    mpz_class margin = price_denominator * (need + eta_z * want) - mu * budget;
    // Sum actual gains over one row per distinct q. Exact valuations make
    // sum(j)=gap and sum(s)=want; product size bounds the sum of adjusted
    // log costs by log(cap/p^(2*gap)). Each q contributes at most its best
    // row; absence contributes 0 only when q has not been required present.
    unsigned long row_work = 0;
    std::size_t mandatory_seen = 0;
    const auto add_base = [&](const mpz_class& q, bool tail) {
        if (stop()) return false;
        const auto paid = valuation(D, q);
        const auto top = std::min(floorlog(cap, q), paid + floorlog(headroom, q));
        const auto order = index(q, target, orders);
        unsigned depth = 0;
        if (order <= top + 1 && order % 2) {
            mpz_class m = p;
            while (depth <= gap && odd_power_is_one(q, order, m)) {
                if (stop()) return false;
                ++depth;
                m *= p;
            }
        }
        std::vector<unsigned> blocked;
        for (const auto& [z, ds] : zero) {
            const unsigned o = index(q, z, ds);
            if (o != 2 && o <= top + 1) blocked.push_back(o);
        }
        const bool feeds_three = mpz_fdiv_ui(q.get_mpz_t(), 3) == 1;
        const mpz_class value = v22joint::detail::gain_upper(q);
        const mpz_class lq = tail ? mpz_class(0) : v22joint::detail::log_lower(q);
        const bool mandatory = present.count(q) != 0;
        bool have_best = !mandatory;
        mpz_class best = 0;
        for (unsigned long a = 2; a <= top; a += 2) {
            if (++row_work > 2000000 || (row_work % 256 == 0 && stop())) return false;
            const auto n = a + 1;
            if (std::any_of(blocked.begin(), blocked.end(), [n](unsigned o) { return n % o == 0; })) continue;
            const unsigned j = n % order == 0 ? depth : 0;
            if (j > gap) continue;
            unsigned s = 0;
            if (feeds_three) for (auto k = n; k % 3 == 0; k /= 3) ++s;
            if (s > want) continue;
            mpz_class cost;
            if (tail) {
                if (!j) continue;
                const mpz_class qa = power(q, a);
                const mpz_class& pj = square_powers[j];
                if (qa >= 2 * pj) continue;
                if (qa >= pj) cost = scaled_ln(qa, pj).lower;
                else cost = -scaled_ln(pj, qa).upper;
            } else {
                cost = a * lq - (2 * j) * up;
            }
            mpz_class gain = price_denominator * (value + eta_z * s) - mu * cost;
            if (!have_best || best < gain) {
                best = std::move(gain);
                have_best = true;
            }
        }
        if (!have_best) return false;
        if (mandatory) ++mandatory_seen;
        margin -= best;
        return true;
    };
    for (unsigned q : v22::knapsack::detail::primes()) {
        if (q > horizon) break;
        if (!excluded(mpz_class(q)) && !add_base(mpz_class(q), false)) return {};
    }
    for (const auto& q : retained) if (!add_base(q, true)) return {};
    if (stop() || mandatory_seen != present.size()) return {};
    return {true, std::move(margin)};
}
} // namespace v22reducedthree
