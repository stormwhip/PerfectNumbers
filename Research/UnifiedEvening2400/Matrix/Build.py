"""Rebuild/cross-check 50 key rows and the complete 54 incidences. No external packages."""
import argparse,csv,json,re
from math import gcd,isqrt,prod
from pathlib import Path
from collections import Counter
H=Path(__file__).resolve().parent
R=H.parents[1]
A=R/'AstraFinalAfternoon2400'
S=(19,7,11,31,13,3,5,17)
def load(p):return json.loads(p.read_bytes())
def integers(s):return [int(x) for x in s.split(',') if x]
def prime(n):return n>1 and all(n%i for i in range(2,isqrt(n)+1))
def make():
    old=load(R/'GeminiFrontier/ShardToKeys.json'); first=load(R/'FinalNight2400/Results.json'); second=load(A/'Results.json')['Entries']; now=load(A/'OpenFrontier.json')
    def full(rows):return {tuple(r['Key']) for r in rows if r['Status']=='VERIFIED_FULL'}
    assert len(full(first))==25 and full(second)=={(7,438),(7,48),(31,6)}
    assert Counter(r['Status'] for r in second)=={'VERIFIED_FULL':3,'VERIFIED_CONDITIONAL':867}
    keys=set.union(*(set(map(tuple,v)) for v in old.values()))-full(first)-full(second)
    invtext=(R/'UnitBalance2400/Inventory.md').read_text(encoding='utf8').splitlines(); notes={}
    for i,line in enumerate(invtext,1):
        m=re.match(r'^\|(\d+)：(\d+(?:,\d+)*)\|',line)
        if m:
            for e in integers(m[2]):notes[int(m[1]),e]=i
    assert keys==set(notes) and len(keys)==50
    reps=load(R/'TeichmullerValuation/Audit2400.json')['open_manifest']; pairs={(s['id'],p,e) for p,e in keys for s in reps if s['root']==p and (e==s['exponent'] if s['exact'] else (e+1)%(s['exponent']+1)==0)}
    assert pairs=={(s,p,e) for s,ks in old.items() for p,e in ks if (p,e) in keys}=={(s,p,e) for s,ks in now['ShardRemainders'].items() for p,e in ks}=={(s,*integers(k)) for k,ss in now['KeyToShards'].items() for s in ss}
    counts=Counter(s for s,p,e in pairs); assert (len(pairs),len(counts),sum(v==1 for v in counts.values()),3072-len(counts))==(54,41,33,3031)
    tsv=R/'Session20261126/OpenFrontier.tsv'; small={(int(r['p']),int(r['e'])):r for r in csv.DictReader(tsv.read_text().splitlines(),delimiter='\t')}; masks=load(R/'Session20261126/OpenSupport.json'); assert tuple(masks['order'])==S
    historical={}
    for i,line in enumerate((R/'LiteratureBreakthrough2400/Historical.md').read_text(encoding='utf8').splitlines(),1):
        m=re.fullmatch(r'\|(\d+),(\d+)\|(\d+)\|(\d+)\|(\d+)\|(\d+)\|(.+)\|',line)
        if m and 32<=i<=47:historical[int(m[1]),int(m[2])]={'table_line':i,'t2300_line':int(m[4]),'sigma_over_C':int(m[6]),'mwrb_line_weight':m[7]}
    assert len(historical)==16 and historical.keys()<=keys
    # Inventory lines bind grouped prose (not just a root-level citation) to every row.
    classes={24:'L',25:'L',26:'L',27:'P',28:'PA',29:'L',30:'J',31:'PJ',32:'J',33:'PJ',34:'L',35:'P',36:'P',37:'PL',38:'A',39:'J',40:'A',41:'A',42:'P',43:'P',44:'PJA',45:'A',46:'PL',47:'A',48:'PA',49:'A'}
    overnight={(7,34):56,(31,268):57,(3,856):59,(19,222):60,(11,16):61,(19,46):62,(3,12):63,(3,6):64,(11,18):65,(19,276):67,(31,2):68}
    specifics=load(H/'Specific.json'); assert {tuple(integers(k)) for k in specifics}==keys
    prime_outputs={19:{18,30,46},7:{4,12},11:{16,18},31:set(),13:{4,6},3:{6,12}}
    pivots=load(H.parent/'PivotInputs.json')['subjects']; assert all(tuple(map(int,k.split(':'))) in keys for k in pivots)
    rows=[]; text=['|键|开放片（规范 ID 后缀）|指标 d>1|L 的十进对数下取整¹|历史类／逐键证据|Astra 条数²|关键前缀/约束（冻结域；以下仍取证书差集）|','|---|---|---|---:|---|---:|---|']
    for p,e in sorted(keys,key=lambda k:(S.index(k[0]),k[1])):
        k=(p,e); n=e+1; a=(p**n-1)//(p-1); rr=small[k]; ban=S[:S.index(p)]; ds=[d for d in range(2,n+1) if n%d==0]; fs=integers(rr['known_small_prime_divisors']); assert integers(rr['forbidden'])==list(ban) and integers(rr['indices'])==ds
        co=a; vals={}; base=p**e*a; assert gcd(p,a)==1
        for q in fs:
            assert q<10**6 and prime(q) and a%q==0; v=0
            while co%q==0: v+=1;co//=q
            vals[str(q)]=v
        assert co.bit_length()==int(rr['unchecked_remainder_bits'])
        # Minimum mass among assignments of at most one eligible Euler position.
        odd=[q for q in fs if vals[str(q)]%2]; discount=max([1]+[q for q in odd if q%4==1 and vals[str(q)]%4==1]); l=base*prod(odd)//discount
        sh=sorted(s for s,u,v in pairs if (u,v)==k); assert sh==sorted(rr['shards'].split(',')); i=notes[k]; ids=[r['Id'] for r in second if tuple(r['Key'])==k]; assert len(ids)==len(set(ids))
        hist=historical.get(k); assert not hist or a%hist['sigma_over_C']==0
        rows.append(dict(key=k,shards=sh,forbidden=ban,indices=ds,small_factor_valuations=vals,unfactored_after_small=str(co),L0=str(base),L=str(l),published_integer_floor=str(max(l,10**1500+1)),support_mask_upper_cover=masks['rows'][f'{p}:{e}'],inventory_line=i,method_classes=classes[i],overnight_line=overnight.get(k),roadblock=hist,astra_ids=ids,finalnight_conditional_rows_1based=[j for j,r in enumerate(first,1) if tuple(r['Key'])==k and r['Status']=='VERIFIED_CONDITIONAL'],fn_ordinary_witness_forced_off_root=gcd(n,15)!=1,subdomain_optimum='未汇总'))
        scope=specifics[f'{p},{e}']
        row=rows[-1]; row['root_output_prime']=e in prime_outputs[p]; row['reported_prefix_or_condition']=scope
        row['package_targets']=['E/root-output']+(['pivot-price'] if f'{p}:{e}' in pivots else [])+(['A','C'] if k==(19,222) else [])+(['C','D','F/three-high'] if k==(31,268) else [])+(['F/price'] if k==(11,16) else [])
        row['cited_uniform_N_ge']=str(max(int(row['published_integer_floor']),10**({(19,222):1605,(31,268):1508}.get(k,0))))
        src=f'[{classes[i]}](../../UnitBalance2400/Inventory.md#L{i})'; src+=f' · [过夜](../../AstraFinalAfternoon2400/Overnight2400/REPORT.md#L{overnight[k]})' if k in overnight else ''; src+=f' · [路障](../../LiteratureBreakthrough2400/Historical.md#L{hist["table_line"]})' if hist else ''
        text.append(f'|{p},{e}|'+', '.join(s.split('_')[1] for s in sh)+'|'+','.join(map(str,ds))+f'|{len(str(l))-1}|{src}|{len(ids)}|{scope}|')
    assert sum(r['fn_ordinary_witness_forced_off_root'] for r in rows)==14
    return {'Rows.json':json.dumps(rows,ensure_ascii=False,indent=2)+'\n','Keys.md':'# 五十键逐行索引\n\n[读表：域、证据等级、逐键差集与各组增量](../MethodCoverage.md)。片名为 `P{根}_` 加所列后缀。¹ L 为本表整数下界，不是全键最优；正文另取已发表统一界。² 同一条记录可刻画必要条件而非排除整个前提；条数不是已闭叶数。\n\n'+'\n'.join(text)+'\n'}
if __name__=='__main__':
    if not __debug__: raise SystemExit('no -O')
    parser=argparse.ArgumentParser();parser.add_argument('--write',action='store_true');args=parser.parse_args()
    for name,data in make().items():
        if args.write:(H/name).write_text(data,encoding='utf8',newline='\n')
        else:assert (H/name).read_text(encoding='utf8')==data,name
    print('PASS 50 keys / 54 incidences / 41 shards / 33 singletons; independent representative intersection and integer divisors checked')
