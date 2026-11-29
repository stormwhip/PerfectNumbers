"""Optional discovery: try short nested pivots if direct owner recursion plateaus.
A trial chooses a forced root, then evaluates ALL actual exponents up to its
monotone size tail. Saved data is never accepted without regenerating the domain.
"""
from Forced import *
import os
from Abundancy import bans
sys.path.insert(0,str(H.parents[1]/'AstraFinalAfternoon2400/Overnight7ThirtyFour'));from Recheck import child_domain
from concurrent.futures import ThreadPoolExecutor

def scout(name,extra_path='Deep',nboost=60):
    seed=json.loads((H/extra_path/(name+'.json')).read_bytes());rows=list(map(tuple,seed['rows']));base=int(os.environ.get('PIVOT','0')) or max(seed['roots']);assert base in seed['roots'];ds,tail=child_domain(rows,(),base);dr=H/os.environ.get('OUTPUT_LEVEL','Final');dr.mkdir(exist_ok=True);print('scout',name,base,len(ds),tail,flush=True)
    for k,v in ds.items():
        file=dr/f'{name}-{k}.json'
        if file.exists():continue
        s=C.State(v);d=reroot(v,seed);bad=bans(d);d['bad']=bad
        if bad is None:d['abundant']=True;d['floor']=0
        else:
            s=C.State(v,absent=bad);rs=d['roots'];seen=set(rs);es=[]
            for q,z in d['owners']:
                if z in seen and q not in bad:es.append([q,z]);seen.add(q)
            d['owners']=es;ff=FastForest(s,rs,es,d['head']);val=ff.lower()[0];d['floor']=len(str(val))-1
        file.write_text(json.dumps(d,separators=(',',':'))+'\n');print('node',name,k,d['floor'],flush=True)
if __name__=='__main__':
    sys.set_int_max_str_digits(0);names=sys.argv[1:];
    with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(lambda name:scout(name,os.environ.get('INPUT_LEVEL','Deep')),names))
