"""Certified per-support lower bounds (not an exact survivor test). Stdlib."""
import argparse,json,csv
from functools import lru_cache
from math import prod
from pathlib import Path
H=Path(__file__).resolve().parent
S=(19,7,11,31,13,3,5,17);B=10**2400
@lru_cache(None)
def minpow(r,c,mode,ban):
    start,step=(max(2,c+c%2),2) if mode=='even' else (max(1,c+(1-c)%4),4)
    if mode=='euler' and r%4!=1:return None
    # h modulo l(l-1) suffices for the tests, but the size budget alone is finite.
    h=start; power=r**h; step_power=r**step
    while power<=B:
        # For prime l != r: (l | sum r^i) iff l(r-1) | (r^(h+1)-1).
        # Avoid giant moduli: when r=1 mod l the sum is h+1 mod l.
        if all((h+1)%l!=0 if r%l==1 else pow(r,h+1,l)!=1 for l in ban):return power
        power*=step_power; h+=step
    return None

def table():
    rows=json.loads((H/'Rows.json').read_bytes());out=['p\te\tmask\tconditional_N_ge_id\tstatus']; sums=[]; catalog={}
    def intern(v):
        if v not in catalog:catalog[v]=f'L{len(catalog):02}'
        return catalog[v]
    for row in rows:
        p,e=row['key'];a=(p**(e+1)-1)//(p-1);v0={int(r):c for r,c in row['small_factor_valuations'].items()}; vals=[]
        # The entire prime outputs, and only those, may be used as one base.
        # For large a the linked E certificate is a mathematical dependency.
        if row['root_output_prime']:v0[a]=1
        for m in row['support_mask_upper_cover']:
            inc=[r for j,r in enumerate(S) if (m>>j)&1]; ban=tuple(r for r in S if r not in inc);assert p in inc
            value=None
            if all(a%r for r in ban):
                weight=dict(v0)
                for r in inc:
                    if r==p:continue
                    co=a; c=0
                    while co%r==0:c+=1;co//=r
                    weight[r]=c
                peeled=prod(r**c for r,c in weight.items()); assert a%peeled==0
                base=p**e*(a//peeled); pool=tuple(weight)
                ordinary=[minpow(r,max(1,weight[r]),'even',ban) for r in pool];odd=[minpow(r,max(1,weight[r]),'euler',ban) for r in pool]
                best=[]
                for j in range(-1,len(pool)):
                    ps=[odd[i] if i==j else ordinary[i] for i in range(len(pool))];
                    if all(x is not None for x in ps):best.append(base*prod(ps))
                if best:value=max(min(best),int(row['cited_uniform_N_ge']))
            valid=value is not None and value<=B
            if valid:vals.append(value)
            out.append(f'{p}\t{e}\t{m}\t{intern(value) if value is not None else "-"}\t'+('bound_only' if valid else 'infeasible'))
        assert vals, (p,e);sums.append(f'{p}\t{e}\t{intern(min(vals))}\t{len(str(min(vals)))-1}\t{len(vals)}\t{len(row["support_mask_upper_cover"])}')
    return {'Bounds.tsv':'id\tfloor_log10\texact_integer_N_ge\n'+''.join(f'{k}\t{len(str(v))-1}\t{v}\n' for v,k in catalog.items()),'SupportBounds.tsv':'\n'.join(out)+'\n','Uniform.tsv':'p\te\tuniform_N_ge_id\tfloor_log10\tpass_this_test\thistorical_masks\n'+'\n'.join(sums)+'\n'}
if __name__=='__main__':
    if not __debug__:raise SystemExit('no -O')
    ap=argparse.ArgumentParser();ap.add_argument('--write',action='store_true');args=ap.parse_args()
    for name,text in table().items():
        if args.write:(H/name).write_text(text,encoding='utf8',newline='\n')
        else:assert (H/name).read_text(encoding='utf8')==text,name
    print('PASS conditional supports and uniform lower bounds (not optimum/attainment)')
