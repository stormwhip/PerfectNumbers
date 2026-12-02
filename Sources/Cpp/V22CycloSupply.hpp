#pragma once

#include <gmpxx.h>

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <iterator>
#include <map>
#include <numeric>
#include <utility>
#include <vector>

namespace v22cyclosupply {
inline constexpr unsigned max_target = 200000, max_deficit = 256, max_weight = 64;
inline constexpr unsigned max_order = 4096, max_root_steps = 200000;
inline constexpr std::uint64_t max_joint_target = 20'000'000'000ULL;
inline constexpr unsigned max_return_gap = 512;

// Maximum valuation possibly supplied by the exceptional Euler row q^1.
inline unsigned linear_euler_supply(const mpz_class& p, unsigned gap, const mpz_class& exterior,
                                    const std::vector<mpz_class>& blocks) {
    mpz_class modulus;
    mpz_pow_ui(modulus.get_mpz_t(), p.get_mpz_t(), gap);
    for (unsigned j = gap; j > 0; --j) {
        const mpz_class min_q = 2 * modulus - 1;
        if (min_q <= exterior) return j;
        for (const auto& piece : blocks) {
            // If q ≡ -1 (mod p^j), its complementary divisor is congruent
            // to -piece; a zero residue requires the positive modulus.
            mpz_class complement = -piece;
            mpz_mod(complement.get_mpz_t(), complement.get_mpz_t(), modulus.get_mpz_t());
            if (complement == 0) complement = modulus;
            if (min_q * complement <= piece) return j;
        }
        mpz_divexact(modulus.get_mpz_t(), modulus.get_mpz_t(), p.get_mpz_t());
    }
    return 0;
}

inline bool small_composite(const mpz_class& q) {
    constexpr unsigned small[] = {3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43,
                                  47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97};
    return std::any_of(std::begin(small), std::end(small), [&](unsigned f) {
        return q != f && mpz_divisible_ui_p(q.get_mpz_t(), f);
    });
}

namespace detail {
template<class T>
std::vector<T> divisors(T n) {
    std::vector<T> ds;
    for (T d = 1; d <= n / d; ++d) {
        if (n % d == 0) {
            ds.push_back(d);
            if (d != n / d) ds.push_back(n / d);
        }
    }
    std::sort(ds.begin(), ds.end());
    return ds;
}

inline std::uint64_t modular(std::uint64_t a, std::uint64_t e, std::uint64_t p) {
    std::uint64_t result = 1;
    for (; e; e >>= 1) {
        if (e & 1U) result = static_cast<std::uint64_t>(static_cast<__uint128_t>(result) * a % p);
        a = static_cast<std::uint64_t>(static_cast<__uint128_t>(a) * a % p);
    }
    return result;
}

inline mpz_class integer(std::uint64_t n) {
    mpz_class out;
    mpz_import(out.get_mpz_t(), 1, 1, sizeof(n), 0, 0, &n);
    return out;
}

inline mpz_class power(const mpz_class& q, unsigned long a) {
    mpz_class result;
    mpz_pow_ui(result.get_mpz_t(), q.get_mpz_t(), a);
    return result;
}

inline bool affordable(const mpz_class& q, std::uint64_t a, const mpz_class& cap) {
    // Bit-length test avoids forming unbounded powers of large lifted roots.
    const auto unit = mpz_sizeinbase(q.get_mpz_t(), 2) - 1;
    if (unit == 0 || a == 0 || a > (mpz_sizeinbase(cap.get_mpz_t(), 2) - 1) / unit)
        return false;
    return power(q, static_cast<unsigned long>(a)) <= cap;
}

inline bool ramification_possible(std::uint64_t p, const mpz_class& minimum,
                                   const mpz_class& cap, bool fixed) {
    return affordable(integer(2 * p + 1), p - 1, cap) ||
           affordable(minimum, (fixed ? 3 : 2) * p - 1, cap);
}

struct Stage { mpz_class modulus; std::vector<mpz_class> roots; mpz_class least = 0; };
struct Ladder {
    std::uint64_t p;
    unsigned order;
    std::vector<std::uint64_t> inverses;
    std::vector<Stage> stages;
};
} // namespace detail

// Caller authenticates the exact target as prime. The per-solver cache stores
// complete lift stages only, keyed by target and exact order, without seed data.
class LiftCache {
    std::vector<detail::Ladder> ladders_;
    static constexpr std::size_t capacity_ = 8;
    static constexpr std::size_t max_cache_bytes_ = 8 * 1024 * 1024;
    std::size_t next_ = 0, cache_bytes_ = 0;
    std::uint64_t generator_limit_;

    static std::size_t estimate(const detail::Ladder& ladder) {
        std::size_t total = 0;
        for (const auto& stage : ladder.stages)
            total += stage.roots.size() * (sizeof(mpz_class) + (mpz_sizeinbase(stage.modulus.get_mpz_t(), 2) + 7) / 8);
        return total;
    }

    template<class Stop>
    bool add_stage(detail::Ladder& entry, Stop stop) const {
        using namespace detail;
        if (entry.stages.empty()) {
            auto factors = divisors(entry.order);
            factors.erase(std::remove_if(factors.begin(), factors.end(), [](unsigned f) {
                return f < 2 || divisors(f).size() != 2;
            }), factors.end());
            std::uint64_t generator = 0;
            for (std::uint64_t z = 2; z < std::min(entry.p, generator_limit_) && !stop(); ++z) {
                const auto w = modular(z, (entry.p - 1) / entry.order, entry.p);
                if (std::all_of(factors.begin(), factors.end(), [&](unsigned f) {
                        return modular(w, entry.order / f, entry.p) != 1;
                    })) { generator = w; break; }
            }
            if (generator == 0) return false;
            Stage first{integer(entry.p), {}};
            std::vector<std::uint64_t> first_inverses;
            std::uint64_t root = 1;
            for (unsigned k = 0; k < entry.order; ++k) {
                if (std::gcd(k, entry.order) == 1) {
                    first.roots.push_back(integer(root));
                    const auto derivative = static_cast<std::uint64_t>(static_cast<__uint128_t>(entry.order) *
                        modular(root, entry.order - 1, entry.p) % entry.p);
                    if (derivative == 0) return false;
                    first_inverses.push_back(modular(derivative, entry.p - 2, entry.p));
                }
                root = static_cast<std::uint64_t>(static_cast<__uint128_t>(root) * generator % entry.p);
            }
            if (first.roots.empty()) return false;
            entry.inverses = std::move(first_inverses);
            entry.stages.push_back(std::move(first));
            return true;
        }
        const auto& previous = entry.stages.back();
        const mpz_class target = integer(entry.p);
        Stage stage{previous.modulus * target, {}};
        stage.roots.reserve(previous.roots.size());
        for (std::size_t i = 0; i < previous.roots.size(); ++i) {
            if (i % 32 == 0 && stop()) return false;
            const auto& root = previous.roots[i];
            mpz_class offset;
            mpz_powm_ui(offset.get_mpz_t(), root.get_mpz_t(), entry.order, stage.modulus.get_mpz_t());
            --offset;
            if (!mpz_divisible_p(offset.get_mpz_t(), previous.modulus.get_mpz_t())) return false;
            mpz_divexact(offset.get_mpz_t(), offset.get_mpz_t(), previous.modulus.get_mpz_t());
            offset *= integer(entry.inverses[i]);
            offset = -offset;
            mpz_mod(offset.get_mpz_t(), offset.get_mpz_t(), target.get_mpz_t());
            stage.roots.push_back(root + offset * previous.modulus);
        }
        entry.stages.push_back(std::move(stage));
        return true;
    }

    template<class Stop>
    const detail::Stage* stage(std::uint64_t p, unsigned order, unsigned j, Stop stop) {
        auto found = std::find_if(ladders_.begin(), ladders_.end(), [=](const auto& entry) {
            return entry.p == p && entry.order == order;
        });
        if (found == ladders_.end()) {
            detail::Ladder entry{p, order, {}, {}};
            if (ladders_.size() < capacity_) {
                ladders_.push_back(std::move(entry));
                found = ladders_.end() - 1;
            } else {
                found = ladders_.begin() + next_;
                next_ = (next_ + 1) % capacity_;
                cache_bytes_ -= estimate(*found);
                *found = std::move(entry);
            }
        }
        while (found->stages.size() < j) {
            if (stop() || !add_stage(*found, stop)) return nullptr;
            const auto& last = found->stages.back();
            cache_bytes_ += last.roots.size() * (sizeof(mpz_class) + (mpz_sizeinbase(last.modulus.get_mpz_t(), 2) + 7) / 8);
            if (cache_bytes_ > max_cache_bytes_) {
                for (auto& other : ladders_) {
                    if (&other == &*found) continue;
                    cache_bytes_ -= estimate(other);
                    other = {0, 0, {}, {}};
                }
                if (cache_bytes_ > max_cache_bytes_) {
                    // An oversized single ladder is an unsupported search,
                    // not a proof that all of its unchecked branches close.
                    *found = {0, 0, {}, {}};
                    cache_bytes_ = 0;
                    return nullptr;
                }
            }
        }
        return &found->stages[j - 1];
    }

    using Layers = std::vector<std::pair<unsigned, std::vector<detail::Stage>>>;

    template<class Excluded>
    static mpz_class lower_in_class(mpz_class q, const mpz_class& modulus, unsigned shape,
                                    const mpz_class& minimum, Excluded excluded) {
        const unsigned rem = mpz_fdiv_ui(q.get_mpz_t(), shape);
        const unsigned inv = mpz_fdiv_ui(modulus.get_mpz_t(), shape); // odd: self-inverse mod 2 or 4
        q += ((1 + shape - rem) * inv % shape) * modulus;
        const mpz_class step = shape * modulus;
        if (q < minimum) {
            mpz_class n = minimum - q;
            mpz_cdiv_q(n.get_mpz_t(), n.get_mpz_t(), step.get_mpz_t());
            q += n * step;
        }
        for (unsigned i = 0; i < 16 && (excluded(q) || small_composite(q)); ++i) q += step;
        return q;
    }

    static std::uint64_t min_exponent(std::uint64_t order, unsigned shape) {
        if (shape == 2) return order % 2 == 0 ? 0 : order - 1;
        return order % 4 == 0 ? 0 : std::max<std::uint64_t>(5, order * (order % 2 == 0 ? 1U : 2U) - 1);
    }

    template<class Excluded, class Stop>
    bool orders(std::uint64_t p, unsigned gap, const mpz_class& cap, const mpz_class& minimum,
                unsigned shape, Excluded excluded, Stop stop, Layers& result) {
        result.emplace_back(1, std::vector<detail::Stage>{{1, {0}, minimum}});
        unsigned steps = 0;
        for (std::uint64_t d : detail::divisors(p - 1)) {
            if (stop()) return false;
            if (d == 1) continue;
            const auto a = min_exponent(d, shape);
            if (a == 0 || !detail::affordable(minimum, a, cap)) continue;
            if (d > max_order) return false;
            std::vector<detail::Stage> layers;
            for (unsigned j = 1; j <= gap; ++j) {
                const auto* current = stage(p, static_cast<unsigned>(d), j, stop);
                if (!current || current->roots.size() > max_root_steps - steps) return false;
                steps += static_cast<unsigned>(current->roots.size());
                mpz_class least = 0;
                for (const auto& r : current->roots) {
                    if (stop()) return false;
                    auto q = lower_in_class(r, current->modulus, shape, minimum, excluded);
                    if (least == 0 || q < least) least = std::move(q);
                }
                if (!detail::affordable(least, a, cap)) break;
                layers.push_back({current->modulus, current->roots, std::move(least)});
            }
            if (!layers.empty()) result.emplace_back(static_cast<unsigned>(d), std::move(layers));
        }
        return true;
    }

public:
    explicit LiftCache(std::uint64_t generator_limit = 65536) : generator_limit_(generator_limit) {}

    // Borrowed complete lift stage; valid until the next cache access.
    // Used by the independent LTE census with the same exact lift kernel.
    template<class Stop>
    const detail::Stage* lifted_stage(std::uint64_t p, unsigned order, unsigned j, Stop stop) {
        if (p < 3 || order < 2 || order > 8192 ||
            (p - 1) % order != 0 || j == 0 || j > max_return_gap) return nullptr;
        return stage(p, order, j, stop);
    }

    template<class Excluded, class Stop>
    bool rejects_finite(std::uint64_t p, unsigned gap, const mpz_class& cap, Excluded excluded,
                        unsigned credit, unsigned num, unsigned den, bool fixed, Stop stop, bool quota = false) {
        using namespace detail;
        if (p < 3 || p > max_joint_target || gap < 1 || gap > max_return_gap || credit > gap ||
            den < 1 || den > num || num > max_weight || num > 4 * den || cap < 1) return false;
        const mpz_class prime = integer(p);
        if (!excluded(prime)) return false;
        const mpz_class target = power(prime, num * gap), cap_cost = power(cap, den);
        const mpz_class linear = power(prime, (num - den) * credit);
        if (target <= cap_cost * linear) return false;
        mpz_class minimum = 3;
        while (excluded(minimum) || small_composite(minimum)) minimum += 2;
        if (ramification_possible(p, minimum, cap, fixed)) return false;
        mpq_class ordinary = 1, euler(linear);
        std::vector<unsigned long> ordinary_dp(quota ? gap + 1 : 0), euler_options(quota ? gap + 1 : 0);
        const auto ceiling_bits = [](const mpz_class& numerator, const mpz_class& denominator) {
            // All ratios here are >=1, so the bit-length difference is nonnegative.
            const auto k = mpz_sizeinbase(numerator.get_mpz_t(), 2) - mpz_sizeinbase(denominator.get_mpz_t(), 2);
            return static_cast<unsigned long>(k + (numerator > (denominator << k)));
        };
        if (quota && !fixed) for (unsigned j = 1; j <= credit; ++j)
            euler_options[j] = ceiling_bits(power(prime, (num - den) * j), 1);
        for (unsigned shape : {2, 4}) {
            if (shape == 4 && fixed) break;
            const mpz_class low = shape == 2 ? minimum : lower_in_class(1, 1, 4, minimum, excluded);
            Layers layers;
            if (!orders(p, gap, cap, low, shape, excluded, stop, layers)) return false;
            std::map<mpz_class, mpq_class> loss;
            std::map<mpz_class, std::map<unsigned, unsigned long>> quota_loss;
            for (const auto& [d, levels] : layers) {
                if (d == 1) continue;
                const auto exponent = min_exponent(d, shape) * den;
                unsigned j = 0;
                for (const auto& entry : levels) {
                    ++j;
                    if (stop()) return false;
                    const mpz_class price = power(entry.modulus, num);
                    if (power(entry.least, exponent) >= price) continue;
                    if (exponent < num) return false; // Need more than one representative per residue.
                    for (const auto& r : entry.roots) {
                        if (stop()) return false;
                        auto q = lower_in_class(r, entry.modulus, shape, low, excluded);
                        if (q >= entry.modulus || excluded(q) || mpz_perfect_square_p(q.get_mpz_t())) continue;
                        const mpz_class unit = power(q, exponent);
                        if (unit >= price) continue;
                        if (quota) {
                            auto& option = quota_loss[std::move(q)][j];
                            option = std::max(option, ceiling_bits(price, unit));
                            if (quota_loss.size() > 10000) return false;
                        } else {
                            mpq_class rebate(price, unit);
                            rebate.canonicalize();
                            auto [it, inserted] = loss.try_emplace(std::move(q), rebate);
                            if (!inserted && rebate > it->second) it->second = std::move(rebate);
                            if (loss.size() > 10000) return false;
                        }
                    }
                }
            }
            if (quota) {
                unsigned long work = 0;
                for (const auto& [q, options] : quota_loss) {
                    (void)q;
                    if (stop()) return false;
                    if (shape == 2) {
                        // Take at most one row for this base. All choices read
                        // the previous layer, so a base cannot spend quota twice.
                        auto next = ordinary_dp;
                        for (const auto& [j, score] : options) {
                            if (stop()) return false;
                            work += gap + 1 - j;
                            if (work > 2000000) return false;
                            for (unsigned t = j; t <= gap; ++t)
                                next[t] = std::max(next[t], ordinary_dp[t - j] + score);
                        }
                        ordinary_dp = std::move(next);
                    } else {
                        for (const auto& [j, score] : options)
                            euler_options[j] = std::max(euler_options[j], score);
                    }
                }
            }
            for (const auto& [q, rebate] : loss) {
                (void)q;
                if (stop()) return false;
                if (shape == 2) {
                    ordinary *= rebate;
                    if (target * ordinary.get_den() <= cap_cost * linear * ordinary.get_num()) return false;
                } else if (euler < rebate) euler = rebate;
            }
        }
        if (quota) {
            unsigned long worst = 0;
            for (unsigned j = 0; j <= gap; ++j)
                worst = std::max(worst, ordinary_dp[gap - j] + euler_options[j]);
            if (mpz_sizeinbase(cap_cost.get_mpz_t(), 2) + worst > mpz_sizeinbase(target.get_mpz_t(), 2))
                return false;
            return target > (cap_cost << worst);
        }
        return target * ordinary.get_den() * euler.get_den() > cap_cost * ordinary.get_num() * euler.get_num();
    }

    template<class Excluded, class Stop>
    bool rejects_single_return(std::uint64_t p, unsigned gap, const mpz_class& cap, Excluded excluded,
                               unsigned credit, unsigned num, unsigned den, bool fixed, Stop stop) {
        using namespace detail;
        if (p < 3 || p > max_joint_target || gap < 1 || gap > max_return_gap || credit > gap ||
            den < 1 || den > num || num > max_weight || cap < 1) return false;
        const mpz_class prime = integer(p);
        if (!excluded(prime) || power(prime, num * gap - (num - den) * credit) <= power(cap, den)) return false;
        mpz_class min_odd = 3;
        while (excluded(min_odd) || small_composite(min_odd)) min_odd += 2;
        if (ramification_possible(p, min_odd, cap, fixed)) return false;
        for (unsigned shape : {2, 4}) {
            if (shape == 4 && fixed) break;
            const mpz_class minimum = shape == 2 ? min_odd : lower_in_class(1, 1, 4, min_odd, excluded);
            Layers layers;
            if (!orders(p, gap, cap, minimum, shape, excluded, stop, layers)) return false;
            for (const auto& [d, choices] : layers) {
                if (d == 1) continue;
                const auto a = min_exponent(d, shape);
                for (const auto& entry : choices) {
                    if (stop() || power(entry.least, a * den) < power(entry.modulus, num)) return false;
                }
            }
        }
        return true;
    }

    template<class Excluded, class Stop>
    bool rejects_joint(std::uint64_t p, unsigned g, std::uint64_t t, unsigned h,
                       const mpz_class& cap, Excluded excluded, const mpz_class& euler_cap,
                       unsigned num, unsigned den, bool fixed, Stop stop) {
        using namespace detail;
        if (p < 3 || p >= t || t > max_joint_target || g < 1 || h < 1 || g > max_deficit ||
            h > max_deficit || den < 1 || den > num || num > max_weight || cap < 1 || euler_cap < 1) return false;
        const mpz_class zp = integer(p), zt = integer(t);
        if (!excluded(zp) || !excluded(zt) ||
            power(zp, num * g) * power(zt, num * h) <= power(cap, den) * power(euler_cap, num - den)) return false;
        mpz_class min_odd = 3;
        while (excluded(min_odd) || small_composite(min_odd)) min_odd += 2;
        // On LLP64 the exponent need not fit unsigned long. The bit-length
        // screen rejects giant powers before casting to the GMP exponent type.
        if (ramification_possible(p, min_odd, cap, fixed) || ramification_possible(t, min_odd, cap, fixed)) return false;
        std::size_t pairs = 0;
        for (unsigned shape : {2, 4}) {
            if (shape == 4 && fixed) break;
            const mpz_class minimum = shape == 2 ? min_odd : lower_in_class(1, 1, 4, min_odd, excluded);
            Layers A, B;
            if (!orders(p, g, cap, minimum, shape, excluded, stop, A) ||
                !orders(t, h, cap, minimum, shape, excluded, stop, B)) return false;
            for (const auto& [d, left] : A) for (const auto& [e, right] : B) {
                if (stop()) return false;
                if (d == 1 && e == 1) continue;
                const unsigned a = min_exponent(std::lcm(d, e), shape);
                if (a == 0 || !affordable(minimum, a, cap)) continue;
                for (const auto& L : left) for (const auto& R : right) {
                    if (!affordable(std::max(L.least, R.least), a, cap)) continue;
                    const std::size_t n = L.roots.size() * R.roots.size();
                    if (n > 2000000 - pairs) return false;
                    pairs += n;
                    mpz_class inverse = 0;
                    if (R.modulus != 1 && !mpz_invert(inverse.get_mpz_t(), L.modulus.get_mpz_t(), R.modulus.get_mpz_t()))
                        return false;
                    const mpz_class w = L.modulus * R.modulus;
                    mpz_class first = 0;
                    for (const auto& r : L.roots) for (const auto& s : R.roots) {
                        if (stop()) return false;
                        mpz_class offset = (s - r) * inverse;
                        mpz_mod(offset.get_mpz_t(), offset.get_mpz_t(), R.modulus.get_mpz_t());
                        auto candidate = lower_in_class(r + L.modulus * offset, w, shape, minimum, excluded);
                        if (first == 0 || candidate < first) first = std::move(candidate);
                    }
                    if (affordable(first, a, cap) && power(first, a * den) < power(w, num)) return false;
                }
            }
        }
        return true;
    }

    // For fixed Euler, show every ordinary contributor with target valuation
    // j must cost q^a >= p^(num*j/den). Costs sum multiplicatively in N/X.
    // excluded contains exact and banned primes, not nonexact forced primes.
    template<class Excluded, class Stop>
    bool rejects_fixed(unsigned p, unsigned deficit, const mpz_class& cap,
                       Excluded excluded, unsigned num, unsigned den, Stop stop) {
        using namespace detail;
        const mpz_class target(p);
        if (p < 3 || p > max_target || deficit < 1 || deficit > max_deficit || den < 1 ||
            den > num || num > max_weight || cap < 1 || !excluded(target)) return false;
        if (power(target, num * deficit) <= power(cap, den)) return false;
        mpz_class minimum = 3;
        while (excluded(minimum)) minimum += 2;
        // This also excludes the ramified d=1 (and d>1 with p | a+1).
        if (affordable(minimum, p - 1, cap)) return false;
        std::vector<unsigned> orders;
        unsigned steps = 0;
        for (unsigned d : divisors(p - 1)) {
            if (d == 1 || d % 2 == 0) continue;
            if (!affordable(minimum, d - 1, cap)) break;
            if (d > max_order || d * deficit > max_root_steps - steps) return false;
            steps += d * deficit;
            orders.push_back(d);
        }
        for (unsigned d : orders) {
            for (unsigned j = 1; j <= deficit; ++j) {
                if (stop()) return false;
                const auto* level = stage(p, d, j, stop);
                if (!level) return false;
                mpz_class least = 0, raw_least = 0;
                for (std::size_t i = 0; i < level->roots.size(); ++i) {
                    if (i % 32 == 0 && stop()) return false;
                    mpz_class q = level->roots[i];
                    if (q < minimum) {
                        mpz_class n = minimum - q;
                        mpz_cdiv_q(n.get_mpz_t(), n.get_mpz_t(), level->modulus.get_mpz_t());
                        q += n * level->modulus;
                    }
                    if (mpz_even_p(q.get_mpz_t())) q += level->modulus;
                    if (raw_least == 0 || q < raw_least) raw_least = q;
                    for (unsigned skip = 0; skip < 16; ++skip) {
                        if (!excluded(q) && !small_composite(q)) break;
                        q += 2 * level->modulus;
                    }
                    if (least == 0 || q < least) least = std::move(q);
                }
                // The uncapped residue minima are nested under lifting. The
                // refined minima (16 skips) alone need not be monotone.
                if (!affordable(raw_least, d - 1, cap)) break;
                if (!affordable(least, d - 1, cap)) continue;
                if (power(least, (d - 1) * den) < power(level->modulus, num)) return false;
            }
        }
        return true;
    }
};
} // namespace v22cyclosupply
