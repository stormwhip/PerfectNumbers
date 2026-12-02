// Diagnostic adapter around the unmodified V21 implementation. The return
// status is never interpreted as a proof. Seed inputs are validated by the
// V22 benchmark driver before calling this adapter.
#define main original_v21_main
#include "../../Sources/Cpp/ProofTreeV21.cpp"
#undef main

int main(int argc, char** argv) {
    if (argc != 4) {
        std::cerr << "usage: LegacyProbe seed.txt v21_data_dir --no-prefix-lp\n";
        return 2;
    }
    if (std::string(argv[3]) != "--no-prefix-lp") return 2;
    const std::string dir = argv[2];
    const auto t0 = std::chrono::steady_clock::now();
    if (!load_prime_cutoff_product((dir + "/PrimeCutoffProduct.bin").c_str()) ||
        !db.load((dir + "/facts.idx").c_str(), (dir + "/facts.dat").c_str())) return 2;
    init_primes(300000);
    State st;
    std::ifstream in(argv[1]);
    std::string token;
    if (!(in >> token) || token != "V22SEED1") return 2;
    std::map<mpz_class, unsigned long> fixed;
    unsigned digits = 0;
    while (in >> token) {
        if (token == "bound") {
            if (!(in >> digits)) return 2;
        } else if (token == "exact") {
            mpz_class q;
            unsigned long e;
            if (!(in >> q >> e)) return 2;
            fixed.emplace(q, e);
        } else if (token == "present" || token == "ban") {
            mpz_class q;
            if (!(in >> q)) return 2;
            if (token == "present") st.unbranched.insert(q);
            else {
                st.forbidden.insert(q);
                if (q.fits_uint_p()) st.forbidden_small.push_back(q.get_ui());
            }
        } else return 2;
    }
    if (digits < 1 || digits > 2400) return 2;
    LOG_BOUND = digits * std::log(10.0);
    for (const auto& [p, e] : fixed) {
        st.branched.emplace(p, BranchedInfo{e, true, 0});
        st.has_special = st.has_special || e % 2;  // The *initial* prefix is exact.
        st.log_size_branched += e * mpz_log(p);
        st.log_abund_lo += ln_sigma_m1(p, e);
        st.log_abund_hi += ln_sigma_m1(p, e);
        st.lp_known_abund_upper += lp_prime_abundancy_upper(p);
    }
    bool prefix_conflict = false;
    for (const auto& [p, e] : fixed) {
        if (st.forbidden.count(p)) prefix_conflict = true;
        const SigmaFact& fact = get_sigma_fact(p, e);
        if (fact.div_by_4) prefix_conflict = true;
        for (const auto& [f, c] : fact.primes) {
            if (st.forbidden.count(f)) prefix_conflict = true;
            if (auto it = st.branched.find(f); it != st.branched.end()) {
                it->second.seen_in_sigma += c;
                if (it->second.seen_in_sigma > it->second.exp) prefix_conflict = true;
            } else st.unbranched.insert(f);
        }
        if (fact.comp_rem > 1) {
            st.composites.push_back(fact.comp_rem);
            st.log_abund_hi += residual_factor_count_upper(fact.comp_rem) * RESIDUAL_ABUND_UPPER;
        }
    }
    refresh_composite_size_bound(st);
    std::atomic<bool> ok{true};
    bool solved = prefix_conflict || solve(st, false, 0, ok);
    const auto elapsed = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    std::cout << "V21_PROBE status=" << (solved ? "LEGACY_CLOSED_UNVERIFIED" : "LEGACY_OPEN")
              << " nodes=" << total_branches.load() << " circular=" << circ_branches.load()
              << " roadblocks=" << failed_roadblocks.load() << " max_b=" << max_rb_b.load()
              << " cache_hits=" << lazy_cache_hits.load() << " elapsed=" << elapsed << '\n';
    return solved ? 0 : 3;
}
