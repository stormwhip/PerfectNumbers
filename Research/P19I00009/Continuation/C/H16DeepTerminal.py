"""Cold typed terminal cuts under h16 R²/38011²; never a parent closure itself."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Child2Fourth as Q,H16Child2Fifth as V
from H10Band import certify
from H20Whole import check

# Old exact packets remain valid for unchanged (or weaker) exterior geometry.
Q_HIGH={22,36,42}
Q_ES={10,12,16,18,20,22,26,36,40,42,48}


def terminal(row,fn,prefix):
    assert __debug__ and not row['closed']
    key=row['scope'];e=key[-1];b=row['linear']
    assert b and {'other','exterior_named'}<=set(row['two_target']['strict_roles'])
    def cert(ws,name):
        p=json.loads((HERE/f'{prefix}{name}{e}Polys.json').read_bytes());r=certify(ws,p,tuple(p['ratio']));assert r['closed'] and r['root_candidates']==0
        return r
    i=None
    if not b['closed_interior']:
        u=fn(interior=e);ws=u['boxes'];assert u['scope']==key and len(ws)==sum(t['interior_boxes'] for t in b['interior'])
        i=cert(ws,'Inside')
    c=fn(carrier=e,details=True);assert c['scope']==b['scope']==key and c['targets']==b['targets'] and c['role']=='exterior_unnamed_linear_euler'
    assert c['sources'][0]['closed'];ex=[]
    for j,t in enumerate(c['sources'][1:],1):
        assert j==t['source']
        if not t['coordinates']:assert t['closed'];continue
        s=t['scan'];assert not any(s[f] for f in ('guarded','hit_guard','divisors'));w=s.pop('wide');assert len(w)==s['oversize'];d=None
        if w:d=cert(w,'Terminal' if j==1 else f'TerminalSource{j}_')
        else:assert t['closed']
        ex.append(dict(source=j,certificate=d))
    return dict(scope=key,carrier=c,interior=i,exterior=ex,closed=True)


def fourth(es):
    assert es and set(es)<=Q_ES and len(es)==len(set(es))
    rows={};cold=[];out=[]
    for high in (False,True):
        if not any((e in Q_HIGH)==high for e in es):continue
        a=Q.run(2,high=high);n='H16Child2Fourth2High' if high else 'H16Child2Fourth2';cold.append(check(f'{n}Receipt.json',a))
        rows[high]={z['scope'][-1]:z for z in a['cuts']}
    for e in es:
        h=e in Q_HIGH;z=rows[h][e];out.append(terminal(z,lambda **kw:Q.run(2,high=h,**kw),'H16Child2Fourth2'))
    return dict(scope=out[0]['scope'][:-2],stages=cold,cuts=out,exact_heights_excluded=list(es),closed=False)


def fifth(v,es,*,high=False):
    a=V.run(v,high=high);s='High' if high else '';nm=f'H16Child2Fifth{v}{s}';st=check(f'{nm}Receipt.json',a)
    actual=a['remaining'];es=tuple(es or actual);assert set(es)<=set(actual) and len(es)==len(set(es))
    cut={z['scope'][-1]:z for z in a['cuts']};out=[]
    for e in es:
        name=f'H16Child2Fifth{v}' if high and e in (4,6,10,12,24) else nm
        out.append(terminal(cut[e],lambda **kw:V.run(v,high=high,**kw),name))
    left=sorted(set(actual)-set(es))
    return dict(scope=a['scope'],owner=a['owner'],stage=st,cuts=out,exact_heights_excluded=list(es),remaining=left,closed=not left)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('v',type=int,choices=(0,2,6,8),help='0 for the fourth owner 1321, otherwise its height');ap.add_argument('e',type=int,nargs='*');ap.add_argument('--high',action='store_true');a=ap.parse_args()
    z=fourth(tuple(a.e) or tuple(sorted(Q_ES))) if a.v==0 else fifth(a.v,tuple(a.e),high=a.high);print(json.dumps(z,indent=2))
