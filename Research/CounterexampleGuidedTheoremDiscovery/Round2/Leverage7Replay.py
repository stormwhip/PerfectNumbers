"""Cold proof: whole (7,24):66:2:4 removes one third-axis value, not the key."""
from pathlib import Path
import argparse
import json
import runpy
import sys

HERE = Path(__file__).resolve().parent
ROOT724 = HERE.parents[1] / 'Dec04Frontier2400' / 'Root724'


def replay(d):
    if not __debug__:
        raise ValueError('run without -O (imported verifiers use assertions)')
    sys.set_int_max_str_digits(0)
    K = runpy.run_path(str(ROOT724/'Deep66E4K18'/'Check.py'))
    C, B, child, req = (K[x] for x in ('C','B','children','req'))
    inherited = K['verify'](ROOT724/'Deep66E4K18'/'Split2551.json')
    req(inherited == json.loads((ROOT724/'Deep66E4K18'/'Receipt.json').read_bytes()),'inherited replay differs')
    req(inherited['remaining_under_e4']==[2,4,12,16,18] and inherited['open']==[2],
        'wrong inherited complement')
    V=K['V']
    src,_=V['novel']['load'](ROOT724/'Novel'/'Split66.json')
    rows=[(7,24),(K['Q'],66),(src['pivot'],2)]
    third=child(rows,(19,),595311860829152636957)[0]
    fourth=child(third['4'],(19,),632591)[0]
    q18=child(fourth['18'],(19,),2551)[0]
    req(set(q18)==set(inherited['leaves'])|{'2'},'wrong fifth domain')
    tail_rows=q18['2']
    q=2801; s=C.State(tail_rows)
    req(C.pc.prime64(q) and q not in s.rows and q not in s.bad and s.D%q==0, 'unforced final pivot')
    final,tail=child(tail_rows,(19,),q)
    full=set(d)=={'direct','final','ecpp','two','six'}
    req(full or set(d)=={'direct','final','ecpp'},'certificate fields')
    req(set(d['direct'])=={'2','4','12','16'} and set(d['final'])==set(final),
        'certificate has overlap/omission')
    reg=V['PrimeRegistry'](d['ecpp']); used=set()
    def prove(p):
        if p>=2**64:used.add(p)
        return reg(p)
    def leaf(rr, cert):
        req(set(cert)=={'roots','owners','head'},'forest fields')
        roots,owners,head=(cert[x] for x in ('roots','owners','head'))
        req(type(roots) is list and all(type(p) is int and p>2 for p in roots) and type(owners) is list
            and all(type(e) is list and len(e)==2 and all(type(p) is int and p>2 for p in e) for e in owners),
            'forest labels')
        s=C.State(rr)
        req(not s.conflict and s.bad==(19,), 'unexpected exact state')
        C.validate_forest(s,roots,owners,head,prove)
        a=C.Forest(s,roots,owners,head).lower()[0]
        b=V['exact_absence_bound'](rr,roots,owners,head,(19,),B)
        req(a==b and a>B, 'not a verified strict contradiction')
        return {'floor':len(str(a))-1,'roots':len(roots),'owners':len(owners)}
    ordinary={k:leaf(fourth[k],r) for k,r in d['direct'].items()}
    terminal={k:leaf(final[k],r) for k,r in d['final'].items()}
    fourth_historic=set(fourth)-set(map(str,inherited['remaining_under_e4']))
    req(set(fourth)==fourth_historic|set(ordinary)|{'18'} and len(fourth_historic)==9,'fourth coverage')
    result={'scope':[7,24,66,2,4], 'inherited_sha256':inherited['packet_sha256'],
            'final_pivot':q,'final_tail':tail,'final':terminal,'direct':ordinary,
            'fourth_domain':list(map(int,fourth)),'complete_third_exponents':[4],
            'remaining_third_exponents':[2,6],'whole_first_fibers':0,'whole_keys':0,'shards':0}
    if full:
        E6=ROOT724/'Deep66E6'
        s6=runpy.run_path(str(E6/'Check.py'))['verify'](E6/'Split2551.json')
        req(s6==json.loads((E6/'Receipt.json').read_bytes()) and s6['remaining']==[2], 'wrong e6 complement')
        c6=child(third['6'],(19,),2551)[0]
        req(set(c6)==set(s6['leaves'])|{'2'}, 'wrong e6 split coverage')
        for name,rr,p in (('two',third['2'],161233),('six',c6['2'],2801)):
            st=C.State(rr)
            req(C.pc.prime64(p) and p not in st.rows and p not in st.bad and st.D%p==0,'unforced nested pivot')
            ds,et=child(rr,(19,),p)
            req(set(ds)==set(d[name]), 'full certificate overlap/omission')
            result[name]={'pivot':p,'tail':et,'leaves':{e:leaf(ds[e],r) for e,r in d[name].items()}}
        prior=runpy.run_path(str(ROOT724/'Deep66Further'/'Check.py'))['verify'](ROOT724/'Deep66Further'/'Split2551.json')
        req(prior==json.loads((ROOT724/'Deep66Further'/'Receipt.json').read_bytes())
            and prior['remaining_third_exponents']==[2,4,6],'wrong third-axis historical complement')
        nov=V['novel']['check'](ROOT724/'Novel'/'Split66.json',{66})
        req(nov['open']==[2], 'wrong second-axis historical complement')
        result.update(scope=[7,24,66],complete_third_exponents=[2,4,6],remaining_third_exponents=[],whole_first_fibers=1)
    req(used==reg.subjects,'unused ECPP')
    result['ecpp_subjects']=len(used)
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--certificate', type=Path,default=HERE/'Leverage7Certificate.json')
    args=p.parse_args()
    print(json.dumps(replay(json.loads(args.certificate.read_bytes())),indent=2))
