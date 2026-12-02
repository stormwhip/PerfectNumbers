"""Root (13,4), canonical first fibers; replay only the pinned 61-cell complement."""
import argparse
from hashlib import sha256
import json
from math import gcd
from pathlib import Path
import runpy
import sys

HERE=Path(__file__).resolve().parent
R=HERE.parents[1]
sys.path[:0]=[str(R/'ProofTreeV22'),str(R/'Night2400')]
import Verify
from BigPrime import load_registry,prime64
from VerifyFibers import C,live
P,E,AXIS=13,4,30941
BANS=(19,7,11,31)
B=10**2400
FILES={
 'AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json':'bf6fe83d89c3c7a49f2d679f82526ae79f6e0926fea2781569b722e04c20fabd',
 'CrossKeys2400/ReplayLarge.json':'cb0bc906b8b9a25415afd440490b7ad3a60fdb9d93145aca048c5db1d4cffbdf',
 'CrossKeys2400/FiberPacket13x4.json.gz':'2890a70b7edaf7369ec005bc09f5ef4e8c1469638a33985a747badb568997a66',
 'UnifiedEvening2400/Matrix/EulerOdd/Net.json':'a0e1578df06d8b92b67793cb7b243fefcf1153605d6f619047270d65f2ec664a',
 'ProofTreeV22/Fiber172.py':'2d1d89a6eb5768a93f843540ce773ec66a645865ceea8ec237daaaee20331903',
 'UnifiedEvening2400/Matrix/EulerOdd/Surplus.json':'066344ead23468c67461eb6260b5721144aba99161b81c22eee6b88ed86e8ee4',
 'UnifiedEvening2400/Matrix/EulerOdd/Child105.py':'5750994ffc5532f8213e8ae12f02378bdc8d7df77dbdca0555cd51f3e7ea306f',
}


def sigma(p,f):return (p**(f+1)-1)//(p-1)


def domain(q):
    assert q==AXIS==sigma(P,E) and prime64(q)
    assert tuple(C.ORDER[:C.ORDER.index(P)])==BANS
    vals=[]; f=1
    parent=C.State([(P,E)])
    while P**E*q**f<=B:
        x=P**E*q**f
        t=q*sigma(q,f)
        odd=t//(1+f%2)
        ok=(f%2==0 or f%4==q%4==1) and t<=2*x and odd%P**(E+1) and odd%q**(f+1) and all(odd%p for p in BANS) and x*(odd//gcd(odd,x))<=B
        assert bool(ok)==(parent.possible(q,f,1) and live(C.State([(P,E),(q,f)])))
        if ok: vals.append(f)
        f+=1
    assert f==534 and len(vals)==122
    return vals,f


def history(vals):
    data=[]
    for filename,expected in FILES.items():
        raw=(R/filename).read_bytes()
        if not filename.endswith('.gz'): raw=raw.replace(b'\r\n',b'\n')
        assert sha256(raw).hexdigest()==expected
        if filename.endswith('.json'): data.append(json.loads(raw))
    forest,cross,net,surplus=data
    a=forest['13:4']; assert a['pivot']==AXIS
    orig=set(a['accepted']); assert len(orig)==28 and set(a['remaining'])==set(vals)-orig
    x=next(r for r in cross['records'] if r['key']==[P,E]); more=set(x['new_complete'])
    assert len(more)==11 and not orig&more and set(x['remaining'])==set(vals)-orig-more
    n=net['13:4']; even=set(n['even']); odd=set(n['odd'])
    assert len(even)==16 and len(odd)==9 and all(f%2==0 for f in even) and all(f%2==1 for f in odd)
    prior=orig|more
    assert even&prior=={186,196,226,228,240} and odd&prior=={185}
    assert 172 not in prior|even|odd
    assert {int(f) for f,row in surplus['13:4'].items() if row[1]}=={101}
    assert not {101,105}&(prior|even|odd|{172})
    covered=prior|even|odd|{101,105,172}; assert covered<=set(vals) and len(covered)==61
    return covered, set(vals)-covered


def seed(q,f):
    assert q==AXIS
    return f'V22SEED1\nbound 2400\nexact {P} {E}\nexact {q} {f}\n'+''.join(f'ban {p}\n' for p in BANS)


def main():
    assert __debug__
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare',action='store_true')
    args=parser.parse_args()
    vals,tail=domain(AXIS)
    covered,rem=history(vals)
    if args.prepare:
        w=HERE/'Work'; w.mkdir(exist_ok=True)
        for f in sorted(rem): (w/f'F{f}.seed').write_text(seed(AXIS,f),encoding='ascii')
        return
    rp=HERE/'Registry.json'; reg=load_registry(rp) if rp.exists() else None
    new=set()
    for path in sorted((HERE/'Certificates').glob('F*.v22')):
        f=int(path.stem[1:]); assert f in rem and f not in new and path.stem==f'F{f}'
        result=Verify.verify_summary(seed(AXIS,f),path.read_text(encoding='ascii'),registry=reg,collect_open=False)
        assert result.proved and not result.open_leaves
        new.add(f)
        print(json.dumps({'f':f,'closed_leaves':result.closed_leaves,'operators':result.operators}),flush=True)
    assert new=={81,93,122,140,158}
    nested_path=HERE/'F168'/'SecondPivot'
    nested=runpy.run_path(str(nested_path/'Check.py'))['verify'](nested_path/'Split.json')
    assert nested==json.loads((nested_path/'Receipt.json').read_bytes())
    complete=set(nested['new_complete'])
    assert complete=={168} and complete<=rem and not complete&new
    new|=complete
    f166_path=HERE/'NextEven'/'FinalResidual'
    f166=runpy.run_path(str(f166_path/'Check.py'))['verify'](f166_path/'Packet.json')
    assert f166==json.loads((f166_path/'Receipt.json').read_bytes()) and not f166['remaining']
    complete=set(f166['new_complete'])
    assert complete=={166} and complete<=rem and not complete&new
    new|=complete
    f162_path=HERE/'F162'/'Trailing10'
    f162=runpy.run_path(str(f162_path/'Check.py'))['verify'](f162_path/'Packet.json')
    assert f162==json.loads((f162_path/'Receipt.json').read_bytes())
    complete=set(f162['new_complete'])
    assert complete=={162} and complete<=rem and not complete&new
    new|=complete
    f138_path=HERE/'F138'
    f138=runpy.run_path(str(f138_path/'Check.py'))['verify'](f138_path/'Packet.json')
    assert f138==json.loads((f138_path/'Receipt.json').read_bytes()) and not f138['result']['remaining']
    complete=set(f138['new_complete'])
    assert complete=={138} and complete<=rem and not complete&new
    new|=complete
    f136_path=HERE/'F136'/'Trailing6'
    f136=runpy.run_path(str(f136_path/'Check.py'))['verify'](f136_path/'Packet.json')
    assert f136==json.loads((f136_path/'Receipt.json').read_bytes()) and not f136['remaining']
    complete=set(f136['new_complete'])
    assert complete=={136} and complete<=rem and not complete&new
    new|=complete
    assert len(covered|new)==71 and len(rem-new)==51
    summary={'key':[P,E],'pivot':AXIS,'bans':BANS,'domain':vals,'tail':tail,'historical_closed':sorted(covered),
             'pinned_residual':sorted(rem),'new_closed':sorted(new),'open':sorted(rem-new)}
    assert json.loads(json.dumps(summary))==json.loads((HERE/'Receipt.jsonl').read_bytes().splitlines()[-1])
    print(json.dumps(summary),flush=True)


if __name__=='__main__':main()
