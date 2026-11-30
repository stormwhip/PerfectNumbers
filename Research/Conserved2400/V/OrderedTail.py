"""Audit all upper-abundance use sites under corrected largest-base Euler discount.
Includes older 73/107 cutoff proofs and enumerated trees; ignores no newly reachable leaves.
"""
from OrderedCheck import upper,ps,H
from functools import cache
from fractions import Fraction as F
from math import prod
from FifthCheck import sig,A
import json
X=7**906;B=10**2400
@cache
def old(rows,r):
    free=(p for p in ps if p>r and p not in dict(rows));x=X*prod(p**h for p,h in rows);u=F(7,6)*prod(F(sig(p,h),p**h) for p,h in rows)
    for i,p in enumerate(free):
        x*=p if i==0 else p*p
        if x>B:return u
        u*=F(p,p-1)
    raise AssertionError

def main():
    inspected=0;uses=0;types={}
    assert upper((),73)<2 and upper(((13,1),),107)<2
    for pat in ['Ordnet160-*','OrdOwn65-*','Ordnet220-3','Color240-*','Color360-*','Color142-*']:
        local=0
        for p in H.glob(pat+'.json'):
            r=int(p.stem.split('-')[-1]);t=json.loads(p.read_bytes());todo=[(t,{},{r})]
            while todo:
                n,fx,fs=todo.pop()
                if n is None:continue
                if n is True:
                    if not fs:
                        rows=tuple(sorted(fx.items()));inspected+=1
                        if old(rows,r)<2:
                            uses+=1
                            if upper(rows,r)>=2:
                                from ColorPremium import cost
                                from FifthCheck import factor
                                if pat.startswith('Color'):
                                    vals=[cost(p,h) for p,h in rows];assert None in vals or prod(vals)>10**int(pat[5:].rstrip('-*')),(pat,r,rows)
                                elif pat.startswith('Ordnet'):
                                    k=int(pat[6:].split('-')[0]);assert prod(factor(p,h) for p,h in rows)>10**k and prod(p**h for p,h in rows)>10**k,(pat,r,rows)
                                elif pat.startswith('OrdOwn'):assert prod(factor(p,h) for p,h in rows)>10**(55 if any(h==1 for p,h in rows) else 65),(pat,r,rows)
                                print('retired abundance pruning; accepted independent price at',pat,r,rows)
                    continue
                if 'second' in n:
                    todo.extend((v,fx,{int(z)}) for z,v in n['second'].items());continue
                z=n['p']
                for hs,(ls,ch) in n['row'].items():todo.append((ch,{**fx,z:int(hs)},(fs|set(ls))-set(fx)-{z}))
            local+=1
        types[pat]=local
    assert [types[k] for k in ['Ordnet160-*','OrdOwn65-*','Ordnet220-3','Color240-*','Color360-*']]==[17,17,1,17,17];print('all old cuts preserved OR replaced by strict price; terminal-empty / earlier contradiction / trees per family',inspected,uses,types)
if __name__=='__main__':
    assert __debug__;main()
