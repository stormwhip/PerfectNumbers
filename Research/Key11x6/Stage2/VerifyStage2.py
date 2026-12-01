"""Strict cold replay of complete and conditional Stage 2 split certificates."""
import argparse, hashlib, json, sys, time
from datetime import datetime
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
H=Path(__file__).resolve().parent
BASE=(H.parent/'Key11x6'/'Verify.py')
if not BASE.is_file():BASE=H.parent/'Verify.py'
s=spec_from_file_location('Key11x6Verifier',BASE);V=module_from_spec(s);s.loader.exec_module(V)


def main():
    if not __debug__:raise SystemExit('remove -O and -OO')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',required=True,type=Path);p.add_argument('--seconds',type=int,default=1200);p.add_argument('--deadline',type=datetime.fromisoformat);p.add_argument('--output',type=Path);p.add_argument('files',nargs='+',type=Path);a=p.parse_args()
    start=time.monotonic();V.DEAD=time.time()+a.seconds
    if a.deadline:
        assert a.deadline.tzinfo is not None
        V.DEAD=min(V.DEAD,a.deadline.timestamp())
    V.bind(a.repo)
    prior={32,72,88,100,108,126}
    summary=V.R/'GeminiMorning2400/Key11x6/Summary11x6.json'
    hist=V.R/'FlashOvernight2400/Keys11/Residual.json'
    frozen=V.R/'GeminiMorning2400/Key11x6/Certs'
    fs,tail=V.independent_dom([(11,6)],45319,(),())
    a0=set(json.loads(hist.read_bytes())['keys']['11:6']['accepted'])
    a1={int(k) for name in ('SingleFibers11x6','SplitFibers11x6') for k in json.loads((frozen/(name+'.json')).read_bytes())}
    assert len(fs)==98 and tail==514 and len(a0)==21 and len(a1)==36 and not (a0&a1)
    untouched=set(fs)-a0-a1
    assert len(untouched)==41 and untouched==set(json.loads(summary.read_bytes())['remaining_fibers']) and prior<=untouched
    remain=untouched-prior;assert len(remain)==35
    results=[]
    status_cases={'forest','split','split35','ban5','ban5_conflict','conflict'}
    for cand in a.files:
        V.tick();assert cand.resolve().parent==H
        raw=cand.read_bytes();d=json.loads(raw);rows=tuple(map(tuple,d['rows']));pr=tuple(d.get('pr',[]));ab=tuple(d.get('ab',[])); f=rows[1][1]
        assert len(rows)>=2 and rows[:2]==((11,6),(45319,f)) and f in remain
        assert (pr,ab) in [((),()),((),(3,)),((),(5,)),((3,),(5,))]
        ck=V.Verify(d.get('pocklington',{}),d.get('ecpp',{}))
        assert all(ck.prim.prime(q) for q,k in rows)
        intrinsic_ban=False
        if ab==(5,):
            V.certify_ban5(list(rows),pr,())
            if not pr and len(rows)==2: intrinsic_ban=True
        for i,(q,k) in enumerate(rows[2:],2):
            assert k in V.independent_dom(list(rows[:i]),q,pr,ab)[0],(q,k)
        assert d['proof']['method'] in status_cases
        proof=ck.verify(list(rows),pr,ab,d['proof'],allow_partial=True)
        if 'domain' in proof:
            assert len(proof['open']) < len(proof['domain']), 'empty claimed exclusion'
        if len(rows)==2 and not pr and (not ab or intrinsic_ban) and not proof.get('open'):
            label='VERIFIED_COMPLETE_FIBER'
        else:
            label='VERIFIED_EXACT_SUBDOMAIN'
        result=dict(file=cand.name,sha256=hashlib.sha256(raw).hexdigest(),rows=rows,present=pr,absent=ab,status=label,replay=proof)
        results.append(result);print(cand.name,label,proof.get('open',[]),flush=True)
    full=sorted({v['rows'][1][1] for v in results if v['status']=='VERIFIED_COMPLETE_FIBER'})
    receipt=dict(key=[11,6],prior_complete_fibers=63,new_complete_fibers=full,updated_open_fibers=sorted(remain-set(full)),whole_key_closed=False,seconds=round(time.monotonic()-start,3),results=results)
    if a.output:
        assert a.output.resolve().parent==H and a.output.resolve() not in {p.resolve() for p in a.files}
        a.output.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':main()
