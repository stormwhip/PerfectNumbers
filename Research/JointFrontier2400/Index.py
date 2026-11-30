"""Check the round's input matrix against both directions of the frozen projection."""
import csv,json,sys
from pathlib import Path
R=Path(__file__).resolve().parent
P=R.parent
BASE='54c149443ca2260de1838bf0aa412b3c31555ba2'
M=P/'UnifiedEvening2400/Matrix'
def load(p):return json.loads(p.read_bytes())
def build():
    ledger=load(P/'Root19x358/OpenFrontier.json');rev={}
    for s,keys in ledger['ShardRemainders'].items():
        assert len(keys)==len(set(map(tuple,keys)))
        for p,e in keys:rev.setdefault((p,e),[]).append(s)
    assert {f'{p},{e}':sorted(v) for (p,e),v in rev.items()}=={k:sorted(v) for k,v in ledger['KeyToShards'].items()}
    assert (len(rev),sum(map(len,rev.values())),len(ledger['ShardRemainders']),sum(len(x)==1 for x in ledger['ShardRemainders'].values()))==(47,51,38,30)
    curr={tuple(r['key']):r for r in load(M/'Current.json')}; hist={tuple(r['key']):r for r in load(M/'Rows.json')}
    with (M/'Uniform.tsv').open(encoding='utf8') as f: floors={(int(r['p']),int(r['e'])):int(r['floor_log10']) for r in csv.DictReader(f,delimiter='\t')}
    rows=[]
    for k,shards in sorted(rev.items()):
        h,c=hist[k],curr[k]; assert sorted(shards)==sorted(c['shards'])
        rows.append(dict(key=k,shards=sorted(shards),forbidden=h['forbidden'],cyclotomic_indices=h['indices'],known_small_valuations=h['small_factor_valuations'],root_output_prime=h['root_output_prime'],roadblock=h['roadblock'],method_classes=h['method_classes'],uniform_floor_log10=floors[k],gap_from_reported_uniform_floor=2400-floors[k],historical_scope=h['reported_prefix_or_condition'],conditional_refs=c['additional_conditional_refs'],frozen_evidence_ids=c['frozen_astra_ids'],current_note=c['note'],deep_prefix_count=12 if k==(19,432) else None,euler_and_abundance_scope='See keyed row and actual referenced hypotheses; unquantified gaps are unknown.'))
    return dict(baseline=BASE,kind='input, not updated results',matrix_reference='Research/UnifiedEvening2400/Matrix/Current.json (references relative to UnifiedEvening2400)',rows=rows)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Require assertions')
    p=R/'Shared/Frontier.json'; text=json.dumps(build(),ensure_ascii=False,indent=2)+'\n'
    if sys.argv[1:]==['--write']:p.write_text(text,encoding='utf8')
    assert json.loads(text)==load(p);print('PASS input matrix: 47 keys, 51 links, 38 open, 30 singletons')
