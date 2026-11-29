"""Check remnant 223-sources against the four exact deficits; scopes and floors separately."""
import sys,json,math
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here));from verify import row,rows,S,val
for line in (here/'extend.jsonl').read_text(encoding='utf-8-sig').splitlines():
    d=json.loads(line);r=d['row'];tar,*_=row(*rows[r-1]);print(r,[(p,h,[val(S(p,h),q) for q in tar]) for p,h,b in d['open'] if any(S(p,h)%q==0 for q in tar)])
