"""Join actual-Euler-pair certificates, not maxima from incomparable projections."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import H
from FermatJoint import run as price5

def main(h):
    assert h in (102,108);old=json.loads((H/f'HighTwo-{h}.json').read_bytes());assert old['unbounded_small_exponent_ceiling']==225
    upper=json.loads((H/f'HighJoint-{h}.json').read_bytes());cap5=price5(h);data={int(a):[q for q in qs if q!=5 or int(a)<=cap5] for a,qs in upper.items()};out={a:q for a,q in data.items() if q};print(h,'exactly left above 225',out,'upper',max([225,*out]),flush=True);return out
if __name__=='__main__':assert __debug__;h=int(sys.argv[1]);x=json.loads(json.dumps(main(h)));path=H/f'BindHeights-{h}.json';
if __name__=='__main__':
    if '--record' in sys.argv:path.write_text(json.dumps(x,separators=(',',':'))+'\n',encoding='utf8')
    else:assert x==json.loads(path.read_bytes())
