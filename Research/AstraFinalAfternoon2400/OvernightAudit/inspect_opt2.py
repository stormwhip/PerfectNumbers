import json
base='Research/AstraFinalAfternoon2400/Overnight3-856/'
d=json.load(open(base+'certificate_m_le_1001.json'))
svs={(x['m'],x['s']):x for x in d['survivors']}
for key in [(77,693),(77,755),(77,829),(121,683),(25,680)]:
    if key in svs:
        x=svs[key]
        print('===',key,'digits',x['q_digits'],'keys',list(x.keys()))
        print(' fac',x['prime_proof']['n_plus_1_factorization'])
        print(' ppf keys',list(x['prime_proof']['per_prime_factor'].keys()))
        print(' ext',x.get('external'))
print('block survivors sample',d['blocks']['77']['survivors'], 'records sample',d['blocks']['77']['records'][:2])
print('counts_total',d['counts_total'])
print('scope multipliers len',len(d['scope']['multipliers']))
# family count across blocks
import statistics
fc=[len(b['families']) for b in d['blocks'].values()]
print('family counts: total',sum(fc),'min/max',min(fc),max(fc))
