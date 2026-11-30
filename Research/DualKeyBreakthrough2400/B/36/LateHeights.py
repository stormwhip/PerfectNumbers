"""Last exact intersection: q=157 shared cubic and order-13 accounting before further height projection."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from EqualCube73 import run,H

def check(h):
    x=json.loads((H/f'BindHeights-{h}.json').read_bytes());r=run(h,157);out={a:[q for q in qs if q!=157 or int(a) in r] for a,qs in x.items()};out={a:qs for a,qs in out.items() if qs};print('final above 225',h,out,flush=True);return out
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);h=int(sys.argv[1]);x=check(h);path=H/f'LateHeights-{h}.json';
if __name__=='__main__':
    if '--record' in sys.argv:path.write_text(json.dumps(x,separators=(',',':'))+'\n',encoding='utf8')
    else:assert x==json.loads(path.read_bytes())
