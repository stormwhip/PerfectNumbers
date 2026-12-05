"""Exact coefficient certificates for surviving W4 linear Euler boxes."""
import argparse,gzip,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6W4Linear import KEY,context,interior,exterior_w4
from H6ExteriorScout import best,check,discover
import H6W4Adaptive as A


def boxes(result,role):
    assert result['scope']==KEY and result['role']==role
    if role=='interior':
        assert result['tested']==17212 and result['remaining_count']==34
        assert result['by_block'] in ({19:34,5:0},{'19':34,'5':0})
        assert len(result['boxes'])==34
        return result['boxes']
    assert not result['sources'][0]['paths'] and result['sources'][0]['closed']
    w=[]
    assert [x['source'] for x in result['sources']]==[0,1,2]
    x1,x2=result['sources'][1:]
    assert x1['coordinates']==500 and x1['paths']==27243 and x1['tail_filtered']+x1['tail_retained']==500
    assert x2['coordinates']==105 and x2['paths']==976
    assert len(x1['scans'])==7 and len(x2['scans'])==6
    assert sum(z['coordinates'] for z in x1['scans'])==x1['tail_retained']
    assert sum(z['coordinates'] for z in x2['scans'])==105
    for x in (x1,x2):
        for z in x['scans']:
            assert not any(z[k] for k in ('guarded','hit_guard','divisors'))
            assert len(z['wide'])==z['oversize']
            w.extend(z['wide'])
    return w

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('role',choices=('interior','exterior'));p.add_argument('mode',choices=('stats','discover','check'));p.add_argument('--band-cap',type=int,default=2900);a=p.parse_args()
    assert __debug__ and 1<=a.band_cap<=3000
    name='H6W4'+a.role.title();dest=HERE/(name+'Polys.json.gz')
    if a.mode!='check':
        src='H6W4ExteriorSplit.discovery.json' if a.role=='exterior' else name+'Boxes.discovery.json'
        z=json.loads((HERE/src).read_text(encoding='utf-8-sig'))
    else:
        c=context();out=interior(*c,50000,boxes=True) if a.role=='interior' else exterior_w4(c,3000000,detail=True,tail=True,split=True)
        z=dict(scope=KEY,role=a.role,**out)
    w=boxes(z,a.role)
    if not w:
        r=dict(boxes=0,verified=0,pending=[],roots=0,closed_role=True)
    elif a.mode=='stats':
        if a.role=='exterior':
            q=A.plan(w);d={}
            for _,ss in q:
                for *_,k in ss:d[k]=d.get(k,0)+1
            r=dict(boxes=len(w),bands=sum(len(s) for _,s in q),dimensions=d)
        else:
            q=[best(v)[1] for v in w];m=[x[2][0] for y in q for x in y if x[1]]
            r=dict(boxes=len(w),bands=sum(map(len,q)),margin_hits=sum(x>=0 for x in m),min_margin=min(m,default=0))
    elif a.mode=='discover':
        g='Research/P19I00009/Continuation/C/.discovery/tools/usr';cmd=['wsl','-e','env',f'LD_LIBRARY_PATH={g}/lib/x86_64-linux-gnu',f'{g}/bin/gp','-fq','-s','128M']
        r=A.discover(w,cmd,dest) if a.role=='exterior' else discover(w,cmd,a.band_cap,dest=dest)
    else:
        q=json.loads(gzip.decompress(dest.read_bytes()))
        r=A.check(w,q) if a.role=='exterior' else check(w,q)
        assert (r.get('closed_role') or r.get('closed_exterior')) and not r['pending']
    if 'closed_exterior' in r:r['closed_role']=r.pop('closed_exterior')
    print(json.dumps(dict(scope=KEY,role=a.role,**r),sort_keys=True))

if __name__=='__main__':main()
