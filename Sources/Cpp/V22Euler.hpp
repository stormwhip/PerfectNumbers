#pragma once

#include "V22Pricing.hpp"

#include <algorithm>
#include <utility>
#include <vector>

namespace v22euler {

inline constexpr unsigned max_pairs = 5000;

enum class Status { skip, open, closed };

struct Coverage {
    Status status = Status::skip;
    unsigned checked = 0;
    std::vector<std::pair<unsigned, unsigned long>> open_pairs;
};

namespace detail {

inline mpz_class power(const mpz_class& p, unsigned long e) {
    mpz_class result;
    mpz_pow_ui(result.get_mpz_t(), p.get_mpz_t(), e);
    return result;
}

inline unsigned first_base(unsigned lo) {
    return lo + (5 - lo % 4) % 4;
}

struct Location {
    // piece=1 means exterior. Otherwise q divides this exact piece of D.
    mpz_class piece;
    unsigned first, last;
    mp_bitcnt_t valuation;
    mpz_class cap;
};

// The caller authenticates primes and exact rows. N contains each exact
// input; (S*sigma(q^a))/2 is the product of distinct odd source outputs.
// Inputs and outputs constrain the same prime valuations, not two purchases.
template<class Exact, class PrimeSet>
bool exact_rejected(const mpz_class& B, const mpz_class& X, const mpz_class& S,
                    const Exact& exact, const PrimeSet& present, const PrimeSet& ban,
                    unsigned q, unsigned long a) {
    const mpz_class prime = q;
    const mpz_class qa = power(prime, a);
    const mpz_class new_x = X * qa;
    if (new_x > B) return true;
    const mpz_class sigma = (qa * q - 1) / (q - 1);
    const mpz_class new_s = S * sigma;
    if (new_s > 2 * new_x) return true;
    // q,a = 1 mod 4 imply v_2(sigma(q^a))=1 by LTE.
    mpz_class unpaid = new_s / 2;
    using v22pricing::detail::divisible;
    for (const auto& p : ban)
        if (divisible(unpaid, p)) return true;
    for (const auto& [p, e] : exact)
        if (mpz_remove(unpaid.get_mpz_t(), unpaid.get_mpz_t(), p.get_mpz_t()) > e)
            return true;
    if (mpz_remove(unpaid.get_mpz_t(), unpaid.get_mpz_t(), prime.get_mpz_t()) > a)
        return true;
    mpz_class price = new_x * unpaid;
    if (price > B) return true;
    for (const auto& p : present) {
        if (p == prime || divisible(unpaid, p)) continue;
        price *= p;
        if (price > B) return true;
    }
    return false;
}

} // namespace detail

// The exact state and S=sigma(X) come from V22, with a vacant Euler slot,
// no pre-existing conflict and bijective exact support X. D is S stripped
// of the *whole* support of X. The arithmetic uses S odd, not a cached odd
// part with a fixed Euler row hidden in it. Any resource excess is SKIP.
// For a candidate q^a, let c=v_q(D) and U=X/(S/D). The stripped Euler
// output W divides the residual after X*D*q^(a-c) because outputs from
// distinct sources add by valuation, and q does not divide its own output.
// Since 2*U*W >= sigma(q^a)>q^a, X*D*q^(2a-c)<2*B*U. In the exterior
// c=0; in a piece b containing q use q^c|b. Strictness is retained via -1.
template<class Exact, class PrimeSet>
Coverage finite_coverage(const mpz_class& B, const mpz_class& X, const mpz_class& S,
                         const mpz_class& D, bool euler_fixed, const Exact& exact,
                         const PrimeSet& present, const PrimeSet& ban,
                         unsigned trial, unsigned q_limit, bool stop_on_open = false) {
    using namespace detail;
    using v22pricing::detail::divisible;
    constexpr unsigned max_sieve = v22pricing::max_rough;
    if (euler_fixed || B < 1 || X < 1 || S < 1 || D < 1 || trial > max_sieve ||
        q_limit < 5 || q_limit > max_sieve || !mpz_odd_p(S.get_mpz_t()) ||
        X * D > B || v22pricing::detail::strip_support(S, X) != D)
        return {};
    for (const auto& [p, e] : exact)
        if (p < 3 || e == 0 || e % 2 != 0 || present.count(p) || ban.count(p)) return {};
    for (const auto& p : present)
        if (ban.count(p)) return {};
    for (const auto& p : ban)
        if (divisible(S, p)) return {};
    const mpz_class fixed = S / D;
    if (!divisible(X, fixed)) return {};
    const mpz_class U = X / fixed;
    const mpz_class denominator = X * D;
    const mpz_class k = 2 * B * U;
    std::vector<Location> locations;
    auto add = [&](const mpz_class& piece, unsigned lo, mp_bitcnt_t valuation = 0,
                   unsigned named = 0) {
        mpz_class cap = (k * piece - 1) / denominator;
        mpz_sqrt(cap.get_mpz_t(), cap.get_mpz_t());
        mpz_class hi = cap;
        if (named) hi = named;
        else if (piece > 1 && piece < hi) hi = piece;
        if (hi < lo || cap < lo) return true;
        if (named) {
            const mpz_class q = named;
            const auto min_a = valuation + (5 - valuation % 4) % 4;
            if (power(q, min_a) > cap) return true;
        } else {
            hi -= (mpz_fdiv_ui(hi.get_mpz_t(), 4) + 3) % 4;
            if (hi < lo) return true;
        }
        if (hi > q_limit) return false;  // Workload guard, not an exclusion.
        locations.push_back({piece, lo, static_cast<unsigned>(hi.get_ui()), valuation, std::move(cap)});
        return true;
    };
    if (!add(1, 5)) return {};
    const auto& primes = v22pricing::detail::small_primes();
    mpz_class rest = D;
    for (unsigned p : primes) {
        if (p > trial || rest == 1) break;
        if (!mpz_divisible_ui_p(rest.get_mpz_t(), p)) continue;
        const mpz_class prime = p;
        const auto c = mpz_remove(rest.get_mpz_t(), rest.get_mpz_t(), prime.get_mpz_t());
        if (p % 4 == 1 && !ban.count(prime) && !exact.count(prime) &&
            !add(power(prime, c), p, c, p)) return {};
    }
    if (rest > 1 && !add(rest, first_base(std::max(5u, trial + 1)))) return {};

    std::vector<std::pair<unsigned, unsigned long>> pairs;
    for (const auto& loc : locations) {
        auto it = std::lower_bound(primes.begin(), primes.end(), loc.first);
        for (; it != primes.end() && *it <= loc.last; ++it) {
            const auto q = *it;
            if (q % 4 != 1) continue;
            const mpz_class prime = q;
            if (exact.count(prime) || ban.count(prime)) continue;
            if (loc.piece == 1 ? divisible(D, prime) : !divisible(loc.piece, prime)) continue;
            unsigned long a = std::max<mp_bitcnt_t>(1, loc.valuation);
            a += (5 - a % 4) % 4;
            const mpz_class step = power(prime, 4);
            for (mpz_class qa = power(prime, a); qa <= loc.cap; qa *= step, a += 4) {
                if (pairs.size() == max_pairs) return {};
                pairs.emplace_back(q, a);
            }
        }
    }
    std::sort(pairs.begin(), pairs.end());
    Coverage result{Status::closed, 0, {}};
    for (const auto& [q, a] : pairs) {
        ++result.checked;
        if (!exact_rejected(B, X, S, exact, present, ban, q, a)) {
            result.status = Status::open;
            result.open_pairs.emplace_back(q, a);
            if (stop_on_open) return result;
        }
    }
    return result;
}

template<class Exact, class PrimeSet>
bool rejects_all(const mpz_class& B, const mpz_class& X, const mpz_class& S,
                 const mpz_class& D, bool euler_fixed, const Exact& exact,
                 const PrimeSet& present, const PrimeSet& ban,
                 unsigned trial, unsigned q_limit) {
    return finite_coverage(B, X, S, D, euler_fixed, exact, present, ban, trial, q_limit,
                           /*stop_on_open=*/true).status == Status::closed;
}

} // namespace v22euler
