// V22 exact-exponent search. The emitted tree is not a proof until replayed
// by the independent checker against the original seed.
#include "V22Blocks.hpp"
#include "V22CycloSupply.hpp"
#include "V22Euler.hpp"
#include "V22Forest.hpp"
#include "V22Joint.hpp"
#include "V22Knapsack.hpp"
#include "V22LTEJoint.hpp"
#include "V22LTEReserve.hpp"
#include "V22LTESupply.hpp"
#include "V22Pricing.hpp"
#include "V22ReducedThree.hpp"
#include "V22Supply.hpp"

#include <gmpxx.h>

#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <map>
#include <numeric>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace {
using U64 = std::uint64_t;
using Count = unsigned long; // GMP exponent/valuation type (also on LLP64).
constexpr unsigned MaxDigits = 2400;
constexpr unsigned MaxSeedExponent = 6000;
constexpr unsigned MaxSieve = 200000;
constexpr unsigned MaxDepth = 256;
constexpr U64 MaxNodes = 1000000;

bool canonical_decimal(const std::string& s) {
    return !s.empty() && (s.size() == 1 || s[0] != '0') &&
           s.find_first_not_of("0123456789") == std::string::npos;
}

U64 number(const std::string& s, U64 max, const char* what) {
    if (!canonical_decimal(s)) throw std::runtime_error(std::string("invalid ") + what);
    U64 n = 0;
    for (char ch : s) {
        const auto digit = static_cast<unsigned>(ch - '0');
        if (n > max / 10 || (n == max / 10 && digit > max % 10))
            throw std::runtime_error(std::string(what) + " exceeds supported range");
        n = 10 * n + digit;
    }
    return n;
}

U64 powmod(U64 a, U64 n, U64 m) {
    U64 b = 1;
    while (n) {
        if (n & 1) b = static_cast<__uint128_t>(b) * a % m;
        a = static_cast<__uint128_t>(a) * a % m;
        n >>= 1;
    }
    return b;
}

bool prime64(U64 n) {
    if (n < 2) return false;
    for (U64 p : {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37})
        if (n % p == 0) return n == p;
    U64 d = n - 1;
    unsigned s = 0;
    while (!(d & 1)) { d >>= 1; ++s; }
    // Deterministic Miller–Rabin basis for the entire uint64 range.
    for (U64 a : {2ULL, 325ULL, 9375ULL, 28178ULL, 450775ULL, 9780504ULL, 1795265022ULL}) {
        if (a % n == 0) continue;
        U64 x = powmod(a % n, d, n);
        if (x == 1 || x == n - 1) continue;
        bool passed = false;
        for (unsigned i = 1; i < s; ++i) {
            x = static_cast<__uint128_t>(x) * x % n;
            if (x == n - 1) { passed = true; break; }
        }
        if (!passed) return false;
    }
    return true;
}

constexpr char MaxU64Text[] = "18446744073709551615";
constexpr unsigned MaxPrimeBits = 8192;
constexpr unsigned MaxPrimeText = 2467; // ceil(8192*log10(2))

bool large_decimal(const std::string& s) {
    return s.size() > 20 || (s.size() == 20 && s > MaxU64Text);
}

mpz_class bounded_large(const std::string& s) {
    if (s.size() > MaxPrimeText) throw std::runtime_error("prime candidate exceeds supported range");
    mpz_class p(s);
    if (mpz_sizeinbase(p.get_mpz_t(), 2) > MaxPrimeBits || !mpz_odd_p(p.get_mpz_t()))
        throw std::runtime_error("invalid large odd prime candidate");
    return p;
}

using PrimeCandidates = std::set<mpz_class>;

// This is only a search allowlist. Neither membership nor the engine's
// output implies primality. The external checker must validate the registry.
PrimeCandidates read_prime_candidates(const std::string& path) {
    if (path.empty()) return {};
    std::ifstream in(path);
    if (!in) throw std::runtime_error("cannot open prime candidates");
    PrimeCandidates approved;
    std::string line;
    unsigned rows = 0;
    while (std::getline(in, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (++rows > 2048 || !canonical_decimal(line) || !large_decimal(line) ||
            !approved.insert(bounded_large(line)).second)
            throw std::runtime_error("invalid or duplicate large prime candidate");
    }
    if (in.bad()) throw std::runtime_error("cannot read prime candidates");
    return approved;
}

mpz_class prime_token(const std::string& s, const PrimeCandidates& candidates) {
    if (!canonical_decimal(s)) throw std::runtime_error("invalid prime token");
    if (large_decimal(s)) {
        mpz_class p = bounded_large(s);
        if (!candidates.count(p)) throw std::runtime_error("large prime missing from search allowlist");
        return p;
    }
    const U64 p = number(s, std::numeric_limits<U64>::max(), "prime");
    if (p <= 2 || !prime64(p)) throw std::runtime_error("expected a certified odd prime: " + s);
    return mpz_class(s);
}

bool fits_u64(const mpz_class& n, U64& out) {
    if (n < 0 || mpz_sizeinbase(n.get_mpz_t(), 2) > 64) return false;
    out = 0;
    mpz_export(&out, nullptr, 1, sizeof(out), 0, 0, n.get_mpz_t());
    return true;
}

mpz_class power(const mpz_class& base, Count e) {
    mpz_class out;
    mpz_pow_ui(out.get_mpz_t(), base.get_mpz_t(), e);
    return out;
}

mpz_class sigma(const mpz_class& p, Count e) {
    return (power(p, e + 1) - 1) / (p - 1);
}

bool divides(const mpz_class& p, const mpz_class& n) {
    return mpz_divisible_p(n.get_mpz_t(), p.get_mpz_t()) != 0;
}

Count remove_all(mpz_class& n, const mpz_class& p) {
    return mpz_remove(n.get_mpz_t(), n.get_mpz_t(), p.get_mpz_t());
}

Count floorlog(const mpz_class& n, const mpz_class& base) {
    if (n < base) return 0;
    const Count n_bits = mpz_sizeinbase(n.get_mpz_t(), 2);
    const Count min_base_bits = mpz_sizeinbase(base.get_mpz_t(), 2) - 1;
    Count low = 1, high = (n_bits - 1) / min_base_bits;
    while (low < high) {
        const Count mid = low + (high - low + 1) / 2;
        if (power(base, mid) <= n) low = mid; else high = mid - 1;
    }
    return low;
}

struct State {
    std::map<mpz_class, Count> exact;
    std::set<mpz_class> present, ban;
    bool euler = false;
    mpz_class x = 1, sx = 1;

    void select(const mpz_class& p, Count e) {
        exact.emplace(p, e);
        present.erase(p);
        if (e % 2) euler = true;
        x *= power(p, e);
        sx *= sigma(p, e);
    }
};

struct Seed { State state; mpz_class bound; };

Seed read_seed(std::istream& in, const PrimeCandidates& candidates) {
    std::string line;
    if (!std::getline(in, line)) throw std::runtime_error("empty seed");
    if (!line.empty() && line.back() == '\r') line.pop_back();
    if (line != "V22SEED1") throw std::runtime_error("expected V22SEED1");
    Seed seed;
    unsigned digits = 0, directives = 0;
    while (std::getline(in, line)) {
        if (++directives > 2048 || line.size() > 4096) throw std::runtime_error("seed exceeds resource limit");
        if (!line.empty() && line.back() == '\r') line.pop_back();
        for (unsigned char ch : line)
            if ((ch < 32 && ch != '\t') || ch > 126) throw std::runtime_error("invalid seed character");
        std::istringstream row(line);
        std::string rule, a, b, extra;
        if (!(row >> rule >> a)) throw std::runtime_error("expected a seed directive and argument");
        if (digits == 0 && rule != "bound") throw std::runtime_error("bound must be first");
        if (rule == "bound") {
            if (digits != 0) throw std::runtime_error("duplicate bound");
            digits = static_cast<unsigned>(number(a, MaxDigits, "bound"));
            if (digits == 0) throw std::runtime_error("bound must be positive");
        } else if (rule == "exact") {
            if (!(row >> b)) throw std::runtime_error("expected exact prime and exponent");
            const mpz_class p = prime_token(a, candidates);
            const auto e = static_cast<Count>(number(b, MaxSeedExponent, "exponent"));
            if (e == 0 || seed.state.exact.size() >= 64 || seed.state.exact.count(p) ||
                (e % 2 && (seed.state.euler || e % 4 != 1 || mpz_fdiv_ui(p.get_mpz_t(), 4) != 1)))
                throw std::runtime_error("illegal exact branch: " + a + " " + b);
            // Defer constructing the products until the complete seed is checked.
            seed.state.exact.emplace(p, e);
            if (e % 2) seed.state.euler = true;
        } else if (rule == "present" || rule == "ban") {
            auto& set = rule == "present" ? seed.state.present : seed.state.ban;
            if (!set.insert(prime_token(a, candidates)).second)
                throw std::runtime_error("duplicate " + rule + ": " + a);
        } else {
            throw std::runtime_error("unknown seed directive: " + rule);
        }
        if (row >> extra) throw std::runtime_error("unexpected seed field: " + extra);
    }
    if (in.bad() || digits == 0) throw std::runtime_error("incomplete seed");
    seed.bound = power(mpz_class(10), digits);
    for (const auto& p : seed.state.present)
        if (seed.state.exact.count(p)) throw std::runtime_error("exact prime repeated in present");
    for (const auto& [p, e] : seed.state.exact) {
        seed.state.x *= power(p, e);
        // X alone is already a sufficient size witness; no unneeded products.
        if (seed.state.x > seed.bound) break;
        seed.state.sx *= sigma(p, e);
    }
    return seed;
}

struct JointWitness {
    unsigned b = 0;
    mpz_class target;
    std::uint32_t mu = 0, tau = 0;
    std::int64_t eta = 0;
    bool exact_valuation = false;
};

struct JointCycloWitness {
    U64 p = 0, q = 0;
    unsigned num = 0, den = 0;
};

enum class CycloRule { Return, Rebate, Quota, LTE };

struct CycloReturnWitness {
    U64 p = 0;
    unsigned num = 0, den = 0;
};

const auto& cyclo_weights() {
    static const auto weights = [] {
        std::vector<std::pair<unsigned, unsigned>> ratios{{1, 1}, {2, 1}, {3, 1}};
        for (unsigned den = 2; den <= 16; ++den)
            for (unsigned num = den + 1; num < 3 * den; ++num)
                if (std::gcd(num, den) == 1) ratios.emplace_back(num, den);
        std::sort(ratios.begin(), ratios.end(), [](const auto& a, const auto& b) {
            return a.first * b.second < b.first * a.second;
        });
        return ratios;
    }();
    return weights;
}

struct Config {
    U64 nodes = 10000;
    unsigned depth = 32, trial = 1000, road = 10000, seconds = 0, knapsack = 0, forest = 0, joint = 0, euler = 0;
    unsigned rough_blocks = 0, lte_reserve_split = 0;
    JointWitness joint_witness;
    JointCycloWitness joint_cyclo_witness, joint_lte_witness; // num/den store the two integer weights for LTE
    CycloReturnWitness cyclo_return_witness, cyclo_rebate_witness, cyclo_quota_witness, lte_supply_witness;
    bool baseline = false, price = false, supply = false, adaptive = false, propagate = false, blocks = false;
    bool cyclo_supply = false, joint_cyclo = false, cyclo_return = false, cyclo_rebate = false, cyclo_quota = false;
    struct ReserveWitness {
        U64 p = 0;
        unsigned w = 0, f = 0, rough = 0;
        std::vector<U64> factors;
        v22ltereserve::Mode mode = v22ltereserve::Mode::basic;
    } lte_reserve_witness;
    bool lte_supply = false, joint_lte = false, reduced_three_witness = false;
    unsigned road_reduced_three = 0;
    bool lte_reserve = false, lte_reserve_full = false, lte_reserve_affine = false;
    bool lte_reserve_return = false, lte_reserve_parity = false;
    std::string hints, candidates;
};

// The hint file is untrusted; neither its contents nor its provenance appear
// in the proof. Only a certified prime actually dividing this state's D is used.
std::vector<mpz_class> read_hints(const std::string& path) {
    if (path.empty()) return {};
    std::ifstream in(path);
    if (!in) throw std::runtime_error("cannot open factor hints");
    std::set<mpz_class> accepted;
    std::string line;
    for (unsigned lines = 0; std::getline(in, line);) {
        if (++lines > MaxSieve || line.size() > 4096)
            throw std::runtime_error("factor hints exceed resource limit");
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (!canonical_decimal(line)) throw std::runtime_error("invalid factor hint");
        if (line.size() > 20 || (line.size() == 20 && line > "18446744073709551615")) continue;
        const U64 q = number(line, std::numeric_limits<U64>::max(), "factor hint");
        if (q > 2 && prime64(q)) accepted.emplace(line);
    }
    if (in.bad()) throw std::runtime_error("cannot read factor hints");
    return {accepted.begin(), accepted.end()};
}

std::vector<unsigned> sieve(unsigned limit) {
    std::vector<bool> composite(limit + 1);
    std::vector<unsigned> primes;
    for (unsigned n = 2; n <= limit; ++n) {
        if (composite[n]) continue;
        primes.push_back(n);
        if (n <= limit / n)
            for (unsigned j = n * n; j <= limit; j += n) composite[j] = true;
    }
    return primes;
}

struct Analysis {
    mpz_class d, base, m, residual;
    bool conflict = false;
    std::map<mpz_class, Count> known; // Present primes and all trial primes in D.
};

struct TrialRow {
    mpz_class residual;
    std::map<mpz_class, Count> factors;
};

class TrialCache {
public:
    TrialRow get(const mpz_class& d, const std::vector<unsigned>& primes, unsigned trial) {
        if (const auto found = rows_.find(d); found != rows_.end()) {
            ++hits;
            return found->second;
        }
        ++misses;
        TrialRow row{d, {}};
        for (unsigned p : primes) {
            if (p > trial || row.residual == 1) break;
            if (p == 2 || !mpz_divisible_ui_p(row.residual.get_mpz_t(), p)) continue;
            const mpz_class q(p);
            row.factors.emplace(q, remove_all(row.residual, q));
        }
        // Held per search and tied to its one fixed trial horizon. Limit the
        // retained integers and clear in batches rather than growing forever.
        if (mpz_sizeinbase(d.get_mpz_t(), 2) <= 8192) {
            if (rows_.size() == 256) rows_.clear();
            rows_.emplace(d, row);
        }
        return row;
    }
    U64 hits = 0, misses = 0;
private:
    std::map<mpz_class, TrialRow> rows_;
};

Analysis analyze(const State& st, const std::vector<unsigned>& primes, unsigned trial, TrialCache& cache) {
    Analysis a;
    a.d = st.sx;
    const Count twos = mpz_scan1(a.d.get_mpz_t(), 0);
    a.d >>= twos;
    a.conflict = twos > 1;
    for (const auto& [p, e] : st.exact)
        if (st.ban.count(p) || remove_all(a.d, p) > e) a.conflict = true;
    if (!a.conflict) {
        for (const auto& p : st.ban)
            if (st.present.count(p) || divides(p, a.d)) { a.conflict = true; break; }
    }
    if (a.conflict) return a;
    a.base = st.x * a.d;
    a.m = a.base;
    auto row = cache.get(a.d, primes, trial);
    a.residual = std::move(row.residual);
    a.known = std::move(row.factors);
    for (const auto& p : st.present) {
        const auto it = a.known.find(p);
        if (it != a.known.end()) continue;
        const Count c = remove_all(a.residual, p);
        a.known.emplace(p, c);
        if (c == 0) a.m *= p;
    }
    return a;
}

Count first_even(Count c) { return c <= 2 ? 2 : c + c % 2; }
Count first_euler(Count c) { c = std::max<Count>(1, c); return c + (5 - c % 4) % 4; }
bool euler_prime(const mpz_class& p) { return mpz_fdiv_ui(p.get_mpz_t(), 4) == 1; }

mpq_class abundance(const mpz_class& p, Count e) {
    mpq_class result(sigma(p, e), power(p, e));
    result.canonicalize();
    return result;
}

// At most one chosen prime can take the Euler exponent. Keeping the least
// per-prime relative factor captures the optimum without testing every mix.
struct MinAbundance {
    mpq_class even;
    mpq_class discount = 1;
    bool euler_spent;

    explicit MinAbundance(const State& st) : even(st.sx, st.x), euler_spent(st.euler) {
        even.canonicalize();
    }

    void add(const mpz_class& p, Count c) {
        const Count e = first_even(c);
        const mpq_class ordinary = abundance(p, e);
        even *= ordinary;
        if (!euler_spent && euler_prime(p)) {
            const Count s = first_euler(c);
            if (s < e) {
                const mpq_class relative = abundance(p, s) / ordinary;
                if (relative < discount) discount = relative;
            }
        }
    }

    bool exceeds_two() const { return even * discount > 2; }
};

struct Options {
    mpz_class p;
    Count even = 0, odd = 0, top = 0, count = 0;
};

Options options(const mpz_class& p, Count c, const mpz_class& budget, bool euler) {
    Options o;
    o.p = p;
    o.even = first_even(c);
    o.odd = !euler && euler_prime(p) ? first_euler(c) : 0;
    o.top = c + floorlog(budget, p);
    if (o.top >= o.even) o.count += (o.top - o.even) / 2 + 1;
    if (o.odd && o.top >= o.odd) o.count += (o.top - o.odd) / 4 + 1;
    return o;
}

struct Stats {
    U64 nodes = 0, open = 0, splits = 0, roads = 0, road_leaves = 0;
    U64 conflict = 0, size = 0, over = 0, budget = 0, unresolved = 0;
    U64 price = 0, hint_hits = 0, knapsack = 0, supply = 0, elapsed_open = 0;
    U64 hint_checks = 0, forest = 0, forest_trials = 0, forest_edges = 0;
    U64 adaptive_checks = 0, adaptive_roads = 0;
    U64 minover = 0, ban_abund = 0, propagation_checks = 0;
    U64 cyclo_supply_trials = 0, cyclo_supply = 0, joint_cyclo_trials = 0, joint_cyclo = 0;
    U64 cyclo_return_trials = 0, cyclo_return = 0, cyclo_rebate_trials = 0, cyclo_rebate = 0;
    U64 cyclo_quota_trials = 0, cyclo_quota = 0, lte_supply_trials = 0, lte_supply = 0;
    U64 joint_lte_trials = 0, joint_lte = 0, lte_reserve_trials = 0, lte_reserve = 0;
    U64 blocks_trials = 0, blocks = 0, rough_blocks_trials = 0, rough_blocks = 0;
    U64 joint_trials = 0, joint = 0, joint_exact_trials = 0, joint_exact = 0;
    U64 euler_trials = 0, euler = 0;
    U64 reduced_three_trials = 0, reduced_three = 0, road_reduced_three = 0;
    v22reducedthree::Result reduced_three_result;
    unsigned max_b = 0;
};

class Search {
public:
    Search(const Config& cfg, const mpz_class& bound, const PrimeCandidates& candidates, std::ostream& out)
        : cfg_(cfg), bound_(bound), out_(out),
          primes_(sieve(std::max({cfg.road, cfg.trial, cfg.knapsack, cfg.joint_witness.b, cfg.road_reduced_three}))),
          propagation_primes_(cfg.propagate && !cfg.baseline ? sieve(20000) : std::vector<unsigned>{}),
          hints_(read_hints(cfg.hints)), candidates_(candidates),
          deadline_(Clock::now() + std::chrono::seconds(cfg.seconds)) {}

    Stats stats;
    TrialCache trial_cache;

    // reserved is the number of already promised siblings on the DFS stack.
    // A rule can only be emitted if *all* its children fit (at least as open).
    void visit(const State& st, unsigned depth = 0, U64 reserved = 0) {
        ++stats.nodes;
        if (expired()) { ++stats.elapsed_open; open(true); return; }
        const U64 available = cfg_.nodes - stats.nodes - reserved;
        if (st.x > bound_) { ++stats.size; out_ << "size\n"; return; }
        const Analysis a = analyze(st, primes_, cfg_.trial, trial_cache);
        if (a.conflict) { ++stats.conflict; out_ << "conflict\n"; return; }
        if (a.base > bound_) { ++stats.size; out_ << "size\n"; return; }
        if (st.sx > 2 * st.x) { ++stats.over; out_ << "over\n"; return; }
        if (!cfg_.baseline && cfg_.road_reduced_three && depth == 0 && depth < cfg_.depth && !expired() &&
            v22reducedthree::applicable(bound_, st.euler, st.exact, st.present, st.ban)) {
            const unsigned b = cfg_.road_reduced_three;
            const auto children = road_candidates(st, a, b, available);
            if (children.size() <= available) {
                State absent = st;
                for (const auto q : children) absent.ban.insert(mpz_class(q));
                ++stats.reduced_three_trials;
                stats.reduced_three_result = v22reducedthree::evaluate(bound_, st.x, st.sx, a.d, st.euler,
                    absent.exact, absent.present, absent.ban, [this] { return expired(); });
                if (stats.reduced_three_result.rejects()) {
                    emit_road(st, children, depth, reserved, b, "road-reduced-three", {}, {});
                    return;
                }
            }
            if (expired()) { ++stats.elapsed_open; open(true); return; }
        }
        if (!cfg_.baseline && cfg_.reduced_three_witness && !stats.reduced_three_trials && !expired() &&
            v22reducedthree::applicable(bound_, st.euler, st.exact, st.present, st.ban)) {
            ++stats.reduced_three_trials;
            stats.reduced_three_result = v22reducedthree::evaluate(bound_, st.x, st.sx, a.d, st.euler,
                st.exact, st.present, st.ban, [this] { return expired(); });
            if (stats.reduced_three_result.rejects()) {
                ++stats.reduced_three;
                out_ << "reduced-three\n";
                return;
            }
            if (expired()) { ++stats.elapsed_open; open(true); return; }
        }
        const bool explicit_joint_lte = cfg_.joint_lte_witness.p != 0;
        if (!cfg_.baseline && stats.joint_lte_trials == 0 && !expired() &&
            ((explicit_joint_lte && depth == 0) || (!explicit_joint_lte && cfg_.joint_lte)) &&
            joint_lte(st, a)) return;
        const bool explicit_cyclo = cfg_.joint_cyclo_witness.p != 0;
        if (!cfg_.baseline && stats.joint_cyclo_trials == 0 && !expired() &&
            ((explicit_cyclo && depth == 0) || (!explicit_cyclo && cfg_.joint_cyclo)) &&
            joint_cyclo(st, a)) return;
        const bool explicit_return = cfg_.cyclo_return_witness.p != 0;
        if (!cfg_.baseline && stats.cyclo_return_trials == 0 && !expired() &&
            ((explicit_return && depth == 0) || (!explicit_return && cfg_.cyclo_return)) &&
            cyclo_return(st, a, CycloRule::Return)) return;
        const bool explicit_rebate = cfg_.cyclo_rebate_witness.p != 0;
        if (!cfg_.baseline && stats.cyclo_rebate_trials == 0 && !expired() &&
            ((explicit_rebate && depth == 0) || (!explicit_rebate && cfg_.cyclo_rebate)) &&
            cyclo_return(st, a, CycloRule::Rebate)) return;
        const bool explicit_quota = cfg_.cyclo_quota_witness.p != 0;
        if (!cfg_.baseline && stats.cyclo_quota_trials == 0 && !expired() &&
            ((explicit_quota && depth == 0) || (!explicit_quota && cfg_.cyclo_quota)) &&
            cyclo_return(st, a, CycloRule::Quota)) return;
        const bool explicit_lte = cfg_.lte_supply_witness.p != 0;
        if (!cfg_.baseline && stats.lte_supply_trials == 0 && !expired() &&
            ((explicit_lte && depth == 0) || (!explicit_lte && cfg_.lte_supply)) &&
            cyclo_return(st, a, CycloRule::LTE)) return;
        const bool explicit_reserve = cfg_.lte_reserve_witness.p != 0;
        if (!cfg_.baseline && stats.lte_reserve_trials == 0 && !expired() &&
            ((explicit_reserve && depth == 0) ||
             (!explicit_reserve && (cfg_.lte_reserve || cfg_.lte_reserve_full || cfg_.lte_reserve_affine ||
                                    cfg_.lte_reserve_return || cfg_.lte_reserve_parity || cfg_.lte_reserve_split))) &&
            lte_reserve(st, a)) return;
        if (cfg_.cyclo_supply && !cfg_.baseline && st.euler && !expired() && cyclo_supply(st)) return;

        auto forced = a.known;
        mpz_class residual = a.residual;
        for (const auto& p : hints_) {
            if (p > residual) break;
            ++stats.hint_checks;
            if (!divides(p, residual)) continue;
            forced.emplace(p, remove_all(residual, p));
            ++stats.hint_hits;
        }
        for (const auto& p : candidates_) {
            if (p > residual) break;
            ++stats.hint_checks;
            if (!divides(p, residual)) continue;
            forced.emplace(p, remove_all(residual, p));
            ++stats.hint_hits;
        }
        U64 residual64;
        if (residual > 1 && fits_u64(residual, residual64) && prime64(residual64))
            forced.emplace(std::move(residual), 1);

        // When explicitly enabled, try the finite Euler witness before the
        // stronger forced-size and abundance cuts can mask it in an ablation.
        if (!cfg_.baseline && cfg_.euler && !st.euler && !expired()) {
            ++stats.euler_trials;
            if (v22euler::rejects_all(bound_, st.x, st.sx, a.d, st.euler, st.exact,
                                       st.present, st.ban, cfg_.trial, cfg_.euler)) {
                ++stats.euler;
                out_ << "euler " << cfg_.trial << ' ' << cfg_.euler << '\n';
                return;
            }
        }

        // Size uses every selected forced prime at its cheapest even exponent,
        // then grants the largest possible single Euler discount.
        mpz_class minimum = a.base, discount = 1;
        for (const auto& [p, c] : forced) {
            const Count e = first_even(c);
            minimum *= power(p, e - c);
            if (!st.euler && euler_prime(p) && first_euler(c) < e && p > discount) discount = p;
        }
        if (minimum > bound_ * discount) {
            ++stats.size;
            out_ << "size";
            for (const auto& [p, c] : forced) { (void)c; out_ << ' ' << p; }
            out_ << '\n';
            return;
        }
        if (cfg_.propagate && !cfg_.baseline && !expired() &&
            propagate(st, a, forced, depth, reserved, available)) return;
        const bool high_blocks = cfg_.rough_blocks && stats.rough_blocks_trials == 0;
        if ((cfg_.blocks || high_blocks) && !cfg_.baseline && a.d > 1 && !expired()) {
            ++stats.blocks_trials;
            if (v22blocks::exceeds(bound_, st.x, a.d, st.euler, st.exact, cfg_.trial)) {
                ++stats.blocks;
                out_ << "blocks " << cfg_.trial << '\n';
                return;
            }
            if (high_blocks && !expired()) {
                ++stats.rough_blocks_trials;
                if (v22blocks::rough_exceeds(bound_, st.x, a.d, st.euler, st.exact, cfg_.trial,
                                             cfg_.rough_blocks, rough_completion_, [this] { return expired(); })) {
                    ++stats.rough_blocks;
                    out_ << "rough-blocks " << cfg_.rough_blocks << '\n';
                    return;
                }
            }
        }
        if (!cfg_.baseline && (cfg_.price || cfg_.forest != 0) && !expired()) {
            std::vector<std::pair<mpz_class, unsigned>> fixed;
            for (const auto& [p, e] : st.exact) fixed.emplace_back(p, static_cast<unsigned>(e));
            const std::vector<mpz_class> banned(st.ban.begin(), st.ban.end());
            std::vector<mpz_class> roots;
            // Cap the expensive optional look-ahead and favor greatest forced emitters.
            for (auto i = forced.rbegin(); i != forced.rend() && roots.size() < 8; ++i)
                if (i->second != 0) roots.push_back(i->first);
            std::reverse(roots.begin(), roots.end());
            mpz_class odd_sigma = st.sx;
            odd_sigma >>= mpz_scan1(odd_sigma.get_mpz_t(), 0);
            if (cfg_.price && v22pricing::price(bound_, st.x, odd_sigma, a.d, st.euler,
                                               fixed, banned, roots, cfg_.trial).exceeds_bound()) {
                ++stats.price;
                out_ << "price " << cfg_.trial;
                for (const auto& p : roots) out_ << ' ' << p;
                out_ << '\n';
                return;
            }
            if (cfg_.forest && !expired()) {
                const auto edges = forest_edges(st, a, roots);
                if (!edges.empty() && !expired()) {
                    ++stats.forest_trials;
                    if (v22forest::price(bound_, st.x, odd_sigma, a.d, st.euler,
                                         fixed, banned, roots, edges, cfg_.forest,
                                         cfg_.trial).exceeds_bound()) {
                        ++stats.forest;
                        stats.forest_edges += edges.size();
                        out_ << "forest " << cfg_.forest << ' ' << cfg_.trial << ' ' << roots.size();
                        for (const auto& p : roots) out_ << ' ' << p;
                        for (const auto& [child, parent] : edges) out_ << ' ' << child << ' ' << parent;
                        out_ << '\n';
                        return;
                    }
                }
            }
        }
        if (expired()) { ++stats.elapsed_open; open(true); return; }
        const U64 joint_trials_before = stats.joint_trials + stats.joint_exact_trials;
        if (!cfg_.baseline && cfg_.joint_witness.b && depth == 0 && st.euler) {
            const auto& w = cfg_.joint_witness;
            const U64 limit = depth < cfg_.depth ? available : 0;
            auto candidates = road_candidates(st, a, w.b, limit);
            if (candidates.size() <= limit && try_joint(st, a, w)) {
                emit_road(st, candidates, depth, reserved, w.b,
                          w.exact_valuation ? "joint-exact" : "joint", {}, w);
                return;
            }
        }
        if (depth >= cfg_.depth || available == 0) { open(true); return; }

        Options chosen;
        chosen.count = std::numeric_limits<Count>::max();
        if (!forced.empty()) {
            const mpz_class budget = bound_ / a.base;
            for (const auto& [p, c] : forced) {
                Options o = options(p, c, budget, st.euler);
                if (o.count <= chosen.count) chosen = std::move(o);
            }
        }
        const bool split_fits = chosen.count <= available;
        // This comparison uses only immediate fan-out, never proof validity.
        // For small splits, skip the extra arithmetic; on a tie, preserve the
        // baseline's forced-prime priority.
        constexpr Count adaptive_threshold = 16;
        const bool compare_road = split_fits && cfg_.adaptive && !cfg_.baseline &&
                                  chosen.count >= adaptive_threshold && a.m <= bound_;
        if (split_fits && !compare_road) { emit_split(st, chosen, depth, reserved); return; }
        if (compare_road) ++stats.adaptive_checks;

        unsigned b = 0;
        std::string road_tag = "road";
        mpz_class supply_target;
        if (!cfg_.baseline && a.m <= bound_) {
            const mpq_class known = known_abundance(st, a);
            b = road_bound(st, a, known);
            if (cfg_.knapsack != 0 && b != 3 && !expired()) {
                const unsigned improved = knapsack_bound(st, a, known, b);
                if (improved != 0) { b = improved; road_tag = "knapsack"; }
            }
            if (cfg_.supply && st.euler && b != 3 && !expired()) {
                auto [improved, target] = supply_bound(st, a, b);
                if (improved != 0) { b = improved; road_tag = "supply"; supply_target = std::move(target); }
            }
        }
        if (expired()) { ++stats.elapsed_open; open(true); return; }
        if (b != 0) {
            // If a split fits, only a strictly narrower road wins. Otherwise
            // all the road's mandatory siblings must still fit the node budget.
            const U64 limit = split_fits ? chosen.count - 1 : available;
            const auto candidates = road_candidates(st, a, b, limit);
            if (candidates.size() > limit) {
                if (split_fits) emit_split(st, chosen, depth, reserved);
                else open(true);
                return;
            }
            if (compare_road) ++stats.adaptive_roads;
            emit_road(st, candidates, depth, reserved, b, road_tag, supply_target, {});
            return;
        }
        if (split_fits) { emit_split(st, chosen, depth, reserved); return; }
        if (!cfg_.baseline && cfg_.joint && st.euler && a.m <= bound_ && !expired()) {
            const JointWitness w = discover_joint(st, a, available, joint_trials_before);
            if (w.b) {
                emit_road(st, road_candidates(st, a, w.b, available), depth, reserved,
                          w.b, "joint", {}, w);
                return;
            }
        }
        if (expired()) { ++stats.elapsed_open; open(true); return; }
        open(!forced.empty());
    }

private:
    bool joint_lte(const State& st, const Analysis& a) {
        auto w = cfg_.joint_lte_witness;
        const auto gap = [&](const mpz_class& p, Count e) -> unsigned {
            mpz_class unused = st.sx;
            const Count used = remove_all(unused, p);
            return used < e && e - used <= v22ltejoint::max_gap ? static_cast<unsigned>(e - used) : 0;
        };
        unsigned gaps[2]{};
        if (w.p) {
            unsigned i = 0;
            for (U64 prime : {w.p, w.q}) {
                const auto it = st.exact.find(v22cyclosupply::detail::integer(prime));
                if (it == st.exact.end() || !(gaps[i++] = gap(it->first, it->second))) return false;
            }
        } else {
            // One generic asymmetric pair: prioritize the greatest gap among
            // small exact primes, then the largest other exact prime with gap.
            for (const auto& [p, e] : st.exact) {
                if (p > 200000 || e < 24) continue;
                const unsigned g = gap(p, e);
                if (g >= 24 && g > gaps[0]) { w.p = p.get_ui(); gaps[0] = g; }
            }
            if (!w.p) return false;
            for (auto it = st.exact.rbegin(); it != st.exact.rend(); ++it) {
                U64 candidate;
                if (!fits_u64(it->first, candidate) || candidate <= w.p) continue;
                const unsigned g = gap(it->first, it->second);
                if (g) { w.q = candidate; gaps[1] = g; break; }
            }
            if (!w.q) return false;
            w.num = 8; w.den = 2;
        }
        std::vector<mpz_class> blocks;
        const auto stop = [this] { return expired(); };
        if (!st.euler && !v22blocks::partition(st.x, a.d, st.exact, blocks, stop)) return false;
        const auto excluded = [&](const mpz_class& q) { return st.exact.count(q) || st.ban.count(q); };
        std::size_t count = st.exact.size();
        for (const auto& q : st.ban) if (!st.exact.count(q)) ++count;
        ++stats.joint_lte_trials;
        if (!v22ltejoint::rejects_joint_lte(w.p, gaps[0], w.num, w.q, gaps[1], w.den, bound_ / st.x,
                                            excluded, count, bound_ / a.base, blocks, st.euler, cyclo_cache_, stop))
            return false;
        ++stats.joint_lte;
        out_ << "joint-lte " << w.p << ' ' << w.q << ' ' << w.num << ' ' << w.den << '\n';
        return true;
    }

    bool joint_cyclo(const State& st, const Analysis& a) {
        using v22cyclosupply::detail::integer;
        std::vector<std::pair<U64, unsigned>> targets;
        const auto& witness = cfg_.joint_cyclo_witness;
        const auto deficit = [&](const mpz_class& prime, Count e) -> unsigned {
            mpz_class unused = st.sx;
            const Count used = remove_all(unused, prime);
            return used < e && e - used <= v22cyclosupply::max_deficit ? static_cast<unsigned>(e - used) : 0;
        };
        if (witness.p) {
            for (U64 prime : {witness.p, witness.q}) {
                const mpz_class key = integer(prime);
                const auto it = st.exact.find(key);
                if (it == st.exact.end()) return false;
                const unsigned gap = deficit(it->first, it->second);
                if (gap == 0) return false;
                targets.emplace_back(prime, gap);
            }
        } else {
            for (const auto& [p, e] : st.exact) {
                if (p < 100 || e < 16) continue;
                U64 small;
                if (!fits_u64(p, small) || small > v22cyclosupply::max_joint_target) break;
                const unsigned gap = deficit(p, e);
                if (gap >= 16) targets.emplace_back(small, gap);
            }
            if (targets.size() < 2) return false;
        }
        mpz_class euler_cap = 1;
        if (!st.euler) {
            std::vector<mpz_class> pieces;
            if (!v22blocks::partition(st.x, a.d, st.exact, pieces, [this] { return expired(); })) return false;
            euler_cap = bound_ / a.base;
            for (const auto& block : pieces) if (block > euler_cap) euler_cap = block;
        }
        const auto excluded = [&](const mpz_class& q) { return st.exact.count(q) || st.ban.count(q); };
        const auto [p, g] = targets[targets.size() - 2];
        const auto [q, h] = targets.back();
        const mpz_class cap = bound_ / st.x;
        const mpz_class target = power(integer(p), g) * power(integer(q), h);
        const std::vector<std::pair<unsigned, unsigned>> explicit_weight{{witness.num, witness.den}};
        const auto& weights = witness.p ? explicit_weight : cyclo_weights();
        for (const auto& [num, den] : weights) {
            if (expired()) break;
            if (power(target, num) <= power(cap, den) * power(euler_cap, num - den)) continue;
            // The per-row inequalities only become stricter as the ratio
            // grows; do not repeat the CRT census at higher weights.
            ++stats.joint_cyclo_trials;
            if (!cyclo_cache_.rejects_joint(p, g, q, h, cap, excluded, euler_cap, num, den,
                                            st.euler, [this] { return expired(); })) return false;
            ++stats.joint_cyclo;
            out_ << "joint-cyclo " << p << ' ' << q << ' ' << num << ' ' << den << '\n';
            return true;
        }
        return false;
    }

    bool cyclo_return(const State& st, const Analysis& a, CycloRule rule) {
        using v22cyclosupply::detail::integer;
        const bool quota = rule == CycloRule::Quota, lte = rule == CycloRule::LTE;
        const bool finite = rule == CycloRule::Rebate || quota;
        const auto& witness = lte ? cfg_.lte_supply_witness : quota ? cfg_.cyclo_quota_witness :
                              finite ? cfg_.cyclo_rebate_witness : cfg_.cyclo_return_witness;
        std::vector<std::pair<U64, unsigned>> targets;
        for (auto it = st.exact.rbegin(); it != st.exact.rend(); ++it) {
            const auto& [p, e] = *it;
            U64 small;
            if (!fits_u64(p, small) || small > v22cyclosupply::max_joint_target ||
                (witness.p ? small != witness.p : (lte ? (small > 200000 || e < 24) : (small < 100 || e < 16))))
                continue;
            mpz_class unused = st.sx;
            const Count used = remove_all(unused, p);
            if (used < e && e - used <= v22cyclosupply::max_return_gap &&
                (witness.p || e - used >= (lte ? 24 : 16)))
                targets.emplace_back(small, static_cast<unsigned>(e - used));
        }
        if (targets.empty()) return false;
        std::vector<mpz_class> blocks;
        if (!st.euler && !v22blocks::partition(st.x, a.d, st.exact, blocks, [this] { return expired(); }))
            return false;
        const mpz_class exterior = bound_ / a.base, cap = bound_ / st.x;
        const auto excluded = [&](const mpz_class& q) { return st.exact.count(q) || st.ban.count(q); };
        const std::vector<std::pair<unsigned, unsigned>> explicit_weight{{witness.num, witness.den}};
        static const std::vector<std::pair<unsigned, unsigned>> rebate_weights{{4, 1}, {3, 1}};
        static const std::vector<std::pair<unsigned, unsigned>> lte_weights{{8, 1}};
        const auto& weights = witness.p ? explicit_weight : (lte ? lte_weights : finite ? rebate_weights : cyclo_weights());
        std::size_t excluded_count = st.exact.size();
        if (lte) for (const auto& q : st.ban) if (!st.exact.count(q)) ++excluded_count;
        if (lte && !witness.p) {
            std::stable_sort(targets.begin(), targets.end(), [](const auto& x, const auto& y) { return x.second > y.second; });
        }
        for (const auto& [p, gap] : targets) {
            if (expired()) break;
            const mpz_class prime = integer(p);
            const unsigned credit = st.euler || lte ? 0 : v22cyclosupply::linear_euler_supply(prime, gap, exterior, blocks);
            for (const auto& [num, den] : weights) {
                if (expired()) return false;
                if (power(prime, num * gap - (num - den) * credit) <= power(cap, den)) continue;
                const auto stop = [this] { return expired(); };
                if (lte) {
                    ++stats.lte_supply_trials;
                    if (!v22ltesupply::rejects_lte(p, gap, cap, excluded, excluded_count, exterior, blocks,
                                                   num, den, st.euler, cyclo_cache_, stop)) return false;
                    ++stats.lte_supply;
                } else if (finite) {
                    ++(quota ? stats.cyclo_quota_trials : stats.cyclo_rebate_trials);
                    if (!cyclo_cache_.rejects_finite(p, gap, cap, excluded, credit, num, den, st.euler, stop, quota))
                        return false;
                    ++(quota ? stats.cyclo_quota : stats.cyclo_rebate);
                } else {
                    ++stats.cyclo_return_trials;
                    if (!cyclo_cache_.rejects_single_return(p, gap, cap, excluded, credit, num, den, st.euler, stop))
                        return false;
                    ++stats.cyclo_return;
                }
                out_ << (lte ? "lte-supply " : quota ? "cyclo-quota " : finite ? "cyclo-rebate " : "cyclo-return ")
                     << p << ' ' << num << ' ' << den << '\n';
                return true;
            }
        }
        return false;
    }

    bool discover_reserve_split(const mpz_class& d, std::vector<U64>& factors) const {
        // Discovery and the replayed roughness bound do different jobs:
        // in particular, a named factor can be larger than the proof's R.
        constexpr unsigned discovery_limit = 1'000'000;
        const auto stop = [this] { return expired(); };
        mpz_class residual = d;
        for (const auto& hint : hints_) {  // read_hints already proves MR64 primality
            if (stop()) return false;
            if (hint > residual) break;
            if (!divides(hint, residual)) continue;
            if (factors.size() == v22ltereserve::max_split_factors) return false;
            U64 q;
            if (!fits_u64(hint, q)) return false;
            factors.push_back(q);
            remove_all(residual, hint);  // Prevent duplicate hits in the sweep.
        }
        if (residual > 1 && !v22rough::detail::visit_divisors(residual, true, discovery_limit, stop,
                [&](unsigned p) {
                    if (factors.size() == v22ltereserve::max_split_factors) return false;
                    factors.push_back(p);
                    return true;
                })) return false;
        std::sort(factors.begin(), factors.end());
        return !stop() && !factors.empty();
    }

    bool lte_reserve(const State& st, const Analysis& a) {
        using v22ltereserve::Mode;
        using v22ltereserve::detail::bits;
        auto witness = cfg_.lte_reserve_witness;
        const bool automatic = witness.p == 0;
        const mpz_class cap = bound_ / st.x;
        if (a.d <= 1 || bits(cap) > v22ltereserve::max_cap_bits ||
            (automatic && bits(a.d) <= bits(cap) / 4)) return false;
        if (automatic) {
            witness.w = witness.f = 9;
            // Automatic flags choose the most capable mode without retrying the census.
            witness.rough = cfg_.lte_reserve_split;
            witness.mode = witness.rough ? Mode::split : cfg_.lte_reserve_parity ? Mode::parity :
                           cfg_.lte_reserve_return ? Mode::returned :
                           cfg_.lte_reserve_affine ? Mode::affine :
                           cfg_.lte_reserve_full ? Mode::full : Mode::basic;
        }
        const mpz_class required = automatic ? mpz_class(0) : v22cyclosupply::detail::integer(witness.p);
        unsigned best_gap = 0;
        for (const auto& [p, e] : st.exact) {
            if (expired()) return false;
            if (!automatic && p != required) continue;
            if (p > v22cyclosupply::max_joint_target || e < (automatic ? 24 : 1)) continue;
            U64 target;
            if (!fits_u64(p, target)) continue;
            // Automatic probe is for genuine odd-order ordinary classes, not
            // targets whose multiplicative group has only 2-power order.
            if (automatic && ((target - 1) & (target - 2)) == 0) continue;
            mpz_class unused = st.sx;
            const Count used = remove_all(unused, p);
            if (used >= e || e - used > v22ltesupply::max_gap || e - used <= best_gap) continue;
            const unsigned gap = static_cast<unsigned>(e - used);
            if (bits(p) * witness.w * witness.f * gap > v22ltereserve::max_price_bits) continue;
            if (automatic && (gap < 24 || v22ltereserve::detail::affordable(p, witness.w * gap, cap))) continue;
            // Ascending map order keeps the lower base at equal gap.
            witness.p = target;
            best_gap = gap;
        }
        if (!best_gap) return false;
        const auto excluded = [&](const mpz_class& q) { return st.exact.count(q) || st.ban.count(q); };
        std::size_t count = st.exact.size();
        for (const auto& q : st.ban) if (!st.exact.count(q)) ++count;
        if (count > v22ltesupply::max_excluded) return false;
        ++stats.lte_reserve_trials;  // At most one partition/census per search.
        std::vector<mpz_class> blocks;
        const auto stop = [this] { return expired(); };
        if (!v22blocks::partition(st.x, a.d, st.exact, blocks, stop)) return false;
        v22ltereserve::ExteriorReturn exterior;
        if (!st.euler && v22ltereserve::uses_return(witness.mode)) {
            mpz_class common;
            mpz_gcd(common.get_mpz_t(), st.x.get_mpz_t(), st.sx.get_mpz_t());
            exterior.unit = st.x / common;
            if (witness.mode == Mode::parity) {
                for (const auto& block : blocks) {
                    if (stop()) return false;
                    // For a 3 mod 4 block the least odd-valuation 3 mod 4
                    // prime is at least the least unrestricted one. This
                    // is Verify.py's ordinary-block completion at MAX_CUT.
                    const bool need_3 = mpz_fdiv_ui(block.get_mpz_t(), 4) == 3;
                    exterior.parity *= v22pricing::detail::anonymous_multiplier(block, !need_3, MaxSieve);
                }
            }
        }
        if (automatic && witness.mode == Mode::split && !discover_reserve_split(a.d, witness.factors)) return false;
        // Even with the Euler slot fixed, replay authenticates every named
        // factor and performs split completion before the reserve census.
        if (witness.mode == Mode::split &&
            !v22ltereserve::split_completion(blocks, witness.factors, witness.rough, rough_completion_, stop,
                                            exterior.parity)) return false;
        if (!v22ltereserve::rejects_reserve(witness.p, best_gap, cap, bound_ / a.base, a.d, blocks,
                                          excluded, count, witness.w, witness.f, st.euler, witness.mode, stop,
                                          exterior)) return false;
        ++stats.lte_reserve;
        out_ << (witness.mode == Mode::split ? "lte-reserve-split " :
                 witness.mode == Mode::parity ? "lte-reserve-parity " :
                 witness.mode == Mode::returned ? "lte-reserve-return " :
                 witness.mode == Mode::affine ? "lte-reserve-affine " :
                 witness.mode == Mode::full ? "lte-reserve-full " : "lte-reserve ")
             << witness.p << ' ' << witness.w << ' ' << witness.f;
        if (witness.mode == Mode::split) {
            out_ << ' ' << witness.rough << ' ' << witness.factors.size();
            for (const auto q : witness.factors) out_ << ' ' << q;
        }
        out_ << '\n';
        return true;
    }

    bool cyclo_supply(const State& st) {
        const auto excluded = [&](const mpz_class& q) { return st.exact.count(q) || st.ban.count(q); };
        const mpz_class cap = bound_ / st.x;
        unsigned probes = 0;
        for (auto it = st.exact.rbegin(); it != st.exact.rend(); ++it) {
            const auto& [p, e] = *it;
            if (p < 100 || probes == 2 || expired()) break;
            if (p > v22cyclosupply::max_target || e < 16) continue;
            mpz_class unused = st.sx;
            const Count used = remove_all(unused, p);
            if (used >= e || e - used < 16 || e - used > v22cyclosupply::max_deficit) continue;
            constexpr std::array<std::pair<unsigned, unsigned>, 2> weights{{{39, 20}, {19, 10}}};
            for (const auto& [num, den] : weights) {
                if (probes == 2 || expired()) break;
                ++probes;
                ++stats.cyclo_supply_trials;
                if (cyclo_cache_.rejects_fixed(static_cast<unsigned>(p.get_ui()), static_cast<unsigned>(e - used),
                                               cap, excluded, num, den, [this] { return expired(); })) {
                    ++stats.cyclo_supply;
                    out_ << "cyclo-supply " << p << ' ' << num << ' ' << den << '\n';
                    return true;
                }
            }
        }
        return false;
    }

    static bool outside(const State& st, const Analysis& a, unsigned q) {
        const mpz_class p(q);
        return q > 2 && !st.exact.count(p) && !st.present.count(p) && !st.ban.count(p) && !divides(p, a.d);
    }

    std::vector<unsigned> road_candidates(const State& st, const Analysis& a,
                                          unsigned b, U64 limit) const {
        std::vector<unsigned> candidates;
        for (unsigned q : primes_) {
            if (q >= b) break;
            if (outside(st, a, q)) {
                candidates.push_back(q);
                if (candidates.size() > limit) break;
            }
        }
        return candidates;
    }

    void emit_road(const State& st, const std::vector<unsigned>& candidates, unsigned depth, U64 reserved,
                   unsigned b, const std::string& tag, const mpz_class& supply_target,
                   const JointWitness& witness) {
        if (tag == "knapsack") ++stats.knapsack;
        else if (tag == "supply") ++stats.supply;
        else if (tag == "joint") ++stats.joint;
        else if (tag == "joint-exact") ++stats.joint_exact;
        else if (tag == "road-reduced-three") ++stats.road_reduced_three;
        else ++stats.roads;
        if (candidates.empty()) ++stats.road_leaves;
        stats.max_b = std::max(stats.max_b, b);
        out_ << tag << ' ' << b;
        if (tag != "road-reduced-three") out_ << ' ' << cfg_.trial;
        if (tag == "knapsack") out_ << ' ' << cfg_.knapsack;
        if (tag == "supply") out_ << ' ' << supply_target;
        if (tag == "joint" || tag == "joint-exact")
            out_ << ' ' << cfg_.joint << ' ' << witness.target << ' ' << witness.mu
                 << ' ' << witness.eta << ' ' << witness.tau;
        out_ << '\n';
        State prefix = st;
        U64 left = candidates.size();
        for (unsigned q : candidates) {
            const mpz_class p(q);
            prefix.present.insert(p);
            visit(prefix, depth + 1, reserved + --left);
            prefix.present.erase(p);
            prefix.ban.insert(p);
        }
    }

    bool try_joint(const State& st, const Analysis& a, const JointWitness& w) {
        if (expired()) return false;
        if (w.exact_valuation) {
            ++stats.joint_exact_trials;
            return v22joint::evaluate_exact(bound_, st.x, st.sx, a.d, st.exact, st.present, st.ban,
                                            cfg_.trial, w.b, cfg_.joint, w.target, w.mu, w.eta,
                                            w.tau).forces_road();
        }
        if (stats.joint_trials + stats.joint_exact_trials >= 24) return false;
        ++stats.joint_trials;
        return v22joint::evaluate(bound_, st.x, st.sx, a.d, st.exact, st.present, st.ban,
                                  cfg_.trial, w.b, cfg_.joint, w.target, w.mu, static_cast<U64>(w.eta),
                                  w.tau).forces_road();
    }

    JointWitness discover_joint(const State& st, const Analysis& a, U64 available, U64 trials_before) {
        if (stats.joint_trials + stats.joint_exact_trials >= 24) return {};
        std::vector<mpz_class> targets;
        for (const auto& [p, e] : st.exact) {
            const mpz_class pm1 = p - 1;
            if (mpz_popcount(pm1.get_mpz_t()) != 1) continue;
            mpz_class used = st.sx;
            const Count c = remove_all(used, p);
            if (c < e && e - c <= v22joint::max_gap) targets.push_back(p);
        }
        if (targets.empty()) return {};
        // Test the no-child threshold and one narrow first-present partition.
        // Avoid spending the whole budget on a single unsuccessful node.
        unsigned narrow = 3, count = 0;
        const U64 width = std::min<U64>(4, available);
        const unsigned max_b = std::min({cfg_.joint, cfg_.road, 97U});
        for (unsigned q : primes_) {
            if (q >= max_b) break;
            if (!outside(st, a, q)) continue;
            if (count == width) break;
            ++count;
            narrow = q + 1;
        }
        // A small deterministic lattice, not an LP optimizer. A bad witness
        // simply leaves the exact node open; it cannot remove a branch.
        constexpr std::array<std::uint32_t, 4> masses{838860, 419430, 1677721, 3355443};
        constexpr std::array<std::int64_t, 2> rewards{10'000'000'000LL, 25'000'000'000LL};
        const U64 stop = std::min<U64>(24, trials_before + 8);
        for (std::size_t i = 0; i < 16 && stats.joint_trials + stats.joint_exact_trials < stop && !expired(); ++i) {
            const auto mass = masses[(i / 2) % masses.size()];
            const auto reward = rewards[(i / 4) % rewards.size()];
            const unsigned b = i % 2 ? narrow : 3;
            if (b == 3 && narrow == 3 && i % 2) continue;
            JointWitness w{b, targets[(i / 2) % targets.size()], mass, mass, reward};
            if (try_joint(st, a, w)) return w;
        }
        return {};
    }

    bool propagate(const State& st, const Analysis& a, const std::map<mpz_class, Count>& forced,
                   unsigned depth, U64 reserved, U64 available) {
        constexpr std::size_t selected_limit = 24;
        constexpr unsigned candidate_limit = 16;
        std::vector<mpz_class> selected;
        MinAbundance minimum(st);
        for (const auto& [p, c] : forced) {
            if (selected.size() == selected_limit || expired()) break;
            selected.push_back(p);
            minimum.add(p, c);
            if (minimum.exceeds_two()) {
                ++stats.minover;
                out_ << "minover";
                for (const auto& q : selected) out_ << ' ' << q;
                out_ << '\n';
                return true;
            }
        }
        if (depth >= cfg_.depth || available == 0) return false;
        unsigned checked = 0;
        for (unsigned q : propagation_primes_) {
            if (q == 2) continue;
            if (checked >= candidate_limit || expired()) break;
            const mpz_class p(q);
            if (st.exact.count(p) || st.present.count(p) || st.ban.count(p) || divides(p, a.d)) continue;
            ++checked;
            ++stats.propagation_checks;
            MinAbundance conditional = minimum;
            conditional.add(p, 0);
            if (!conditional.exceeds_two()) continue;
            ++stats.ban_abund;
            out_ << "ban-abund " << p;
            for (const auto& r : selected) out_ << ' ' << r;
            out_ << '\n';
            State next = st;
            next.ban.insert(p);
            visit(next, depth + 1, reserved);
            return true;
        }
        return false;
    }

    void emit_split(const State& st, const Options& chosen, unsigned depth, U64 reserved) {
        ++stats.splits;
        out_ << "split " << chosen.p << '\n';
        Count left = chosen.count;
        Count even = chosen.even, odd = chosen.odd;
        while (left) {
            const bool use_odd = odd && odd <= chosen.top && (even > chosen.top || odd < even);
            const Count e = use_odd ? odd : even;
            if (use_odd) odd += 4; else even += 2;
            State next = st;
            next.select(chosen.p, e);
            visit(next, depth + 1, reserved + --left);
        }
    }

    using Clock = std::chrono::steady_clock;

    bool expired() const { return cfg_.seconds != 0 && Clock::now() >= deadline_; }

    void open(bool budget) {
        ++stats.open;
        if (budget) ++stats.budget; else ++stats.unresolved;
        out_ << "open\n";
    }

    using Edge = std::pair<mpz_class, mpz_class>;

    std::vector<Edge> forest_edges(const State& st, const Analysis& a,
                                  const std::vector<mpz_class>& roots) const {
        // Heuristic edges affect only which forest is proposed. Replay prices
        // every retained exponent and uses a conservative tail, not these samples.
        constexpr std::size_t edge_limit = 32;
        std::vector<Edge> edges;
        std::set<mpz_class> used;
        std::size_t probes = 0;
        const auto append = [&](const mpz_class& q, const mpz_class& p) {
            if (q > 2 && !st.ban.count(q) && !st.present.count(q) &&
                !divides(q, a.base) && used.insert(q).second)
                edges.emplace_back(q, p);
        };
        for (const auto& p : roots) {
            if (edges.size() >= edge_limit || expired()) break;
            mpz_class unused = a.d;
            const Count c = remove_all(unused, p);
            const auto sample = [&](Count start, Count stride) {
                for (unsigned i = 0; i < std::min(cfg_.forest, 6U) && edges.size() < edge_limit && !expired(); ++i) {
                    const Count e = start + stride * i;
                    if (a.base * power(p, e - c) > bound_) break;
                    mpz_class s = sigma(p, e);
                    s >>= mpz_scan1(s.get_mpz_t(), 0);
                    for (unsigned q : primes_) {
                        if (q == 2) continue;
                        if (q > std::min(cfg_.trial, 257U) || edges.size() >= edge_limit) break;
                        if (mpz_divisible_ui_p(s.get_mpz_t(), q)) append(mpz_class(q), p);
                    }
                    // Bounded look-ahead; a large hint file cannot multiply
                    // node work by the entire number of sampled exponent rows.
                    for (const auto& q : hints_) {
                        if (q > s || edges.size() >= edge_limit || probes >= 4096) break;
                        ++probes;
                        if (divides(q, s)) append(q, p);
                    }
                    for (const auto& q : candidates_) {
                        if (q > s || edges.size() >= edge_limit || probes >= 4096) break;
                        ++probes;
                        if (divides(q, s)) append(q, p);
                    }
                    U64 q;
                    if (edges.size() < edge_limit && fits_u64(s, q) && prime64(q)) append(s, p);
                }
            };
            sample(first_even(c), 2);
            if (!st.euler && euler_prime(p)) sample(first_euler(c), 4);
        }
        std::sort(edges.begin(), edges.end());
        return edges;
    }

    mpq_class known_abundance(const State& st, const Analysis& a) const {
        mpq_class known(st.sx, st.x);
        known.canonicalize();
        for (const auto& [p, c] : a.known) { (void)c; known *= mpq_class(p, p - 1); }
        const mpz_class rough(cfg_.trial + 1);
        const Count k = floorlog(a.residual, rough);
        known *= mpq_class(power(rough, k), power(rough - 1, k));
        return known;
    }

    unsigned road_bound(const State& st, const Analysis& a, const mpq_class& known) const {
        if (known >= 2) return 0;
        const mpz_class budget = bound_ / a.m;
        const auto closes = [&](unsigned b) {
            const mpz_class p(b);
            const Count m = floorlog(budget, p);
            const Count count = st.euler ? m / 2 : (m + 1) / 2;
            return known.get_num() * power(p, count) <
                   2 * known.get_den() * power(p - 1, count);
        };
        unsigned low = 3, high = cfg_.road;
        if (!closes(high)) return 0;
        while (low < high) {
            const unsigned mid = low + (high - low) / 2;
            if (closes(mid)) high = mid; else low = mid + 1;
        }
        return low;
    }

    unsigned knapsack_bound(const State& st, const Analysis& a, const mpq_class& known,
                            unsigned basic_b) const {
        if (known >= 2) return 0;
        unsigned low = 3, high = std::min(cfg_.road, cfg_.knapsack);
        if (basic_b) high = std::min(high, basic_b - 1);
        std::vector<std::uint32_t> excluded;
        for (unsigned q : primes_) {
            if (q == 2) continue;
            if (q > cfg_.knapsack) break;
            const mpz_class p(q);
            if (st.exact.count(p) || st.present.count(p) || st.ban.count(p) || divides(p, a.d))
                excluded.push_back(q);
        }
        const auto closes = [&](unsigned b) {
            return v22::knapsack::strict_upper_below_two(bound_, a.m, known, st.euler, b,
                                                         cfg_.knapsack, excluded);
        };
        if (high < low || !closes(high)) return 0;
        while (low < high && !expired()) {
            const unsigned mid = low + (high - low) / 2;
            if (closes(mid)) high = mid; else low = mid + 1;
        }
        return high;
    }

    std::pair<unsigned, mpz_class> supply_bound(const State& st, const Analysis& a,
                                                unsigned current_b) const {
        unsigned low = 3, high = current_b ? current_b - 1 : cfg_.road;
        if (high < low) return {};
        mpz_class odd_sigma = st.sx;
        odd_sigma >>= mpz_scan1(odd_sigma.get_mpz_t(), 0);
        const auto eval = [&](unsigned b, const mpz_class& target) {
            return v22supply::evaluate(bound_, st.x, odd_sigma, a.d, st.exact, st.present,
                                       st.ban, cfg_.trial, b, target);
        };
        const auto candidate = eval(high, mpz_class(0));
        if (!candidate.forces_road()) return {};
        // Keep the first explicitly validated target throughout the search.
        while (low < high && !expired()) {
            const unsigned mid = low + (high - low) / 2;
            if (eval(mid, candidate.target).forces_road()) high = mid; else low = mid + 1;
        }
        return {high, candidate.target};
    }

    Config cfg_;
    const mpz_class& bound_;
    std::ostream& out_;
    std::vector<unsigned> primes_;
    std::vector<unsigned> propagation_primes_;
    std::vector<mpz_class> hints_;
    v22rough::Completion rough_completion_;
    v22cyclosupply::LiftCache cyclo_cache_;
    const PrimeCandidates& candidates_;
    Clock::time_point deadline_;
};
} // namespace

int main(int argc, char** argv) {
    try {
        if (argc < 3) throw std::runtime_error(
            "usage: ProofTreeV22 seed.txt cert.txt [--baseline] [--adaptive] [--propagate] [--blocks] [--cyclo-supply] [--joint-cyclo] "
            "[--joint-cyclo-witness P Q NUM DEN] [--cyclo-return] [--cyclo-return-witness P NUM DEN] [--cyclo-rebate] [--cyclo-rebate-witness P NUM DEN] [--cyclo-quota] [--cyclo-quota-witness P NUM DEN] [--lte-supply] [--lte-supply-witness P NUM DEN] [--lte-reserve] [--lte-reserve-witness P W F] "
            "[--lte-reserve-full] [--lte-reserve-full-witness P W F] [--lte-reserve-affine] [--lte-reserve-affine-witness P W F] "
            "[--lte-reserve-return] [--lte-reserve-return-witness P W F] [--lte-reserve-parity] [--lte-reserve-parity-witness P W F] "
            "[--lte-reserve-split R] [--lte-reserve-split-witness P W F R COUNT primes...] "
            "[--joint-lte] [--joint-lte-witness P Q WP WQ] [--rough-blocks R] [--price] [--supply] [--euler T] [--nodes N] "
            "[--depth N] [--seconds N] [--trial R] [--road R] [--knapsack T] [--forest HEAD] "
            "[--joint T [--joint-witness B P MU ETA TAU | --joint-exact-witness B P MU SIGNED_ETA TAU]] "
            "[--reduced-three-witness] [--road-reduced-three B] [--factor-cache PATH] [--prime-candidates PATH]");
        Config cfg;
        std::string joint_target;
        for (int i = 3; i < argc; ++i) {
            const std::string opt = argv[i];
            if (opt == "--baseline") { cfg.baseline = true; continue; }
            if (opt == "--adaptive") { cfg.adaptive = true; continue; }
            if (opt == "--propagate") { cfg.propagate = true; continue; }
            if (opt == "--blocks") { cfg.blocks = true; continue; }
            if (opt == "--cyclo-supply") { cfg.cyclo_supply = true; continue; }
            if (opt == "--joint-cyclo") { cfg.joint_cyclo = true; continue; }
            if (opt == "--cyclo-return") { cfg.cyclo_return = true; continue; }
            if (opt == "--cyclo-rebate") { cfg.cyclo_rebate = true; continue; }
            if (opt == "--cyclo-quota") { cfg.cyclo_quota = true; continue; }
            if (opt == "--lte-supply") { cfg.lte_supply = true; continue; }
            if (opt == "--reduced-three-witness" || opt == "--reduced-three") {
                cfg.reduced_three_witness = true;
                continue;
            }
            if (opt == "--cyclo-return-witness" || opt == "--cyclo-rebate-witness" ||
                opt == "--cyclo-quota-witness" || opt == "--lte-supply-witness") {
                const bool lte = opt == "--lte-supply-witness", quota = opt == "--cyclo-quota-witness";
                const bool finite = quota || opt == "--cyclo-rebate-witness";
                auto& w = lte ? cfg.lte_supply_witness : quota ? cfg.cyclo_quota_witness :
                          finite ? cfg.cyclo_rebate_witness : cfg.cyclo_return_witness;
                if (argc - i <= 3 || w.p != 0) throw std::runtime_error("missing or duplicate " + opt + " fields");
                w.p = number(argv[++i], v22cyclosupply::max_joint_target, "cyclotomic witness target");
                w.num = number(argv[++i], v22cyclosupply::max_weight, "cyclotomic witness numerator");
                w.den = number(argv[++i], w.num, "cyclotomic witness denominator");
                if (w.p < 3 || w.den == 0 || !prime64(w.p) || (finite && w.num > 4 * w.den))
                    throw std::runtime_error("invalid " + opt + " fields");
                continue;
            }
            if (opt == "--lte-reserve") { cfg.lte_reserve = true; continue; }
            if (opt == "--lte-reserve-full") { cfg.lte_reserve_full = true; continue; }
            if (opt == "--lte-reserve-affine") { cfg.lte_reserve_affine = true; continue; }
            if (opt == "--lte-reserve-return") { cfg.lte_reserve_return = true; continue; }
            if (opt == "--lte-reserve-parity") { cfg.lte_reserve_parity = true; continue; }
            if (opt == "--lte-reserve-witness" || opt == "--lte-reserve-full-witness" ||
                opt == "--lte-reserve-affine-witness" || opt == "--lte-reserve-return-witness" ||
                opt == "--lte-reserve-parity-witness" || opt == "--lte-reserve-split-witness") {
                using v22ltereserve::Mode;
                const bool split = opt == "--lte-reserve-split-witness";
                auto& w = cfg.lte_reserve_witness;
                if (argc - i <= (split ? 5 : 3) || w.p != 0)
                    throw std::runtime_error("missing or duplicate lte-reserve witness fields");
                w.mode = split ? Mode::split : opt == "--lte-reserve-parity-witness" ? Mode::parity :
                         opt == "--lte-reserve-return-witness" ? Mode::returned :
                         opt == "--lte-reserve-affine-witness" ? Mode::affine :
                         opt == "--lte-reserve-full-witness" ? Mode::full : Mode::basic;
                w.p = number(argv[++i], v22cyclosupply::max_joint_target, "lte-reserve target");
                w.w = number(argv[++i], v22cyclosupply::max_weight, "lte-reserve weight");
                w.f = number(argv[++i], v22ltereserve::max_scale, "lte-reserve scale");
                if (w.p < 3 || !prime64(w.p) || w.w == 0 || w.f < 2)
                    throw std::runtime_error("invalid lte-reserve witness fields");
                if (split) {
                    w.rough = number(argv[++i], v22rough::max_rough, "lte-reserve-split horizon");
                    const int count = number(argv[++i], v22ltereserve::max_split_factors, "lte-reserve-split factor count");
                    if (w.rough < 2 || count == 0 || argc - i <= count)
                        throw std::runtime_error("invalid lte-reserve-split horizon or factor count");
                    std::set<U64> seen;
                    for (int j = 0; j < count; ++j) {
                        const U64 q = number(argv[++i], std::numeric_limits<U64>::max(), "lte-reserve-split factor");
                        if (q < 3 || !prime64(q) || !seen.insert(q).second)
                            throw std::runtime_error("lte-reserve-split: expected distinct proved odd primes");
                        w.factors.push_back(q);
                    }
                }
                continue;
            }
            if (opt == "--joint-lte") { cfg.joint_lte = true; continue; }
            if (opt == "--joint-lte-witness") {
                auto& w = cfg.joint_lte_witness;
                if (argc - i <= 4 || w.p != 0) throw std::runtime_error("missing or duplicate joint-lte witness fields");
                w.p = number(argv[++i], std::numeric_limits<U64>::max(), "joint-lte target p");
                w.q = number(argv[++i], std::numeric_limits<U64>::max(), "joint-lte target q");
                w.num = number(argv[++i], v22ltejoint::max_weight, "joint-lte p price");
                w.den = number(argv[++i], v22ltejoint::max_weight, "joint-lte q price");
                if (w.p < 3 || w.q < 3 || w.p == w.q || !prime64(w.p) || !prime64(w.q) || !w.num || !w.den)
                    throw std::runtime_error("invalid joint-lte witness fields");
                continue;
            }
            if (opt == "--joint-cyclo-witness") {
                auto& w = cfg.joint_cyclo_witness;
                if (argc - i <= 4 || w.p != 0) throw std::runtime_error("missing or duplicate joint-cyclo witness fields");
                w.p = number(argv[++i], v22cyclosupply::max_joint_target, "joint-cyclo target p");
                w.q = number(argv[++i], v22cyclosupply::max_joint_target, "joint-cyclo target q");
                w.num = number(argv[++i], v22cyclosupply::max_weight, "joint-cyclo numerator");
                w.den = number(argv[++i], w.num, "joint-cyclo denominator");
                if (w.p < 3 || w.p >= w.q || w.den == 0 || !prime64(w.p) || !prime64(w.q))
                    throw std::runtime_error("invalid joint-cyclo witness range or target");
                continue;
            }
            if (opt == "--price") { cfg.price = true; continue; }
            if (opt == "--supply") { cfg.supply = true; continue; }
            if (opt == "--joint-witness" || opt == "--joint-exact-witness") {
                if (argc - i <= 5 || !joint_target.empty())
                    throw std::runtime_error("missing or duplicate joint witness fields");
                auto& w = cfg.joint_witness;
                w.exact_valuation = opt == "--joint-exact-witness";
                w.b = number(argv[++i], MaxSieve, "joint threshold");
                joint_target = argv[++i];
                w.mu = number(argv[++i], std::numeric_limits<std::uint32_t>::max(), "joint mu");
                const std::string raw_eta = argv[++i];
                const bool negative = w.exact_valuation && !raw_eta.empty() && raw_eta[0] == '-';
                const auto magnitude = static_cast<std::int64_t>(number(
                    negative ? raw_eta.substr(1) : raw_eta, v22joint::max_eta, "joint eta"));
                w.eta = negative ? -magnitude : magnitude;
                w.tau = number(argv[++i], w.mu, "joint tau");
                if (w.b < 3 || w.mu == 0 || w.eta == 0 || joint_target.empty())
                    throw std::runtime_error("invalid joint witness range");
                continue;
            }
            if (++i == argc) throw std::runtime_error("missing value for " + opt);
            if (opt == "--nodes") cfg.nodes = number(argv[i], MaxNodes, "nodes");
            else if (opt == "--depth") cfg.depth = number(argv[i], MaxDepth, "depth");
            else if (opt == "--trial") cfg.trial = number(argv[i], MaxSieve, "trial limit");
            else if (opt == "--road") cfg.road = number(argv[i], MaxSieve, "road limit");
            else if (opt == "--seconds") cfg.seconds = number(argv[i], 86400, "seconds");
            else if (opt == "--knapsack") cfg.knapsack = number(argv[i], MaxSieve, "knapsack limit");
            else if (opt == "--joint") cfg.joint = number(argv[i], MaxSieve, "joint limit");
            else if (opt == "--road-reduced-three") {
                cfg.road_reduced_three = number(argv[i], 20001, "reduced road cutoff");
                if (cfg.road_reduced_three < 4) throw std::runtime_error("invalid reduced road cutoff");
            }
            else if (opt == "--euler") cfg.euler = number(argv[i], MaxSieve, "Euler limit");
            else if (opt == "--lte-reserve-split") {
                cfg.lte_reserve_split = number(argv[i], v22rough::max_rough, "lte-reserve-split horizon");
                if (cfg.lte_reserve_split < 2) throw std::runtime_error("invalid lte-reserve-split horizon");
            }
            else if (opt == "--rough-blocks") {
                cfg.rough_blocks = number(argv[i], v22rough::max_rough, "high rough block limit");
                if (cfg.rough_blocks <= v22pricing::max_rough)
                    throw std::runtime_error("rough-blocks limit must exceed 200000");
            }
            else if (opt == "--forest") cfg.forest = number(argv[i], v22forest::max_head, "forest head");
            else if (opt == "--hints" || opt == "--factor-cache") cfg.hints = argv[i];
            else if (opt == "--prime-candidates") cfg.candidates = argv[i];
            else throw std::runtime_error("unknown option: " + opt);
        }
        if (cfg.nodes == 0 || cfg.trial < 2 || cfg.road < 3 || (cfg.knapsack != 0 && cfg.knapsack < 3) ||
            (cfg.joint != 0 && cfg.joint < 3) || cfg.joint_witness.b > cfg.joint ||
            (cfg.euler != 0 && cfg.euler < 5))
            throw std::runtime_error("invalid resource limit");
        std::ifstream in(argv[1]);
        if (!in) throw std::runtime_error("cannot open seed");
        const PrimeCandidates candidates = read_prime_candidates(cfg.candidates);
        if (!joint_target.empty()) cfg.joint_witness.target = prime_token(joint_target, candidates);
        const Seed seed = read_seed(in, candidates);
        in.close();
        if (std::filesystem::exists(argv[2]) && std::filesystem::equivalent(argv[1], argv[2]))
            throw std::runtime_error("seed and certificate paths must differ");
        std::ofstream out(argv[2]);
        if (!out) throw std::runtime_error("cannot open certificate output");
        out << "V22CERT1\n";
        Search search(cfg, seed.bound, candidates, out);
        search.visit(seed.state);
        out.close();
        if (!out) throw std::runtime_error("cannot finish certificate output");
        const auto& s = search.stats;
        std::cout << "V22_RESULT status=" << (s.open ? "OPEN" : "CLOSED_UNVERIFIED")
                  << " nodes=" << s.nodes << " open=" << s.open << " splits=" << s.splits
                  << " roads=" << s.roads << " road_leaves=" << s.road_leaves << " max_b=" << s.max_b
                  << " conflict=" << s.conflict << " size=" << s.size << " over=" << s.over
                  << " price=" << s.price << " knapsack=" << s.knapsack
                  << " supply=" << s.supply << " forest=" << s.forest
                  << " forest_trials=" << s.forest_trials << " forest_edges=" << s.forest_edges
                  << " adaptive_checks=" << s.adaptive_checks << " adaptive_roads=" << s.adaptive_roads
                  << " minover=" << s.minover << " ban_abund=" << s.ban_abund
                  << " propagation_checks=" << s.propagation_checks
                  << " cyclo_supply_trials=" << s.cyclo_supply_trials << " cyclo_supply=" << s.cyclo_supply
                  << " joint_cyclo_trials=" << s.joint_cyclo_trials << " joint_cyclo=" << s.joint_cyclo
                  << " cyclo_return_trials=" << s.cyclo_return_trials << " cyclo_return=" << s.cyclo_return
                  << " cyclo_rebate_trials=" << s.cyclo_rebate_trials << " cyclo_rebate=" << s.cyclo_rebate
                  << " cyclo_quota_trials=" << s.cyclo_quota_trials << " cyclo_quota=" << s.cyclo_quota
                  << " lte_supply_trials=" << s.lte_supply_trials << " lte_supply=" << s.lte_supply
                  << " lte_reserve_trials=" << s.lte_reserve_trials << " lte_reserve=" << s.lte_reserve
                  << " joint_lte_trials=" << s.joint_lte_trials << " joint_lte=" << s.joint_lte
                  << " blocks_trials=" << s.blocks_trials << " blocks=" << s.blocks
                  << " rough_blocks_trials=" << s.rough_blocks_trials << " rough_blocks=" << s.rough_blocks
                  << " joint_trials=" << s.joint_trials << " joint=" << s.joint
                  << " joint_exact_trials=" << s.joint_exact_trials << " joint_exact=" << s.joint_exact
                  << " euler_trials=" << s.euler_trials << " euler=" << s.euler
                  << " hint_checks=" << s.hint_checks << " hint_hits=" << s.hint_hits
                  << " trial_cache_hits=" << search.trial_cache.hits << " trial_cache_misses=" << search.trial_cache.misses
                  << " budget=" << s.budget << " elapsed_open=" << s.elapsed_open
                  << " unresolved=" << s.unresolved;
        if (cfg.reduced_three_witness || cfg.road_reduced_three) {
            std::cout << " reduced_three_trials=" << s.reduced_three_trials << " reduced_three=" << s.reduced_three
                      << " road_reduced_three=" << s.road_reduced_three;
            if (s.reduced_three_result.valid) std::cout << " reduced_three_margin=" << s.reduced_three_result.margin;
        }
        std::cout << '\n';
        return s.open ? 3 : 0;
    } catch (const std::exception& error) {
        std::cerr << "V22_ERROR " << error.what() << '\n';
        return 2;
    }
}
