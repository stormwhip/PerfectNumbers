import json
base='Research/AstraFinalAfternoon2400/Overnight3-856/'
d=json.load(open(base+'certificate_m_le_1001.json'))
svs={(x['m'],int(x['s'])):x for x in d['survivors']}
import collections
c=collections.Counter()
for k,x in svs.items():
    pr=x['prime_proof']; c[pr.get('d')]+=1
print('d distribution',c)
for key in [(155,689),(935,680),(805,694),(455,719),(77,693),(7,776)]:
    x=svs[key]; pr=x['prime_proof']
    print(key,'d',pr.get('d'),'jac',pr.get('jacobi_d_n'),'fac',pr['n_plus_1_factorization'])
    for r,w in pr['per_prime_factor'].items():
        print('  r',r,'P,Q',w['lucas_p'],w['lucas_q'])
    break
