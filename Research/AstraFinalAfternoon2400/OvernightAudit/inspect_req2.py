import json
base='Research/AstraFinalAfternoon2400/Overnight3-856/'
d=json.load(open(base+'certificate_m1_m5_m17.json'))
print('scope=',json.dumps(d['scope'],indent=1)[:1500])
print('counts_total',d['counts_total'])
for m,blk in d['blocks'].items():
    print('=== block m=',m,'keys',list(blk.keys()))
    for k,v in blk.items():
        if isinstance(v,(list,dict)): print('   ',k,type(v).__name__,len(v))
        else: print('   ',k,type(v).__name__,str(v)[:120])
    if 'families' in blk:
        fams=blk['families']
        if isinstance(fams,dict):
            k0=list(fams)[0]; print('   family sample key',k0,json.dumps(fams[k0])[:400])
        else: print('   family sample',json.dumps(fams[0])[:400])
    for key in blk:
        if 'record' in key:
            v=blk[key]; item=(v[list(v)[0]] if isinstance(v,dict) else v[0])
            print('   record sample',json.dumps(item)[:500])
        if key=='survivors': print('   survivors sample',json.dumps(v[:1])[:500] if v else v)
