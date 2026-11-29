"""Independently project accepted B/F whole key from frozen incidence. No proof replay."""
from pathlib import Path
import json
from collections import Counter
R=Path(__file__).resolve().parents[2]
a=json.loads((R/'AstraFinalAfternoon2400/OpenFrontier.json').read_bytes());k=(19,222)
s={(v,p,e) for v,ks in a['ShardRemainders'].items() for p,e in ks};assert {v for v,p,e in s if (p,e)==k}=={'P19_I00046'}
def count(s):
 c=Counter(v for v,p,e in s);return 3072-len(c),len(c),len({(p,e) for _,p,e in s}),sum(n==1 for n in c.values()),len(s)
assert __debug__ and count(s)==(3031,41,50,33,54);after={row for row in s if row[1:]!=k};assert count(after)==(3032,40,49,32,53)
assert {v for v,_,_ in s}-{v for v,_,_ in after}=={'P19_I00046'}
assert (R/'UnifiedEvening2400/F/Full19.md').is_file()
print('PASS independent projection using accepted F/Full19:',count(s),'->',count(after),'only P19_I00046')
