"""An exact conditional no-gap rerooting split at a genuine prime divisor of D.
Record which children require more work after reusing an owner's tree.
"""
from Forced import *
from math import prod
sys.path.insert(0,str(H.parents[1]/'AstraFinalAfternoon2400/Overnight7ThirtyFour'));from Recheck import child_domain

def main(args):
    sys.set_int_max_str_digits(0);name,base,*selection=args;base=int(base);d=json.loads((H/'Intense'/(name+'.json')).read_bytes());rows=list(map(tuple,d['rows']));s=C.State(rows);cases,tail=child_domain(rows,s.bad,base);print('partition',name,base,'rawtail',tail,'live',len(cases),flush=True);dr=H/'Partitions';dr.mkdir(exist_ok=True);res=[]
    for k,v in sorted(cases.items(),key=lambda kv:int(kv[0])):
        if selection and int(k) not in list(map(int,selection)):continue
        f=dr/f'{name}-{base}-{k}.json';tmp=reroot(v,d);ff=FastForest(C.State(v),tmp['roots'],tmp['owners'],tmp['head']);score=ff.lower()[0];tmp['floor']=len(str(score))-1
        f.write_text(json.dumps(tmp,separators=(',',':'))+'\n');res.append([int(k),tmp['floor']]);print(res[-1],flush=True)
    print('open',[(k,v) for k,v in res if v<2401],flush=True)
if __name__=='__main__':main(sys.argv[1:])
