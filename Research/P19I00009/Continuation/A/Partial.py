"""Replay partial h6 reductions; never subtract an original triple."""
import argparse,json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Frontier import cold

HERE=Path(__file__).resolve().parent


def read(name):return json.loads((HERE/name).read_bytes())


def part(name,argv,scope,owner,open_,replay):
    z=read(name)
    assert z['scope']==scope and z['owner']==owner and z['open']==open_
    assert set(z['results'])==set(map(str,z['live']))
    assert all(v['closed']==(int(h) not in open_) for h,v in z['results'].items())
    if replay:assert cold(HERE/argv[0],*argv[1:],'--check')==z
    return dict(scope=scope,owner=owner,live=z['live'],open=open_)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true')
    choices=['a2x4','a2x8','a2x30','a22x2']
    p.add_argument('scope',nargs='*',metavar='SCOPE',help='one or more of '+', '.join(choices));a=p.parse_args()
    ids=a.scope or choices
    if len(set(ids))!=len(ids) or not set(ids)<=set(choices):p.error('invalid or repeated SCOPE')
    roots=[]
    if 'a2x4' in ids:
        s=[2,6,2,719850697,4];p=23280019128724694477380389391
        q=part('X4SplitReceipt.json',['Scout.py','4'],s,p,[2,6,8,10,12],a.cold)
        z=read('X4Upper12Receipt.json')
        assert z['scope']==s+[p,12] and z['closed'] and z['ready']
        assert all(not(v['guarded'] or v['oversize'] or v['divisors']) for v in z['scans'])
        if a.cold:assert cold(HERE/'X4Upper.py','12','--check')==z
        roots.append(dict(original=s[2:],partitions=[q],closed_descendants=[z['scope']],remaining=[2,6,8,10]))
    if 'a2x8' in ids:
        s=[2,6,2,719850697,8];p=1314825435597615274913540679176170005577;q=802916437042261
        ls=[part('X8SplitReceipt.json',['Scout.py','8'],s,p,[1,4,6],a.cold),
            part('X8EulerLevel1Receipt.json',['X8Axis.py','1'],s+[p,1],q,[2,6,8,10,12],a.cold),
            part('X8EulerLevel2Receipt.json',['X8Axis.py','2'],s+[p,1,q,2],151652506439106063280719133,[2,4,6],a.cold)]
        more=[]
        tail=[2,8,10,12,16,18,22,26,28,30,32,36,38,40,42,46,50,52]
        for h,n,rem in ((2,18,[2,8,10,12]),(6,16,[2,8]),(8,15,[]),(10,14,[]),(12,13,[])):
            sc=s+[p,1,q,h]
            z=part(f'X8Upper{h}Receipt.json',['X8Upper.py',str(h)],sc,43182706001,rem,a.cold)
            assert z['live']==tail[:n]
            if rem:ls.append(z)
            else:more.append(sc)
        z=read('X8AbundanceReceipt.json')
        assert z['scope']==s+[p,4] and z['owner']==3 and z['owner_exact']==4 and z['status']=='OPEN'
        assert z['new_original_exclusions']==[] and len(z['bans'])==53
        if a.cold:assert cold(HERE/'X8Abundance.py','--check')==z
        roots.append(dict(original=s[2:],partitions=ls,remaining=[1,4,6],closed_descendants=more,
                          refined_owner_remaining=[2,6],local_exact=[dict(scope=z['scope'],owner=3,height=4,
                                                                         bans=z['bans'],
                                                                          placement_domains=z['placement_domains'])]))
    if 'a2x30' in ids:
        s=[2,6,2,719850697,30];o=[2,6,8,10,12,16,18,22,26,28,30,36]
        z=part('X30SplitReceipt.json',['Scout.py','30'],s,54251,o,a.cold)
        roots.append(dict(original=s[2:],partitions=[z],remaining=o))
    if 'a22x2' in ids:
        s=[2,6,22,47,2];o=[2,6,8,10,12,16,18,20,22,26,28,30,32,36,38,40,42,46,48,50,52,56,58,60,62,66,68,70,72,76,78,80,82,86,88,90,92,96,98,100,102,106,108]
        z=part('Anchor22X2SplitReceipt.json',['A22Low.py','2'],s,61,o,a.cold)
        roots.append(dict(original=s[2:],partitions=[z],remaining=o))
    print(json.dumps(dict(status='OPEN',scope=[2,6],cold=a.cold,partial=roots,new_original_exclusions=[]),sort_keys=True))

if __name__=='__main__':main()
