import json,collections
base='Research/AstraFinalAfternoon2400/Overnight3-856/'
d=json.load(open(base+'certificate_m1_m5_m17.json'))
print('statement:',d['statement'][:400])
print('scope keys',list(d['scope'].keys()))
srv=d['survivors'][0]
print('survivor keys',list(srv.keys()),'m,s',srv['m'],srv['s'])
print('ppf keys',list(srv['prime_proof']['per_prime_factor'].keys()))
for r,v in srv['prime_proof']['per_prime_factor'].items():
    print(' factor',r,'keys',list(v.keys()),'P,Q',v['lucas_p'],v['lucas_q'])
c=collections.Counter(); maxbits=0
for m,blk in d['blocks'].items():
    for r in blk['records']:
        c[(r['divisor'] is None, r['divisor_is_prime'], r['mr_witness_base'] is not None, r['gcd_witness_base'] is not None, r['fermat_base'])]+=1
        if r['divisor']: maxbits=max(maxbits,r['divisor_bits'])
print('record variants',c,'max divisor bits',maxbits)
# counts per block
for m,blk in d['blocks'].items(): print(m,blk['counts'],len(blk['records']),len(blk['survivors']))
# check survivor block counts
print('counts_total',d['counts_total'])
