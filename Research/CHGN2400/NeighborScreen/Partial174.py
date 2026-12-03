"""Exact h174 nonlinear/exterior certificate, explicitly not a cell proof."""
from hashlib import sha256
from pathlib import Path
import gzip,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Forecast import geometry
from Screen import A,scan
from Nonlinear import admissible,nonlinear

HERE=Path(__file__).resolve().parent
CERT_HASH='74915fff6598a28fbf85e93aa05dcf6fe5155d6dc2b1a16efbc34f5e8086f9ba'
# Individual windows with a low approximate discovery cost; do not touch
# central windows whose predicted tile count exceeds the preflight cap.
CHEAP=(0,1,2,3,4,5,6,7,8,40,41,42)
LINEAR_HASH='527daeb8233ea93a79ff8dc6c91911a046dd8d706af17ba34806e476e3090cb6'
OPEN_HASH='f808d0cb89f153dd4537ffe89ccbffc7f49980e555b237907ab5e87744760973'


def main():
    sys.set_int_max_str_digits(0)
    registry,_=A._historical_q46(A.F.REPO/'Research/Night2400/C11/DeepLeaves.json.gz')
    fixed=f'V22SEED1\nbound 2400\nexact 19 46\nexact 23 174\nexact 4098026841288271 16\nexact {A.Q46} 10\n'
    bound,seed=A.V._seed(fixed,registry=registry)
    st,ar,env,blocks,H,U,price,factors=scan(174,context=True)
    A.need(bound==10**2400 and seed==st,'partial exact seed changed')
    nl,ng,t,ext,calls,probes,hits=geometry(174)
    A.need(not ext and not hits and (len(ng),len(t.gaps),len(t.foreign),calls,probes+t.total_direct)==(14,43,0,89,392730),
           'partial geometry changed')
    keys=[g[:5] for g in ng]
    openraw=(json.dumps(dict(phi11=t.gaps,other=t.foreign),separators=(',',':'))+'\n').encode('ascii')
    if len(sys.argv)==2 and sys.argv[1] in ('--discover','--discover-cheap'):
        from importlib.util import module_from_spec,spec_from_file_location
        spec=spec_from_file_location('_neighbor204_discover',HERE.parent/'Neighbor204'/'Discover.py')
        D=module_from_spec(spec);spec.loader.exec_module(D)
        cheap=sys.argv[1]=='--discover-cheap'
        rows=[]
        for i,key in enumerate([t.gaps[i] for i in CHEAP] if cheap else keys):
            tiles,tries=D.tile(key,16 if cheap else 6)
            rows.append([key,tiles])
            if cheap:print(CHEAP[i],len(tiles),max((x[0] for x in tries),default=0),flush=True)
        raw=(json.dumps(rows,separators=(',',':'))+'\n').encode('ascii')
        (HERE/('Linear174.json.gz' if cheap else 'Nonlinear174.json.gz')).write_bytes(gzip.compress(raw,mtime=0))
        if not cheap:(HERE/'Open174.json').write_bytes(openraw)
        print('DISCOVERY only',sha256(openraw).hexdigest(),flush=True);return
    A.need(len(sys.argv)==1,'usage: Partial174.py [--discover]')
    archive=HERE/'Nonlinear174.json.gz'; compressed=archive.read_bytes()
    A.need(len(compressed)<=100_000 and sha256(compressed).hexdigest()==CERT_HASH,'nonlinear certificate changed')
    with gzip.open(archive,'rb') as f: raw=f.read(500_001)
    A.need(len(raw)<=500_000,'certificate expansion cap')
    rows=json.loads(raw); A.need([tuple(key) for key,_ in rows]==keys,'nonlinear coordinates changed')
    data={tuple(key):proof for key,proof in rows}; used=set()
    checker=A.S.S.B.P.check_new
    def resolve(key):
        A.need(key in data and key not in used,'missing or duplicate nonlinear witness')
        used.add(key);return checker(key,data[key])
    checked=nonlinear(env,23,9,9,orders=admissible(blocks,st.exact),resolve=resolve)
    A.need(len(used)==14 and checked==nl and checked['exterior']==0,'nonlinear coverage incomplete')
    A.need(sha256(openraw).hexdigest()==OPEN_HASH and (HERE/'Open174.json').read_bytes().replace(b'\r\n',b'\n')==openraw,
           'open internal coordinates changed')
    covered=0
    if CHEAP:
        archive=HERE/'Linear174.json.gz'; compressed=archive.read_bytes()
        A.need(len(compressed)<=3_000_000 and sha256(compressed).hexdigest()==LINEAR_HASH,'linear subfamily changed')
        with gzip.open(archive,'rb') as f: linraw=f.read(3_000_001)
        A.need(len(linraw)<=3_000_000,'linear receipt expansion cap')
        records=json.loads(linraw)
        A.need([tuple(key) for key,_ in records]==[t.gaps[i] for i in CHEAP],'unexpected linear subfamily coordinates')
        linear={tuple(key):proof for key,proof in records}
        for key,proof in linear.items():
            A.need(not list(checker(key,proof)),'linear subfamily contains a divisor that must be screened')
        covered=len(linear)
    print(f'PARTIAL h174: nonlinear cleared; linear exterior empty; {len(t.gaps)-covered} internal linear gaps NOT PROVED.',dict(checked),flush=True)


if __name__=='__main__':main()
