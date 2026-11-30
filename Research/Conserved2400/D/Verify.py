"""Standard-library replay, no -O. Historical forests and 27 inherited axes not rerun here."""
import sys,json
from pathlib import Path
assert __debug__
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
import Emitter,Abundance,Premium,Summary,Transfer,Other,OtherEmitter

def run():
    data=json.loads((H/'Results.json').read_bytes());assert data['closed_keys']==[] and data['closed_shards']==[]
    Emitter.verify_blocks();m=data['small_bound'];assert m['T']==Abundance.T
    Abundance.bound(m['any_euler_log10'],True);Abundance.bound(m['large_euler_log10']);Premium.prove(m['large_euler_supplement_after_joint_ordinary_price_log10'],Premium.bank())
    obj=json.loads((H/'High.json').read_bytes());sys.argv.append('--verify');Summary.run(obj['weights'],obj['small_premium_log10']);h=data['high_positive'];assert (h['baseline'],h['closed'],h['remaining'],h['size'])==(obj['baseline'],obj['closed'],len(obj['remain']),268*101)
    import Internal,InteriorPrice,SimpleAxis,StrongAxis
    Internal.sweep(39,20,20,1);InteriorPrice.run();reserve=json.loads((H/'Reserved.json').read_bytes());v=data['reserved_positive'];assert (reserve['base'],reserve['closed'],len(reserve['remain']))==(v['base'],v['closed'],v['remaining'])
    a=SimpleAxis.run();b=StrongAxis.run();ax=data['high_axes_final'];assert set(a[0]+b[0])==set(range(ax['first_i'],65)) and set(a[1]+b[1])==set(range(ax['first_j'],30)) and 95-ax['first_i']-ax['first_j']==ax['delta_from_i65_j30']
    q,c,f=Transfer.final();v=data['all_alpha_positive'];assert len(c)==v['coarse_bound'] and len(f)==v['complete_multiplier_edge'] and len(set(c)|set(f))==v['union'] and len(str(q))-1==v['q_upper_decimal_floor'] and 10**2*q<210*10**606
    for e in [456,466]:
        Other.run(e,True,33);Other.run(e,False,56);assert OtherEmitter.run(e)==data['extra_root_alpha_max'][f'31:{e}']
    import FullHigh,OtherClose
    assert FullHigh.run()==data['high_positive_layers']
    for e in [456,466]:assert OtherClose.bound(e,(61,73,157,193,229))==data['extra_root_joint_alpha_max'][f'31:{e}']
    print('VERIFIED scoped root31 results; neither key nor shard closed',flush=True)
if __name__=='__main__':run()
