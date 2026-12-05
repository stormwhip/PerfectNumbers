"""Exact positive-three 36 mandatory-five branches, with local abundance propagation."""
from argparse import ArgumentParser
from fractions import Fraction
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1Budget48 import E
from H1AbundanceBudget import costs,pareto
from H1DiscountBudget import anonymous,combined
from H1ForcedGuard import guard as forced_guard
from H1BudgetHeights import FACTORS
from H1LocalSupport import tighten
from H1Ordinary5 import run as mandatory_five


def run(cutoff=1103, subset=(), *, height=36, stronger=None):
    E.FACTORS[height]=FACTORS[height]
    (axis,)=mandatory_five((height,)); assert axis['scope']==[18,1,height] and axis['owner']==5
    es=list(subset or axis['open']); assert len(set(es))==len(es) and set(es)<=set(axis['open'])
    notes={}
    def joint(P,fixed,bans,L,X,D,U,parity,gaps,J,A,ps,named):
        finite=tighten(P,fixed,D,parity,parity,U,bans,(p for p in ps if p<L))
        if finite is None:
            notes[fixed[5]]='strict_support'
            # The hypothesis space at this exact leaf is empty; any finite lower bound is valid.
            return Fraction((P.B+1)**2,X**2*P.T**(4*J)*L**(4*A))
        newb,mins,_=finite
        caps=(J,A,*gaps.values()); dp={(0,)*len(caps):1}
        moduli=tuple(q**(g+1) for q,g in gaps.items())
        for p,u in mins.items():
            pw=p**u; room=U*p**parity[p]; d=p-1; col={}
            while pw<=room:
                j,a=P.return_t(p,u),P.return_3(p,u)
                if j<=J and a<=A:
                    z=tuple(((pow(p,u+1,m*d)-1)%(m*d))//d for m in moduli)
                    if all(z) and all(pow(p,u+1,b*d)!=1 for b in newb):
                        v=(j,a,*(P.val(s,q) for s,q in zip(z,gaps)))
                        col.setdefault(v,pw)
                u+=2; pw*=p*p
            fresh={}
            for v,w in dp.items():
                for vv,ww in col.items():
                    c=tuple(i+k for i,k in zip(v,vv)); weight=w*ww
                    if all(i<=k for i,k in zip(c,caps)) and (c not in fresh or weight<fresh[c]):
                        fresh[c]=weight
            dp=fresh
        if not dp:
            notes[fixed[5]]='empty_local_named'
            return Fraction((P.B+1)**2,X**2*P.T**(4*J)*L**(4*A))
        optimized={v:Fraction(w*w,P.T**(4*v[0])*L**(4*v[1])) for v,w in dp.items()}
        assert optimized.keys()<=named.keys() and all(w>=named[v] for v,w in optimized.items())
        if stronger is not None:
            return max(stronger(P,fixed,newb,L,X,D,U,mins,gaps,J,A,ps,optimized),
                       abundance_with_guard(P,fixed,newb,L,X,D,U,mins,gaps,J,A,ps,optimized))
        return abundance_with_guard(P,fixed,newb,L,X,D,U,mins,gaps,J,A,ps,optimized)
    def abundance_with_guard(P,fixed,newb,L,X,D,U,mins,gaps,J,A,ps,optimized):
        cols=anonymous(P,fixed,newb,L,X,D,U,mins,gaps,J,A,ps,with_base=True,
                       extra_guard=forced_guard(P,fixed,mins,newb,ps))
        cap,charge=costs(P,fixed,mins)
        return combined(optimized,pareto(cols,J,A,cap,charge,P.T,L),J,A)
    out=E.run(height,es,cutoff=cutoff,combine=joint)
    assert out['scope']==axis['scope'] and [r['v5'] for r in out['results']]==es
    for r in out['results']:
        if r['v5'] in notes:
            assert r.pop('lower_floor')==2400 and r['closed']
            r['reason']=notes[r['v5']]
    return dict(scope=axis['scope'],axis=axis['open'],cutoff=cutoff,tail=axis['tail'],
                results=out['results'],open=sorted(set(axis['open'])-{r['v5'] for r in out['results'] if r['closed']}))


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__); ap.add_argument('e',type=int,nargs='*')
    ap.add_argument('--cutoff',type=int,default=1103)
    ap.add_argument('--check',action='store_true')
    a=ap.parse_args(); out=run(a.cutoff,a.e)
    if a.check:
        expected={1103:{22:2402},1301:{10:2402,36:2483,48:2402,52:2403,58:2407,60:2410,
                                      70:2433,72:2417,76:2422,78:2421,82:2424},
                  2401:{40:2405,42:2406,46:2409}}
        assert a.cutoff in expected and a.e and set(a.e)<=expected[a.cutoff].keys()
        assert [(r['v5'],r['lower_floor'],r['closed']) for r in out['results']]==[
            (e,expected[a.cutoff][e],True) for e in a.e]
    print(json.dumps(out,sort_keys=True,separators=(',',':')))
