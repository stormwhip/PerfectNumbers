"""Read all independent cold checkers to bind the whole h10/P8 branch."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10EightUpper import check as upper
from H10EightQ1 import check as q1
from H10EightQ2Upper import check as q2upper
from H10EightQ2Four import check as q2four
from H10EightQ2Rest import check as q2rest
from H10Eight import P,Q


def bind(a,b,c,d,e):
    assert a['scope']==[12,10,P,8] and a['remaining']==[1,2]
    assert b['scope']==[12,10,P,8,Q,1] and b['closed'] and b['remaining']==[]
    assert c['scope']==e['scope']==[12,10,P,8,Q,2] and c['split']==e['split']
    assert d['scope']==[12,10,P,8,Q,2,c['split']['owner'],4] and d['closed'] and d['remaining']==[]
    assert set(c['remaining'])&set(e['remaining'])=={4}
    assert set(c['remaining'])|set(e['remaining'])==set(c['split']['spectrum'])
    assert 4 in c['remaining'] and 4 in e['remaining']
    leaves=len(a['closed_heights'])+1+b['leaves']+len(c['bank'])+2+len(e['euler'])+len(e['ordinary_carrier_crt'])
    assert leaves==34
    return dict(scope=[12,10,P,8],secondary=a['split'],tertiary_q2=c['split'],leaves=leaves,remaining=[],closed=True)


def check():return bind(upper(),q1(),q2upper(),q2four(),q2rest())

if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in (['--check'],['--bind-receipts'])
    if sys.argv[1]=='--check':print(json.dumps(check()),flush=True)
    else:
        here=Path(__file__).resolve().parent
        print(json.dumps(bind(*(json.loads((here/f'H10Eight{k}Receipt.json').read_text(encoding='ascii')) for k in ('Upper','Q1','Q2Upper','Q2Four','Q2Rest')))),flush=True)
