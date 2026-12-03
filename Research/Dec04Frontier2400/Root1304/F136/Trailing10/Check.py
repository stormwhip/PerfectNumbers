"""Exclude only v_Q=10 from the frozen (13,4):136 first fiber."""
import json,runpy,sys
from math import prod
from pathlib import Path
H=Path(__file__).resolve().parent
P=runpy.run_path(str(H.parent/'Check.py'))
C,B,child_domain,PrimeRegistry,load,req=(P[k] for k in ('C','B','child_domain','PrimeRegistry','load','req'))
SMALL=(23,605023,355116037)


def verify(path):
    s0,h0=load(H.parent/'Receipt.json')
    req(s0==P['verify'](H.parent/'Packet.json') and s0['result']['remaining']==[6,10,12],'inherited residual drift')
    cs,_=child_domain(P['ROWS'],P['BAD'],P['Q']); rows=cs['10']; st=C.State(rows); output=C.sigma(P['Q'],10)
    d,h=load(path);req(set(d)=={'large_prime','chain','abundance_atoms'},'wrong packet fields')
    q=d['large_prime'];pr=PrimeRegistry({str(q):d['chain']})
    req(q>2**64 and pr(q) and all(C.pc.prime64(p) for p in SMALL) and output==q*prod(SMALL)
        and C.valuation(st.D,q)==1,'uncertified sigma factorization')
    sub,tail=child_domain(rows,P['BAD'],q)
    req(list(sub)==['1'] and q%4==1 and tail==4 and st.X*st.D*q**2<=B<st.X*st.D*q**3,
        'exact Euler singleton did not reproduce')
    exact=sub['1']; a=C.State(exact); atoms=d['abundance_atoms']
    req(type(atoms) is list and all(type(p) is int and p>2 and p not in a.rows and p not in a.bad
        and C.pc.prime64(p) and C.valuation(a.D,p)==1 for p in atoms)
        and len(atoms)==len(set(atoms)),'invalid forced ordinary prime')
    terms=rows+[(p,2) for p in atoms]; n=prod(C.sigma(p,e) for p,e in terms); den=prod(p**e for p,e in terms)
    req(n>2*den,'ordinary abundance not strictly above two')
    return {'key':[13,4],'first':136,'inherited_sha256':h0,'packet_sha256':h,'excluded_exact_exponent':10,
            'sigma_factors':[*SMALL,q],'large_prime_digits':len(str(q)),'prepaid':1,'domain':[1],'bare_tail':tail,
            'fixed_euler_exponent':1,'abundance_minima':{str(p):2 for p in atoms},
            'excess_floor_billionths':(n-2*den)*10**9//den,'remaining':[6,12],
            'new_complete':[],'key_closed':False,'shards_claimed':0}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    r=verify(H/'Packet.json');req(r==load(H/'Receipt.json')[0],'pinned replay differs');print(json.dumps(r,indent=2))

if __name__=='__main__':main()
