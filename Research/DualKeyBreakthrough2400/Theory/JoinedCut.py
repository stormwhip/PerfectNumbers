"""CRT cofactor-power join above 10^592. See Order.md."""
from pathlib import Path
import sys,json
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from PowerCofactor import census, A,C,R,P
from CofactorJoin import cert

def run(exp):
    out=[]
    for (l,c,a),U in sorted(census(10**exp).items()):
        row=cert(A if l==269 else C,l,c,a,U,R,P);out.append(dict(ell=l,c=c,a=a,**row));print(l,c,a,row.get('undecided',False),row.get('estimate',row.get('candidates')),row.get('tested'),flush=True)
    return dict(exponent=exp,bins=out,proved=all(not row.get('undecided') for row in out))
if __name__=='__main__':
    assert __debug__;e=int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else 593;z=run(e);f=H/('JoinedCut.json' if e==593 else f'JoinedCut{e}.json')
    if '--record' in sys.argv:assert z['proved'];f.write_text(json.dumps(z,indent=2)+'\n',encoding='utf8')
    elif '--explore' not in sys.argv:assert z==json.loads(f.read_bytes());print('MATCH')
    print('proved',z['proved'])
