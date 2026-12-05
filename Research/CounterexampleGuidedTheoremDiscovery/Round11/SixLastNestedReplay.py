"""Independently join a final two-branch supplemental patch with frozen proofs."""
import argparse,json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from SixNestedReplay import P,Z,Q,coverage,verify,require,child_domain,fourth_closed,prior_replay
from SixNestedReplay import replay as earlier


def replay(path):
    baseline=prior_replay(HERE.parent/'Round10/EighteenSixBoundedPacket.json')
    before=earlier(HERE/'SixNestedBoundedPacket.json')
    a=verify(path); root=a['proof']
    require(a['first']==18 and root['pivot']==P and set(root['cases'])=={'6'},'wrong outer patch')
    n=root['cases']['6'];require(n['pivot']==Z and n['cases'].keys()<={'6','36'},'wrong third patch')
    for h,branch in n['cases'].items():
        pivot,k=(1792027833325577,'16') if h=='6' else (7530037231623583321,'6')
        require(branch['pivot']==pivot and set(branch['cases'])=={k},'out of delegated scope')
    exact=child_domain([(7,24),(Q,18)],(19,),P)[0]['6'];ar=[]
    def fill(rows,node,depth):
        if 'pivot' not in node:return
        ds,_=child_domain(rows,tuple(node.get('active_absent',[19])),node['pivot'])
        for k,r in ds.items():
            if k in node['cases']:fill(r,node['cases'][k],depth+1)
            elif depth>=3 and fourth_closed(r,node['pivot']):
                node['cases'][k]={'strict_arithmetic':True};ar.append(r[2:])
        node['missing']=[k for k in node['missing'] if str(k) not in node['cases']]
    fill(exact,n,1)
    evidence=before['patch']; prior={'key':[7,24],'first':18,'sha256':evidence['sha256'],'proof':evidence['proof']}
    all_=coverage([baseline,prior,a])[18]
    left=[v[1:] for v in all_['open_paths'] if v and tuple(v[0])==(P,6)]
    return {'key':[7,24],'first':18,'second':6,'whole_third_count':100-len({x[0][1] for x in left}),
            'whole_second':not left,'remaining_under_g6':left,'patch_sha256':a['sha256'],'proof':a['proof'],
            'strict_leaf_paths':a['strict_leaf_paths'],'arithmetic_paths':ar,'assisted':True}


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('packet',type=Path);a=p.parse_args()
    print(json.dumps(replay(a.packet)))
