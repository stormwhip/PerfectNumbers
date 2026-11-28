import json
base='Research/AstraFinalAfternoon2400/Overnight3-856/'
d=json.load(open(base+'certificate_m1_m5_m17.json'))
print('TOP KEYS',list(d.keys()))
for k,v in d.items():
    if isinstance(v,(list,dict)):
        print(' ',k,type(v).__name__,len(v))
    else:
        print(' ',k,type(v).__name__,str(v)[:100])
import pprint
# show structure of a family and record and survivor
def sample(name,obj):
    print('---',name,'---')
    print(json.dumps(obj,indent=1)[:1200])
if 'families' in d: sample('family', (d['families'][list(d['families'])[0]] if isinstance(d['families'],dict) else d['families'][0]))
for key in d:
    if 'record' in key or 'composite' in key or 'survivor' in key:
        v=d[key]; sample(key, (v[list(v)[0]] if isinstance(v,dict) else (v[0] if v else v)))
