#pragma once

#include "V22AffineDivisor.hpp"
#include "V22LTESupply.hpp"
#include "V22Rough.hpp"

#include <algorithm>
#include <cstdint>
#include <map>
#include <utility>
#include <vector>

namespace v22ltereserve {
inline constexpr unsigned max_cap_bits = 8192, max_scale = 32;
inline constexpr unsigned max_price_bits = 300000;
inline constexpr unsigned max_split_factors = 64;
enum class Mode { basic, full, affine, returned, parity, split };

inline bool uses_return(Mode mode) {
    return mode == Mode::returned || mode == Mode::parity || mode == Mode::split;
}

struct ExteriorReturn {
    mpz_class unit = 0, parity = 1;
};

namespace detail {
using v22ltesupply::detail::divisors;
using v22ltesupply::detail::index_exponent;
using v22ltesupply::detail::integer;
using v22ltesupply::detail::power;
using v22ltesupply::detail::progression;

inline std::size_t bits(const mpz_class& n) { return mpz_sizeinbase(n.get_mpz_t(), 2); }

// Do not materialize large failed powers. For x >= 2, x^e >= 2^((bits(x)-1)*e).
inline bool affordable(const mpz_class& x, unsigned long e, const mpz_class& limit) {
    if (limit <= 0) return false;
    if (x == 1 || e == 0) return true;
    return e <= (bits(limit) - 1) / (bits(x) - 1) && power(x, e) <= limit;
}

inline mpz_class floor_root(const mpz_class& n, unsigned long exponent) {
    if (exponent == 1 || n < 2) return n;
    if (exponent >= bits(n)) return 1;
    mpz_class root;
    mpz_root(root.get_mpz_t(), n.get_mpz_t(), exponent);
    return root;
}

// Exact floor log on a known finite exponent interval containing the answer.
inline unsigned floor_log(const mpz_class& n, const mpz_class& p, unsigned hi) {
    unsigned lo = 0;
    while (hi - lo > 1) {
        const unsigned mid = lo + (hi - lo) / 2;
        if (affordable(p, mid, n)) lo = mid;
        else hi = mid;
    }
    return lo;
}

struct LiftWork {
    std::uint64_t roots = 0, payload = 0, arithmetic = 0;
    bool add(const v22cyclosupply::detail::Stage& stage) {
        roots += stage.roots.size();
        payload += stage.roots.size() * bits(stage.modulus);
        // Same payload guard as replay plus an arithmetic work ceiling.
        arithmetic += std::uint64_t(stage.roots.size()) * bits(stage.modulus) * bits(stage.modulus);
        return roots <= 50000 && payload <= 32000000 && arithmetic <= 4000000000ULL;
    }
};

// Visit every affordable exact v_p(a+1) class; do not stop on a failed
// shape-specific minimum, since those minima need not increase monotonically.
template<class Visit>
bool index_classes(std::uint64_t d, const mpz_class& p, unsigned shape,
                   unsigned long amax, unsigned g, Visit visit) {
    mpz_class pv = 1;
    const mpz_class order = integer(d);
    for (unsigned v = 0; v <= g && order * pv <= amax + 1; ++v, pv *= p) {
        const mpz_class a = index_exponent(d, pv, p, shape);
        if (a != 0 && a <= amax && !visit(v, a.get_ui())) return false;
    }
    return true;
}

template<class Excluded, class Stop>
bool internal_rebate(std::uint64_t target, const mpz_class& p, unsigned g,
                     const mpz_class& C, const std::vector<mpz_class>& blocks,
                     const std::vector<std::uint64_t>& orders, Excluded excluded,
                     unsigned w, unsigned f, v22cyclosupply::LiftCache& lifts,
                     Stop stop, mpq_class& rebate) {
    const auto amax = floor_log(C, mpz_class(3), static_cast<unsigned>(bits(C)));
    std::vector<mpz_class> block_roots;
    for (const auto& block : blocks) block_roots.push_back(floor_root(block, 2));
    std::map<mpz_class, mpq_class> by_base;
    std::vector<mpz_class> insertion_order;
    unsigned windows = 0, candidates = 0, hits = 0;
    LiftWork lift_work;
    for (auto d : orders) {
        if (stop()) return false;
        if (!(d % 2)) continue;
        if (!index_classes(d, p, 2, amax, g, [&](unsigned v, unsigned long a) {
            if (stop()) return false;
            if (d == 1) {
                // For v>0 an odd base congruent to 1 mod p is at least 2p+1.
                return !v || !affordable(mpz_class(2 * p + 1), (f - 1) * a, power(p, w * f * v) - 1);
            }
            if (v == g) return true;
            if (d > v22cyclosupply::max_order) return false;
            const mpz_class rcap = floor_root(C, a);
            for (unsigned j = 1; j <= g - v; ++j) {
                if (stop()) return false;
                const auto* stage = lifts.lifted_stage(target, static_cast<unsigned>(d), j, stop);
                if (!stage || !lift_work.add(*stage)) return false;
                const mpz_class step = 2 * stage->modulus;
                std::vector<std::pair<mpz_class, mpz_class>> odd_roots;
                mpz_class low = 0;
                for (const auto& root : stage->roots) {
                    const mpz_class u = mpz_odd_p(root.get_mpz_t()) ? root : mpz_class(root + stage->modulus);
                    const mpz_class first = u >= 3 ? u : mpz_class(u + step);
                    if (low == 0 || first < low) low = first;
                    odd_roots.emplace_back(u, first);
                }
                if (low > rcap) break;  // Further lifts are subsets of this class.
                const mpz_class weight = power(p, w * f * (j + v));
                const mpz_class strict = weight - 1;
                for (unsigned beta : {1, 2}) {
                    const unsigned long E = beta == 1 ? f * a - 1 : (f - 1) * a;
                    if (!affordable(low, E, strict)) continue;
                    const mpz_class h = affordable(rcap, E, strict) ? rcap : floor_root(strict, E);
                    for (std::size_t iz = 0; iz < blocks.size(); ++iz) {
                        if (stop()) return false;
                        const auto& z = blocks[iz];
                        const mpz_class hi = std::min(h, beta == 1 ? z : block_roots[iz]);
                        if (hi < low) continue;
                        const mpz_class hi_power = power(hi, beta);
                        const mpz_class lk = (z + hi_power - 1) / hi_power;
                        for (const auto& [u, first] : odd_roots) {
                            if (first > hi) continue;
                            if (++windows > 25000 || stop()) return false;
                            const mpz_class n = (hi - first) / step + 1;
                            const mpz_class hk = z / power(first, beta);
                            const mpz_class residue = power(u, beta);
                            mpz_class inverse;
                            if (!mpz_invert(inverse.get_mpz_t(), residue.get_mpz_t(), step.get_mpz_t())) return false;
                            const auto k = progression(lk, hk, z * inverse % step, step);
                            const mpz_class count = std::min(n, k.count);
                            if (count > 500 || count > 200000 - candidates) return false;
                            candidates += count.get_ui();
                            const auto record = [&](const mpz_class& r) {
                                if (excluded(r) || (beta == 1 && z % (r * r) == 0)) return true;
                                if (++hits > 512) return false;
                                mpq_class factor(weight, power(r, E));
                                factor.canonicalize();
                                auto [it, fresh] = by_base.try_emplace(r, factor);
                                if (fresh) insertion_order.push_back(r);
                                else if (it->second < factor) it->second = std::move(factor);
                                return true;
                            };
                            const bool direct = n <= k.count;
                            mpz_class test = direct ? first : k.first;
                            for (unsigned long i = count.get_ui(); i; --i, test += step) {
                                if (stop()) return false;
                                if (direct) {
                                    if (z % power(test, beta) == 0 && !record(test)) return false;
                                } else if (z % test == 0) {
                                    const mpz_class q = floor_root(z / test, beta);
                                    if (q >= first && q <= hi && q % step == u && power(q, beta) * test == z &&
                                        !record(q)) return false;
                                }
                            }
                        }
                    }
                }
            }
            return true;
        })) return false;
    }
    rebate = 1;
    for (const auto& base : insertion_order) {
        if (stop()) return false;
        rebate *= by_base.at(base);
        if (bits(rebate.get_num()) + bits(rebate.get_den()) > 262144) return false;
    }
    return true;
}

template<class Stop>
bool excludes_nonlinear(std::uint64_t target, const mpz_class& p, unsigned g, unsigned required,
                        const mpz_class& C, const std::vector<std::uint64_t>& orders,
                        v22cyclosupply::LiftCache& lifts, Stop stop) {
    const auto amax = floor_log(C, mpz_class(5), static_cast<unsigned>(bits(C)));
    LiftWork lift_work;
    for (auto d : orders) {
        if (stop()) return false;
        if (!index_classes(d, p, 4, amax, g, [&](unsigned v, unsigned long a) {
            if (stop() || v >= required) return false;
            if (d == 1) return true;
            if (d > v22cyclosupply::max_order) return false;
            const auto depth = required - v;
            const mpz_class cap = floor_root(C, a);
            for (unsigned j = 1; j <= depth; ++j) {
                if (stop()) return false;
                const auto* stage = lifts.lifted_stage(target, static_cast<unsigned>(d), j, stop);
                if (!stage || !lift_work.add(*stage)) return false;
                if (j != depth) continue;
                const auto& m = stage->modulus;
                const auto inv = mpz_fdiv_ui(m.get_mpz_t(), 4);  // odd residues are self-inverse mod 4
                for (const auto& r : stage->roots) {
                    const auto residue = mpz_fdiv_ui(r.get_mpz_t(), 4);
                    mpz_class first = r + ((5 - residue) * inv % 4) * m;
                    if (first < 5) first += 4 * m;
                    if (first <= cap) return false;
                }
            }
            return true;
        })) return false;
    }
    return true;
}

// Advance within the nonlinear Euler shape while preserving the exact index valuation.
inline unsigned long index_at_least(unsigned long a, unsigned long c, unsigned long n,
                                    const mpz_class& p) {
    if (a >= c) return a;
    const unsigned long period = n * (n % 2 ? 4 : 2);
    a += ((c - a + period - 1) / period) * period;
    // The period changes the multiplier (a+1)/n by 2 or 4, hence a single
    // additional step suffices if the rounded exponent hits a multiple of p.
    return (a + 1) / n % p == 0 ? a + period : a;
}

// Exact nonlinear scaled reserve from LTEReserve.py. A candidate is viable
// unless affordability or a deterministic compositeness witness removes it.
template<class Excluded, class Stop>
bool excludes_scaled_nonlinear(std::uint64_t target, const mpz_class& p, unsigned g, unsigned required,
                               const mpz_class& C, const mpz_class& H, const std::vector<mpz_class>& blocks,
                               const std::vector<std::uint64_t>& orders, Excluded excluded, unsigned f,
                               const mpz_class& numerator, const mpz_class& denominator,
                               const mpz_class& qweight, v22cyclosupply::LiftCache& lifts, Stop stop) {
    const auto amax = floor_log(C, mpz_class(5), static_cast<unsigned>(bits(C)));
    const v22cyclosupply::detail::Stage order_one{p, {mpz_class(1)}};
    unsigned exterior = 0, internal = 0, windows = 0;
    std::size_t fermat_work = 0;
    LiftWork lift_work;
    for (auto d : orders) {
        if (stop()) return false;
        if (!index_classes(d, p, 4, amax, g, [&](unsigned v, unsigned long a) {
            if (stop()) return false;
            if ((d > 1 && v == g) || (d == 1 && v < required)) return true;
            if (d > v22cyclosupply::max_order) return false;
            const mpz_class max_q = floor_root(C, a);
            // index_classes guarantees d*p^v <= amax+1, so this fits natively.
            const mpz_class index_unit = integer(d) * power(p, v);
            const unsigned long n = index_unit.get_ui();
            mpz_class scale = denominator * power(qweight, g - v);
            for (unsigned j = d == 1 ? 0 : 1; j <= (d == 1 ? 0 : g - v); ++j) {
                if (stop()) return false;
                const auto* stage = d == 1 ? &order_one :
                    lifts.lifted_stage(target, static_cast<unsigned>(d), j, stop);
                if (!stage || !lift_work.add(*stage)) return false;
                if (j) scale /= qweight;
                const auto& m = stage->modulus;
                const mpz_class mod = 4 * m;
                const auto inv4 = mpz_fdiv_ui(m.get_mpz_t(), 4);
                std::vector<std::pair<mpz_class, mpz_class>> classes;
                mpz_class low = 0;
                for (const auto& root : stage->roots) {
                    const auto residue = mpz_fdiv_ui(root.get_mpz_t(), 4);
                    const mpz_class r = root + ((5 - residue) * inv4 % 4) * m;
                    const mpz_class first = r >= 5 ? r : mpz_class(r + mod);
                    if (low == 0 || first < low) low = first;
                    classes.emplace_back(r, first);
                }
                if (low > max_q) break;  // Deeper lifts are subsets.
                if (j + v < required) continue;
                const mpz_class budget = numerator / scale;
                if (budget < 1) continue;
                const mpz_class ext = std::min({floor_root(budget, f * a), floor_root(H, a), max_q});
                const mpz_class interior = std::min(floor_root(budget, (f - 1) * a), max_q);
                const mpz_class next_lift = d > 1 ? mpz_class(m * p) : mpz_class(0);
                const auto viable = [&](const mpz_class& q, const mpz_class* block) {
                    if (excluded(q) || v22cyclosupply::small_composite(q)) return false;
                    if (d > 1) {
                        mpz_class value;
                        mpz_powm_ui(value.get_mpz_t(), q.get_mpz_t(), static_cast<unsigned long>(d),
                                    next_lift.get_mpz_t());
                        if (value == 1) return false;  // Its exact supply belongs to a deeper class.
                    }
                    mpz_class paid_cap = H;
                    unsigned long exponent = a, c = 0;
                    if (block) {
                        mpz_class paid;
                        c = mpz_remove(paid.get_mpz_t(), block->get_mpz_t(), q.get_mpz_t());
                        if (!c) return false;
                        paid_cap *= *block / paid;  // mpz_remove returns the cofactor.
                        if (paid_cap > C) paid_cap = C;
                        exponent = index_at_least(a, c, n, p);
                    }
                    if (!affordable(q, exponent, paid_cap) || !affordable(q, f * exponent - c, budget))
                        return false;
                    const auto b = bits(q);
                    if (b > 512 || fermat_work + b * b > 10000000) return true;
                    fermat_work += b * b;
                    const mpz_class two = 2, exponent_fermat = q - 1;
                    mpz_class value;
                    mpz_powm(value.get_mpz_t(), two.get_mpz_t(), exponent_fermat.get_mpz_t(), q.get_mpz_t());
                    return value == 1;
                };
                for (const auto& [r, first] : classes) {
                    if (stop()) return false;
                    if (first <= ext) {
                        const mpz_class count = (ext - first) / mod + 1;
                        if (count > 500 || count > 50000 - exterior) return false;
                        exterior += count.get_ui();
                        mpz_class q = first;
                        for (unsigned long i = count.get_ui(); i; --i, q += mod)
                            if (stop() || viable(q, nullptr)) return false;
                    }
                    if (first > interior) continue;
                    mpz_class inverse;
                    if (!mpz_invert(inverse.get_mpz_t(), r.get_mpz_t(), mod.get_mpz_t())) return false;
                    for (const auto& block : blocks) {
                        if (stop()) return false;
                        const mpz_class hi = std::min(interior, block);
                        if (hi < first) continue;
                        const auto k = progression((block + hi - 1) / hi, block / first, block * inverse % mod, mod);
                        const mpz_class nq = (hi - first) / mod + 1;
                        const mpz_class count = std::min(nq, k.count);
                        if (++windows > 25000 || count > 500 || count > 150000 - internal) return false;
                        internal += count.get_ui();
                        const bool direct = nq <= k.count;
                        mpz_class test = direct ? first : k.first;
                        for (unsigned long i = count.get_ui(); i; --i, test += mod) {
                            if (stop()) return false;
                            // In the complement direction, the interval and inverse
                            // congruence already force first <= q <= hi and q == r mod mod.
                            if (block % test == 0 && viable(direct ? test : mpz_class(block / test), &block))
                                return false;
                        }
                    }
                }
            }
            return true;
        })) return false;
    }
    return !stop();
}

// The Euler base consumes one factor of H (exterior), or exactly one
// factor of its coprime block from D (interior). Unsupported work returns false.
template<class Excluded, class Stop>
bool excludes_linear(const mpz_class& p, unsigned g, const mpz_class& H, const mpz_class& D,
                     const std::vector<mpz_class>& blocks, Excluded excluded, unsigned f,
                     const mpz_class& qweight, mpz_class budget, Stop stop,
                     v22affinedivisor::Work* affine_work = nullptr,
                     const ExteriorReturn* exterior = nullptr) {
    mpz_class m = power(p, g), parity_cap = H, quad = H;
    if (exterior) {
        parity_cap = H / exterior->parity;
        quad = (floor_root(1 + 8 * H * exterior->unit, 2) - 1) / 2;
    }
    unsigned work = 0, exterior_checks = 0;
    std::uint64_t fermat_work = 0;
    for (unsigned remaining = g + 1; remaining && budget > 0; --remaining) {
        if (stop()) return false;
        const mpz_class modulus = 4 * m, residue = 2 * m - 1;
        const mpz_class deep_mod = modulus * p, deep_res = 2 * m * p - 1;
        const mpz_class lo = std::max(mpz_class(5), residue);
        mpz_class first = progression(lo, lo + modulus, residue, modulus).first;
        if (first % deep_mod == deep_res) first += modulus;
        if (first <= parity_cap && affordable(first, f, budget)) {
            if (!exterior) return false;
            // The returned cofactor can pay the same top-ups as the parity
            // completion. Bound them separately; their costs cannot be multiplied.
            mpz_class common;
            mpz_gcd(common.get_mpz_t(), m.get_mpz_t(), exterior->unit.get_mpz_t());
            const mpz_class linear_cap = H / (m / common);
            const mpz_class upper = std::min({parity_cap, linear_cap, quad, floor_root(budget, f)});
            const auto r = progression(lo, upper, residue, modulus);
            if (r.count > 10000 || r.count > 40000 - exterior_checks) return false;
            exterior_checks += r.count.get_ui();
            mpz_class q = r.first;
            for (unsigned long i = r.count.get_ui(); i; --i, q += modulus) {
                if (stop()) return false;
                if (excluded(q) || q % deep_mod == deep_res || D % q == 0 ||
                        v22cyclosupply::small_composite(q)) continue;
                const mpz_class t = (q + 1) / 2;
                mpz_gcd(common.get_mpz_t(), t.get_mpz_t(), exterior->unit.get_mpz_t());
                if (q * (t / common) > H) continue;
                const auto b = bits(q);
                if (b > 2048) return false;
                const mpz_class exponent = q - 1;
                bool composite = false;
                for (const unsigned a : {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31}) {
                    if (a >= q) continue;
                    fermat_work += b * b;
                    if (fermat_work > 160000000 || stop()) return false;
                    mpz_class value, base = a;
                    mpz_powm(value.get_mpz_t(), base.get_mpz_t(), exponent.get_mpz_t(), q.get_mpz_t());
                    if (value != 1) { composite = true; break; }
                }
                if (!composite) return false;
            }
        }
        if (affordable(lo, f - 1, budget)) {
            const mpz_class hi = std::min(D, floor_root(budget, f - 1));
            // (2m-1)^2 = 1 mod 4m.
            for (const auto& block : blocks) {
                if (stop()) return false;
                const mpz_class upper = std::min(hi, block);
                if (upper < lo) continue;
                const auto r = progression(lo, upper, residue, modulus);
                const auto c = progression((block + upper - 1) / upper, block / lo,
                                            block * residue % modulus, modulus);
                const mpz_class count = std::min(r.count, c.count);
                const auto ruled_out = [&](const mpz_class& q, const mpz_class& k) {
                    return k % q == 0 || excluded(q) || v22cyclosupply::small_composite(q);
                };
                if (count > 500 && affine_work) {
                    // scan checks the exact lift itself; the remaining linear
                    // conditions are the same as for direct/complement probes.
                    if (!v22affinedivisor::scan(block, modulus, residue, lo, upper, p, deep_res, *affine_work,
                            [&](const mpz_class& q) { return ruled_out(q, block / q); }, stop)) return false;
                    continue;
                }
                if (count > 500 || count > 150000 - work) return false;
                work += count.get_ui();
                const bool direct = r.count <= c.count;
                mpz_class test = direct ? r.first : c.first;
                for (unsigned long i = count.get_ui(); i; --i, test += modulus) {
                    if (stop()) return false;
                    if (block % test != 0) continue;
                    const mpz_class other = block / test;
                    const auto& q = direct ? test : other;
                    const auto& k = direct ? other : test;
                    if (q % deep_mod != deep_res && !ruled_out(q, k)) return false;
                }
            }
        }
        // floor(floor(N/D)/qweight) = floor(N/(D*qweight)); no huge repeated rational divisions.
        budget /= qweight;
        m /= p;
    }
    return !stop();
}
} // namespace detail

// The caller validates distinct odd MR64 primes and builds the coprime
// partition. Strip full powers from a copy for exterior Euler completion only;
// the valuation census still needs the original paid blocks.
template<class Stop>
bool split_completion(const std::vector<mpz_class>& blocks, const std::vector<std::uint64_t>& factors,
                      unsigned rough, v22rough::Completion& completion, Stop stop, mpz_class& premium) {
    if (rough < 2 || rough > v22rough::max_rough || factors.empty() || factors.size() > max_split_factors ||
        blocks.empty() || stop()) return false;
    auto residual = blocks;
    premium = 1;
    for (const auto q : factors) {
        if (stop()) return false;
        const mpz_class p = detail::integer(q);
        mpz_class* hit = nullptr;
        for (auto& block : residual) {
            if (!mpz_divisible_p(block.get_mpz_t(), p.get_mpz_t())) continue;
            if (hit) return false;
            hit = &block;
        }
        if (!hit) return false;
        if (mpz_remove(hit->get_mpz_t(), hit->get_mpz_t(), p.get_mpz_t()) % 2 != 0) premium *= p;
    }
    for (const auto& block : residual) {
        if (stop()) return false;
        if (mpz_perfect_square_p(block.get_mpz_t())) continue;
        // A 3 mod 4 block requires an odd valuation in that same residue
        // class, which also pays for its nonsquare completion.
        const bool any_prime = mpz_fdiv_ui(block.get_mpz_t(), 4) != 3;
        if (rough > v22pricing::max_rough) {
            const auto low = v22pricing::detail::anonymous_multiplier(block, any_prime, v22pricing::max_rough, stop);
            if (low == 0) return false;
            if (low <= v22pricing::max_rough) { premium *= low; continue; }
        }
        const unsigned cost = completion.multiplier(block, any_prime, rough, stop);
        if (cost == 0) return false;
        premium *= cost;
    }
    return !stop();
}

// Counterpart of LTEReserve.py. The caller authenticates the exact prime target,
// gap and complete coprime partition of D. All caps and interruption fail open.
template<class Excluded, class Stop>
bool rejects_reserve(std::uint64_t target, unsigned g, const mpz_class& C, const mpz_class& H,
                     const mpz_class& D, const std::vector<mpz_class>& blocks,
                     Excluded excluded, std::size_t excluded_count, unsigned w, unsigned f,
                     bool fixed, Mode mode, Stop stop, const ExteriorReturn& exterior = {}) {
    using namespace detail;
    const mpz_class p = integer(target);
    const bool returned = uses_return(mode);
    if (returned && !fixed && (exterior.unit < 1 || exterior.parity < 1)) return false;
    if (target < 3 || target % 2 == 0 || target > v22cyclosupply::max_joint_target ||
        g == 0 || g > v22ltesupply::max_gap || w == 0 || w > v22cyclosupply::max_weight ||
        f < 2 || f > max_scale || H < 1 || H > C || D <= 1 || D > C || bits(C) > max_cap_bits ||
        blocks.empty() || blocks.size() > 128 || excluded_count > v22ltesupply::max_excluded ||
        !excluded(p) || bits(p) * w * f * g > max_price_bits || stop()) return false;
    for (const auto& block : blocks)
        if (block <= 1 || block > C || mpz_even_p(block.get_mpz_t()) || block % p == 0) return false;
    const mpz_class target_mass = power(p, w * g);
    const auto orders = divisors(target - 1);
    v22cyclosupply::LiftCache lifts(4098);  // Replay's exclusive subgroup-generator search ceiling.
    mpq_class R, O, unused_euler;
    if (!internal_rebate(target, p, g, C, blocks, orders, excluded, w, f, lifts, stop, R) ||
        !v22ltesupply::detail::rebates(target, g, C, excluded, w, 1, true, target_mass, C,
                                     lifts, stop, O, unused_euler) || stop()) return false;
    const mpz_class numerator = power(H, f) * power(D, f - 1) * R.get_num() * power(O.get_num(), f);
    const mpz_class denominator = R.get_den() * power(O.get_den(), f);
    const mpz_class budget = numerator / denominator, qweight = power(p, w * f);
    if (budget < 1 || affordable(qweight, g, budget) || stop()) return false;
    if (fixed) return true;
    const unsigned required = g - floor_log(budget, qweight, g);
    const bool nonlinear = mode == Mode::basic ?
        excludes_nonlinear(target, p, g, required, C, orders, lifts, stop) :
        excludes_scaled_nonlinear(target, p, g, required, C, H, blocks, orders, excluded, f,
                                  numerator, denominator, qweight, lifts, stop);
    v22affinedivisor::Work affine_work;
    return nonlinear && excludes_linear(p, g, H, D, blocks, excluded, f, qweight, budget, stop,
                                       (mode == Mode::affine || returned) ? &affine_work : nullptr,
                                       returned ? &exterior : nullptr);
}
} // namespace v22ltereserve
