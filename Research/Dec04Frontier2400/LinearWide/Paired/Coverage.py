"""Reconstruct exact disjoint location slices and serialize compact per-i j intervals."""
import argparse
import gzip
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Band import HERE, Q, baseline
from Positions import A,C,P,S,parameters,verify,require,path
from LowerShort import FLOOR

OLD=[(61,1),(45,8),(40,10),(28,15),(16,20),(5,25),(1,27)]

def compact(points):
    ans={}
    for i,j in sorted(points):
        a=ans.setdefault(str(i),[])
        if a and a[-1][1]+1==j:a[-1][1]=j
        else:a.append([j,j])
    return ans

def original_block(key,i,j):
    if key=='A':return i==0 and j<30
    return i<64 and j<28 and (412*P**i*S**j)**7<=C**2 and not any(i>=a and j>=b for a,b in OLD)

def ledger():
    m,base=baseline();live=set(base);closed=set();records=[]
    for f in sorted(HERE.glob('Band*.json'),key=lambda f:int(f.stem[4:])):
        d=json.loads(f.read_bytes());lo=d.get('after',1000000);hi=d['through']
        require(lo==(records[-1]['through'] if records else 1000000) and hi>lo,'band chain')
        expect=sorted(t for t in base if 2*m[t]-1>=FLOOR and lo<Q//(2*m[t])<=hi)
        require(hi==int(f.stem[4:]) and [tuple(r['ij']) for r in d['rows']]==expect and d['before']==len(live) and d['remaining']==len(live)-len(expect) and
                all(t in live and r['status']=='excluded' and r['kmax']==Q//(2*m[t]) for t,r in zip(expect,d['rows'],strict=True)),'wrong stored band')
        live-=set(expect);closed.update(expect);records.append({'after':lo,'through':hi,'new':expect})
    universe={(i,j) for i in range(269) for j in range(102)}
    all_axes={t for t in universe if not (t[0]*t[1])}
    outside=live|all_axes; old={k:{(i,j) for i,j in outside if original_block(k,i,j)} for k in ('A','C')}; internal={k:set(v) for k,v in old.items()}; anchors=[]
    for f in sorted((HERE/'Positions').glob('*.json.gz')):
        rec=json.loads(gzip.decompress(f.read_bytes()));key,a,b=rec[:3]; windows=verify(rec)
        require(f==path((key,a,b)),'wrong position file')
        take={(i,j) for i,j in internal[key] if i>=a and j>=b};internal[key]-=take
        anchors.append(dict(block=key,i=a,j=b,windows=windows,increment=sorted(take)))
    # Compose the proved uniform far K100 with the ten exhaustive small Euler
    # classes. The net and upper-band certificates are different predicates.
    from NetGrid import near,project,internal_min
    from Replay import CHAIN,INTERNAL_K
    current=CHAIN[-1];near();price=project(current,rebated=True);full={tuple(t) for t in price['whole']}
    delta=set(live)&full;axes=all_axes-full
    require(not closed&full,'whole-coordinate double credit')
    int_K=max(current,INTERNAL_K);int_price=price if int_K==current else project(int_K,rebated=True)
    for k in internal:internal[k]-={tuple(t) for t in int_price['large_'+k]}
    from Bounded import verify as bounded_verify,path as bounded_path
    bounded=[]
    from PacketList import rows as bounded_rows
    for f,row in bounded_rows():
        K,block,i,j=row[:4]
        if K>int_K:continue  # a narrower conditional interval cannot be spent
        require(f==bounded_path(*row[:4]),'wrong bounded filename');n=bounded_verify(row)
        take=(i,j) in internal[block];internal[block].discard((i,j));bounded.append([K,block,i,j,n,take])
    extremain=(live|all_axes)-{tuple(t) for t in price['large_exterior']}
    full_after=(live|all_axes)-(extremain|internal['A']|internal['C'])
    # Rebuild projected positive and axial residuals by union of locations, so a
    # bounded internal certificate can finish a coordinate already exterior-empty.
    surviving=(extremain|internal['A']|internal['C']);axes=all_axes&surviving
    pos_after=live&surviving
    floors=[(max(10**8+1,2*P**i*S**j-1),'ext',i,j) for i,j in extremain]
    floors.extend((internal_min(k,i,j),k,i,j) for k in internal for i,j in internal[k]);least=min(floors)
    require(len(base)==22193 and len(all_axes)==370 and len(universe)==27438 and len(m)==27068,'raw domain')
    return dict(strict_Q=str(Q),before_positive=len(base),after_positive=len(pos_after),bands=records,bounded=bounded,
                price_K=current,internal_K=int_K,scalar_loss_at_scale20=237,whole_net=sorted(full),positive_net_delta=sorted(delta),whole_low=sorted(full_after),positive_low_delta=sorted(live&full_after),whole_axis_remaining=compact(axes),
                remaining_positive=compact(pos_after),exterior_remaining=compact(extremain),near_q_exclusive=10**8,minimum_q_inclusive=least[0],weakest_location=least[1:],
                prior_internal_counts={k:len(v) for k,v in old.items()}, anchors=anchors,
                internal_after={k:compact(v) for k,v in internal.items()},internal_remaining_counts={k:len(v) for k,v in internal.items()})

if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path);parser.add_argument('--compare',type=Path);a=parser.parse_args();data=ledger()
    # Canonical JSON shape for tuples as well as lists.
    text=json.dumps(data,sort_keys=True,separators=(',',':'))+'\n'
    if a.output:
        with a.output.open('x',encoding='ascii',newline='\n') as f:f.write(text)
    if a.compare:require(json.loads(text)==json.loads(a.compare.read_bytes()),'record mismatch')
    print('PASS',data['before_positive'],data['after_positive'],data['prior_internal_counts'],data['internal_remaining_counts'])
