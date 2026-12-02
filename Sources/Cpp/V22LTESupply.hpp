#pragma once

#include "V22CycloSupply.hpp"

#include <algorithm>
#include <cstdint>
#include <map>
#include <vector>

namespace v22ltesupply {
inline constexpr unsigned max_gap = 512, max_excluded = 1024;
inline constexpr unsigned max_root_work = 200000, max_row_work = 100000;
inline constexpr unsigned max_valuations = 8, max_rebates = 10000;
inline constexpr unsigned max_product_bits = 262144, max_complements = 64;

namespace detail {
using v22cyclosupply::detail::integer;
using v22cyclosupply::detail::power;
using v22cyclosupply::detail::divisors;
using v22cyclosupply::small_composite;

inline mpz_class cost(const mpz_class& q, const mpz_class& exponent, const mpz_class& cap) {
    const auto unit = mpz_sizeinbase(q.get_mpz_t(), 2) - 1;
    if (unit == 0 || exponent < 1 || exponent > (mpz_sizeinbase(cap.get_mpz_t(), 2) - 1) / unit)
        return 0;
    mpz_class value = power(q, exponent.get_ui());
    return value <= cap ? value : mpz_class(0);
}

// Least a with d|a+1, exact v_p(a+1)=v, and the requested shape.
inline mpz_class index_exponent(std::uint64_t d, const mpz_class& pv, const mpz_class& p, unsigned shape) {
    const mpz_class n = integer(d) * pv;
    unsigned first, step, minimum;
    if (shape == 2) {
        if (mpz_even_p(n.get_mpz_t())) return 0;
        first = 1; step = 2; minimum = 3;
    } else {
        const unsigned residue = mpz_fdiv_ui(n.get_mpz_t(), 4);
        if (residue == 0) return 0;
        first = residue == 2 ? 1 : 2;
        step = residue == 2 ? 2 : 4;
        minimum = 6;
    }
    unsigned k = first;
    while (n * k < minimum) k += step;
    if (mpz_class(k) % p == 0) k += step;
    return n * k - 1;
}

inline mpz_class first_base(const mpz_class& r, const mpz_class& m, unsigned shape) {
    const unsigned rr = mpz_fdiv_ui(r.get_mpz_t(), shape), mm = mpz_fdiv_ui(m.get_mpz_t(), shape);
    mpz_class q = r + ((1 + shape - rr) * mm % shape) * m;
    const mpz_class step = shape * m;
    while (q < 3) q += step;
    return q;
}

struct Progression { mpz_class first, count; };
inline Progression progression(const mpz_class& lo, const mpz_class& hi, const mpz_class& r, const mpz_class& m) {
    mpz_class first = r - lo;
    mpz_mod(first.get_mpz_t(), first.get_mpz_t(), m.get_mpz_t());
    first += lo;
    mpz_class count = first > hi ? mpz_class(0) : mpz_class((hi - first) / m + 1);
    return {std::move(first), std::move(count)};
}

// Returns true for a surviving linear row *or* unsupported work. Either
// outcome prevents a contradiction from being emitted.
template<class Excluded, class Stop>
bool linear_possible(const mpz_class& p, unsigned gap, const mpz_class& cap, const mpz_class& exterior,
                     const std::vector<mpz_class>& blocks, unsigned num, unsigned den, Excluded excluded,
                     const mpz_class& threshold_num, const mpz_class& threshold_den, Stop stop) {
    mpz_class m = power(p, gap), weight = power(m, num);
    const mpz_class step_weight = power(p, num), cap_cost = power(cap, den);
    unsigned complement_work = 0;
    for (unsigned k = gap + 1; k != 0; --k) {
        if (stop()) return true;
        const mpz_class residue = 2 * m - 1, modulus = 4 * m;
        const mpz_class too_deep = 2 * m * p - 1, deeper_mod = modulus * p;
        const mpz_class lo = std::max(mpz_class(5), residue);
        const mpz_class budget = threshold_num * weight / threshold_den;
        if (lo <= cap && cost(lo, mpz_class(den), budget) != 0) {
            mpz_class hi = cap;
            if (budget < cap_cost) mpz_root(hi.get_mpz_t(), budget.get_mpz_t(), den);
            mpz_class q = progression(lo, hi, residue, modulus).first;
            if (q % deeper_mod == too_deep) q += modulus;
            if (q <= hi && q <= exterior) return true;
            mpz_class inv, deeper_inv;
            if (!mpz_invert(inv.get_mpz_t(), residue.get_mpz_t(), modulus.get_mpz_t()) ||
                !mpz_invert(deeper_inv.get_mpz_t(), too_deep.get_mpz_t(), deeper_mod.get_mpz_t())) return true;
            for (const auto& block : blocks) {
                if (stop()) return true;
                const mpz_class left = (block + hi - 1) / hi, right = block / lo;
                if (left > right) continue;
                const auto candidates = progression(left, right, block * inv % modulus, modulus);
                const mpz_class bad = block * deeper_inv % deeper_mod;
                const auto removed = progression(left, right, bad, deeper_mod);
                const mpz_class count = candidates.count - removed.count;
                if (count > max_complements) return true;
                complement_work += count.get_ui();
                if (complement_work > 65536) return true;
                for (mpz_class c = candidates.first; c <= right; c += modulus) {
                    if (c % deeper_mod == bad || !mpz_divisible_p(block.get_mpz_t(), c.get_mpz_t())) continue;
                    q = block / c;
                    if (!excluded(q) && !small_composite(q)) return true;
                }
            }
        }
        if (k != 1) {
            mpz_divexact(m.get_mpz_t(), m.get_mpz_t(), p.get_mpz_t());
            mpz_divexact(weight.get_mpz_t(), weight.get_mpz_t(), step_weight.get_mpz_t());
        }
    }
    return false;
}

// Shared finite rebate envelope. A false return is inconclusive, not a proof.
template<class Excluded, class Stop>
bool rebates(std::uint64_t p, unsigned gap, const mpz_class& cap, Excluded excluded,
             unsigned num, unsigned den, bool fixed, const mpz_class& target,
             const mpz_class& cap_cost, v22cyclosupply::LiftCache& lifts, Stop stop,
             mpq_class& ordinary, mpq_class& euler) {
    const mpz_class prime = integer(p);
    std::vector<mpz_class> prices{1}, index_powers;
    const mpz_class unit_price = power(prime, num);
    if (1ULL * mpz_sizeinbase(unit_price.get_mpz_t(), 2) * gap * (gap + 1) / 2 > 64000000) return false;
    for (unsigned j = 1; j <= gap; ++j) prices.push_back(prices.back() * unit_price);
    mpz_class pv = 1;
    for (unsigned v = 0; v <= gap; ++v, pv *= prime) {
        if (v && cost(3, pv - 1, cap) == 0) break;
        if (v > max_valuations) return false;
        index_powers.push_back(pv);
    }
    const auto orders = divisors(p - 1);
    unsigned root_work = 0, row_work = 0;
    std::uint64_t lift_work = 0, fermat_work = 0, rebate_bits = 0;
    std::vector<mpz_class> base_order;
    const auto fraction_bits = [](const mpq_class& q) {
        return mpz_sizeinbase(q.get_num_mpz_t(), 2) + mpz_sizeinbase(q.get_den_mpz_t(), 2);
    };
    std::map<mpz_class, mpq_class> by_base;
    std::map<mpz_class, bool> fermat;
    euler = 1;
    for (unsigned shape : {2, 4}) {
        if (shape == 4 && fixed) break;
        for (auto d : orders) for (unsigned v = 0; v < index_powers.size(); ++v) {
            if (stop()) return false;
            if ((d == 1 && v == 0) || (d > 1 && v == gap)) continue;
            const mpz_class a = index_exponent(d, index_powers[v], prime, shape);
            if (a == 0 || cost(3, a, cap) == 0) continue;
            if (d > v22cyclosupply::max_order) return false;
            const unsigned first_j = d == 1 ? 0 : 1, end_j = d == 1 ? 0 : gap - v;
            const std::vector<mpz_class> trivial{1};
            for (unsigned j = first_j; j <= end_j; ++j) {
                if (stop()) return false;
                const auto* stage = j ? lifts.lifted_stage(p, static_cast<unsigned>(d), j, stop) : nullptr;
                if (j && !stage) return false;
                const auto& roots = j ? stage->roots : trivial;
                const auto& modulus = j ? stage->modulus : prime;
                if (roots.size() > max_root_work - root_work) return false;
                root_work += static_cast<unsigned>(roots.size());
                const auto modulus_bits = mpz_sizeinbase(modulus.get_mpz_t(), 2);
                lift_work += 1ULL * roots.size() * modulus_bits * modulus_bits;
                if (lift_work > 350000000) return false;
                const mpz_class step = shape * modulus;
                std::vector<mpz_class> first;
                mpz_class minimum = 0;
                for (const auto& r : roots) {
                    if (stop()) return false;
                    auto q = first_base(r, modulus, shape);
                    for (unsigned z = 0; z < 16 && (excluded(q) || small_composite(q)); ++z) q += step;
                    if (minimum == 0 || q < minimum) minimum = q;
                    first.push_back(std::move(q));
                }
                const mpz_class low = cost(minimum, a, cap);
                if (low == 0) break;
                const auto& price = prices[v + j];
                const mpz_class low_unit = power(low, den);
                if (low_unit >= price) continue;
                if (shape == 4) {
                    mpq_class rebate(price, low_unit);
                    rebate.canonicalize();
                    if (euler < rebate) euler = std::move(rebate);
                    continue;
                }
                for (auto q : first) for (;; q += step) {
                    if (++row_work > max_row_work || stop()) return false;
                    const mpz_class base_cost = cost(q, a, cap);
                    if (base_cost == 0) break;
                    const mpz_class unit = power(base_cost, den);
                    if (unit >= price) break;
                    if (excluded(q) || small_composite(q)) continue;
                    auto it = fermat.find(q);
                    const auto bits = mpz_sizeinbase(q.get_mpz_t(), 2);
                    if (it == fermat.end() && bits <= 512 && fermat_work + bits * bits <= 10000000) {
                        fermat_work += bits * bits;
                        const mpz_class two(2), qm1 = q - 1;
                        mpz_class residue;
                        mpz_powm(residue.get_mpz_t(), two.get_mpz_t(), qm1.get_mpz_t(), q.get_mpz_t());
                        it = fermat.emplace(q, residue == 1).first;
                    }
                    if (it != fermat.end() && !it->second) continue;
                    mpq_class rebate(price, unit);
                    rebate.canonicalize();
                    auto [hit, inserted] = by_base.try_emplace(q, rebate);
                    if (inserted) {
                        base_order.push_back(q);
                        rebate_bits += fraction_bits(rebate);
                    } else if (hit->second < rebate) {
                        rebate_bits -= fraction_bits(hit->second);
                        rebate_bits += fraction_bits(rebate);
                        hit->second = std::move(rebate);
                    }
                    if (by_base.size() > max_rebates || rebate_bits > 4194304) return false;
                }
            }
        }
    }
    ordinary = 1;
    for (const auto& q : base_order) {
        if (stop()) return false;
        ordinary *= by_base.at(q);
        if (mpz_sizeinbase(ordinary.get_num_mpz_t(), 2) > max_product_bits ||
            mpz_sizeinbase(ordinary.get_den_mpz_t(), 2) > max_product_bits ||
            target * ordinary.get_den() <= cap_cost * ordinary.get_num()) return false;
    }
    return true;
}
} // namespace detail

// The caller supplies exact, prime target data and the complete coprime
// sigma partition. Interruption or any resource guard returns false.
template<class Excluded, class Stop>
bool rejects_lte(std::uint64_t p, unsigned gap, const mpz_class& cap, Excluded excluded,
                 std::size_t excluded_count, const mpz_class& exterior,
                 const std::vector<mpz_class>& blocks, unsigned num, unsigned den, bool fixed,
                 v22cyclosupply::LiftCache& lifts, Stop stop) {
    using namespace detail;
    const mpz_class prime = integer(p);
    if (p < 3 || p % 2 == 0 || p > v22cyclosupply::max_joint_target || gap < 1 || gap > max_gap ||
        den < 1 || den > num || num > v22cyclosupply::max_weight || cap < 1 ||
        mpz_sizeinbase(cap.get_mpz_t(), 2) > 32768 || excluded_count > max_excluded ||
        !excluded(prime) || exterior < 0 || exterior > cap || blocks.size() > 128) return false;
    for (const auto& b : blocks)
        if (b < 1 || b > cap || mpz_even_p(b.get_mpz_t()) ||
            mpz_divisible_p(b.get_mpz_t(), prime.get_mpz_t())) return false;
    const mpz_class target = power(prime, num * gap), cap_cost = power(cap, den);
    mpq_class ordinary, euler;
    if (target <= cap_cost || stop() ||
        !rebates(p, gap, cap, excluded, num, den, fixed, target, cap_cost, lifts, stop, ordinary, euler)) return false;
    const mpz_class threshold_num = cap_cost * ordinary.get_num(), threshold_den = target * ordinary.get_den();
    if (threshold_den * euler.get_den() <= threshold_num * euler.get_num()) return false;
    return fixed || !linear_possible(prime, gap, cap, exterior, blocks, num, den, excluded,
                                     threshold_num, threshold_den, stop);
}
} // namespace v22ltesupply
