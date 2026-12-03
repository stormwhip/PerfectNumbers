"""Partial f2.h10 proof: fifteen exact children of the certified factor 467187333647."""
from hashlib import sha256
import gzip,json,runpy,sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
R=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(R/'AstraFinalAfternoon2400/Overnight7ThirtyFour')]
from Recheck import C,B,exact_absence_bound,prime64
PARENT=runpy.run_path(str(HERE.parent/'Replay.py'))
kids,T,SECOND,load_registry,cases=(PARENT[k] for k in ('kids','T','SECOND','load_registry','cases'))

P=467187333647
SEED=PARENT['seed']; STOCK=PARENT['Verify']
ROOTS=(89,199,397,87517,2397555791695021)


def verify():
    if not __debug__:raise ValueError('frozen helpers require assertions')
    reg=load_registry(HERE.parent/'Registry.json');_,_,_,rem=cases(reg)
    assert (2,10) in rem and not (HERE.parent/'Certificates'/'F2_10.v22').exists()
    prefix=[(19,30),(T,2),(SECOND[2],10)]
    forced=C.sigma(SECOND[2],10)
    assert all(prime64(q) and C.valuation(forced,q)==1 for q in (89,P,2397555791695021))
    dom,tail=kids(prefix,P)
    assert dom==list(range(2,33,2)) and tail==68
    rows=prefix+[(P,32)];s=C.State(rows)
    C.validate_forest(s,ROOTS,[],56,prime64)
    v=C.Forest(s,ROOTS,[],56).lower()[0]
    w=exact_absence_bound(rows,ROOTS,[],56,(),B)
    assert v==w and v>B and len(str(v))-1==2404
    checked={}
    for e in (24,28,30):
        r=STOCK.verify_summary(SEED(2,10)+f'exact {P} {e}\n',(HERE/f'H{e}.v22').read_text(encoding='ascii'),registry=reg,collect_open=False)
        assert r.proved and not r.open_leaves
        checked[e]=r.closed_leaves
    raw=gzip.decompress((HERE/'H26.tree.gz').read_bytes())
    assert sha256(raw).hexdigest()=='5f10cbc05f87edce61d3a2a5d6a629d47014baf5740acc62371d5e62e94bb661'
    r=STOCK.verify_summary(SEED(2,10)+f'exact {P} 26\n',raw.decode('ascii'),registry=reg,collect_open=False)
    assert r.proved and not r.open_leaves
    checked[26]=r.closed_leaves
    more=load_registry(HERE/'H20Registry.json'); combined=lambda p:reg(p) or more(p)
    fac=(2039170631,1520507236690463010820867,61259052254180446913519094356029711589297887508446415700551)
    assert all(combined(p) for p in fac) and C.sigma(2397555791695021,6)==fac[0]*fac[1]*fac[2]
    raw=gzip.decompress((HERE/'H20.tree.gz').read_bytes())
    assert sha256(raw).hexdigest()=='198ee9088b36c92556f2fe25f7d467136a96f60985c53208928fe357dbcb05a8'
    r=STOCK.verify_summary(SEED(2,10)+f'exact {P} 20\n',raw.decode('ascii'),registry=combined,collect_open=False)
    assert r.proved and not r.open_leaves
    checked[20]=r.closed_leaves
    extra=load_registry(HERE/'H18Registry.json')
    raw=gzip.decompress((HERE/'H18.tree.gz').read_bytes())
    assert sha256(raw).hexdigest()=='58abd54216055bd7467adbccd0fa5b2ecd5de712759a3ecf68c06ceaf5f88409'
    r=STOCK.verify_summary(SEED(2,10)+f'exact {P} 18\n',raw.decode('ascii'),
                           registry=lambda p:combined(p) or extra(p),collect_open=False)
    assert r.proved and not r.open_leaves
    checked[18]=r.closed_leaves
    raw=(HERE/'H22.v22').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()=='5abdfbd0e8f20b3dbf59c6ae091ffcb28a8258f32e0c09b12c46b2d883a5b016'
    r=STOCK.verify_summary(SEED(2,10)+f'exact {P} 22\n',raw.decode('ascii'),
                           registry=lambda p:combined(p) or extra(p),collect_open=False)
    assert r.proved and not r.open_leaves
    checked[22]=r.closed_leaves
    low=load_registry(HERE/'H4Registry.json')
    raw=gzip.decompress((HERE/'H4.tree.gz').read_bytes())
    assert sha256(raw).hexdigest()=='0315d6d82530927d34ddef5597294ed933fe7cb54983c5a81d4f3b502f45684d'
    r=STOCK.verify_summary(SEED(2,10)+f'exact {P} 4\n',raw.decode('ascii'),
                           registry=lambda p:combined(p) or extra(p) or low(p),collect_open=False)
    assert r.proved and not r.open_leaves
    checked[4]=r.closed_leaves
    six=load_registry(HERE/'H6Registry.json')
    raw=gzip.decompress((HERE/'H6.tree.gz').read_bytes())
    assert sha256(raw).hexdigest()=='01c9b0dcadb21201847b74ade39c08e30978a8e95a5e7ec629786226aa430717'
    r=STOCK.verify_summary(SEED(2,10)+f'exact {P} 6\n',raw.decode('ascii'),
                           registry=lambda p:combined(p) or extra(p) or low(p) or six(p),collect_open=False)
    assert r.proved and not r.open_leaves
    checked[6]=r.closed_leaves
    raw=(HERE/'H14.v22').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()=='3815ea24cf4c9c9e6228f3731d51b1f365fa09a11377f741a57b73be2f4df051'
    r=STOCK.verify_summary(SEED(2,10)+f'exact {P} 14\n',raw.decode('ascii'),
                           registry=lambda p:combined(p) or extra(p) or low(p) or six(p),collect_open=False)
    assert r.proved and not r.open_leaves
    checked[14]=r.closed_leaves
    ten=load_registry(HERE/'H10Registry.json')
    raw=gzip.decompress((HERE/'H10.tree.gz').read_bytes())
    assert sha256(raw).hexdigest()=='92303232d4b43e7544a1fd169538d76dd2723c93669cf8ed7d3f4bfbdcf81a69'
    r=STOCK.verify_summary(SEED(2,10)+f'exact {P} 10\n',raw.decode('ascii'),
                           registry=lambda p:combined(p) or extra(p) or low(p) or six(p) or ten(p),collect_open=False)
    assert r.proved and not r.open_leaves
    checked[10]=r.closed_leaves
    eight=load_registry(HERE/'H8Registry.json')
    raw=gzip.decompress((HERE/'H8.tree.gz').read_bytes())
    assert sha256(raw).hexdigest()=='5bc801fd40760ea8951db3566b457acd6ec6c2f6688ff9315b88e84195900653'
    r=STOCK.verify_summary(SEED(2,10)+f'exact {P} 8\n',raw.decode('ascii'),
                           registry=lambda p:combined(p) or extra(p) or low(p) or six(p) or ten(p) or eight(p),collect_open=False)
    assert r.proved and not r.open_leaves
    checked[8]=r.closed_leaves
    raw=(HERE/'H16.v22').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()=='d9b941bc1a58ac6cecb3fbbd646d11236ca61f61a0cb6a3c919cd04b10d849ca'
    r=STOCK.verify_summary(SEED(2,10)+f'exact {P} 16\n',raw.decode('ascii'),
                           registry=lambda p:combined(p) or extra(p) or low(p) or six(p) or ten(p) or eight(p),collect_open=False)
    assert r.proved and not r.open_leaves
    checked[16]=r.closed_leaves
    twelve=load_registry(HERE/'H12Registry.json')
    raw=gzip.decompress((HERE/'H12.tree.gz').read_bytes())
    assert sha256(raw).hexdigest()=='36e182e06a304e364df34d0779b04f733e538f7760e45cacaa4ddabc7094c19e'
    r=STOCK.verify_summary(SEED(2,10)+f'exact {P} 12\n',raw.decode('ascii'),
                           registry=lambda p:combined(p) or extra(p) or low(p) or six(p) or ten(p) or eight(p) or twelve(p),collect_open=False)
    assert r.proved and not r.open_leaves
    checked[12]=r.closed_leaves
    closed=checked.keys()|{32}
    assert closed<=set(dom) and checked=={4:18353,6:18741,8:17481,10:9278,12:70525,14:32,16:1552,18:25033,20:20647,22:90,24:385,26:15513,28:293,30:783}
    return {'status':'OPEN','key':[19,30],'first':2,'second':10,'pivot':P,
            'bare_tail':tail,'closed':sorted(closed),'native_closed_leaves':checked,'remaining':sorted(set(dom)-closed),
            'strict_floor':len(str(v))-1,'bound_sha256':sha256(str(v).encode('ascii')).hexdigest()}


if __name__=='__main__':
    print(json.dumps(verify(),sort_keys=True))
