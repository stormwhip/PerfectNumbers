"""Generate the public dashboard from the selected Git mainline."""

import argparse
from collections import Counter
import csv
import json
from datetime import datetime
from pathlib import Path
import re
import shutil
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
STUDY_LEDGER = 'StudyDec02/OpenFrontier.json'
NEW_STUDY_LEDGER = 'StudyDec02/Key11x16/OpenFrontier.json'
KEY_11X6_LEDGER = 'StudyDec02/Key11x6/OpenFrontier.json'
STUDY_LEDGERS = (STUDY_LEDGER, NEW_STUDY_LEDGER, KEY_11X6_LEDGER)
LEDGERS = (':(glob)Research/*/OpenFrontier.json', *STUDY_LEDGERS)
CENSUS = 'Research/FermatRootValuation/Results.csv'
GITHUB = 'https://github.com/stormwhip/PerfectNumbers'

# The milestones preceding the machine-readable OpenFrontier ledgers.
MILESTONES = [
    ('26cb81d5', 1805, '根 3、5 赋值与来源'),
    ('7cceb374', 1851, '批量来源与因子链'),
    ('af56fcd3', 1869, '指标容量'),
    ('64e830c9', 2015, 'Teichmüller 提升'),
    ('652c1f27', 2027, 'Gemini 批次并集'),
    ('3b50576b', 2192, '来源间隙与多根因子链'),
    ('f2885e86', 2646, '夜间并集'),
    ('6732a1a8', 2666, '11 月 25 日上午'),
    ('ec84fbbd', 2868, '11 月 25 日午间'),
    ('2b53c830', 2974, '11 月 26 日主线基线'),
    ('49b19bbd', 2990, '晚间增量 · PR #7'),
    ('65891c45', 3003, '夜间增量 · PR #8'),
    ('79781fc0', 3004, 'Gemini 精确键 (13,508)'),
]

EARLY_REMAINDER = 'Research/GeminiFrontier/ShardToKeys.json'
DEFAULT_MODEL = 'GPT 6.2 Astra'
HISTORICAL_ATTRIBUTION_TIP = '78de878a'


def git(*args):
    return subprocess.check_output(['git', '-C', str(ROOT), *args], encoding='utf-8')


def commit_info(ref):
    sha, timestamp, title = git('show', '-s', '--format=%H%x09%cI%x09%s', ref).rstrip().split('\t', 2)
    return dict(sha=sha, timestamp=timestamp, title=title, url=f'{GITHUB}/commit/{sha}')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_ledger(commit, filename, catalog):
    ledger = json.loads(git('show', f'{commit}:{filename}'))
    if filename in STUDY_LEDGERS:
        require(ledger['scope'] == 'RESEARCH_FRONTIER', 'Unexpected study ledger scope')
        require(ledger['closed'] + ledger['open'] == len(catalog), 'Study ledger total disagrees with census')
        ledger.update(TotalShards=len(catalog), ClosedShards=ledger['closed'],
                      OpenShards=ledger['open'], DistinctKeys=ledger['distinctKeys'],
                      SingletonShards=ledger['singletonShards'], ShardKeyEdges=ledger['shardKeyEdges'],
                      GlobalStatus='INCOMPLETE_FRONTIER')
    remainder = ledger['ShardRemainders']
    require(remainder.keys() <= catalog.keys(), 'Frontier contains an unknown canonical shard')
    keys = set()
    for shard, pairs in remainder.items():
        unique = {tuple(pair) for pair in pairs}
        require(pairs and len(unique) == len(pairs), f'Invalid remainder for {shard}')
        require(all(p == catalog[shard] and e > 0 for p, e in unique),
                f'Unexpected root or exponent for {shard}')
        keys.update(unique)
    require(len(catalog) == ledger['TotalShards'], 'Census and frontier totals disagree')
    counts = dict(ClosedShards=len(catalog) - len(remainder), OpenShards=len(remainder),
                  DistinctKeys=len(keys), SingletonShards=sum(len(rows) == 1 for rows in remainder.values()))
    for field, count in counts.items():
        require(ledger[field] == count, f'{field} disagrees with the frontier projection')
    if 'ShardKeyEdges' in ledger:
        require(ledger['ShardKeyEdges'] == sum(map(len, remainder.values())), 'Invalid edge count')
    return ledger, keys


def document(commit, path):
    return json.loads(git('show', f'{commit}:{path}'))


def permalink(commit, path):
    return f'{GITHUB}/blob/{commit}/{path}'


def attribution(closed_ids, early_closed, first_closures, human_ids):
    """Record exceptions by ID, then apply the owner's historical attribution."""
    registry = json.loads((HERE / 'Attribution.json').read_text(encoding='utf-8'))
    entries = {}
    for event in registry['batches']:
        path = event['record']
        if 'at_closure_of' in event:
            sha = first_closures.get(event['at_closure_of'])
            if sha is None:
                continue
        else:
            sha = commit_info(event['commit'])['sha']
        record = document(sha, path)[event['field']]
        ids = [item['id'] if isinstance(item, dict) else item for item in record]
        require(len(ids) == event['count'] and len(set(ids)) == len(ids), f'Bad attribution batch {path}')
        if event['epoch'] == 'early':
            before_ref, before_path, *field = event['before']
            before = document(before_ref, before_path)
            prior_open = {item['id'] for item in before[field[0]]} if field else set(before)
            require(set(ids) <= prior_open, f'Historical attribution includes a previously closed shard in {path}')
        for shard in ids:
            require(shard not in entries, f'Duplicate attribution for {shard}')
            if event['epoch'] == 'early':
                require(shard in early_closed, f'{shard} did not close in the historical ledger')
            else:
                require(first_closures.get(shard) == sha, f'{shard} did not close in {sha}')
            entries[shard] = dict(model=event['model'], evidence=permalink(sha, path), reason=event['reason'])
    historical = set(git('rev-list', '--first-parent', HISTORICAL_ATTRIBUTION_TIP).splitlines())
    return {
        shard: entries.get(shard, dict(model='Human', reason='baseline BASE_SIZE census') if shard in human_ids else dict(model=DEFAULT_MODEL, reason='owner-historical-attribution')
                           if shard in early_closed or first_closures.get(shard) in historical
                           else dict(model='待核实', reason='awaiting-attribution'))
        for shard in sorted(closed_ids)
    }


def research_series(ref, keys):
    """Read selected comparable conditional domains from published research packets."""
    series = []
    for row in json.loads((HERE / 'Frontier.json').read_text(encoding='utf-8')):
        if tuple(row['key']) not in keys:
            continue
        samples = []
        for sample in row['samples']:
            src = sample['source']
            revisions = git('log', '-1', '--first-parent', '--format=%H', ref, '--', src).splitlines()
            if not revisions:
                continue
            sha = revisions[0]
            review = sample.get('review')
            if review:
                audits = git('log', '-1', '--first-parent', '--format=%H', ref, '--', review).splitlines()
                if not audits:
                    continue
                audit = audits[0]
            value = document(sha, src)
            for key in sample['at']:
                if isinstance(value, list) and isinstance(key, str):
                    value = next(item for item in value if item.get('key') == key)
                else:
                    value = value[key]
            if sample.get('count_list'):
                require(type(value) is list, f'Expected a list of remaining obligations in {src}')
                value = len(value)
            require(type(value) is int and value >= 0, f'Invalid frontier observation {src}')
            require('total' not in row or value <= row['total'], f'Out-of-domain observation {src}')
            samples.append(dict(commit_info(audit if review else sha), value=value,
                                evidence=permalink(audit, review) if review else permalink(sha, src)))
        if samples:
            samples.sort(key=lambda sample: datetime.fromisoformat(sample['timestamp']))
            item = {k: v for k, v in row.items() if k not in {'samples', 'proof'}}
            proof = row['proof']
            if git('ls-tree', '--name-only', ref, '--', proof).strip():
                item['proofUrl'] = permalink(commit_info(ref)['sha'], proof)
            series.append(dict(item, samples=samples))
    return series


def build(ref):
    tip = commit_info(ref)
    rows = csv.DictReader(git('show', f'{ref}:{CENSUS}').splitlines())
    catalog = {}
    initial_result = {}
    census_rows = {}
    for row in rows:
        shard, prime = row['shard'], int(row['p'])
        require(re.fullmatch(rf'P{prime}_I\d{{5}}', shard) and shard not in catalog,
                f'Invalid canonical shard {shard}')
        catalog[shard] = prime
        initial_result[shard] = row['result']
        census_rows[shard] = row
    require(len(catalog) == 3072, 'The canonical census must contain 3,072 unique shards')

    # Read changes along main's first parents so branch experiments never enter the chart.
    # On merges, diff explicitly against the first parent to resolve new ledger paths.
    revisions = git('log', '--first-parent', '--format=%H', ref, '--', *LEDGERS).splitlines()
    require(bool(revisions), 'No mainline frontier ledger found')
    history = [dict(commit_info(sha), closed=closed, label=label) for sha, closed, label in MILESTONES]
    early_remainder = document('79781fc0', EARLY_REMAINDER)
    early_closed = set(catalog) - early_remainder.keys()
    require(len(early_closed) == history[-1]['closed'], 'Historical closure ledger disagrees with milestones')
    first_closures = {}
    previous_remainder = early_remainder
    latest = None
    for revision in reversed(revisions):
        changes = git('diff', '--name-only', '--diff-filter=AM', f'{revision}^1', revision, '--', *LEDGERS)
        candidates = changes.splitlines()
        if not candidates:
            continue
        require(len(candidates) == 1, f'Multiple frontier ledgers changed in {revision}')
        filename = candidates[0]
        ledger, keys = read_ledger(revision, filename, catalog)
        stamp = commit_info(revision)
        snapshot = dict(stamp, closed=ledger['ClosedShards'], keys=len(keys))
        remaining = ledger['ShardRemainders']
        for shard in previous_remainder.keys() - remaining.keys():
            first_closures.setdefault(shard, revision)
        if remaining != previous_remainder:
            history.append(snapshot)
        previous_remainder = remaining
        latest = (stamp, filename)

    require(latest is not None, 'No active frontier ledger found')
    snapshot, filename = latest
    ledger, keys = read_ledger(ref, filename, catalog)
    remainder = ledger['ShardRemainders']
    totals = Counter(catalog.values())
    opens = Counter(catalog[shard] for shard in remainder)
    by_root = [
        dict(root=p, total=totals[p], open=opens[p], keys=sum(q == p for q, _ in keys))
        for p in sorted(totals)
    ]
    closed_ids = set(catalog) - remainder.keys()
    human_ids = {s for s, result in initial_result.items() if result == 'BASE_SIZE'} & closed_ids
    credits = attribution(closed_ids, early_closed, first_closures, human_ids)
    counts = Counter(row['model'] for row in credits.values())
    require(set(credits) == closed_ids and sum(counts.values()) == ledger['ClosedShards'], 'Invalid attribution coverage')
    require(history[-1]['closed'] == len(closed_ids), 'History and current ledger disagree')
    require(all(datetime.fromisoformat(a['timestamp']) <= datetime.fromisoformat(b['timestamp'])
                for a, b in zip(history, history[1:])), 'History must be ordered by publication time')
    frontier = [dict(root=p, exponent=e, shards=[s for s, pairs in remainder.items() if [p, e] in pairs])
                for p, e in sorted(keys)]
    ratings = json.loads((HERE / 'DifficultyReviews.json').read_text(encoding='utf-8'))
    require(set(ratings) <= set(catalog), 'Difficulty reviews contain an unknown shard')
    def difficulty(shard):
        # Intervals represent unassessed ratings, never default unknowns to zero.
        k = len(remainder.get(shard, []))
        dimensions = {name: [0, 10] for name in ('B', 'M', 'G', 'E')}
        source = None
        status = 'unassessed'
        if initial_result[shard] in ('BASE_SIZE', 'BASE_FORBIDDEN') and shard not in remainder:
            dimensions = {name: [0, 0] for name in dimensions}
            source = permalink(tip['sha'], CENSUS)
            status = 'direct_size' if initial_result[shard] == 'BASE_SIZE' else 'direct_forbidden'
        elif initial_result[shard] == 'VALUATION' and shard not in remainder:
            require(int(census_rows[shard]['floor_log10_bound']) >= 2400,
                    f'Uncertified size bound for {shard}')
            dimensions['G'] = [0, 0]
            source = permalink(tip['sha'], CENSUS)
            status = 'partial_size'
        review = ratings.get(shard)
        if review and review.get('keys') == [e for _, e in remainder.get(shard, [])]:
            require(review.get('reviewer') and review.get('evidence') and
                    all(review.get('reasons', {}).get(name) for name in dimensions),
                    f'Missing rating provenance for {shard}')
            for name in dimensions:
                value = review['ratings'][name]
                require(type(value) in (int, float) and 0 <= value <= 10, f'Invalid {name} for {shard}')
                dimensions[name] = [value, value]
            source = review['evidence']
            require(source.startswith(GITHUB + '/'), f'Unexpected rating evidence URL for {shard}')
            status = 'reviewed'
        weights = {'B': 3, 'M': 2.5, 'G': 2, 'E': 1.5}
        key_term = min(10, 2 * k)
        lo = sum(weights[name] * bounds[0] for name, bounds in dimensions.items()) + key_term
        hi = sum(weights[name] * bounds[1] for name, bounds in dimensions.items()) + key_term
        return dict(low=lo, high=hi, dimensions=dimensions, keys=k, keyTerm=key_term,
                    status=status, evidence=source, category=initial_result[shard],
                    reviewer=review['reviewer'] if status == 'reviewed' else None,
                    reasons=review['reasons'] if status == 'reviewed' else None)

    return dict(
        series=research_series(ref, keys), frontier=frontier, latest=snapshot, source=tip,
        ledgerUrl=permalink(tip['sha'], filename),
        status=ledger['GlobalStatus'], total=len(catalog), open=len(remainder), closed=ledger['ClosedShards'],
        keys=len(keys), singletons=ledger['SingletonShards'], roots=by_root, history=history,
        contributors=[dict(model=model, closed=count) for model, count in counts.most_common() if model],
        attribution=credits,
        shards=[dict(id=shard, root=p, exponents=[e for _, e in remainder.get(shard, [])], difficulty=difficulty(shard))
                for shard, p in sorted(catalog.items(), key=lambda item: (item[1], item[0]))],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ref', default='HEAD')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--attribution-out', type=Path, help='Write the internal per-shard attribution audit separately')
    args = parser.parse_args()
    data = build(args.ref)
    attribution_rows = data.pop('attribution')
    args.out.mkdir(parents=True, exist_ok=True)
    for source, target in [('Index.html', 'index.html'), ('Style.css', 'style.css'), ('App.js', 'app.js')]:
        shutil.copyfile(HERE / source, args.out / target)
    (args.out / 'data.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n',
                                      encoding='utf-8')
    if args.attribution_out:
        args.attribution_out.write_text(json.dumps(attribution_rows, ensure_ascii=False, indent=2) + '\n',
                                        encoding='utf-8')
    print(f"{data['closed']}/{data['total']} closed, {data['open']} open, {data['keys']} exact keys")


if __name__ == '__main__':
    main()
