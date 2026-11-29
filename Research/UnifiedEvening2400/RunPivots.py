"""Build or replay the two-row price pack. Input lists are trial domains, not an assertion of complete coverage."""
import argparse,json,sys
from pathlib import Path
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
import PivotPrice as P

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write',action='store_true');ap.add_argument('keys',nargs='*');args=ap.parse_args()
    x=json.loads((H/'PivotInputs.json').read_bytes());prime=P.primes(x['pratt'])
    for key in args.keys or x['subjects']:
        t,fs=x['subjects'][key];p,e=map(int,key.split(':'));P.check(prime(p) and prime(t),'uncertified pivot');g=x['pratt'][str(t)][0] if str(t) in x['pratt'] else next(z for z in range(2,t) if len({pow(z,i,t) for i in range(1,t)})==t-1)
        w=min([o-1 for o in range(3,P.LIMIT+1,2) if (t-1)%o==0] or [2]);w=min(w,16)
        table,out=P.fibers(p,e,t,fs,g,w);data={'key':[p,e],'pivot':t,'weight':w,'losses':table,'fibers':out};path=H/'Pivots'/f'{p}-{e}.json';blob=json.dumps(data,separators=(',',':'))+'\n'
        if args.write:path.parent.mkdir(exist_ok=True);path.write_text(blob)
        else:P.check(json.loads(path.read_bytes())==json.loads(blob),'pivot packet differs: '+key)
        print(key,'w',w,'loss rows',len(table),'complete fibers',[f for f,v in out.items() if v['remaining']==[[],[]]],flush=True)
if __name__=='__main__':main()
