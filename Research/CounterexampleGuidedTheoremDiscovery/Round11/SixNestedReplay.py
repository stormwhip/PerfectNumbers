"""Cold verify a scoped patch to the exact f18:g6 Round10 frontier."""
import argparse,json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'Round10'),str(HERE.parent/'Round7'),str(HERE.parent/'Round4')]
from EighteenSixReplay import replay as prior_replay,fourth_closed
from AutoAbsence import verify,require,child_domain,Q
from EighteenSixReturn import P,Z
from JoinSeven import coverage


def replay(path):
    b=prior_replay(HERE.parent/'Round10/EighteenSixBoundedPacket.json')
    a=verify(path)
    require(a['key']==[7,24] and a['first']==18,'wrong root')
    require(set(a['proof']['cases'])=={'6'},'wrong second')
    node=a['proof']['cases']['6']; require(node['pivot']==Z and set(map(int,node['cases']))<={6,22,30,36},'wrong third scopes')
    scope=child_domain([(7,24),(Q,18)],(19,),P)[0]['6']; ar=[]
    def fill(rows, n, trail):
        if 'pivot' not in n:return
        q=n['pivot'];ds,_=child_domain(rows,tuple(n.get('active_absent',[19])),q)
        for h,rr in ds.items():
            if h in n['cases']:fill(rr,n['cases'][h],trail+[(q,int(h))])
            elif len(trail)>=2 and fourth_closed(rr,q):
                n['cases'][h]={'strict_arithmetic':True};ar.append(trail+[(q,int(h))])
        n['missing']=[h for h in n['missing'] if str(h) not in n['cases']]
    fill(scope,node,[(P,6)])
    joined=coverage([b,a])[18]
    open_paths=[p[1:] for p in joined['open_paths'] if p and tuple(p[0])==(P,6)]
    new={'sha256':a['sha256'],'proof':a['proof'],'forest_paths':a['strict_leaf_paths'],'arithmetic_paths':ar}
    return {'key':[7,24],'first':18,'second':6,'whole_second':not open_paths,'remaining_under_g6':open_paths,
            'whole_third_count':len(node['domain'])-len({p[0][1] for p in open_paths}), 'patch':new,
            'base_sha256':b['sha256'],'assisted':True}


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('packet',type=Path)
    print(json.dumps(replay(ap.parse_args().packet)))
