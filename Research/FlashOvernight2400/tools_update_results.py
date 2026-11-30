import json, io
p = r'Research/FlashOvernight2400/Results.json'
d = json.load(io.open(p, encoding='utf-8'))
d['BaselineVerification'] = {
  "full_independent_chain": {"log": "baseline_verify_Vfull.log", "exit": 0,
    "note": "Research/DualKeyBreakthrough2400/V/Verify.py --full replayed: Frozen, SevenCheck, EulerCheck+rebate, HeadCheck 602/599/598, PowerCheck 595, JoinCheck 593/592, Domain31, third packet, FinalSeven 40 rows/0 nonempty, Axis31, kernels, Tariff36, SizeGrid, OrderCheck WholeGrid, all 699 graft/split/nested/fourth rows, ReserveCapacity 16/12, Reserve31, Axis31-12; final message: 'Full named-batch and reserve replay passed on the inherited historical foundation. No shard emptied.'"},
  "fast_chain": {"log": "baseline_verify_fast.log", "exit": 0}
}
for t in d['Targets']:
    if t['key'] == '19,30':
        t['verification'] = "V independent PASS (214 cells rebuilt, 18 closed >10^2400, 196 remaining, no coverage gap; author adding more closed cells, rerun pending)"
    if t['key'] == '7,12':
        t['after'] = {"remaining": 59, "exactCellsClosed": 1, "crossed": "42,2,36|58 bound 10^2433 > 10^2400", "note": "batch growth running; verifier bug found by lead and fixed by author"}
    if t['key'] == '31,268' and 'double-positive' in t.get('scope', ''):
        t['verification'] = "author replay PASS; V independently PASS window counts and residual sets 15/1/1, 19/2/1 (1/10 layer uses frozen CANDIDATE analytic kernels: double-kernel cross-check only, no independent signature; 1/11 pure exact enumeration)"
for l in d['Lemmas']:
    l['verification'] = "V independently recomputed all 43 keys: trials/blocks/named/base/h/floor match (28 gains, max +21, 0 closures); verified at 22:00"
d['Notes'].append("Baseline full independent V chain exit 0 at 22:06, log baseline_verify_Vfull.log (41 KB).")
d['Notes'].append("Independent verification receipts: V/Verification.md (in progress) and this file's fields.")
st = json.dumps(d, indent=1, ensure_ascii=False)
io.open(p, 'w', encoding='utf-8').write(st + '\n')
json.loads(io.open(p, encoding='utf-8').read())
print('updated', p)
