"""Read-only exact exclusion at (31,2):h192:v3=1460 and scoped gap audit."""
import json,runpy,sys
from hashlib import sha256
from math import gcd
from pathlib import Path
H=Path(__file__).resolve().parent
R=H.parents[1]
F=R/'FlashOvernight2400'/'Keys312'
V=runpy.run_path(str(F/'Verify312.py'))
sys.path.insert(0,str(R/'AstraFinalAfternoon2400'/'Overnight7ThirtyFour'))
from Recheck import C,B,exact_absence_bound

A,Q=438301,12364016389
BAD=(19,7,11)
OLD='cb03144f440daa4b3ed15ebfd0a0eb4d94a73d20d0b3942a90553632f56fdbf9'
EXTRA={1446:[96208295171],1428:[82883,2912303],1426:[362459,3102299,74316638819],1408:[182007487643]}


def req(ok,msg):
    if not ok:raise ValueError(msg)


def floor(n):return len(str(n))-1


def ab_comparison():
    J=runpy.run_path(str(R/'DualKeyBreakthrough2400'/'G'/'Joint.py'))
    out={}
    for name,h in [('A',102),('B',108)]:
        rr=[(3,12),(797161,1),(398581,h)]; s=C.State(rr); p=398581
        req(s.bad==(19,7,11,31,13) and s.D==C.sigma(p,h) and not s.conflict,'wrong A/B terminal')
        v=J['F'](J['price2'](J['CASES'][f'12-1-{h}'],p)[0]); k0=J['K0'][h]
        x=v*s.D*k0
        bound=min(max(v,x/p**(2*b)) for b in range(h))
        req(bound==v and v<B,'unexpected joint-price gap')
        out[name]={'h':h,'fixed_euler':797161,'bare_floor':floor(s.base),'scalar_and_joint_b_free_floor':J['floor10'](v),
                   'floor_cap_over_bound':J['floor10'](J['F'](B)/v),
                   'b0_conditional_floor':J['floor10'](x),'minimum_internal_units':sum(x>B*p**(2*b) for b in range(h))}
    return out


def replay(roots=(A,Q)):
    raw=(F/'certs'/'NewRoots312.json').read_bytes().replace(b'\r\n',b'\n')
    req(sha256(raw).hexdigest()==OLD,'historical domain hash mismatch')
    cert=json.loads(raw); ent=cert['firsts']['192']
    k=V['Key'](192,ent['roots'],ent['lambdas']); cells={e:(x,d) for e,x,d in k.candidates()}
    previously={r['e'] for r in cert['new_closures'] if r['h']==192}
    for e in previously:
        a=next(r for r in cert['new_closures'] if r['h']==192 and r['e']==e)
        b=V['closure_bound'](k,e,*cells[e],[a['r']])[0]
        req(e in ent['open'] and b>B,'inherited closure did not verify')
    domain=sorted(set(ent['open'])-previously)
    req(k.p==3 and k.c==1 and sorted(cells)==sorted(ent['closed_frozen']+ent['open'])
        and len(cells)==598 and len(domain)==407 and 1460 in domain,'unexpected exact domain')
    rows=[(31,2),(331,192),(3,1460)];s=C.State(rows);l,d=cells[1460]
    req(s.bad==BAD and s.D==d and s.base==l and not s.conflict,'prefix arithmetic disagreement')
    req(tuple(roots)==(A,Q) and all(V['prime64'](q) and V['val'](d,q)==1 for q in roots),
        'invalid named forced roots')
    # Rebuild the prior published near miss via the same exact single-root LCM branch rule.
    old,mode,*_=V['closure_bound'](k,1460,l,d,[Q]);req(floor(old)==2398 and old<B,'same-scope baseline drift')
    # One named root suffices: odd valuation of Q would emit 11; exponent 2 emits 7.
    req(Q%4==1 and (Q+1)%11==0 and C.sigma(Q,2)%7==0,'local exclusion failed')
    # At e=4 use only an LCM, so no support or parity reserve is charged twice.
    m=l*Q**3; sig=C.sigma(Q,4); simple4=m//gcd(m,sig)*sig; simple6=l*Q**5
    req(min(simple4,simple6)>B,'direct single-root split bound is not strict')
    details={}
    for label,rs in [('A',[A]),('Q',[Q]),('A_Q',list(roots))]:
        C.validate_forest(s,rs,[],64,V['prime64']);forest=C.Forest(s,rs,[],64,record=True);a,mode=forest.lower()
        req(a==exact_absence_bound(rows,rs,[],64,BAD,B),'independent forest recurrence disagreement')
        details[label]={'floor':floor(a),'beats_cap':a>B,'euler_root':mode,'minimizers':[[q,e] for q,e,_ in forest.witness(mode)]}
    req(details['A_Q']['beats_cap'],'two-root forest is not strict')
    applications={str(q):[[e,V['val'](cells[e][1],q)] for e in domain if cells[e][1]%q==0] for q in roots}
    rows486=[(31,2),(331,192),(3,486)]
    s486=C.State(rows486)
    req(V['val'](s486.D,Q)==1 and s486.bad==BAD,'unexpected actual transfer scope')
    at486=C.Forest(s486,[Q],[],64).lower()[0]
    req(at486==exact_absence_bound(rows486,[Q],[],64,BAD,B),'far transfer recurrence drift')
    old_close_raw=(F/'Close.json').read_bytes().replace(b'\r\n',b'\n')
    close_hash=sha256(old_close_raw).hexdigest()
    req(close_hash=='055dce6ac01eb8382835d7112a80299c8fd479a750b59ac830d37e18181801b6',
        'published discovery ledger hash mismatch')
    old_close=json.loads(old_close_raw)
    additional={}
    for e,rs in EXTRA.items():
        rr=[(31,2),(331,192),(3,e)]; ss=C.State(rr); ll,dd=cells[e]
        req(e in domain and ss.bad==BAD and ss.D==dd and ss.base==ll and not ss.conflict,
            'additional row not independently regenerated')
        req(all(V['prime64'](q) and V['val'](dd,q)==1 for q in rs),'additional root is not certified forced once')
        C.validate_forest(ss,rs,[],64,V['prime64']);f=C.Forest(ss,rs,[],64,record=True);x,m=f.lower()
        req(x==exact_absence_bound(rr,rs,[],64,BAD,B) and x>B,'additional forest is not strict')
        arith=floor(k.base(e,ll,dd)[0]); req(arith==ent['bounds_arith'][str(e)],'old arithmetic floor drift')
        prior=old_close[f'192:{e}']
        _,_,known=k.pieces(e,dd)
        ext=list(map(int,prior['factors']))
        req(prior['src'] in ('plain','frozen') and all(V['prime64'](q) and V['val'](dd,q)==1 for q in ext),
            'invalid published earlier factor premise')
        earlier=ll*max(k.h0(e,dd,known|set(ext)),k.em47(e))
        req(floor(earlier)==prior['best10'],'published same-scope bound did not reproduce')
        additional[str(e)]={'roots':rs,'frozen_floor':ent['bounds_frozen'][str(e)],
                            'prior_same_scope_floor':floor(earlier),'strict_floor':floor(x),
                            'minimizers':[[q,j] for q,j,_ in f.witness(m)]}
    parent=C.State([(31,2),(331,192)])
    closed=sorted([1460,*map(int,additional)])
    residual=sorted(set(domain)-set(closed))
    return {'h192':{'domain_sha256':OLD,'prior_comparison_sha256':close_hash,'direct':len(cells),'old_open':len(domain),
                    'scoped_open_after':len(residual),'remaining_v3':residual,
                    'bare_parent_floor':floor(parent.base),'prior_open_subset_min_floor':min(floor(k.base(e,*cells[e])[0]) for e in domain),
                    'exact_v3':1460,'bare_cell_floor':floor(l),'same_scope_lcm_floor':floor(old),'forests':details,
                    'single_root_direct_floors_e4_e6_tail':[floor(simple4),floor(simple6)],
                    'root_applications_exact_D_valuations':applications,'far_486_Q_forest_floor':floor(at486),
                    'additional_cells':additional,'new_exact_closed':closed,'whole_first_closed':False},
            'root3_fixed_euler_comparison':ab_comparison(),'keys_claimed':0,'shards_claimed':0}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    out=replay();req(out==json.loads((H/'Receipt.json').read_bytes()),'pinned replay differs');print(json.dumps(out,indent=2))

if __name__=='__main__':main()
