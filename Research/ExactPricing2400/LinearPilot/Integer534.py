"""Strict Q534 attempt on a fresh K149 ordinary-mass scope; exact subdivided native c7 join."""
from pathlib import Path
import argparse,sys,subprocess,json,tempfile,hashlib
from math import prod
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import Integer535 as I
Q=10**534;K=10**149;PREV=H/'Budget148Q535.json';PACK=H/'Budget149Q534.json'
def scope():
    previous,oldgaps=I.plan();pr=json.loads(PREV.read_bytes());I.need(pr['Q']==str(I.Q) and pr['K']==str(I.K) and pr['predecessor']==I.BASE and [(tuple(r['key']),r['lo'],r['hi']) for r in pr['tests']]==oldgaps and all(r['result']['excluded'] for r in pr['tests']),'prior gaps differ');parts=I.partition({r['key']:r['interval'] for r in previous},I.census(Q,K));tasks=[(r['key'],l,h) for r in parts for l,h in r['gaps']];I.need(len(tasks)==15,'unexpected q534 shape');return parts,tasks

def mass():
    hints,_=I.baseline(Q);hh=dict(I.MEXTRA);r,a,t=I.hint();extras={**hh};extras[r,a]=[*extras.get((r,a),()),t];r,a=1663,4;t=7652973802241;I.need(I.sig(r,a)==t,'new donor equality');extras[r,a]=[*extras.get((r,a),()),t]
    for pair,ss in extras.items():
        I.need(all(I.certified(t) and t<Q and I.D%t and I.sig(*pair)%t==0 for t in ss),'bad new ordinary hint');hints[pair]=sorted(set(hints.get(pair,()))|set(ss))
    sat=sorted({t for ss in hints.values() for t in ss if t>=I.BOTH_R});return I.verify(K,extras=hints,eu_min=Q,owner_cap=I.BOTH_R-1,block_roughness=I.BOTH_R,satellites=sat,distinct_free=True)

def gaps(exe):
    parts,tasks=scope();out=[]
    for key,lo,hi in tasks:
        if key==(269,7,1):
            gr=I.filters(7);width=80_000_000*prod(p for gg in gr[:2] for p,v in gg)//prod(len(v) for gg in gr[:2] for _,v in gg);ts=[]
            for l in range(lo,hi+1,width):ts.append(I.native(exe,7,l,min(l+width-1,hi)));print('tile',len(ts),ts[-1]['pairs'],flush=True)
            I.need(ts and ts[0]['lo']==lo and ts[-1]['hi']==hi and all(m['hi']+1==n['lo'] for m,n in zip(ts,ts[1:])),'incomplete interval');result=dict(excluded=True,tiles=ts)
        else:
            result=I.choose((key,lo,hi),I.PAIR_CAP);I.need(result.get('excluded') is True and 0<=result['tested']<=result['candidates']<=I.PAIR_CAP,'unproved auxiliary shape')
        out.append(dict(key=key,lo=lo,hi=hi,result=result));print('gap',key,flush=True)
    return dict(Q=str(Q),K=str(K),predecessor=I.pin(PREV.read_bytes().replace(b'\r\n',b'\n')),parts=parts,tests=out)
if __name__=='__main__':
    I.need(__debug__,'assertions required');p=argparse.ArgumentParser();p.add_argument('--gaps-only',action='store_true');p.add_argument('--out',type=Path);p.add_argument('--compare',type=Path);a=p.parse_args();I.need(bool(a.out)^bool(a.compare),'choose output or comparison')
    with tempfile.TemporaryDirectory() as td:
        exe=Path(td)/'grid.exe';src=H/'Stream536.cpp';I.need(I.pin(src.read_bytes().replace(b'\r\n',b'\n'))==I.CPP_SHA,'native code changed');subprocess.run(['g++',*I.FLAGS,str(src),'-o',str(exe)],check=True);I.controls(exe);z=gaps(exe)
    if not a.gaps_only:z['mass']=mass()
    z=json.loads(json.dumps(z));
    if a.compare:I.need(z==json.loads(a.compare.read_bytes()),'cold mismatch')
    else:
        with a.out.open('x',encoding='ascii',newline='\n') as f:json.dump(z,f,indent=1);f.write('\n')
    print('PASS',len(z['tests']),'mass-replayed',not a.gaps_only)
