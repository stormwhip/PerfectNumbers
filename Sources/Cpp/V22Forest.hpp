#pragma once

#include "V22Pricing.hpp"

#include <cstddef>
#include <map>

namespace v22forest {

inline constexpr unsigned max_head = 32;
inline constexpr std::size_t max_nodes = 64;

namespace detail {

using v22pricing::detail::divisible;
using v22pricing::detail::multiply;
using v22pricing::detail::strip_support;

struct Modes {
    mpz_class zero;
    mpz_class one;
};

inline void relax(mpz_class& result, const mpz_class& candidate) {
    if (candidate < result) result = candidate;
}

inline void join(Modes& left, const Modes& right, const mpz_class& missing) {
    mpz_class one = multiply(left.one, right.zero, missing);
    relax(one, multiply(left.zero, right.one, missing));
    left.zero = multiply(left.zero, right.zero, missing);
    left.one = std::move(one);
}

struct Node {
    const mpz_class* p;
    std::size_t parent;
    std::vector<std::size_t> children;
    mp_bitcnt_t paid_valuation = 0;
    mpz_class paid_power = 1;
    bool self_can_euler = false;
    bool proper_descendant_can_euler = false;
    std::map<mp_bitcnt_t, Modes> memo;

    Node(const mpz_class& prime, std::size_t owner)
        : p(&prime), parent(owner) {}
};

struct Solver {
    std::vector<Node>& nodes;
    const std::vector<mpz_class>& banned;
    const std::vector<mpz_class>& fixed_overflow;
    const mpz_class& support;
    const mpz_class& missing;
    const unsigned head;

    bool allowed(const mpz_class& sigma) const {
        for (const auto& q : banned) if (divisible(sigma, q)) return false;
        for (const auto& overflow : fixed_overflow) if (divisible(sigma, overflow)) return false;
        return true;
    }

    void rows(Modes& best, Node& node, mp_bitcnt_t minimum, unsigned residue, unsigned step) {
        const mpz_class& p = *node.p;
        const unsigned offset = (residue + step - minimum % step) % step;
        mp_bitcnt_t extra = minimum - node.paid_valuation;
        mpz_class bare = 1;
        // The offset is separate so adding it cannot overflow mp_bitcnt_t.
        for (; extra != 0 && bare < missing; --extra) bare = multiply(bare, p, missing);
        for (unsigned i = 0; i < offset && bare < missing; ++i) bare = multiply(bare, p, missing);
        mpz_class stride = 1;
        for (unsigned i = 0; i < step && stride < missing; ++i) stride = multiply(stride, p, missing);
        const bool self_euler = residue == 1;
        const mpz_class denominator = p - 1;
        unsigned seen = 0;
        for (; seen < head && bare < missing; ++seen, bare = multiply(bare, stride, missing)) {
            // Bare powers are monotone, so a slot already dominated in every
            // possible Euler mode needs neither sigma nor a subtree traversal.
            if ((self_euler || bare >= best.zero) &&
                (!(self_euler || node.proper_descendant_can_euler) || bare >= best.one)) return;
            mpz_class sigma = bare * node.paid_power * p - 1;
            mpz_divexact(sigma.get_mpz_t(), sigma.get_mpz_t(), denominator.get_mpz_t());
            mpz_fdiv_q_2exp(sigma.get_mpz_t(), sigma.get_mpz_t(), mpz_scan1(sigma.get_mpz_t(), 0));
            if (!allowed(sigma)) continue;
            const mpz_class price = multiply(bare, strip_support(sigma, support), missing);
            if (price == missing) continue;
            Modes row = self_euler ? Modes{missing, price} : Modes{price, missing};
            for (const std::size_t child : node.children) {
                const auto& q = *nodes[child].p;
                if (!divisible(sigma, q)) continue;
                mpz_class rest;
                const mp_bitcnt_t val = mpz_remove(rest.get_mpz_t(), sigma.get_mpz_t(), q.get_mpz_t());
                join(row, solve(child, val), missing);
                if (row.zero == missing && row.one == missing) break;
            }
            relax(best.zero, row.zero);
            relax(best.one, row.one);
        }
        // Any unexamined exponent has at least this naked power. Drop all
        // descendant obligations, including who actually supplies a possible
        // descendant Euler slot in the ordinary-self tail.
        if (!self_euler) relax(best.zero, bare);
        if (self_euler || node.proper_descendant_can_euler) relax(best.one, bare);
    }

    const Modes& solve(std::size_t index, mp_bitcnt_t minimum) {
        Node& node = nodes[index];
        const auto hit = node.memo.find(minimum);
        if (hit != node.memo.end()) return hit->second;
        Modes best{missing, missing};
        rows(best, node, minimum, 0, 2);
        if (node.self_can_euler) rows(best, node, minimum, 1, 4);
        return node.memo.emplace(minimum, std::move(best)).first->second;
    }
};

} // namespace detail

// As in v22pricing::price, callers are responsible for proving all supplied
// primes and S and checking outer conflicts. Each edge is (child, owner).
// Only roots may divide X*D and every root must divide D. All other nodes are
// distinct, non-banned, and must have one owner in a forest rooted at roots.
// A proposed edge is not assumed to activate: it requires positive valuation
// in the owner's actual sigma. Other contributions to explicit nodes are
// deliberately dropped, never added to the assigned owner valuation.
// head counts exponent slots per (node, minimum, exponent class), including
// rejected rows. The first unchecked slot supplies a monotone naked-power
// tail, not evidence that its eligibility or descendant obligations hold.
inline v22pricing::Result price(const mpz_class& B, const mpz_class& X, const mpz_class& S,
                                const mpz_class& D, bool hasEuler,
                                const std::vector<std::pair<mpz_class, unsigned>>& fixed,
                                const std::vector<mpz_class>& banned,
                                const std::vector<mpz_class>& roots,
                                const std::vector<std::pair<mpz_class, mpz_class>>& edges,
                                unsigned head, unsigned R) {
    if (head == 0 || head > max_head || R < 2 || R > v22pricing::max_rough ||
        roots.size() > max_nodes || edges.size() > max_nodes - roots.size()) return {};
    // Validate the common row without evaluating the actual retained roots.
    auto result = v22pricing::price(B, X, S, D, hasEuler, fixed, banned, {}, 0);
    if (!result.valid) return result;

    const std::size_t count = roots.size() + edges.size();
    std::vector<detail::Node> nodes;
    nodes.reserve(count);
    std::map<mpz_class, std::size_t> indexes;
    auto add = [&](const mpz_class& p) {
        if (p < 3 || !mpz_odd_p(p.get_mpz_t())) return false;
        for (const auto& q : banned) if (p == q) return false;
        if (!indexes.emplace(p, nodes.size()).second) return false;
        nodes.emplace_back(p, count);
        nodes.back().self_can_euler = !hasEuler && mpz_fdiv_ui(p.get_mpz_t(), 4) == 1;
        return true;
    };
    mpz_class anonymous = D;
    for (const auto& p : roots) {
        if (!add(p)) return {};
        auto& root = nodes.back();
        mpz_class rest;
        root.paid_valuation = mpz_remove(rest.get_mpz_t(), anonymous.get_mpz_t(), p.get_mpz_t());
        if (root.paid_valuation == 0) return {};
        mpz_divexact(root.paid_power.get_mpz_t(), anonymous.get_mpz_t(), rest.get_mpz_t());
        anonymous = std::move(rest);
    }
    for (const auto& edge : edges) {
        const auto& p = edge.first;
        if (!add(p) || detail::divisible(X, p) || detail::divisible(D, p)) return {};
    }
    for (std::size_t i = 0; i < edges.size(); ++i) {
        const auto owner = indexes.find(edges[i].second);
        const std::size_t child = roots.size() + i;
        if (owner == indexes.end() || owner->second == child) return {};
        nodes[child].parent = owner->second;
        nodes[owner->second].children.push_back(child);
    }
    for (std::size_t i = roots.size(); i < count; ++i) {
        std::size_t ancestor = nodes[i].parent;
        for (std::size_t depth = 0; ancestor != count; ++depth) {
            if (depth == count) return {}; // Cycle, hence not rooted.
            if (nodes[i].self_can_euler) nodes[ancestor].proper_descendant_can_euler = true;
            ancestor = nodes[ancestor].parent;
        }
    }
    result.anonymous = v22pricing::detail::anonymous_multiplier(anonymous, hasEuler, R);
    if (result.cap == 0) return result;
    const mpz_class missing = result.cap + 1;
    mpz_class support = X * D;
    for (const auto& edge : edges) support *= edge.first; // Root support already in D.

    std::vector<mpz_class> fixed_overflow;
    fixed_overflow.reserve(fixed.size());
    for (const auto& row : fixed) {
        mpz_class rest, overflow;
        const mp_bitcnt_t used = mpz_remove(rest.get_mpz_t(), S.get_mpz_t(), row.first.get_mpz_t());
        mpz_pow_ui(overflow.get_mpz_t(), row.first.get_mpz_t(), row.second - used);
        overflow *= row.first;
        fixed_overflow.push_back(std::move(overflow));
    }
    detail::Solver solver{nodes, banned, fixed_overflow, support, missing, head};
    detail::Modes best{1, missing};
    for (std::size_t i = 0; i < roots.size(); ++i) {
        detail::join(best, solver.solve(i, nodes[i].paid_valuation), missing);
        if (best.zero == missing && best.one == missing) break;
    }
    result.ordinary = std::move(best.zero);
    result.with_euler = std::move(best.one);
    const auto& least = result.ordinary < result.with_euler ? result.ordinary : result.with_euler;
    result.total = detail::multiply(least, result.anonymous, missing);
    return result;
}

} // namespace v22forest
