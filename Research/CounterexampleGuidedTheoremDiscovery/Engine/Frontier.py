"""Normalize the checked-in 10**2400 research frontier, not search output.

One key row per formal ledger key (shard incidence is retained); finer rows
are typed scopes, not additional keys or disjoint from their parents. OPEN
means unresolved at the recorded scope, not that a completion exists. CLOSED
means a recorded exclusion at that scope, not a new proof by this module.
Coverage: the main P19 handoff, selected other keys, and formal key incidence;
not every historical closure, proof-tree leaf, or arithmetic obligation for
other keys. This adapter reads named sources and never executes their scripts.
"""

import json
from collections import Counter
from math import gcd, prod
from pathlib import Path


LEDGER = 'Research/P19I00006/OpenFrontier.json'
P19 = 'Research/P19I00009/'
LOCAL = P19 + 'LocalFrontier.json'
OBLIGATIONS = P19 + 'RemainingObligations.json'
HANDOFF = P19 + 'Handoff.md'
ORIGINAL = P19 + 'Continuation/Original28Checkpoint.json'
H42 = P19 + 'Continuation/H42FourthCheckpoint.json'
X2 = P19 + 'Continuation/A/R6X2'
AOE = 'Research/OpenSourceSolverResearch/CrossKeyAOE/'
LINEAR = 'Research/Dec04Frontier2400/LinearWide/'
SNAPSHOT = 'Research/Dec04Frontier2400/PairedSnapshot.md'
K19 = (19, 30)
T = (19**31 - 1) // 18
SECOND = {2: 1517447385988826624856071573502814124388188817307601190223067900871037679977,
          12: 130027, 18: 42409}
ANCHOR = 43534329360652033
BOUND = 10**2400
H6_BANS = 'Research/Dec04Frontier2400/Root1930/LeadCells/H6LocalBans.py'


def _load(repo, path):
    return json.loads((repo / path).read_text(encoding='utf-8-sig'))


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _row(key, scope, status, source, coordinate=(), *, arithmetic=None,
         evidence_status='checked_in_scope', semantic_class='local_research', path=None):
    coordinate = list(coordinate)
    prefix = f'{key[0]}x{key[1]}:{scope}'
    return dict(key=list(key), scope=scope, status=status, source=source,
                path=path or source, coordinates=coordinate,
                id=':'.join([prefix, *map(str, coordinate)]),
                evidence_status=evidence_status, semantic_class=semantic_class,
                arithmetic={} if arithmetic is None else arithmetic)


def _ledger(repo):
    data = _load(repo, LEDGER)
    forward = {}
    for k, shards in data['KeyToShards'].items():
        key = tuple(map(int, k.split(',')))
        _require(len(key) == 2 and key not in forward and shards and
                 len(shards) == len(set(shards)), f'invalid key incidence: {k}')
        forward[key] = sorted(shards)
    reverse = {}
    for shard, keys in data['ShardRemainders'].items():
        typed = [tuple(k) for k in keys]
        _require(typed and len(typed) == len(set(typed)), f'invalid shard incidence: {shard}')
        for key in typed:
            reverse.setdefault(key, []).append(shard)
    _require(forward == {k: sorted(v) for k, v in reverse.items()}, 'ledger maps disagree')
    totals = dict(total_shards=data['TotalShards'], closed_shards=data['ClosedShards'])
    _require((len(forward), len(data['ShardRemainders']), sum(map(len, forward.values())),
              sum(len(v) == 1 for v in data['ShardRemainders'].values())) ==
             (data['DistinctKeys'], data['OpenShards'], data['ShardKeyEdges'], data['SingletonShards'])
             and data['TotalShards'] == data['ClosedShards'] + data['OpenShards'], 'ledger counts disagree')
    for key, shards in sorted(forward.items()):
        ar = dict(shards=shards, ledger_totals=totals)
        if key == (19, 2):
            guard = AOE + 'Guards/TreeReceipt.jsonl'
            total = json.loads((repo / guard).read_text(encoding='utf-8-sig').splitlines()[-1])['total']
            ar['rule_audits'] = [dict(id='aoe-guard-historical', rule='abundance guards (net new)',
                unit='historical V22 trees', tested=total['trees'], excluded=total['guard_open_leaves'],
                source=guard, scope='historical measurement across five keys',
                covered_keys=[[19, e] for e in (2, 8, 14, 20, 32)],
                already_closed_hits=total['guard_matches'] - total['guard_open_leaves'])]
        yield _row(key, 'key', 'OPEN', LEDGER, arithmetic=ar,
                   evidence_status='formal_ledger', semantic_class='formal_key')
    # Only explicit whole-key additions in this ledger, not the absent keys or prior rounds.
    fresh = [tuple(k) for k in data['NewKeys']]
    _require(len(fresh) == len(set(fresh)) == data['NewFullKeys'], 'invalid ledger closure additions')
    for key in sorted(fresh):
        _require(key not in forward, f'whole-key exclusion still open: {key}')
        yield _row(key, 'key', 'CLOSED', LEDGER, path=data['Evidence'],
                   arithmetic=dict(ledger_totals=totals), evidence_status='formal_ledger',
                   semantic_class='formal_key')


def _valuation(n, p):
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def _sigma(p, e):
    return (p**(e + 1) - 1) // (p - 1)


def _arithmetic(rows, banned=(), forced=()):
    rows = [list(row) for row in rows]
    _require(len({p for p, _ in rows}) == len(rows) and all(p > 2 and e >= 0 for p, e in rows),
             'invalid arithmetic fixed rows')
    x = prod(p**e for p, e in rows)
    out = prod(_sigma(p, e) for p, e in rows)
    odd = out // (out & -out)
    d = odd // gcd(x, odd)
    gaps = [[p, e - _valuation(out, p)] for p, e in rows]
    bans = sorted(set(banned) | {p for p, e in rows if e == 0})
    known = sorted(set(forced) | {p for p, e in rows if e > 0})
    eulers = [p for p, e in rows if e % 2]
    return dict(fixed_rows=rows, banned_primes=bans, forced_primes=known,
                known_forced_valuations=[[p, _valuation(d, p)] for p in known if d % p == 0],
                euler_fixed=eulers[0] if len(eulers) == 1 else None,
                required_returns=[[p, gap] for p, gap in gaps if gap > 0],
                fixed_mass=str(x), forced_odd_divisor=str(d),
                unpaid_multiplier_cap=str(BOUND // (x * d)), bound_exponent=2400)


def _p19_arithmetic(coord):
    f, h, *trail = coord
    rows = [[19, 30], [T, f], [SECOND[f], h]]
    if f == 2 and trail:
        rows.append([ANCHOR, trail[0]])
        trail = trail[1:]
    _require(len(trail) % 2 == 0, f'malformed P19 coordinates: {coord}')
    rows.extend(zip(trail[::2], trail[1::2]))
    banned, forced = [], []
    if (f, h) == (2, 6):
        banned.append(5)
        forced.extend([3, 13, 43, ANCHOR])
        if prod(_sigma(p, e) % 27 for p, e in rows) % 27 == 0:
            banned.append(7)
    return _arithmetic(rows, banned, forced)


def _cells(mapping):
    pairs = [(int(f), h) for f, hs in mapping.items() for h in hs]
    _require(len(pairs) == len(set(pairs)), 'duplicate second cells')
    return set(pairs)


def _census(data, field, ident, source):
    counts = Counter()
    open_terminals = 0
    pending = [data[field]] if field == 'tree' else list(data[field])
    while pending:
        node = pending.pop()
        if node.get('leaves'):
            pending.extend(node['leaves'])
        elif node['closed']:
            counts[node['why']] += 1
        else:
            open_terminals += 1
    return dict(id=ident, source=source, terminal_counts=dict(sorted(counts.items())),
                open_terminals=open_terminals)


def _spectrum(prior, removed, remaining, label):
    p, x, r = set(prior), set(removed), set(remaining)
    _require((len(p), len(x), len(r)) == (len(prior), len(removed), len(remaining)) and
             not x & r and p == x | r, f'inconsistent spectrum: {label}')


def _axis_paths(data, prefix):
    for exponent in data['open']:
        coord = (*prefix, int(data['owner']), exponent)
        child = data.get(f'owner={exponent}')
        if child:
            yield from _axis_paths(child, coord)
        else:
            yield coord


def _p19(repo):
    local, fresh, archived, h42 = (_load(repo, n) for n in (LOCAL, ORIGINAL, OBLIGATIONS, H42))
    _require(all(tuple(d['key']) == K19 and d['status'] == 'OPEN' for d in (local, fresh, archived))
             and local['official_source'] == LEDGER and fresh['shard'] == local['shard'] == 'P19_I00009'
             and archived['source'] == Path(LOCAL).name,
             'inconsistent P19 source identity')
    cells = _cells(fresh['remaining_cells'])
    _require(cells == _cells(local['seconds_remaining']), 'P19 second-cell snapshots disagree')
    old_triples = [tuple(t) for t in local['h6_triples_remaining']]
    triples = {tuple(t) for t in fresh['remaining_original_triples']}
    _spectrum(old_triples, [tuple(fresh['closed'])], [tuple(t) for t in fresh['remaining_original_triples']], 'h6 original')
    for cell in sorted(cells):
        ar = _p19_arithmetic(cell)
        if cell == (2, 6):
            ar.update(ban_source=H6_BANS, original_triples_remaining=len(triples))
        yield _row(K19, 'second_cell', 'OPEN', ORIGINAL, cell, arithmetic=ar, path=HANDOFF)
    cell_proofs = {14: 'CloseTwelveFourteen', 16: 'CloseTwelveSixteen', 18: 'CloseTwelveEighteen',
                   26: 'CloseTwentySix', 28: 'CloseTwentyEight', 66: 'CloseSixtySix'}
    for h, proof in sorted(cell_proofs.items()):
        _require((12, h) not in cells, 'a handoff exclusion conflicts with the current cell complement')
        yield _row(K19, 'second_cell', 'CLOSED', HANDOFF, (12, h),
                   path=P19 + f'Continuation/{proof}.py', evidence_status='scoped_handoff_exclusion')

    x2 = (2, 6, 2, 719850697, 2)
    cert_path, decic_path, low_path = (X2 + s + 'Receipt.json' for s in ('Certificate', 'Decic', 'EulerLow'))
    cert, decic, low = (_load(repo, n) for n in (cert_path, decic_path, low_path))
    euler_path = X2 + 'EulerFinalReceipt.json'
    euler = _load(repo, euler_path)
    owner = cert['owner']
    _require(tuple(cert['scope']) == tuple(decic['scope']) == x2 and owner == decic['owner']
             and cert['remaining'] == decic['previous'] and tuple(low['scope']) == (*x2, owner, 1),
             'broken x2 handoff chain')
    part, = local['refined_cells']['2,6']['nested']['scopes']['2,719850697,2']['partitions']
    _require(part['open'] == cert['prior_open'] and part['owner'] == owner, 'wrong x2 baseline')
    _spectrum(cert['prior_open'], cert['excluded'], cert['remaining'], 'x2 first cuts')
    _spectrum(decic['previous'], decic['excluded'], decic['remaining'], 'x2 decic cut')
    _spectrum(low['prior'], low['excluded'], low['remaining'], 'x2 Euler low cuts')
    _require(euler['scope'] == low['scope'] and euler['split']['owner'] == low['owner'] and
             euler['remaining'] == low['prior'],
             'wrong x2 Euler low baseline')
    for t in sorted(triples):
        coord = (2, 6, *t)
        ar = _p19_arithmetic(coord)
        ar['ban_source'] = H6_BANS
        if coord == x2:
            ar['rule_audits'] = [dict(id='p19-x2-axis', rule='scoped exact cuts (combined methods)',
                unit='previously open owner heights', tested=len(cert['prior_open']),
                excluded=len(cert['excluded']) + len(decic['excluded']), source=decic_path),
                dict(id='p19-x2-euler-low-axis', rule='scoped fixed-Euler lower-axis cuts',
                     unit='previously open 111753857 heights under owner 9163816273=1',
                     tested=len(low['prior']), excluded=len(low['excluded']), source=low_path)]
            ar['rule_census'] = [_census(d, field, ident, p) for d, field, ident, p in (
                (cert, 'trees', 'p19-x2-certificate', cert_path),
                (decic, 'tree', 'p19-x2-decic', decic_path),
                (low, 'trees', 'p19-x2-euler-low', low_path))]
        yield _row(K19, 'original_triple', 'OPEN', ORIGINAL, coord, arithmetic=ar)
    for t, proof, src in ((tuple(fresh['closed']), fresh['proof'], ORIGINAL),
                           ((2, 719850697, 6), 'Continuation/CloseOriginalSix.py', HANDOFF),
                           ((2, 719850697, 20), 'Continuation/A/H6ProductAxes.py', HANDOFF)):
        _require(t not in triples, 'closed original triple in the open complement')
        yield _row(K19, 'original_triple', 'CLOSED', src, (2, 6, *t),
                   path=P19 + proof, evidence_status='scoped_handoff_exclusion')

    for data, src in ((cert, cert_path), (decic, decic_path), (low, low_path)):
        for e in data['excluded']:
            yield _row(K19, 'axis_value', 'CLOSED', src, (*data['scope'], data['owner'], e),
                       evidence_status='scoped_receipt')
    # v5=6 has component results but no unified leaf replay in the handoff.
    euler_parent = (18, 1, 3, 18, 5)
    for e in (10, 12):
        yield _row(K19, 'axis_value', 'CLOSED', HANDOFF, (*euler_parent, e),
                   path=P19 + 'Continuation/Lead/R6FixedEuler.py',
                   evidence_status='scoped_component_replays' if e == 10 else 'scoped_independent_replay')
    four_squares = (12, 42, 2879327920921, 2, 58777774029199, 2,
                    11514856938241, 2, 12462616249229936551, 2)
    yield _row(K19, 'axis_value', 'CLOSED', H42, four_squares,
               path=P19 + 'Continuation/F/H42FourthPowerEnd.py', evidence_status='scoped_handoff_exclusion')

    # Overlay rather than concatenate: archived obligations include superseded parent scopes.
    archived_rows = {}
    for old in archived['rows']:
        coord = tuple(old['scope'])
        _require(coord not in archived_rows, f'duplicate archived obligation: {coord}')
        archived_rows[coord] = old
    obligations = {}
    for coord, old in archived_rows.items():
        if coord[:2] not in cells or coord[:2] == (12, 42) or \
           (coord[:2] == (2, 6) and (coord[2:5] not in triples or coord[:5] == x2)) or \
           coord in {(*euler_parent, 10), (*euler_parent, 12)}:
            continue
        ar = _p19_arithmetic(coord)
        _require(ar['required_returns'] == [[int(p), v] for p, v in old['required_returns']]
                 and ar['unpaid_multiplier_cap'] == old['unpaid_multiplier_cap']
                 and ar['euler_fixed'] == (int(old['euler_fixed']) if old['euler_fixed'] else None),
                 f'archived arithmetic mismatch: {coord}')
        src = HANDOFF if coord == (*euler_parent, 6) else OBLIGATIONS
        evidence = 'pending_unified_replay' if src == HANDOFF else 'archived_obligation'
        obligations[coord] = (ar, src, evidence)
    overlay = [(coord, H42) for coord in _axis_paths(h42, (12, 42))]
    _require(four_squares not in {coord for coord, _ in overlay}, 'closed fourth square is still open')
    overlay.extend(((*x2, owner, e), decic_path) for e in decic['remaining'] if e != 1)
    overlay.extend(((*low['scope'], low['owner'], e), low_path) for e in low['remaining'])
    for coord, src in overlay:
        _require(coord not in obligations, f'duplicate overlay obligation: {coord}')
        obligations[coord] = (_p19_arithmetic(coord), src, 'scoped_receipt' if src != H42 else 'scoped_checkpoint')
    _require({coord[:2] for coord in obligations} == cells, 'obligations do not cover all open second cells')
    for coord, (ar, src, evidence) in sorted(obligations.items()):
        if coord[:2] == (2, 6):
            ar['ban_source'] = H6_BANS
        yield _row(K19, 'obligation', 'OPEN', src, coord, arithmetic=ar, evidence_status=evidence)


def _projection31(repo):
    post = _load(repo, LINEAR + 'Paired/Post160.json')
    expand = lambda ranges: {(int(i), j) for i, spans in ranges.items() for a, b in spans for j in range(a, b + 1)}
    positive, other = (expand(post[n]) for n in ('remaining_positive', 'remaining_axes'))
    upper = _load(repo, LINEAR + 'PairedUpper518.json')
    cuts = {tuple(k) for k in upper['direct']}
    for packet in (upper, *(_load(repo, LINEAR + f'Paired{n}.json') for n in (536, 535))):
        rows = packet['rows']
        new = {tuple(r['ij']) for r in rows}
        _require(len(new) == len(rows) and not cuts & new and all(r['status'] == 'excluded' for r in rows),
                 'linear Euler exclusion lists overlap or contain unproved rows')
        cuts |= new
    _require(not positive & other and not cuts & other and len(cuts) == 857 and len(cuts & positive) == 811,
             'unexpected linear Euler coordinate union')
    ar = _arithmetic(((31, 268), (3229, 102)), (7, 11, 19))
    ar.update(positive_coordinates=len(positive - cuts), axis_origin_coordinates=len(other),
              euler_exponent=1, euler_position='exterior', q_lower_exclusive=str(post['lower_exclusive']),
              q_upper_exclusive=str(10**518))
    return _row((31, 268), 'euler_projection', 'OPEN', SNAPSHOT, arithmetic=ar,
                path='Research/Dec04Frontier2400/PairedJoin.py', evidence_status='checked_in_projection')


def _edge47(repo):
    source = AOE + 'Edge47/Certificate.json'
    d = _load(repo, source)
    open_exponents = d['hop']['2']['unresolved']
    _require(d['even'] == d['zero_or_overflow_rejects'] + d['legal'] and
             d['legal'] == d['hop']['2']['closed'] + len(open_exponents), 'inconsistent Edge47 partition')
    excluded = d['even'] - len(open_exponents)
    bans = (5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43)
    rows = ((3, 12), (398581, 108), (797161, 1))
    ar = _arithmetic(rows, bans, (47,))
    audits = [dict(id='edge47', rule='direct bans and two-hop pricing', unit='in-size even heights',
                   tested=d['even'], excluded=excluded, source=source, comparison_group='edge47')]
    audits.append(dict(id='edge47-direct', rule='direct bans or fixed-row saturation',
                       unit='in-size even heights', tested=d['even'], excluded=d['zero_or_overflow_rejects'],
                       source=source, comparison_group='edge47', subcriterion_ban37=d['banned37']))
    audits.extend(dict(id=f'edge47-hop-{hop}', rule=f'{hop}-hop pricing (alternatives, nonadditive)',
                       unit='heights passing direct bans/saturation', tested=d['legal'],
                       excluded=d['hop'][str(hop)]['closed'], source=source, comparison_group='edge47')
                  for hop in range(3))
    ar.update(owner=47, remaining_exponents=open_exponents, tested_exponents=d['even'], excluded_exponents=excluded,
              rule_audits=audits)
    yield _row((3, 12), 'ordered_child', 'OPEN', source, (47,), arithmetic=ar)
    for e in open_exponents:
        yield _row((3, 12), 'obligation', 'OPEN', source, (47, e),
                   arithmetic=_arithmetic((*rows, (47, e)), bans))


def extract(repo: Path) -> list[dict]:
    """Read the named checkout sources, validate joins, and return stable unique rows."""
    repo = Path(repo)
    rows = list(_ledger(repo))
    open_keys = {tuple(r['key']) for r in rows if r['status'] == 'OPEN'}
    for key, read_more in ((K19, _p19), ((3, 12), _edge47), ((31, 268), lambda p: [_projection31(p)])):
        if key in open_keys:
            rows.extend(read_more(repo))
    if (13, 6) in open_keys:
        # Explicitly a frozen sampling, not an exhaustive first-fiber complement.
        for e in (4, 126, 130):
            rows.append(_row((13, 6), 'first_fiber', 'OPEN', 'Research/ExactPricing2400/Proof.md', (e,),
                             arithmetic=_arithmetic(((13, 6), (5229043, e)), (7, 11, 19, 31)),
                             evidence_status='frozen_open_sample'))
    seen = {}
    for row in rows:
        key = row['id']
        _require(key not in seen or seen[key] == row, f'conflicting duplicate: {key}')
        seen[key] = row
    return sorted(seen.values(), key=lambda r: (r['key'] != [19, 30], r['key'],
                                               r['scope'] != 'key', r['scope'], r['coordinates']))
