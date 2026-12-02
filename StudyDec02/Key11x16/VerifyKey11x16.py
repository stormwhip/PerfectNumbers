"""Isolated proof-component replay and disjoint key (11,16) -> singleton shard P11_I00005 projection.
Default relies on baseline-accepted complete firsts (29 historical + 5 PR26 CrossKeys2400).
--history also re-runs CrossKeys2400 ScopeDigest.py to re-verify the 5 baseline CrossKeys2400 fibers.
"""
import argparse, gzip, hashlib, json, subprocess, sys, time
from ast import literal_eval
from pathlib import Path

H = Path(__file__).resolve().parent
R = H.parents[1]
K = (11, 16)
OLD = R / "Research/CrossKeys2400"
sys.path.insert(0, str(OLD))
import Verify as V

if not __debug__:
    raise RuntimeError("assertions required")
sys.set_int_max_str_digits(0)


def run_json(path, *args):
    cmd = [sys.executable, "-I", "-S", "-B", "-X", "int_max_str_digits=0", str(path), *map(str, args)]
    p = subprocess.run(cmd, cwd=R, capture_output=True, text=True, check=True)
    return json.loads(p.stdout)


def run_py(path, *args):
    cmd = [sys.executable, "-I", "-S", "-B", "-X", "int_max_str_digits=0", str(path), *map(str, args)]
    p = subprocess.run(cmd, cwd=R, capture_output=True, text=True, check=True)
    return literal_eval(p.stdout.strip())


def sha256_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def covered():
    stages = {}
    start = time.monotonic()
    V.bind(R)
    T = V.PIVOTS[K]
    kc, kt = V.children([K], T)
    assert len(kc) == 47 and kt == 143

    # 1. Baseline 29 historical complete fibers from ForestCoverage.json (+ nested {10, 13, 25, 26})
    led = json.loads((R / "Research/AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json").read_bytes())["11:16"]
    old = set(led["accepted"]) | {10, 13, 25, 26}
    assert len(old) == 29

    # 2. Baseline 5 PR26 CrossKeys2400 fibers: {16, 46, 60} (FiberPacket11x16), {24} (Fiber24x11x16), {52} (ReplayFull52)
    for name in ["FiberPacket11x16.json.gz", "Fiber24x11x16.json.gz"]:
        doc = json.load(gzip.open(OLD / name))
        assert tuple(doc["key"]) == K
        fs = set(map(int, doc["claims"]))
        assert not (old & fs)
        old.update(fs)
    r52 = json.loads((OLD / "ReplayFull52.json").read_bytes())
    assert tuple(r52["key"]) == K and r52["closed"] == [52] and 52 not in old
    old.add(52)
    assert len(old) == 34

    expected_new = [1, 2, 4, 6, 8, 12, 18, 22, 28, 30, 36, 40, 42]
    assert sorted(set(kc) - old) == expected_new

    # 3. Cold-replay all 8 new proof components in isolated (-I -S -B) Python subprocesses
    new_sets = []

    # 3a. Standard Verify.py packet: f in {4, 6, 8, 12, 18, 30}
    p_std = H / "PacketVerify.json.gz"
    rec_std = run_py(OLD / "Verify.py", "--repo", R, p_std)
    assert tuple(rec_std["key"]) == K and sorted(rec_std["new_complete"]) == [4, 6, 8, 12, 18, 30] and not rec_std["partial_fibers"]
    assert rec_std["sha256"] == sha256_file(p_std)
    stages["PacketVerify.json.gz"] = dict(fibers=[4, 6, 8, 12, 18, 30], sha256=rec_std["sha256"], ecpp=rec_std["ecpp_subjects"])
    new_sets.append(set(rec_std["new_complete"]))

    # 3b. Standard GenericPrice.py packets: f = 36 and f = 42
    for f_gp in [36, 42]:
        p_gp = H / f"Fiber{f_gp}x11x16.json.gz"
        r_gp = run_py(OLD / "GenericPrice.py", "--repo", R, "--key", "11:16", "--fiber", f_gp, "--packet", p_gp)
        assert tuple(r_gp["key"]) == K and r_gp["closed"] == [f_gp] and r_gp["status"] == "VERIFIED_CONDITIONAL_FULL_FIBER"
        assert r_gp["packet_sha256"] == sha256_file(p_gp)
        stages[p_gp.name] = dict(fibers=[f_gp], sha256=r_gp["packet_sha256"], min_floor=r_gp["minimum_floor"], labels=r_gp["prime_labels"], ecpp=r_gp["chains"])
        new_sets.append({f_gp})

    # 3c. Support-branched forest packet: f = 2
    p_f2 = H / "Fiber2x11x16.json.gz"
    r_f2 = run_json(H / "VerifySupport.py", p_f2)
    assert tuple(r_f2["key"]) == K and r_f2["whole"] == [2] and r_f2["sha256"] == sha256_file(p_f2)
    stages[p_f2.name] = dict(fibers=[2], sha256=r_f2["sha256"], min_floor=r_f2["floor"], edges=r_f2["edges"], ecpp=r_f2["ecpp"])
    new_sets.append({2})

    # 3d. Axis-split forest packet: f = 1
    p_f1 = H / "Fiber1x11x16.json.gz"
    r_f1 = run_json(H / "VerifyAxis1.py", p_f1)
    assert tuple(r_f1["key"]) == K and r_f1["whole"] == [1] and r_f1["sha256"] == sha256_file(p_f1)
    stages[p_f1.name] = dict(fibers=[1], sha256=r_f1["sha256"], pivot=r_f1["pivot"], domain_size=r_f1["domain_size"], tail=r_f1["tail"], min_floor=r_f1["min_floor"], unique_edges=r_f1["unique_edges"], ecpp=r_f1["ecpp"])
    new_sets.append({1})

    # 3e. Axis-split + supply-priced packets: f = 28, 40, 22
    for f_ax in [28, 40, 22]:
        p_ax = H / f"Fiber{f_ax}x11x16.json.gz"
        r_ax = run_json(H / "VerifyAxisPriced.py", p_ax)
        assert tuple(r_ax["key"]) == K and r_ax["whole"] == [f_ax] and r_ax["sha256"] == sha256_file(p_ax)
        stages[p_ax.name] = dict(fibers=[f_ax], sha256=r_ax["sha256"], pivot=r_ax["pivot"], domain_size=r_ax["domain_size"], tail=r_ax["tail"], min_floor=r_ax["min_floor"], unique_edges=r_ax["unique_edges"], ecpp=r_ax["ecpp"])
        new_sets.append({f_ax})

    # 4. Pairwise disjointness & exact 47/47 cover
    new_union = set()
    for s in new_sets:
        assert not (new_union & s)
        assert not (old & s)
        new_union.update(s)
    assert sorted(new_union) == expected_new
    assert old | new_union == set(kc)

    # 5. Projection onto StudyDec02/OpenFrontier.json -> singleton shard P11_I00005 closure
    ledger = json.loads((R / "StudyDec02/OpenFrontier.json").read_bytes())
    kts = ledger["KeyToShards"]
    sh = "P11_I00005"
    assert kts["11,16"] == [sh]
    srs = {k: {tuple(x) for x in v} for k, v in ledger["ShardRemainders"].items()}
    assert srs[sh] == {K}
    after = {k: v - {K} for k, v in srs.items() if v - {K}}
    assert len(srs) == 34 and len(after) == 33 and set(srs) - set(after) == {sh}

    published = json.loads((H / "OpenFrontier.json").read_bytes())
    assert published["base"] == "6cd4e0b6abc2b6e7df8903be3205f310df7b7ab2"
    assert published["source"] == "StudyDec02/OpenFrontier.json"
    assert published["closed"] == 3039 and published["open"] == 33
    assert published["distinctKeys"] == 40 and published["singletonShards"] == 27 and published["shardKeyEdges"] == 43
    assert published["newClosedShards"] == [sh] and published["newFullKeys"] == [[11, 16]]
    assert {s: set(map(tuple, v)) for s, v in published["ShardRemainders"].items()} == after
    assert published["KeyToShards"] == {k: v for k, v in kts.items() if k != "11,16"}

    return dict(
        baseline="6cd4e0b6abc2b6e7df8903be3205f310df7b7ab2",
        key=list(K),
        pivot=T,
        first_domain=kc,
        tail=kt,
        baseline_firsts=len(old),
        new_firsts=expected_new,
        remaining=[],
        whole_key=True,
        closed_shard=sh,
        root11_open_after=sorted(k for k in after if k.startswith("P11_")),
        research_frontier=dict(
            closed=3072 - len(after),
            total=3072,
            open=len(after),
            distinct_keys=len(set.union(*after.values())),
            singleton_shards=sum(len(v) == 1 for v in after.values()),
            shard_key_edges=sum(map(len, after.values())),
        ),
        artifacts=stages,
        wall=round(time.monotonic() - start, 3),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--history", action="store_true")
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    out = covered()
    if a.history:
        cmd = [sys.executable, "-I", "-S", "-B", str(OLD / "ScopeDigest.py"), "--repo", str(R), "--without-large"]
        s = literal_eval(subprocess.check_output(cmd, cwd=R).decode())
        assert next(x for x in s["keys"] if tuple(x["key"]) == K)["remaining"] == [1, 2, 4, 6, 8, 12, 18, 22, 28, 30, 36, 40, 42]
        out["pr26_cold"] = True
    txt = json.dumps(out, indent=2) + "\n"
    if a.output:
        a.output.write_text(txt, encoding="utf-8")
    print(txt, end="")
