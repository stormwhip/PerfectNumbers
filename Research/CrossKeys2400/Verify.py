"""Offline exact replay of cross-key complete fibers. No discovery imports or network."""
import argparse,gzip,hashlib,json,sys,time
from functools import cache
from importlib.util import spec_from_file_location,module_from_spec
from math import gcd,prod
from pathlib import Path
H=Path(__file__).resolve().parent
B=10**2400
ORDER=(19,7,11,31,13,3,5,17)
PIVOTS={(11,4):3221,(11,16):50544702849929377,(11,18):6115909044841454629,(13,4):30941}
NEST={(11,16):(10,13,25,26),(11,18):(9,)}
COUNTS={(11,4):(211,683,42),(11,16):(47,143,29),(11,18):(37,127,16),(13,4):(122,534,28)}
C=Coverage=PrimeCheck=None

def bind(repo):
    global C,Coverage,PrimeCheck
    global Repo
    Repo=repo
    r=repo/'Research'
    sys.path[:0]=[str(r/'Session20261126'),str(r/'AstraFinalAfternoon2400/ElevenThirteen')]
    from PivotCheck import C
    import Coverage
    spec=spec_from_file_location('CrossKeysProjective',r/'NightSevenForest/Release/PrimeCheck.py')
    PrimeCheck=module_from_spec(spec);spec.loader.exec_module(PrimeCheck)
    assert tuple(C.ORDER)==tuple(Coverage.ORDER)==ORDER

def sigma(q,k):return (q**(k+1)-1)//(q-1)

def value(n,q):
    k=0
    while n%q==0:n//=q;k+=1
    return k

def strip(n,u):
    while (g:=gcd(n,u))>1:n//=g
    return n

def state(rows,absent=(),present=()):
    X=prod(p**a for p,a in rows); S=prod(sigma(p,a) for p,a in rows)
    h=sum(a%2 for p,a in rows);Q=prod(p for p,a in rows)
    bad=ORDER[:ORDER.index(rows[0][0])]+absent
    A=S//(S&-S); D=strip(A,Q)
    conflict=(h>1 or any(a%2 and (a%4!=1 or p%4!=1) for p,a in rows) or gcd(S*Q*prod(present),prod(bad))>1 or S>2*X or any(A%(p**(a+1))==0 for p,a in rows))
    return X,D,h,bad,bool(conflict)

def children(rows,q):
    X,D,_,_,conflict=state(rows);assert not conflict and D%q==0 and q not in dict(rows)
    c=value(D,q); lb=X*D;ks=[]
    while lb<=B:
        xx,dd,_,_,bad=state(rows+[(q,c)])
        if not bad and xx*dd<=B:ks.append(c)
        c+=1; lb*=q
    assert lb>B and lb//q<=B
    return ks,c

def independent_leaf(rows,roots,head,absent=(),present=()):
    X,D,h,bans,con=state(rows,absent,present);bad=prod(bans); U=X*D*prod(present)
    assert not con
    def min_for(z,odd):
        c=max(1,value(D,z)); k=c+((1-c)%4 if odd else c%2);step=4 if odd else 2
        chosen=B+1; count=0
        while count<head and (w:=z**k)<chosen:
            sig=(z*w-1)//(z-1)
            if gcd(sig,bad)==1:
                count+=1; chosen=min(chosen,w*strip(sig//(1+int(odd)),U))
            k+=step
        return min(chosen,z**k)
    pairs=[(z,min_for(z,False)) for z in roots]
    L=X*(D//prod(z**value(D,z) for z in roots))*prod(u for _,u in pairs)
    return min([L]+[L//u*min_for(z,True) for z,u in pairs if not h and z%4==1 and gcd(z+1,bad)==1])

def floor10(n):return len(str(n))-1

def check_packet(doc,prior,allow_partial=False):
    strict=set(doc)=={'key','claims','ecpp'};assert strict
    key=tuple(doc['key']);q=PIVOTS[key];book=doc['ecpp'];used=set()
    @cache
    def prime(z):
        assert type(z)==int and z>2
        a=z
        if z>=2**64:
            used.add(str(z)); rs=book[str(z)];assert rs
            for row in rs:
                assert row[0]==a
                b=PrimeCheck.level(*row)
                assert C.pc.level(*row)==b
                a=b
        assert PrimeCheck.prime64(a) and C.pc.prime64(a)
        return True

    @cache
    def frozen_price():
        from subprocess import run,PIPE,STDOUT
        base=Repo/'Research/AstraFinalAfternoon2400/Overnight1116'
        src=base/'Verify11X16.py'; cert=base/'Certificate11X16.json'; raw=cert.read_bytes()
        r=run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(src),'--quiet'],stdout=PIPE,stderr=STDOUT,text=True,encoding='utf8',timeout=300)
        assert r.returncode==0,r.stdout[-3000:]
        c=json.loads(raw)['price_ibranch']
        for f,cut in ((52,12),(60,36)):
            z=c[str(f)]; assert z['d']==f-1 and z['alpha_ge5_closed_i']==list(range(f)) and z['alpha_ge5_open_i']==[]
            assert z['alpha1_closed_i']==list(range(cut)) and z['alpha1_open_i']==list(range(cut,f))
        return c,hashlib.sha256(raw).hexdigest()

    def walk(rows,t,ab=(),pr=()):
        assert all(prime(p) for p,a in rows)
        X,D,h,bad,con=state(rows,ab,pr)
        m=t['method']
        if m=='join':
            assert set(t)=={'method','axes','intersection'} and not ab and not pr and not con
            assert type(t['axes'])==list and len(t['axes'])==2
            zs=[]; opens=[]; trace=[]
            for a in t['axes']:
                assert set(a)=={'method','pivot','domain','cases','tail'} and a['method']=='partial_split'
                z=a['pivot'];assert prime(z);ks,tail=children(rows,z);covered=set(map(int,a['cases']))
                assert tail==a['tail'] and ks==a['domain'] and covered and covered<set(ks) and len(covered)==len(a['cases'])
                op=sorted(set(ks)-covered);zs.append(z);opens.append(op)
                trace.append(dict(pivot=z,domain=ks,partial_closed=sorted(covered),partial_open=op,proofs={k:walk(rows+[(z,k)],a['cases'][str(k)]) for k in sorted(covered)}))
            assert len(set(zs))==2
            expected={(k,l) for k in opens[0] for l in opens[1]}
            assert len(t['intersection'])==len(expected) and {(k,l) for k,l,a in t['intersection']}==expected
            tails=[]
            for k,l,a in t['intersection']:
                rr=rows+[(zs[0],k),(zs[1],l)]
                if a=={'method':'contradiction'}:
                    X,D,_,_,dead=state(rr);assert dead or X*D>B; v={'contradiction':True}
                else:v=walk(rr,a)
                tails.append([k,l,v])
            return dict(join=trace,intersection=tails)
        if m=='price60':
            raise ValueError('Complete f60 temporarily suspended: inherited alpha>=5 Euler supplier requires a new proof')
            assert set(t)=={'method'} and key==(11,16) and rows==[(11,16),(q,60)] and not ab and not pr and not con and not h
            prices,chash=frozen_price(); c=prices['60']
            A=sigma(q,60);assert sigma(11,16)==q and D==A and gcd(X,D)==1
            lower=[]
            for i in c['alpha1_open_i']:
                m=q**i; Q=2*m-1; r=(-A)%m
                assert i>0 and Q%4==1 and 0<r<m and r==m-sigma(q,i-1)
                # If the Euler prime e divides A, then A/e == -A (mod m),
                # so A >= Q*r, which is impossible. It therefore divides N
                # outside the entire known compulsory XD; e cannot be 11 or q.
                assert Q*r>A and X*D*Q>B
                lower.append(floor10(X*D*Q))
            return {'prior_price_certificate_sha256':chash,'alpha1_added_i':c['alpha1_open_i'],'added_min_floor':min(lower)}
        if m=='split':
            assert set(t)=={'method','pivot','cases','tail'} and not ab and not pr
            z=t['pivot'];assert prime(z);ks,tail=children(rows,z)
            assert t['tail']==tail and set(t['cases'])==set(map(str,ks))
            return {'pivot':z,'domain':ks,'tail':tail,'cases':{k:walk(rows+[(z,k)],t['cases'][str(k)]) for k in ks}}
        if m=='ordinary35':
            assert set(t)=={'method'} and not con and h==1
            rr=dict(rows); assert rr.get(11,0)>=2 and all(D%z==0 and z not in rr for z in (3,5))
            # Since Euler is fixed, the two ordinary valuations are even.
            # v_3>=4 closes directly; v_3=2 adds sigma(3²)=13.
            assert sigma(3,2)==13 and 13 not in rr and 13 not in bad
            assert all(prime(z) for z in (3,5,13))
            for atoms in [[(3,4),(5,2)],[(3,2),(5,2),(13,2)]]:
                rs=rows+atoms; assert prod(sigma(z,k) for z,k in rs)>2*prod(z**k for z,k in rs)
            return {'abundance':True,'even_v3_split':[2,'>=4']}
        if m=='abundance':
            assert set(t)=={'method','atoms'}; aa=t['atoms']; allrows=dict(rows); atoms=dict(aa)
            assert len(atoms)==len(aa) and all(prime(z) for z in atoms) and not (set(atoms)&set(allrows))
            for z,k in aa:
                assert (D%z==0 or z in pr) and k>=1
                c=max(1,value(D,z)); assert k<=c or k==2 and (h or z%4!=1 or gcd(z+1,prod(bad))!=1)
            rs=rows+aa; sf=prod(sigma(z,k) for z,k in rs);xf=prod(z**k for z,k in rs)
            assert sf>2*xf
            return {'abundance':True}
        if m=='support':
            assert set(t)=={'method','pivot','absent','present'}
            z=t['pivot'];assert prime(z) and z not in set(bad)|set(pr)|set(dict(rows)) and D%z
            return {'support':z,'absent':walk(rows,t['absent'],ab+(z,),pr),'present':walk(rows,t['present'],ab,pr+(z,))}
        if m=='forest':
            assert set(t)=={'method','roots','owners','head','floor'} and not con and not ab and not pr
            from PivotCheck import exact_leaf
            rs,es,head=t['roots'],t['owners'],t['head']
            st=C.State(rows);assert not st.conflict and st.X==X and st.D==D
            C.validate_forest(st,rs,es,head,prime)
            w=C.Forest(st,rs,es,head).lower()[0];v=exact_leaf(rows,rs,es,head)
            assert w==v and w>B and floor10(w)==t['floor'],(floor10(w),floor10(v))
            return {'floor':floor10(w),'roots':len(rs),'owner_edges':len(es),'largest_root_digits':max(len(str(z)) for z in rs)}
        assert m=='leaf' and set(t)=={'method','roots','head','floor'} and not con
        rs,head=t['roots'],t['head'];assert all(prime(z) for z in ab+pr)
        st=C.State(rows,absent=ab,present=pr);assert not st.conflict and st.X==X and st.D==D
        C.validate_forest(st,rs,[],head,prime)
        w=C.Forest(st,rs,[],head).lower()[0]; v=independent_leaf(rows,rs,head,ab,pr)
        assert w==v and w>B and floor10(w)==t['floor']
        return {'floor':floor10(w),'roots':len(rs),'largest_root_digits':max((len(str(z)) for z in rs),default=0)}

    assert prime(key[0]) and prime(q) and sigma(*key)%q==0
    fs,tail=children([key],q);assert Coverage.domain(*key)[:2]==(fs,tail)
    a=set(prior['accepted']);r=set(prior['remaining']);dn,expected_tail,old=COUNTS[key];nested=set(NEST.get(key,()))
    assert a.isdisjoint(r) and a|r==set(fs) and nested<=r and (len(fs),tail,len(a)+len(nested))==(dn,expected_tail,old)
    f_new=[int(i) for i in doc['claims']]; assert len(f_new)==len(set(f_new)) and f_new and set(f_new)<=r-nested
    proofs={};whole=set();partial=[]
    for f in sorted(f_new):
        rows=[key,(q,f)]; t=doc['claims'][str(f)]
        if t['method']=='partial_split':
            assert allow_partial and set(t)=={'method','pivot','domain','cases','tail'}
            z=t['pivot'];assert prime(z); ds,ta=children(rows,z); covered=set(map(int,t['cases']))
            assert ta==t['tail'] and ds==t['domain'] and covered and covered<set(ds) and len(covered)==len(t['cases'])
            proofs[f]={'pivot':z,'domain':ds,'tail':ta,'partial_closed':sorted(covered),'partial_open':sorted(set(ds)-covered),'cases':{k:walk(rows+[(z,k)],t['cases'][str(k)]) for k in sorted(covered)}}
            partial.append(f)
        else:
            proofs[f]=walk(rows,t);whole.add(f)
    assert used==set(book)
    return {'key':key,'domain':dn,'raw_tail':tail,'old_complete':old,'new_complete':sorted(whole),'partial_fibers':partial,'total_complete':old+len(whole),'remaining':sorted(r-nested-whole),'proofs':proofs,'ecpp_subjects':len(used),'full_key':not (r-nested-whole)}

def main():
    if not __debug__:raise SystemExit('cannot verify with -O')
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',type=Path,default=H.parents[1]);p.add_argument('--output',type=Path);p.add_argument('--partial',action='store_true');p.add_argument('packets',nargs='*',type=Path);a=p.parse_args();bind(a.repo.resolve())
    f=a.repo/'Research/AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json'; raw=f.read_bytes().replace(b'\r\n',b'\n');prior=json.loads(raw)
    defaults=('FiberPacket11x16Safe.json.gz','FiberPacket11x18.json.gz','FiberSupplement11x18.json.gz','Fiber24x11x18.json.gz','Fiber22x11x18.json.gz','FiberPacket13x4.json.gz','FiberPacket11x4.json.gz')
    paths=a.packets or [H/n for n in defaults];assert paths
    report=[]; seen={}; t=time.monotonic()
    for path in paths:
        raw=path.read_bytes();obj=json.loads(gzip.decompress(raw));key=tuple(obj['key'])
        res=check_packet(obj,prior[':'.join(map(str,key))],a.partial); new=set(res['new_complete']); assert not new & seen.get(key,set()); seen.setdefault(key,set()).update(new)
        res.update(file=path.name,sha256=hashlib.sha256(raw).hexdigest());report.append(res);print(res,flush=True)
    combined=[]
    for key,fs in sorted(seen.items()):
        rem=set(prior[':'.join(map(str,key))]['remaining'])-set(NEST.get(key,()))-fs
        combined.append(dict(key=key,domain=COUNTS[key][0],old_complete=COUNTS[key][2],new_complete=sorted(fs),total_complete=COUNTS[key][2]+len(fs),remaining=sorted(rem),full_key=not rem))
    if a.output:
        assert a.output.resolve().parent==H and a.output.resolve() not in {v.resolve() for v in paths}
        a.output.write_text(json.dumps({'records':report,'combined':combined,'seconds':round(time.monotonic()-t,3)},indent=2)+'\n',encoding='utf8')

if __name__=='__main__':main()
