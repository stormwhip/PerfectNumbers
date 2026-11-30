"""Union actual certified exclusions without summing overlapping donor and fourth cells. Whole = upper-coordinate exclusion; per-parent children are exact differences only where a fourth split was supplied."""
import json,sys
from pathlib import Path
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));from Domain import space

def current():
 orig=space();whole=set();groups={};seen={};piv={};used=[]
 for p in sorted(R.glob('Pack[0-9]*.json'))+sorted(R.glob('Donors[0-9]*.json')):
  rows=json.loads(p.read_bytes())['rows'];assert set(rows)<=orig.keys() and not set(rows)&whole;whole.update(rows);used.append(p.name)
 for p in sorted(R.glob('Fiber[0-9]*.json'))+sorted(R.glob('Transfer[0-9]*.json')):
  used.append(p.name)
  for tag,v in json.loads(p.read_bytes())['rows'].items():
   assert tag in orig;z,dom=v['pivot'],sorted(v['direct']);assert piv.setdefault(tag,(z,dom))==(z,dom);a=seen.setdefault(tag,set());b=set(map(int,v['closed']));assert not a&b and b<=set(dom);a.update(b)
 extra=sum(len(seen[k]) for k in seen if k not in whole);remaining={}
 for tag in orig:
  if tag in whole:continue
  if tag in piv:
   z,dom=piv[tag];rest=sorted(set(dom)-seen[tag]);
   if not rest:continue
   remaining[tag]={'pivot':z,'exponents':rest}
  else:remaining[tag]=None
 return {'status':'NON_CLOSED' if remaining else 'PROVED_FULL_KEY','origin':len(orig),'parent_remaining':len(remaining),'net_conditional_child_exclusions_after_whole_donor':extra,'files':used,'remaining':remaining}
if __name__=='__main__':
 assert __debug__;res=current();
 if '--save' in sys.argv:(R/'Residual.json').write_text(json.dumps(res,indent=1)+'\n')
 else:assert res==json.loads((R/'Residual.json').read_bytes())
 print('Parents',res['origin'],'=>',res['parent_remaining'],'fourth declared wins (including full-fiber components, excluding direct donor duplicate)',res['net_conditional_child_exclusions_after_whole_donor']);print('Groups',[(k,sum(tag.startswith(k+',') for tag in res['remaining'])) for k in ('12,2','42,2','42,6','42,10')]);
