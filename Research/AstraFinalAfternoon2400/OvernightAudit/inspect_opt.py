import json
base='Research/AstraFinalAfternoon2400/Overnight3-856/'
d=json.load(open(base+'certificate_m_le_1001.json'))
print('TOP KEYS',list(d.keys()))
print('version',d.get('version'),'counts_total',d.get('counts_total'))
print('scope keys',list(d['scope'].keys()))
print('multipliers count',len(d['scope']['multipliers']),'sample',d['scope']['multipliers'][:10],'...',d['scope']['multipliers'][-3:])
print('blocks type',type(d['blocks']).__name__,'len',len(d['blocks']))
k0=list(d['blocks'])[0]; blk=d['blocks'][k0]
print('block key',k0,'block keys',list(blk.keys()))
for kk,vv in blk.items():
    print('  ',kk,type(vv).__name__,len(vv) if isinstance(vv,(list,dict)) else vv)
print('survivors count',len(d['survivors']))
print('survivor sample',json.dumps(d['survivors'][0])[:800])
# records with divisor null vs not
import collections
c=collections.Counter()
for m,blk in d['blocks'].items():
    for r in blk['records']:
        c[(r['divisor'] is None, r['mr_witness_base'] is not None, r['gcd_witness_base'] is not None, r['fermat_base'])]+=1
print('record variant counts',c)
print('family sample',json.dumps(d['blocks'][k0]['families'][0])[:300])
