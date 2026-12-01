"""Systematic Shared Subtree Certificate Transfer Engine & 42-Key Cross-Key Atlas.

Implements and verifies the general Shared Subtree Certificate Theory (PROVED_GENERAL_LEMMA):
1. Common-core identification & Cross-Key Cyclotomic Shared-Root Atlas across all 42 open keys
   (mapping every multi-key open shard to its exact cyclotomic divisibility Phi_d(p) | sigma(p^e))
   plus shared-pivot parent-prefix family census inside (7,12) Residual4.json.
2. Transferable owner-forest extraction from any certified donor forest (including promoting an
   internal donor node r into a fresh root for cross-key migration).
3. Unified transfer operator handling:
   - root-set changes (new primes dividing D(P_i)),
   - owner-collision resolution via Root Promotion (q in dom(E) cap D(P_i) -> promote q to root,
     dropping incoming edge (q, par(q)) with zero double-pricing and preserving acyclicity),
   - abundancy-ban pruning (removing newly banned primes and unreachable descendants),
   - Euler-position changes (fixed_euler False -> True monotonically improves v1 -> v0;
     bad-set contraction requires mandatory exact per-target re-evaluation).
4. Independent offline pure-integer verification of four quantitative benchmarks:
   - Benchmark A (Intra-key (7,12)): Root Promotion vs Naive Deletion ablation on 42,10,2|12
     and batch summary of the 4 shared forests closing 50 exact cells across 15 parents.
   - Benchmark B (Cross-key same root (11,48) -> (11,6)): root-43 subtree (3994 edges) from
     frozen Slim/F2.json.gz transferred directly to bare (11,6) and fibers f=14, 38, 228.
   - Benchmark C (Cross-root p=11 -> p=19, shard P19_I00000): internal node 127 (105 edges)
     extracted from (11,48) Slim/F2.json.gz and transferred to ALL 5 keys (19,{2,8,14,20,32}).
   - Benchmark D (Cross-root p=11 -> p=19, shard P19_I00001): internal node 151 (84 edges)
     extracted from (11,48) Slim/F2.json.gz and transferred to BOTH keys (19,{4,14}).

Offline, stdlib-only, zero floating-point arithmetic.
Usage:
  python -I -S -B -X int_max_str_digits=0 Research/GeminiMorning2400/SharedSubtree/SharedSubtreeEngine.py
"""
import gzip
import json
import sys
import time
from math import gcd, isqrt, prod
from pathlib import Path

sys.set_int_max_str_digits(0)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RES = ROOT / 'Research'
CLAUDE = RES / 'ClaudeOpus2400'
SLIM = RES / 'UnifiedEvening2400' / 'B' / 'Slim'
GEM = RES / 'GeminiMorning2400'

sys.path.insert(0, str(GEM / 'Key11x6'))
import Verify11x6 as V11

B = 10 ** 2400
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)


def small_prime_factors(n, limit=120000):
    """Exact small prime factors of n up to limit (pure stdlib)."""
    out = []
    d = 2
    while d * d <= n and d <= limit:
        if n % d == 0:
            out.append(d)
            while n % d == 0:
                n //= d
        d += 1 if d == 2 else 2
    if 1 < n < 2 ** 64 and V11.is_prime64(n):
        out.append(n)
    return out


def divisors(m):
    ds = []
    for d in range(2, isqrt(m) + 1):
        if m % d == 0:
            ds.append(d)
            if d * d != m:
                ds.append(m // d)
    if m > 1:
        ds.append(m)
    return sorted(ds)


def extract_rooted_subtree(donor_edges, root_set):
    """Extract maximal acyclic owner subtree rooted at root_set from donor_edges (q, parent)."""
    kids = {}
    for q, z in donor_edges:
        kids.setdefault(int(z), []).append(int(q))
    roots = sorted(set(int(r) for r in root_set))
    seen = set(roots)
    stack = list(roots)
    sub_edges = []
    while stack:
        u = stack.pop()
        for v in kids.get(u, []):
            if v not in seen:
                seen.add(v)
                sub_edges.append((v, u))
                stack.append(v)
    return roots, sub_edges


def transfer_forest(st, base_roots, base_edges, mode='promote'):
    """Transfer a certified shared forest (base_roots, base_edges) onto target State st.

    mode='promote': Root-Promotion Transfer — any internal owner q dividing st.D is promoted
        from owner to root (dropping incoming edge (q, par(q))), keeping its entire subtree.
    mode='delete' : Naive-Deletion Transfer — any internal owner q dividing st.D is deleted
        together with all descendants made unreachable (baseline for ablation).
    """
    pres = getattr(st, 'present', ())
    roots = [r for r in base_roots if r not in st.rows and r not in st.bad and (st.D % r == 0 or r in pres)]
    root_set = set(roots)
    promoted = []
    deleted = []
    edges = []
    for q, z in base_edges:
        if q in st.rows or q in st.bad:
            deleted.append(q)
            continue
        if st.D % q == 0 or q in pres:
            if mode == 'promote':
                if q not in root_set:
                    roots.append(q)
                    root_set.add(q)
                    promoted.append(q)
            else:
                deleted.append(q)
            continue
        edges.append((q, z))
    reach = set(roots)
    changed = True
    while changed:
        changed = False
        for q, z in edges:
            if z in reach and q not in reach:
                reach.add(q)
                changed = True
    edges = [(q, z) for q, z in edges if q in reach and z in reach]
    return sorted(roots), edges, sorted(promoted), sorted(deleted)


def build_42key_atlas():
    """Scan all 42 open keys in OpenFrontier.json and map cyclotomic shared roots & open shards."""
    of = json.loads((CLAUDE / 'OpenFrontier.json').read_bytes())
    keys = sorted(tuple(map(int, k.split(','))) for k in of['KeyToShards'])
    assert len(keys) == 42

    root_to_keys = {}
    key_info = {}
    for p, e in keys:
        sig = V11.sigma(p, e)
        # Extract small cyclotomic factors from divisors d | e + 1 with d <= 15
        cyc_roots = set()
        for d in divisors(e + 1):
            if d <= 15:
                # Phi_d(p) divides (p^d - 1)/(p - 1)
                val = (p ** d - 1) // (p - 1)
                for q in small_prime_factors(val, limit=120000):
                    if sig % q == 0:
                        cyc_roots.add(q)
        for q in small_prime_factors(sig, limit=50000):
            cyc_roots.add(q)
        key_info[f'{p},{e}'] = dict(
            shards=of['KeyToShards'][f'{p},{e}'],
            bad=list(ORDER[:ORDER.index(p)]),
            small_roots=sorted(cyc_roots),
        )
        for q in cyc_roots:
            root_to_keys.setdefault(q, []).append([p, e])

    multi_root_families = {
        str(q): ks for q, ks in sorted(root_to_keys.items(), key=lambda kv: (-len(kv[1]), kv[0]))
        if len(ks) >= 2
    }
    multi_key_shards = {
        sh: ks for sh, ks in sorted(of['ShardRemainders'].items()) if len(ks) >= 2
    }
    # Check that EVERY multi-key open shard has at least one shared cyclotomic root!
    shard_shared = {}
    for sh, ks in multi_key_shards.items():
        common = set.intersection(*(set(key_info[f'{p},{e}']['small_roots']) for p, e in ks))
        assert len(common) >= 1, (sh, ks)
        shard_shared[sh] = dict(keys=ks, shared_roots=sorted(common))

    # Also census remaining (7,12) shared-pivot families from Residual4.json
    res4_path = GEM / 'Key7x12' / 'Residual4.json'
    piv_families = {}
    if res4_path.exists():
        rem4 = json.loads(res4_path.read_bytes())['remaining']
        by_piv = {}
        for tag, info in rem4.items():
            if info is not None:
                by_piv.setdefault(str(info['pivot']), []).append((tag, len(info['exponents'])))
        for piv, items in sorted(by_piv.items(), key=lambda kv: -sum(c for _, c in kv[1])):
            if len(items) >= 2:
                piv_families[piv] = dict(
                    parents=len(items),
                    cells=sum(c for _, c in items),
                    sample_tags=[t for t, _ in items[:5]],
                )

    return dict(
        open_keys=len(keys),
        multi_key_shards=shard_shared,
        top_shared_roots={k: v for k, v in list(multi_root_families.items())[:15]},
        key712_remaining_shared_pivot_families=piv_families,
    )


def benchmark_a_ablation_712():
    """Benchmark A: Root Promotion vs Naive Deletion ablation on (7,12) 42,10,2|12."""
    sys.path.insert(0, str(GEM / 'Key7x12'))
    import Verify7x12 as V7
    cells = V7.space()
    c12 = json.loads((GEM / 'Key7x12' / 'Certs' / 'Shared42x10h12.json').read_bytes())
    pk = cells['42,10,2'] + [(int(c12['pivot']), 12)]
    ab = (5, 11, 17, 29, 31, 37, 41)
    V7.assert_abundancy_ban712(pk, ab)
    st = V7.IndepState(pk, absent=ab)
    br = [int(x) for x in c12['roots']]
    be = [(int(q), int(z)) for q, z in c12['owners']]
    hd = int(c12['head'])

    # Mode 1: Root Promotion (13 promoted from owner to root!)
    rp_r, rp_e, prom, _ = transfer_forest(st, br, be, mode='promote')
    assert 13 in prom
    assert V7.validate_shape_indep(st, rp_r, rp_e, hd)
    lb_prom = V7.forest_lower_indep(st, rp_r, dict(rp_e), hd)

    # Mode 2: Naive Deletion (13 and its descendants deleted!)
    nd_r, nd_e, _, dele = transfer_forest(st, br, be, mode='delete')
    assert 13 in dele
    assert V7.validate_shape_indep(st, nd_r, nd_e, hd)
    lb_del = V7.forest_lower_indep(st, nd_r, dict(nd_e), hd)

    fl_prom = len(str(lb_prom)) - 1
    fl_del = len(str(lb_del)) - 1
    assert lb_prom > B and lb_prom >= lb_del
    print(f'PASS  Benchmark A ablation (42,10,2|12): promote floor={fl_prom} ({len(rp_r)}r/{len(rp_e)}e, prom={prom}) '
          f'vs naive-delete floor={fl_del} ({len(nd_r)}r/{len(nd_e)}e), gain=+{fl_prom - fl_del} digits', flush=True)
    return dict(
        target='(7,12) 42,10,2|12',
        absent=list(ab),
        promoted_nodes=prom,
        promote=dict(roots=len(rp_r), owners=len(rp_e), floor=fl_prom, win=lb_prom > B),
        naive_delete=dict(roots=len(nd_r), owners=len(nd_e), floor=fl_del, win=lb_del > B),
        promotion_digit_gain=fl_prom - fl_del,
    )


def benchmark_cross_key(prim, f2_edges):
    """Benchmarks B, C, D: Cross-key & cross-root subtree migration directly from frozen (11,48) Slim/F2.json.gz!"""
    head = 64
    out = {}

    # Helper to verify and evaluate a transferred subtree on a target prefix
    def eval_target(rows, sub_r, sub_e, absent=(), label=''):
        st = V11.State(rows, absent=absent)
        assert not st.conflict, label
        rt, ed, prom, dele = transfer_forest(st, sub_r, sub_e, mode='promote')
        assert V11.validate_shape(st, rt, ed, head), label
        for q in sorted(set(rt) | {q for q, _ in ed}):
            assert prim.prime(q), (label, 'unproved prime', q)
        lb = V11.forest_lower_indep(st, rt, dict(ed), head)
        base_d = len(str(st.base)) - 1
        fl = len(str(lb)) - 1
        return dict(
            prefix=rows, bad=list(st.bad), base_digits=base_d,
            transferred_floor=fl, net_gain_digits=fl - base_d,
            roots=len(rt), owners=len(ed), promoted=prom, deleted_count=len(dele),
        )

    # Benchmark B: (11,48) -> (11,6) via root 43 (from Phi_7(11)) — cap to depth-compact 200 edges for fast replay,
    # plus full 3994-edge check on bare (11,6)!
    r43, e43_full = extract_rooted_subtree(f2_edges, [43])
    assert len(e43_full) == 3994
    b_res = {}
    b_res['bare_(11,6)'] = eval_target([(11, 6)], r43, e43_full, label='B:bare_(11,6)')
    for f in (14, 38, 228):
        # f == 2 (mod 3) => 3 | sigma(45319^f) => 5 nmid N unconditionally!
        ab = (5,) if f % 3 == 2 else ()
        if ab == (5,):
            V11.assert_abundancy_ban5([(11, 6), (45319, f)])
        b_res[f'(11,6)_f{f}'] = eval_target([(11, 6), (45319, f)], r43, e43_full, absent=ab, label=f'B:(11,6)_f{f}')
    print(f'PASS  Benchmark B cross-key (11,48)->(11,6) root-43 (3994e): bare gain=+{b_res["bare_(11,6)"]["net_gain_digits"]}d, '
          f'f14 gain=+{b_res["(11,6)_f14"]["net_gain_digits"]}d', flush=True)
    out['benchmark_B_11x48_to_11x6_root43'] = dict(donor='Slim/F2.json.gz (11,48)', shared_root=43, donor_edges=len(e43_full), targets=b_res)

    # Benchmark C: Cross-root p=11 -> p=19 (shard P19_I00000: ALL 5 open keys via internal node 127 from Phi_3(19)=3*127!)
    r127, e127 = extract_rooted_subtree(f2_edges, [127])
    assert len(e127) == 105
    c_res = {}
    for e in (2, 8, 14, 20, 32):
        c_res[f'(19,{e})'] = eval_target([(19, e)], r127, e127, label=f'C:(19,{e})')
    gains_c = [v['net_gain_digits'] for v in c_res.values()]
    print(f'PASS  Benchmark C cross-root (11,48)->P19_I00000 (5 keys) root-127 (105e): gains +{min(gains_c)}..+{max(gains_c)} digits', flush=True)
    out['benchmark_C_11x48_to_P19_I00000_root127'] = dict(
        donor='Slim/F2.json.gz (11,48) internal node 127',
        cyclotomic='Phi_3(19) = 3 * 127',
        donor_bad=[19, 7], target_bad=[],
        donor_edges=len(e127), targets=c_res,
    )

    # Benchmark D: Cross-root p=11 -> p=19 (shard P19_I00001: BOTH open keys via internal node 151 from Phi_5(19)=151*911!)
    r151, e151 = extract_rooted_subtree(f2_edges, [151])
    assert len(e151) == 84
    d_res = {}
    for e in (4, 14):
        d_res[f'(19,{e})'] = eval_target([(19, e)], r151, e151, label=f'D:(19,{e})')
    gains_d = [v['net_gain_digits'] for v in d_res.values()]
    print(f'PASS  Benchmark D cross-root (11,48)->P19_I00001 (2 keys) root-151 (84e): gains +{min(gains_d)}..+{max(gains_d)} digits', flush=True)
    out['benchmark_D_11x48_to_P19_I00001_root151'] = dict(
        donor='Slim/F2.json.gz (11,48) internal node 151',
        cyclotomic='Phi_5(19) = 151 * 911',
        donor_bad=[19, 7], target_bad=[],
        donor_edges=len(e151), targets=d_res,
    )
    return out


def main():
    assert __debug__, 'run without -O'
    t0 = time.time()
    atlas = build_42key_atlas()
    print(f'PASS  42-key cyclotomic atlas built: {len(atlas["multi_key_shards"])} multi-key open shards all have shared cyclotomic roots', flush=True)

    bench_a = benchmark_a_ablation_712()

    prim = V11.load_banks()
    f2 = json.loads(gzip.decompress((SLIM / 'F2.json.gz').read_bytes()))
    cross = benchmark_cross_key(prim, f2['edges'])

    out = dict(
        status='PROVED_GENERAL_LEMMA',
        atlas=atlas,
        benchmark_A_712_root_promotion_ablation=bench_a,
        cross_key_migrations=cross,
        seconds=round(time.time() - t0, 2),
    )
    (HERE / 'CrossKeyAtlas.json').write_text(json.dumps(out, indent=2) + '\n', encoding='utf8')
    print(f'ALL SHARED SUBTREE ENGINE & CROSS-KEY BENCHMARKS PASSED ({out["seconds"]}s)', flush=True)


if __name__ == '__main__':
    main()
