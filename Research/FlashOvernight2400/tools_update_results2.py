import json, io
p = r'Research/FlashOvernight2400/Results.json'
d = json.load(io.open(p, encoding='utf-8'))
d['GeneratedAt'] = '2026-11-30T23:10+08:00'
byk = {}
for t in d['Targets']:
    byk.setdefault(t['key'], []).append(t)

# (19,30): 24 closed / 190 remaining
t = [x for x in byk['19,30']][0]
t['after'] = {"closed": 24, "open": 190}
t['verification'] = "author Verify1930 exit 0; V independent PASS for the 24-closed version (214 cells rebuilt, 24 closed >10^2400, 190 remaining, no coverage gap)"
t['notes'] = "closest gaps before the 24-cell extension: 18_90 1 bit, 12_138/18_92 19 bit; 214 cells cover all four open first values"

# (11,48) update placeholder
t = [x for x in byk['11,48']][0]
t['after'] = {"cells": 35, "closed": 31, "remaining": 4,
              "remainingCells": {"12,2": 2173, "12,4": 2325, "12,6": 2248, "16,2": 2361},
              "note": "growth still adding ~10-20 digits/round; 119 h-domains total = forest cells + auxiliary bounds"}
t['verification'] = "Verify11.py being run; author certs certs/cell48_*.json + aux48_*.json; V independent check queued"

# (31,2) final
t = [x for x in byk['31,2']][0]
t['status'] = 'NON_CLOSED'
t['after'] = {"reconstructedCells": 962, "frozenClosed": 380, "remaining": 579,
              "newlyClosedCells": ["h=192: v3=1482,1488,1492"],
              "closestGapsDecimalDigits": "6-1180 (closest residual h=192,e=1460 at 2398)"}
t['certificate'] = "Keys312/certs/NewRoots312.json"
t['verifier'] = "Keys312/Verify312.py"
t['verification'] = "author Verify312.py exit 0 and Blocks.py exit 0 (962 cells match frozen closed+open; per-cell D/L/Euler/unfactored-block/Z/gap recorded)"
t['method'] = "new odd-multiplicity prime roots r|sigma(3^e), v_r(D)=1; branch a=v_r(N) (a=1 forces Euler at r, a>=2 forces r^a sigma_odd(r^a)); exact lcm merge without duplicate Euler discount"
t['obstacles'] = "residual floors 1220-2041, gaps 6-1180 digits; cross-h forest transplant measured to DECREASE bounds (h=282: 1524<2059), rejected; (31,456)/(31,466): Phi457/Phi467(31) nonsquare composite, no prime factor in r=1 mod 2l progression <= 1e8, alpha=1 and j<140/136 open"

# (7,12) update
t = [x for x in byk['7,12']][0]
t['after'] = {"remaining": 59, "newlyClosedExactCells": 11, "cellResidual": 308,
              "note": "phase 2 targeting whole-parent closures 12,2,66|2 and 12,2,78|4,10"}
t['verification'] = "author Verify712.py PASS: 11 exact cells, Residual2/Rows/RowsTracker field-by-field; lead found and reported the results.append bug (fixed)"

# (3,856) counts correction
t = [x for x in byk['3,856']][0]
t['after'] = {"survivorsExcluded": "214 distinct primes (215 certificate rows; (17,827) duplicated)",
              "residueClasses": "131478 distinct (131484 rows; difference = 6 seven-order classes of (17,827))",
              "classes": "47 no-admissible-order + 167 all-orders-die",
              "remainingScopes": "m>1001, interior Euler, alpha>=3"}
t['verification'] = "author Verify3.py PASS (22 s; --full PASS 5m34s); V independent PASS (351 s): coverage 531/59118 replayed, 214 distinct survivors, all Lucas/primitive-emitter residue-class exclusions, tariff; both counting defects (215->214, 131484->131478) found by V and corrected"

# append new targets if missing
have = {x['key'] for x in d['Targets']}
if '13,6' not in have:
    d['Targets'].append({
        "key": "13,6", "status": "NON_CLOSED",
        "scope": "35 live first values of first pivot 5229043 (e=6; A=5229043 prime =3 mod 4)",
        "after": {"firstValuesClosedByBatch": [106, 138, 162, 166], "note": "witness-guided minimal-branch forest growth with new roots; f=156 within 121 bit"},
        "method": "freeze Compose.Forest(record)+witness and attach new sigma-residual prime roots to the minimal branch; 18 new ECPP chains",
        "verification": "author certificate + Verify13.py being finalized"
    })
if '7,18' not in have:
    d['Targets'].append({
        "key": "7,18", "status": "NON_CLOSED",
        "scope": "44 live first values of first pivot 4534166740403 (frozen 30 closed; Gemini h=66)",
        "after": {"newlyClosedFirstValue": 8, "remaining": 12,
                  "note": "h=8 certificate: roots 12, owners 1241 (51 new donor edges certified), head 128; Compose.Forest.lower and exact_leaf both 8103 bit (floor 2438 > 2400); D(h) fully factored for h=2,4,6,8,12; 8 h's still have unfactored large cofactors"},
        "certificate": "Keys7low/certs/Closed718_h8.json",
        "verifier": "Keys7low/Verify7low.py",
        "verification": "author Verify7low.py PASS (includes Gemini h=66 reference, 30 frozen forests, new h=8, exact 12 remainders)"
    })

# V verification ledger update
d['IndependentVerification'] = {
  "report": "V/Verification.md",
  "entry": "V/VerifyAll.py --fast (exit 0 required)",
  "passed": [
    "baseline ledger reconstruction (3072 shards, 3037/35/43/28/46, inverse maps, census compatibility, ByRoot) - independent",
    "frozen baseline full chain (DualKey V/Verify.py --full) exit 0",
    "Lemma I 43-key recomputation field-by-field incl. independent primorial-gcd R-roughness proof (466 s)",
    "(31,268) 1/10 and 1/11 window counts and residual sets 15/1/1, 19/2/1 (1/10 CANDIDATE analytic kernels boundary noted)",
    "(19,30) 24 closed / 190 remaining / no coverage gap - independent",
    "(19,46) q^6 12 closed cells independently rebuilt (57=12+45)",
    "(3,856) independent PASS: 214 distinct survivors, 131478 residue classes, Lucas proofs, primitive-emitter exclusions",
    "VerifyTheory double run PASS (author 1105.8 s, V 995 s)"
  ],
  "pending": ["(7,12) 11 certificates independent recomputation", "(11,48) 31/35 package (author verifier pending)"],
  "found_defects": [
    "(7,12) Verify712.py missing results.append -> wrong Residual2 (reported by lead, fixed by author)",
    "(3,856) 215 prime survivors double-counted (17,827) -> 214 distinct; residue classes 131484 rows -> 131478 distinct (found by V, corrected by author)"
  ]
}
st = json.dumps(d, indent=1, ensure_ascii=False)
io.open(p, 'w', encoding='utf-8').write(st + '\n')
json.loads(io.open(p, encoding='utf-8').read())
print('updated', p, 'targets', len(d['Targets']))
