"""Typed cold packet for proved partial scopes; never reports a second-cell close."""
import argparse,json,sys
from pathlib import Path
from subprocess import run
HERE=Path(__file__).resolve().parent
KEY=[19,30]
P=1349274194381
Q=4051399901325325820640551937927989723302982337546761


def verify(axis,owner,scope,tail,cuts):
    assert axis['scope']==scope and axis['owner']==owner and axis['tail']==tail
    old=axis['axis']; actual=axis['cut'];remain=axis['remaining']
    assert old==sorted(set(old)) and actual==cuts and set(actual)<=set(old)
    assert remain==sorted(set(old)-set(actual))
    return dict(kind='forced_owner_exact_exponents',scope=scope,owner=owner,
                strict_naked_tail=tail,initial=old,excluded=actual,remaining=remain)


def child(script,*argv):
    print('RUN',script,*argv,file=sys.stderr,flush=True)
    p=run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(HERE/script),*argv],check=True,text=True,stdout=-1)
    return json.loads(p.stdout.splitlines()[-1])


def h2():
    r=child('H2Primary.py','--check')
    r['cut']=sorted(r['support']+[w['scope'][-1] for w in r['proofs'] if w['closed']])
    return verify(r,206803,[18,2],183,sorted(list(range(2,91,6))+[82,84,88,90]))


def h4():
    r=child('H4Primary.py','--check')
    return verify(r,13299301,[18,4],135,[14,20,29,41,44,60,61,62,64,65,66])


def h6():
    hi=child('H6Primary.py','--check-high');assert hi['scope']==[18,6]
    old=child('H6Primary.py','9','21','25','29','33','37','--pair-only','--stock-hints');assert old['scope']==hi['scope']
    assert old['axis']==hi['axis'] and old['cut']==[9,21,25,29,33,37]
    hi['cut']=sorted(hi['cut']+old['cut']);hi['remaining']=sorted(set(hi['axis'])-set(hi['cut']))
    a=verify(hi,P,[18,6],78,[9,21,22,24,25,26,28,29,30,32,33,34,36,37,38]);assert len(a['remaining'])==14
    n=child('H6Nested.py','6','--check-high');assert n['cuts']==[4,5,6,8]
    q1=child('H6FixedEuler.py','--check');assert q1['scope']==[18,6,P,6,Q,1] and q1['closed'] and q1['floor']==2529
    n['cut']=sorted(n['cuts']+[1]);n['remaining']=sorted(set(n['axis'])-set(n['cut']))
    b=verify(n,Q,[18,6,P,6],17,[1,4,5,6,8]);assert b['remaining']==[2]
    return [a,b,dict(kind='excluded_exact_refinement',scope=q1['scope'],floor=q1['floor'])]


def emitters():
    r=child('H6SquareRoles.py','exterior','--check-sources')
    assert r['scope']==[18,6,P,6,Q,2] and r['role']=='exterior' and not r['closed']
    assert [z['source'] for z in r['sources']]==[0,2] and all(z['closed'] for z in r['sources'])
    return dict(kind='excluded_anonymous_exterior_emitter_sources',scope=r['scope'],
                sources=['disjoint_from_unpaid_blocks','Phi_3_of_Q'],remaining=['Phi_19_of_T'])


def main():
    assert __debug__
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('part',choices=('h2','h4','h6','emitters','all'),default='all',nargs='?');a=ap.parse_args()
    out=[]
    for p,f in (('h2',h2),('h4',h4),('h6',h6),('emitters',emitters)):
        if a.part not in (p,'all'):continue
        z=f();out.extend(z if isinstance(z,list) else [z])
    print(json.dumps(dict(key=KEY,partial_exclusions=out,whole_second_cells_closed=[]),sort_keys=True))

if __name__=='__main__':main()
