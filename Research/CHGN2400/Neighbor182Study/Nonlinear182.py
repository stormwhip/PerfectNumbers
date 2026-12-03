"""Separate h182 nonlinear coverage receipt; no linear exclusion is asserted."""
import gzip,json,sys
from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'NeighborScreen'))
from Screen import A,scan
from Nonlinear import admissible,nonlinear

DIGEST='1ebf4106359abd34d988710d7a1e7d1b94953e69e52acd3a7e4f4f71a3680831'


def main():
    sys.set_int_max_str_digits(0)
    h=182
    registry,_=A._historical_q46(A.F.REPO/'Research/Night2400/C11/DeepLeaves.json.gz')
    seed=f'V22SEED1\nbound 2400\nexact 19 46\nexact 23 {h}\nexact 4098026841288271 16\nexact {A.Q46} 10\n'
    bound,exact=A.V._seed(seed,registry=registry)
    st,_,env,blocks,_,_,_,_=scan(h,context=True)
    A.need(bound==10**2400 and exact==st,'h182 seed changed')
    os=admissible(blocks,st.exact);open_rows=[]
    baseline=nonlinear(env,23,9,9,orders=os,collect=open_rows)
    keys=[r[:5] for r in open_rows]
    A.need(len(keys)==2 and baseline['roots']==1153 and baseline['internal']==34352 and baseline['exterior']==0,
           'h182 nonlinear coverage census changed')
    path=HERE/'Nonlinear182.json.gz'
    if sys.argv[1:]==['--discover']:
        spec=spec_from_file_location('_neighbor204_discover',HERE.parent/'Neighbor204'/'Discover.py')
        D=module_from_spec(spec);spec.loader.exec_module(D)
        rows=[[key,D.tile(key,4)[0]] for key in keys]
        path.write_bytes(gzip.compress((json.dumps(rows,separators=(',',':'))+'\n').encode('ascii'),mtime=0))
        print('DISCOVERY ONLY',sha256(path.read_bytes()).hexdigest(),flush=True);return
    A.need(len(sys.argv)==1,'usage: Nonlinear182.py [--discover]')
    b=path.read_bytes();A.need(len(b)<=30_000 and sha256(b).hexdigest()==DIGEST,'h182 witness hash changed')
    with gzip.open(path,'rb') as f:raw=f.read(100_001)
    A.need(len(raw)<=100_000,'h182 witness expansion cap')
    rows=json.loads(raw)
    A.need([tuple(key) for key,_ in rows]==keys,'h182 nonlinear exact coordinates changed')
    data={tuple(key):proof for key,proof in rows}; used=set()
    def resolve(key):
        A.need(key in data and key not in used,'unexpected nonlinear proof key')
        used.add(key);return A.S.S.B.P.check_new(key,data[key])
    checked=nonlinear(env,23,9,9,orders=os,resolve=resolve)
    A.need(used==data.keys() and checked==baseline,'h182 nonlinear coverage incomplete')
    print('PARTIAL h182: nonlinear Euler cases excluded; linear exterior and internal unproved.',dict(checked))


if __name__=='__main__':main()
