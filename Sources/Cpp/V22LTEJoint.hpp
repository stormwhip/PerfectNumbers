#pragma once

#include "V22LTESupply.hpp"

#include <algorithm>
#include <cstdint>
#include <map>
#include <numeric>
#include <utility>
#include <vector>

namespace v22ltejoint {
inline constexpr unsigned max_gap = 512;
inline constexpr unsigned max_weight = 64;
inline constexpr unsigned max_order = 8192;
inline constexpr std::uint64_t max_ladder_payload_bits = 32000000;
inline constexpr std::uint64_t max_table_payload_bits = 16ULL * 1024 * 1024;
inline constexpr unsigned max_table_keys = 10000;
inline constexpr unsigned max_fermat_bits = 512;
inline constexpr std::uint64_t max_fermat_work = 10000000;

namespace detail {
using v22ltesupply::detail::cost;
using v22ltesupply::detail::integer;
using v22ltesupply::detail::power;
using v22ltesupply::detail::progression;
using v22cyclosupply::small_composite;

// nullptr means that target contributes zero and imposes no index valuation.
inline mpz_class index(unsigned shape, unsigned d, const mpz_class& p, const mpz_class* pv,
                       const mpz_class& q, const mpz_class* qv) {
    mpz_class n(d);
    const auto merge = [&](const mpz_class& t, const mpz_class* tv) {
        if (!tv) return true;
        const mpz_class beyond = t * *tv;
        if (mpz_divisible_p(n.get_mpz_t(), beyond.get_mpz_t())) return false;
        mpz_lcm(n.get_mpz_t(), n.get_mpz_t(), tv->get_mpz_t());
        return true;
    };
    if (!merge(p, pv) || !merge(q, qv)) return 0;
    unsigned k, step, minimum;
    if (shape == 2) {
        if (mpz_even_p(n.get_mpz_t())) return 0;
        k = 1; step = 2; minimum = 3;
    } else {
        const unsigned residue = mpz_fdiv_ui(n.get_mpz_t(), 4);
        if (residue == 0) return 0;
        k = residue == 2 ? 1 : 2; step = residue == 2 ? 2 : 4; minimum = 6;
    }
    while (n * k < minimum) k += step;
    for (unsigned tries = 0; tries < 3; ++tries, k += step)
        if ((!pv || mpz_class(k) % p != 0) && (!qv || mpz_class(k) % q != 0))
            return n * k - 1;
    return 0;
}

inline unsigned index_limit(const mpz_class& cap) {
    unsigned lo = 0, hi = static_cast<unsigned>(mpz_sizeinbase(cap.get_mpz_t(), 2)) + 1;
    while (hi - lo > 1) {
        const unsigned mid = (lo + hi) / 2;
        if (power(mpz_class(3), mid) <= cap) lo = mid; else hi = mid;
    }
    return lo + 1;
}

template<class Excluded>
mpz_class first_base(const mpz_class& r, const mpz_class& m, unsigned shape, Excluded excluded) {
    mpz_class q = v22ltesupply::detail::first_base(r, m, shape);
    for (unsigned i = 0; i < 16 && (excluded(q) || small_composite(q)); ++i) q += shape * m;
    return q;
}

struct Layer { unsigned supply; mpz_class modulus; std::vector<mpz_class> roots; mpz_class least; };
struct Class {
    unsigned order;
    mpz_class pv; // 0 = absent valuation, not v=0
    std::vector<Layer> layers;
};

template<class Excluded, class Stop>
bool options(std::uint64_t target, unsigned gap, unsigned shape, unsigned limit,
             const mpz_class& cap, Excluded excluded, v22cyclosupply::LiftCache& lifts,
             Stop stop, std::vector<Class>& result) {
    const mpz_class p = integer(target), dummy = 3;
    result.push_back({1, 0, {{0, 1, {0}, 3}}});
    std::size_t work = 0;
    std::uint64_t payload = 0;
    for (unsigned d = 1; d <= limit; ++d) {
        if ((target - 1) % d != 0) continue;
        mpz_class pv = 1;
        for (unsigned v = 0; v <= gap && d * pv <= limit; ++v, pv *= p) {
            if (stop()) return false;
            if ((d == 1 && v == 0) || (d > 1 && v == gap)) continue;
            const mpz_class a = index(shape, d, p, &pv, dummy, nullptr);
            if (a == 0 || a >= limit) continue;
            const unsigned depth = gap - v;
            if (d > 1 && (d * depth > 100000 ||
                1ULL * d * mpz_sizeinbase(p.get_mpz_t(), 2) * depth * (depth + 1) / 2 > 32000000)) return false;
            Class option{d, pv, {}};
            const std::vector<mpz_class> one{1};
            for (unsigned j = d == 1 ? 0 : 1; j <= (d == 1 ? 0 : depth); ++j) {
                if (stop()) return false;
                const auto* stage = j ? lifts.lifted_stage(target, d, j, stop) : nullptr;
                if (j && !stage) return false;
                const auto& roots = j ? stage->roots : one;
                const auto& m = j ? stage->modulus : p;
                work += roots.size();
                if (work > 100000) return false;
                mpz_class least = 0;
                for (const auto& r : roots) {
                    if (stop()) return false;
                    auto base = first_base(r, m, shape, excluded);
                    if (least == 0 || base < least) least = std::move(base);
                }
                if (cost(least, a, cap) == 0) break;
                payload += 1ULL * (roots.size() + 1) * mpz_sizeinbase(m.get_mpz_t(), 2) +
                           mpz_sizeinbase(least.get_mpz_t(), 2);
                if (payload > max_ladder_payload_bits) return false;
                option.layers.push_back({v + j, m, roots, std::move(least)});
            }
            if (!option.layers.empty()) result.push_back(std::move(option));
        }
    }
    return true;
}

template<class Excluded, class Stop>
bool linear_possible(const mpz_class& p, const mpz_class& q, unsigned g, unsigned h,
                     const mpz_class& cap, const mpz_class& exterior, const std::vector<mpz_class>& blocks,
                     Excluded excluded, const std::vector<mpz_class>& wp, const std::vector<mpz_class>& wq,
                     const mpz_class& vn, const mpz_class& vd, Stop stop) {
    std::vector<mpz_class> qp{1};
    for (unsigned j = 1; j <= h; ++j) qp.push_back(qp.back() * q);
    mpz_class pp = power(p, g), max_base = exterior;
    for (const auto& b : blocks) if (b > max_base) max_base = b;
    unsigned work = 0;
    for (unsigned k = g + 1; k > 0; --k, pp /= p) {
        if (stop()) return true;
        const mpz_class scale = wp[k - 1] * vd;
        unsigned lo = 0;
        if (wq[1] > q) {
            const auto enough = [&](unsigned j) { return vn * (2 * pp * qp[j] - 1) <= scale * wq[j]; };
            if (!enough(h)) continue;
            unsigned hi = h;
            while (lo < hi) {
                const unsigned mid = (lo + hi) / 2;
                if (enough(mid)) hi = mid; else lo = mid + 1;
            }
        }
        for (unsigned j = lo; j <= h; ++j) {
            if (stop()) return true;
            const mpz_class m = pp * qp[j], r = 2 * m - 1;
            const mpz_class minimum = std::max(mpz_class(5), r);
            if (minimum > max_base) break;
            if (++work > 50000) return true;
            mpz_class hi = scale * wq[j] / vn;
            if (hi > cap) hi = cap;
            if (minimum > hi) continue;
            if (minimum <= exterior) return true;
            const mpz_class modulus = 4 * m, pnext = pp * p, qnext = qp[j] * q;
            for (const auto& block : blocks) {
                if (stop()) return true;
                if (minimum > block) continue;
                if (++work > 50000) return true;
                const mpz_class left = (block + hi - 1) / hi, right = block / minimum;
                const auto candidates = progression(left, right, block * r, modulus);
                if (candidates.count > 64) return true;
                for (mpz_class c = candidates.first; c <= right; c += modulus) {
                    if (!mpz_divisible_p(block.get_mpz_t(), c.get_mpz_t())) continue;
                    const mpz_class base = block / c;
                    if (!excluded(base) && !small_composite(base) &&
                        (base + 1) % pnext != 0 && (base + 1) % qnext != 0) return true;
                }
            }
        }
    }
    return false;
}
} // namespace detail

template<class Excluded, class Stop>
bool rejects_joint_lte(std::uint64_t p, unsigned g, unsigned wp, std::uint64_t q, unsigned h, unsigned wq,
                       const mpz_class& cap, Excluded excluded, std::size_t excluded_count,
                       const mpz_class& exterior, const std::vector<mpz_class>& blocks, bool fixed,
                       v22cyclosupply::LiftCache& lifts, Stop stop) {
    using namespace detail;
    if (p < 3 || q < 3 || p == q || p % 2 == 0 || q % 2 == 0 || g < 1 || h < 1 ||
        g > max_gap || h > max_gap || wp < 1 || wq < 1 || wp > max_weight || wq > max_weight ||
        cap < 1 || mpz_sizeinbase(cap.get_mpz_t(), 2) > 12000 || excluded_count > 1024 ||
        exterior < 0 || exterior > cap || blocks.size() > 128) return false;
    const mpz_class zp = integer(p), zq = integer(q);
    if (!excluded(zp) || !excluded(zq) || mpz_sizeinbase(zp.get_mpz_t(), 2) * g * wp +
        mpz_sizeinbase(zq.get_mpz_t(), 2) * h * wq > 131072) return false;
    for (const auto& b : blocks) if (b < 1 || b > cap) return false;
    const unsigned limit = index_limit(cap);
    if (limit > max_order) return false;
    std::vector<mpz_class> Wp{1}, Wq{1};
    const mpz_class PS = power(zp, wp), QS = power(zq, wq);
    for (unsigned i = 0; i < g; ++i) Wp.push_back(Wp.back() * PS);
    for (unsigned i = 0; i < h; ++i) Wq.push_back(Wq.back() * QS);
    const mpz_class target = Wp.back() * Wq.back();
    if (target <= cap) return false;
    std::map<mpz_class, mpq_class> by_base;
    std::vector<mpz_class> base_order;
    std::map<mpz_class, bool> fermat;
    mpq_class euler = 1;
    unsigned class_work = 0, pair_work = 0, row_work = 0;
    std::uint64_t table_payload = 0, fermat_work = 0;
    const auto fraction_bits = [](const mpq_class& fraction) {
        return mpz_sizeinbase(fraction.get_num_mpz_t(), 2) + mpz_sizeinbase(fraction.get_den_mpz_t(), 2);
    };
    for (unsigned shape : {2, 4}) {
        if (shape == 4 && fixed) break;
        std::vector<Class> left, right;
        if (!options(p, g, shape, limit, cap, excluded, lifts, stop, left) ||
            !options(q, h, shape, limit, cap, excluded, lifts, stop, right)) return false;
        for (const auto& L : left) for (const auto& R : right) {
            if (stop()) return false;
            if (L.pv == 0 && R.pv == 0) continue;
            if (++class_work > 8192) return false;
            const mpz_class a = index(shape, std::lcm(L.order, R.order), zp, L.pv == 0 ? nullptr : &L.pv,
                                      zq, R.pv == 0 ? nullptr : &R.pv);
            if (a == 0 || a >= limit) continue;
            for (const auto& x : L.layers) {
                if (cost(x.least, a, cap) == 0) break;
                for (const auto& y : R.layers) {
                    if (++pair_work > 400000 || stop()) return false;
                    const mpz_class lower = cost(std::max(x.least, y.least), a, cap);
                    if (lower == 0) break;
                    const mpz_class price = Wp[x.supply] * Wq[y.supply];
                    if (lower >= price) continue;
                    const std::size_t pairs = x.roots.size() * y.roots.size();
                    if (pairs > 400000 - pair_work) return false;
                    pair_work += static_cast<unsigned>(pairs);
                    mpz_class inv = 0;
                    if (y.modulus != 1 && !mpz_invert(inv.get_mpz_t(), x.modulus.get_mpz_t(), y.modulus.get_mpz_t()))
                        return false;
                    const mpz_class m = x.modulus * y.modulus, step = shape * m;
                    for (const auto& u : x.roots) for (const auto& v : y.roots) {
                        mpz_class offset = (v - u) * inv;
                        mpz_mod(offset.get_mpz_t(), offset.get_mpz_t(), y.modulus.get_mpz_t());
                        for (mpz_class base = first_base(u + x.modulus * offset, m, shape, excluded);; base += step) {
                            if (++row_work > 100000 || stop()) return false;
                            const mpz_class c = cost(base, a, cap);
                            if (c == 0 || c >= price) break;
                            if (shape == 4) {
                                mpq_class rebate(price, c); rebate.canonicalize();
                                if (rebate > euler) euler = std::move(rebate);
                                break;
                            }
                            if (excluded(base) || small_composite(base)) continue;
                            const auto bits = mpz_sizeinbase(base.get_mpz_t(), 2);
                            auto [it, fresh] = fermat.try_emplace(base, false);
                            if (fresh) {
                                if (bits > max_fermat_bits || fermat.size() > max_table_keys) return false;
                                fermat_work += bits * bits;
                                table_payload += bits;
                                if (fermat_work > max_fermat_work || table_payload > max_table_payload_bits) return false;
                                const mpz_class two(2), exp = base - 1;
                                mpz_class r;
                                mpz_powm(r.get_mpz_t(), two.get_mpz_t(), exp.get_mpz_t(), base.get_mpz_t());
                                it->second = r == 1;
                            }
                            if (!it->second) continue;
                            mpq_class rebate(price, c); rebate.canonicalize();
                            auto [hit, inserted] = by_base.try_emplace(base, rebate);
                            if (inserted) {
                                base_order.push_back(base);
                                table_payload += 2 * bits + fraction_bits(rebate);
                            } else if (hit->second < rebate) {
                                table_payload -= fraction_bits(hit->second);
                                table_payload += fraction_bits(rebate);
                                hit->second = std::move(rebate);
                            }
                            if (table_payload > max_table_payload_bits) return false;
                        }
                    }
                }
            }
        }
    }
    mpq_class ordinary = 1;
    for (const auto& base : base_order) {
        if (stop()) return false;
        ordinary *= by_base.at(base);
        if (mpz_sizeinbase(ordinary.get_num_mpz_t(), 2) > 262144 ||
            mpz_sizeinbase(ordinary.get_den_mpz_t(), 2) > 262144) return false;
    }
    const mpz_class vn = target * ordinary.get_den(), vd = cap * ordinary.get_num();
    if (vn * euler.get_den() <= vd * euler.get_num()) return false;
    return fixed || !linear_possible(zp, zq, g, h, cap, exterior, blocks, excluded, Wp, Wq, vn, vd, stop);
}
} // namespace v22ltejoint
