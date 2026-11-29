"""Whole-fibre Euler-pivot price, via ordinary rows only. No runtime discovery."""
import argparse,json,sys,gzip
from math import prod,gcd,isqrt
from pathlib import Path
H=Path(__file__).resolve().parent;U=H.parents[1];R=U.parent;A=R/'AstraFinalAfternoon2400';sys.path.insert(0,str(U));import PivotPrice as P
load=lambda p:json.loads(p.read_bytes())
def hist():
    rows=load(A/'Results.json')['Entries']; raw=load(A/'ElevenThirteen/ForestCoverage.json');old={}
    for k,v in raw.items():
        t=v['pivot'];p,e=map(int,k.split(':')); singles={r['Conditions']['Exact'][0][1] for r in rows if r['Key']==[p,e] and r['Status']=='VERIFIED_CONDITIONAL' and set(r['Conditions'])=={'Exact'} and len(r['Conditions']['Exact'])==1 and int(r['Conditions']['Exact'][0][0])==t}
        left=set(v['remaining'])-singles
        assert len(left)=={(11,4):169,(11,6):77,(11,16):18,(11,18):21,(11,48):10,(13,2):246,(13,4):94,(13,6):35,(13,8):76}[p,e]
        old[k]=(t,sorted(left))
    # Non-nine named firsts: all odd survivors in cited receipt/projection. 7,16 independent reconstruction below.
    for k,t,fs in [('7:34',77192844961,[1]),('19:30',243270318891483838103593381595151809701,[1]),('19:432',11842464881317660217,[1]),('19:222',7579985624053,[1]),('3:12',797161,[1])]:old[k]=(t,fs)
    k='7:16';p,e,t=7,16,2767631689;a=P.G(p,e); v=P.vp(a,t); cp=json.loads(gzip.decompress((R/'FinalNight2400/LowSeven/Seven16.json.gz').read_bytes()));bad={*map(int,cp['cases'])};sup=load(R/'GeminiFrontier/November28/Results.json')['Entries'];bad.update(next(row['Excluded'] for row in sup if row['Key']==[7,16]));res=[];f=v
    while p**e*a*t**(f-v)<=P.B:
        if f%4==1 and f not in bad:
            X=p**e*t**f; s=a*P.G(t,f); D=P.strip(P.strip(s//2,p),t)
            if s%19 and P.vp(s,p)<=e and P.vp(s,t)<=f and X*D<=P.B and s<=2*X:res.append(f)
        f+=1
    old[k]=(t,res)
    return old

def evaluate():
    data=load(U/'PivotInputs.json');cert=data['pratt']|load(H/'ExtraPratt.json');prime=P.primes(cert);old=hist();out={}
    for k,(t,fs) in old.items():
        p,e=map(int,k.split(':'));fs=[f for f in fs if f%2]; assert all(f%4==t%4==1 for f in fs) and prime(p) and prime(t)
        if not fs:continue
        g=cert[str(t)][0] if str(t) in cert else next(g for g in range(2,t) if len({pow(g,i,t) for i in range(t-1)})==t-1)
        a=P.vp(P.G(p,e),t);assert a>0; ban=set(P.ORDER[:P.ORDER.index(p)]);orders=[o for o in range(3,P.LIMIT+1,2) if (t-1)%o==0];w=min([16]+[o-1 for o in orders]);cap=max(fs)-a
        # For no relevant odd order and huge t there is no supply at all; handle separately.
        special=(not orders and t>5100)
        if not special: assert 3**min(t-1,5100)>=t**w or t>5100
        ts=P.loss_table(t,g,cap,w,ban|{p,t}) if cap and not special else [];ts=[r for r in ts if isqrt(r[0])**2!=r[0]] # entire Euler is already fixed
        res={}
        for f in fs:
            X=p**e*t**f;d=f-a; s=P.G(p,e)*P.G(t,f);D=P.strip(P.strip(s//2,p),t);assert s%4==2 and P.vp(s,p)<=e and P.vp(s,t)==a
            F=P.correction(ts,t,w,d); left=X*t**(w*d)*F.denominator; left2=X*D*t**((w-1)*d)*F.denominator;right=F.numerator
            lb1=(left+right-1)//right;lb2=(left2+right*p**e-1)//(right*p**e); lb=max(X*D,lb1,lb2)
            res[f]=[len(str(lb))-1,lb>P.B or (special and d>0)]
        out[k]={'t':t,'orders':orders,'weight':w,'loss_table':ts,'firsts':res}; print(k,len(fs),'closed',[f for f,v in res.items() if v[1]],flush=True)
    return out
if __name__=='__main__':
    if not __debug__:raise SystemExit('no -O')
    parser=argparse.ArgumentParser();parser.add_argument('--write',action='store_true');arg=parser.parse_args();s=json.dumps(evaluate(),indent=1)+'\n';path=H/'Odd.json'
    if arg.write:path.write_text(s)
    else:assert json.loads(s)==load(path)
