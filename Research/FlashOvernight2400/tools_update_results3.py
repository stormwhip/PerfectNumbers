import json, io
p = r'Research/FlashOvernight2400/Results.json'
d = json.load(io.open(p, encoding='utf-8'))
# Update 11,48 with the V audit result: author reports 32/35, but independent V found 6 inconsistent checks => not accepted.
for t in d['Targets']:
    if t['key'] == '11,48':
        t['status'] = 'IN_PROGRESS_UNAUDITED'
        t['after'] = {'cells': 35, 'authorClaimedClosed': 32, 'authorClaimedRemaining': 3,
                      'remainingCells': {'v_t_12': [2, 4, 6]},
                      'v_t_16_fibre': 'author claims fully excluded (domain 76)',
                      'auxiliaryCells': 86, 'cellCertificates': 32}
        t['verification'] = ('author Verify11.py (offline stdlib, frozen verifiers as subprocesses). '
                             'INDEPENDENT V AUDIT: PARTIAL - 31 of 32 cell verdicts agree, but 6 checks fail '
                             '(cell48_16_18 certificate floor; f=12 second pivot vs aux root; f=16 aux graft roots '
                             'vs certificate roots; f=16 second pivot vs aux root). Therefore the (11,48) counts '
                             'are NOT accepted as verified in this round; the key is NOT closed (V residual f=12: '
                             '3 open cells (2,4,6)). Treat as author-reported pending audit.')
        t['notClaimed'] = True
# 712: V independent PASS
for t in d['Targets']:
    if t['key'] == '7,12':
        t['verification'] = ('author Verify712 PASS (11 exact cells, Residual2/Rows field-by-field); '
                             'V independent recomputation PASS (11 certificates, 319 = 11 + 308; V/Keys712Indep.py)')
# Verifiers: keep only those that are accepted claims / should pass; V entry points are documented separately.
d['Verifiers'] = [
 {'name': '7,12 packet', 'script': 'Research/FlashOvernight2400/712/Verify712.py', 'args': [], 'fast': True},
 {'name': '19,46 batch fast', 'script': 'Research/FlashOvernight2400/Batch/VerifyBatch.py', 'args': ['--skip-price'], 'fast': True},
 {'name': '19,30 packet', 'script': 'Research/FlashOvernight2400/Keys1930/Verify1930.py', 'args': [], 'fast': True},
 {'name': 'root-3 packet', 'script': 'Research/FlashOvernight2400/Keys3/Verify3.py', 'args': [], 'fast': True},
 {'name': '31,2 packet', 'script': 'Research/FlashOvernight2400/Keys312/Verify312.py', 'args': [], 'fast': True},
 {'name': 'root-13 packet', 'script': 'Research/FlashOvernight2400/Keys13/Verify13.py', 'args': [], 'fast': True},
 {'name': '7,18 packet', 'script': 'Research/FlashOvernight2400/Keys7low/Verify7low.py', 'args': [], 'fast': False},
 {'name': 'theory + 31,268 layers', 'script': 'Research/FlashOvernight2400/Theory/VerifyTheory.py', 'args': [], 'fast': False},
 {'name': '19,46 batch full (price)', 'script': 'Research/FlashOvernight2400/Batch/VerifyBatch.py', 'args': [], 'fast': False}
]
d['IndependentVerification'] = {
  'report': 'V/Verification.md',
  'entry': 'V/VerifyAll.py --fast (see note)',
  'passed': [
    'baseline ledger reconstruction (3072 shards, 3037/35/43/28/46, inverse maps, census compatibility, ByRoot) - independent',
    'frozen baseline full chain (DualKey V/Verify.py --full) exit 0',
    'Lemma I 43-key recomputation field-by-field incl. independent primorial-gcd R-roughness proof',
    '(31,268) 1/10 and 1/11 window counts and residual sets 15/1/1, 19/2/1 (1/10 CANDIDATE analytic kernels boundary noted)',
    '(19,30) 24-closed version PASS (author later extended to 37/177, pending V rerun)',
    '(19,46) q^6 12 closed cells independently rebuilt (57=12+45); q^10 conditional layer author-replayed',
    '(3,856) independent PASS: 214 distinct survivors, 131478 residue classes, Lucas proofs, primitive-emitter exclusions',
    '(7,12) 11 certificates independent recomputation PASS (319 = 11 + 308)',
    'VerifyTheory double run PASS (author 1105.8 s, V 995.1 s)'
  ],
  'partial_or_failed': [
    'Keys11 (11,48): PARTIAL - 31/32 cell verdicts agree but 6 consistency checks fail; NOT accepted; see Targets entry and V/keys11_indep.log',
    'V/VerifyAll.py --fast includes the Keys11 stage when Keys11/Residual.json exists and is therefore expected to FAIL until the author packet is fixed; all other stages pass independently'
  ],
  'found_defects': [
    '(7,12) Verify712.py missing results.append -> wrong Residual2 (reported by lead, fixed by author)',
    '(3,856) 215 prime survivors double-counted (17,827) -> 214 distinct; residue classes 131484 rows -> 131478 distinct (found by V, corrected by author)',
    '(11,48) cell48_16_18 certificate floor claim and auxiliary-root consistency failures (found by V; author packet not yet fixed)'
  ]
}
d['Notes'].append('(11,48) is author-reported only: V independent audit found 6 failing consistency checks; it is NOT counted as verified in this round.')
io.open(p, 'w', encoding='utf-8').write(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
json.loads(io.open(p, encoding='utf-8').read())
print('results updated with V audit')
