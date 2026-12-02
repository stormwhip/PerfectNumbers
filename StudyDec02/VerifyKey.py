"""Isolated proof-component replay and disjoint key -> singleton shard projection.
Default relies on baseline-accepted complete firsts. --history also re-runs PR26 packets.
"""
import argparse,gzip,json,subprocess,sys,time,hashlib
from pathlib import Path
from ast import literal_eval
H=Path(__file__).resolve().parent;R=H.parent;K=(11,18);OLD=R/'Research/CrossKeys2400';sys.path.insert(0,str(OLD));import Verify as V
if not __debug__:raise RuntimeError('assertions required')
sys.set_int_max_str_digits(0)
def run(path,*args):
    cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(path),*map(str,args)];p=subprocess.run(cmd,cwd=R,capture_output=True,check=True);return json.loads(p.stdout)
def covered():
    stages={};start=time.monotonic();V.bind(R);T=V.PIVOTS[K];Z=3349427;kc,kt=V.children([K],T);assert len(kc)==37 and kt==127;led=json.loads((R/'Research/AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json').read_bytes())['11:18'];old=set(led['accepted'])|{9};assert len(old)==16
    # These are the accepted PR26 packets. Counts are calculated from their claims, not the narrative total.
    for name in ['Packet','Supplement','04','05','10','12','22','24']:
        doc=json.load(gzip.open(OLD/f'Fiber{name}11x18.json.gz' if name in ('Packet','Supplement') else OLD/f'Fiber{name}x11x18.json.gz'));assert tuple(doc['key'])==K;fs=set(map(int,doc['claims']));assert not old&fs;old.update(fs)
    for f in [36,42,46]:
        receipt=json.loads((OLD/f'ReplayFull{f}x11x18.json').read_bytes());assert receipt['closed']==[f] and tuple(receipt['key'])==K and f not in old;old.add(f)
    assert set(kc)-old=={1,2,8,30}
    t=time.monotonic();a=run(H/'Low/AxisReplay.py');assert a['first']==1 and a['complete'] and not a['open'];stages['f1']=a['sha256'];b=run(H/'Low/Support.py',H/'Low/Whole2.json.gz');assert b['whole']==[2];stages['f2']=b['sha256'];c=run(H/'Low/Replay.py',H/'Low/Whole8.json.gz',H/'Low/Axis30.json.gz');assert c['whole']==[8];stages.update({k:data['sha256'] for k,data in c['records'].items()});axis=c['records']['Axis30.json.gz']['proofs']['30'];assert axis['pivot']==Z
    m=run(H/'Main18/Replay.py','--old');stages['branch_packet']=m['sha256'];assert m['cold_old'];q=next(v for v in m['axes'] if v['f']==30 and v['second']==22 and v['pivot']==461);ds,tail=V.children([K,(T,30),(Z,22)],461);assert len(ds)==81 and set(q['closed'])==set(ds)-{2,162} and set(q['remaining'])=={2,162}
    u=run(H/'Low/Exterior.py');v=run(H/'Low/Price162.py');assert u['whole_cell'] and v['whole_cell'] and u['rows']==[[11,18],[T,30],[Z,22],[461,2]] and v['rows']==[[11,18],[T,30],[Z,22],[461,162]];stages['exterior']=u['sha256'];assert set(ds)==set(q['closed'])|{2,162}
    # 26 old exact second cases, plus six uniquely covered residuals (24 has two certificates).
    full=set(axis['partial_closed'])|{r[1] for r in m['full_second'] if r[0]==30}|{22};md,mt=V.children([K,(T,30)],Z);old30=json.load(gzip.open(OLD/'Fiber30Partial11x18.json.gz'))['claims']['30'];assert md==old30['domain'] and mt==old30['tail'] and set(map(int,old30['cases']))==set(md)-full and full=={4,6,22,24,46,60}
    assert set(kc)==old|{1,2,8,30};ledger=json.loads((R/'Research/GeminiMorning2400/OpenFrontier.json').read_bytes());kts=ledger['KeyToShards'];sh='P11_I00006';assert kts['11,18']==[sh];srs={k:{tuple(x) for x in v} for k,v in ledger['ShardRemainders'].items()};assert srs[sh]=={K};after={k:v-{K} for k,v in srs.items() if v-{K}};assert len(after)==34 and len(srs)==35 and set(srs)-set(after)=={sh};
    published=json.loads((H/'OpenFrontier.json').read_bytes());assert {s:set(map(tuple,v)) for s,v in published['ShardRemainders'].items()}==after and published['KeyToShards']=={k:v for k,v in kts.items() if k!='11,18'}
    return dict(baseline='adbccdcd623613113c469da8b53f91bcd21f213a',key=K,first_domain=kc,tail=kt,baseline_firsts=len(old),new_firsts=[1,2,8,30],remaining=[],whole_key=True,closed_shard=sh,root11_open_after=[k for k in after if k.startswith('P11_')],research_frontier=dict(closed=3072-len(after),total=3072,open=len(after),distinct_keys=len(set.union(*after.values())),singleton_shards=sum(len(v)==1 for v in after.values()),shard_key_edges=sum(map(len,after.values()))),f30=dict(second_domain=len(md),second_tail=mt,old=26,new=sorted(full),axis22=len(ds),axis22_tail=tail,axis22_separate=[2,162]),artifacts=stages,wall=time.monotonic()-start)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--history',action='store_true');a=p.parse_args();out=covered();
    if a.history:
        cmd=[sys.executable,'-I','-S','-B',str(OLD/'ScopeDigest.py'),'--repo',str(R),'--without-large'];s=literal_eval(subprocess.check_output(cmd,cwd=R).decode());assert next(x for x in s['keys'] if tuple(x['key'])==K)['remaining']==[1,2,8,30];out['pr26_cold']=True
    print(json.dumps(out,indent=2))
