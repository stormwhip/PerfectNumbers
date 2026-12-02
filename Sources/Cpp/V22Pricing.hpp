#pragma once

#include <gmpxx.h>

#include <array>
#include <vector>
#include <utility>

namespace v22pricing {

inline constexpr unsigned max_rough = 200000;

struct Result {
    mpz_class cap = 0;
    mpz_class ordinary = 0;   // All retained roots ordinary.
    mpz_class with_euler = 0; // Exactly one retained root Euler.
    mpz_class anonymous = 1;
    mpz_class total = 0;
    bool valid = false;

    bool exceeds_bound() const { return valid && total > cap; }
};

namespace detail {

inline bool divisible(const mpz_class& x, const mpz_class& divisor) {
    return mpz_divisible_p(x.get_mpz_t(), divisor.get_mpz_t()) != 0;
}

inline mpz_class strip_support(mpz_class value, const mpz_class& support) {
    mpz_class common;
    for (;;) {
        mpz_gcd(common.get_mpz_t(), value.get_mpz_t(), support.get_mpz_t());
        if (common == 1) return value;
        mpz_divexact(value.get_mpz_t(), value.get_mpz_t(), common.get_mpz_t());
    }
}

// Inputs are positive; a missing operand remains missing under multiplication.
inline mpz_class multiply(const mpz_class& a, const mpz_class& b,
                          const mpz_class& missing) {
    if (a >= missing || b >= missing) return missing;
    mpz_class result = a * b;
    if (result > missing) return missing;
    return result;
}

inline const std::vector<unsigned>& small_primes() {
    static const std::vector<unsigned> primes = [] {
        std::array<bool, max_rough + 1> composite{};
        std::vector<unsigned> result;
        for (unsigned p = 3; p <= max_rough; p += 2) {
            if (composite[p]) continue;
            result.push_back(p);
            if (p <= max_rough / p) {
                for (unsigned j = p * p; j <= max_rough; j += 2 * p) composite[j] = true;
            }
        }
        return result;
    }();
    return primes;
}

// Zero is reserved for an interrupted scan.
template<class Stop>
mpz_class anonymous_multiplier(const mpz_class& block, bool has_euler, unsigned rough, Stop stop) {
    if (stop()) return 0;
    if (rough == 0) return 1;
    // With the Euler slot spent, any prime of odd valuation in a nonsquare
    // block needs another copy. Otherwise we need a guaranteed ordinary
    // prime, which a 3 mod 4 block supplies.
    if (has_euler ? mpz_perfect_square_p(block.get_mpz_t()) != 0
                  : mpz_fdiv_ui(block.get_mpz_t(), 4) != 3) return 1;

    if (rough >= 3) {
        mpz_class rest;
        unsigned checked = 0;
        for (unsigned p : small_primes()) {
            if (p > rough) break;
            if (++checked % 256 == 0 && stop()) return 0;
            if ((!has_euler && p % 4 != 3) || !mpz_divisible_ui_p(block.get_mpz_t(), p)) continue;
            const mpz_class prime = p;
            if (mpz_remove(rest.get_mpz_t(), block.get_mpz_t(), prime.get_mpz_t()) % 2 != 0)
                return prime;
        }
    }
    if (stop()) return 0;
    return rough + 1;
}

inline mpz_class anonymous_multiplier(const mpz_class& block, bool has_euler, unsigned rough) {
    return anonymous_multiplier(block, has_euler, rough, [] { return false; });
}

struct Root {
    const mpz_class* prime;
    mp_bitcnt_t valuation;
    mpz_class paid_power;
};

inline mpz_class root_price(const Root& root, unsigned residue, unsigned step,
                            const mpz_class& base, const mpz_class& missing,
                            const std::vector<mpz_class>& banned,
                            const std::vector<mpz_class>& fixed_overflow) {
    const mpz_class& p = *root.prime;
    // c >= 1; the congruence gives the first *positive* exponent >= c.
    const unsigned offset = (residue + step - root.valuation % step) % step;
    mpz_class bare = 1;
    for (unsigned i = 0; i < offset && bare < missing; ++i) bare = multiply(bare, p, missing);
    mpz_class stride = 1;
    for (unsigned i = 0; i < step && stride < missing; ++i) stride = multiply(stride, p, missing);

    mpz_class best = missing;
    // p^(e-c) increases strictly; no remaining exponent in this class
    // can improve best once even the bare price meets it.
    for (; bare < best; bare = multiply(bare, stride, missing)) {
        mpz_class sigma = bare * root.paid_power * p - 1;
        const mpz_class denominator = p - 1;
        mpz_divexact(sigma.get_mpz_t(), sigma.get_mpz_t(), denominator.get_mpz_t());
        mpz_fdiv_q_2exp(sigma.get_mpz_t(), sigma.get_mpz_t(), mpz_scan1(sigma.get_mpz_t(), 0));

        bool permitted = true;
        for (const auto& q : banned) {
            if (divisible(sigma, q)) { permitted = false; break; }
        }
        if (!permitted) continue;
        for (const auto& overflow : fixed_overflow) {
            if (divisible(sigma, overflow)) { permitted = false; break; }
        }
        if (!permitted) continue;

        const mpz_class outside = strip_support(std::move(sigma), base);
        const mpz_class candidate = multiply(bare, outside, missing);
        if (candidate < best) best = candidate;
    }
    return best;
}

} // namespace detail

// Preconditions: fixed is the complete exact prime-power factorization of X;
// S is odd(sigma(X)), D is S with the entire support of X removed, and
// hasEuler says whether fixed spends the Euler slot. The caller must establish
// prime inputs (in particular distinct retained roots forced by D), the
// correctness of S, and all outer conflicts before using this operator.
// This function checks cheap structural consistency without proving primality
// or recomputing S. A detected invalid input returns valid=false, never a prune.
// R=0 disables anonymous completion, otherwise R <= max_rough.
// With valid inputs, ordinary, with_euler and total are *incremental* over
// X*D, saturated at cap+1 (including impossible modes). anonymous is exact as
// a standalone multiplier. Only total > floor(B/(X*D)) is a strict prune.
inline Result price(const mpz_class& B, const mpz_class& X, const mpz_class& S,
                    const mpz_class& D, bool hasEuler,
                    const std::vector<std::pair<mpz_class, unsigned>>& fixed,
                    const std::vector<mpz_class>& banned,
                    const std::vector<mpz_class>& roots, unsigned R) {
    if (B < 1 || X < 1 || S < 1 || D < 1 || R > max_rough ||
        !mpz_odd_p(X.get_mpz_t()) || !mpz_odd_p(S.get_mpz_t()) || !mpz_odd_p(D.get_mpz_t()))
        return {};

    for (const auto& q : banned) {
        if (q < 3 || !mpz_odd_p(q.get_mpz_t()) || detail::divisible(X, q) || detail::divisible(S, q))
            return {};
    }
    mpz_class x_rest = X, s_rest = S;
    bool found_euler = false;
    std::vector<mpz_class> fixed_overflow;
    fixed_overflow.reserve(fixed.size());
    for (const auto& row : fixed) {
        const auto& p = row.first;
        const unsigned e = row.second;
        if (p < 3 || !mpz_odd_p(p.get_mpz_t()) || e == 0) return {};
        if (e % 2 != 0) {
            if (found_euler || e % 4 != 1 || mpz_fdiv_ui(p.get_mpz_t(), 4) != 1) return {};
            found_euler = true;
        }
        if (mpz_remove(x_rest.get_mpz_t(), x_rest.get_mpz_t(), p.get_mpz_t()) != e) return {};
        const mp_bitcnt_t used = mpz_remove(s_rest.get_mpz_t(), s_rest.get_mpz_t(), p.get_mpz_t());
        if (used > e) return {};
        mpz_class overflow;
        mpz_pow_ui(overflow.get_mpz_t(), p.get_mpz_t(), e - used);
        overflow *= p;
        fixed_overflow.push_back(std::move(overflow));
    }
    if (x_rest != 1 || s_rest != D || found_euler != hasEuler) return {};

    mpz_class anonymous_block = D;
    std::vector<detail::Root> retained;
    retained.reserve(roots.size());
    for (const auto& p : roots) {
        if (p < 3 || !mpz_odd_p(p.get_mpz_t())) return {};
        mpz_class rest;
        const mp_bitcnt_t c = mpz_remove(rest.get_mpz_t(), anonymous_block.get_mpz_t(), p.get_mpz_t());
        if (c == 0) return {};
        mpz_class paid_power;
        mpz_divexact(paid_power.get_mpz_t(), anonymous_block.get_mpz_t(), rest.get_mpz_t());
        retained.push_back({&p, c, std::move(paid_power)});
        anonymous_block = std::move(rest);
    }

    Result result;
    result.anonymous = detail::anonymous_multiplier(anonymous_block, hasEuler, R);
    result.cap = B / X / D;
    const mpz_class missing = result.cap + 1;
    result.ordinary = 1;
    result.with_euler = missing;
    result.valid = true;
    if (result.cap == 0) {
        result.total = missing;
        return result;
    }

    const mpz_class base = X * D;
    // An emitter's external factors are coprime to the whole base and hence
    // disjoint from all root top-ups and anonymous completion. Repeated
    // external primes across emitters are valid: valuations add in sigma(N).
    for (const auto& root : retained) {
        const mpz_class ordinary = detail::root_price(root, 0, 2, base, missing, banned, fixed_overflow);
        if (!hasEuler) {
            mpz_class euler = missing;
            if (mpz_fdiv_ui(root.prime->get_mpz_t(), 4) == 1)
                euler = detail::root_price(root, 1, 4, base, missing, banned, fixed_overflow);
            const mpz_class keep = detail::multiply(result.with_euler, ordinary, missing);
            const mpz_class spend = detail::multiply(result.ordinary, euler, missing);
            result.with_euler = keep < spend ? keep : spend;
        }
        result.ordinary = detail::multiply(result.ordinary, ordinary, missing);
        if (result.ordinary == missing && result.with_euler == missing) break;
    }
    const mpz_class& least = result.ordinary < result.with_euler ? result.ordinary : result.with_euler;
    result.total = detail::multiply(least, result.anonymous, missing);
    return result;
}

} // namespace v22pricing
