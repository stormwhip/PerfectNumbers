"""Create/check this branch's research overlay. No mining and no new legacy ledger rows."""
from pathlib import Path
from collections import Counter
import json,sys
H=Path(__file__).resolve().parent
A=H.parent/'AstraFinalAfternoon2400'

def load(p):return json.loads(p.read_bytes())
def make():
    old=load(A/'OpenFrontier.json'); hist=load(A/'Results.json')['Entries']; ks={tuple(z) for vv in old['ShardRemainders'].values() for z in vv};assert len(ks)==50
    full=[[19,222]];accepted=set(map(tuple,full));s={k:[x for x in vv if tuple(x) not in accepted] for k,vv in old['ShardRemainders'].items()};closed=[k for k,vv in s.items() if not vv];s={k:v for k,v in s.items() if v};keys=sorted(set(map(tuple,(v for vv in s.values() for v in vv))));assert accepted.isdisjoint(keys) and len(ks)==len(keys)+len(accepted) and closed==['P19_I00046']
    bykey={k:[] for k in ks};N=load(H/'Matrix/EulerOdd/Net.json'); extras={'11:4':[137],'13:4':[101,105]}
    subjects=load(H/'PivotInputs.json')['subjects']
    for k,rows in N.items():
        p,e=map(int,k.split(':'));ev=rows['even'];od=rows['odd']+extras.get(k,[]);assert len(set(ev+od))==len(ev+od)
        if k in subjects:t=subjects[k][0]
        else:raise ValueError(k)
        bykey[p,e].append({'kind':'complete first fibers','pivot':t,'even':ev,'odd':sorted(od),'replay':['F/BatchAudit.py','Matrix/EulerOdd/Check.py','Matrix/EulerOdd/SurplusAudit.py','Matrix/EulerOdd/Child105.py']})
    for p,e,f in [(7,34,[10,18,30]),(19,276,[8,16]),(31,2,[172,280])]:
        bykey[p,e].append({'kind':'complete first fibers','pivot':{7:77192844961,19:1176672733,31:331}[p],'values':f,'replay':{7:['B/Verify.py','B/More34.py 30'],19:['Hybrid/StateReplay.py','../AstraFinalAfternoon2400/Audit/CheckFirst16Q1.py','../AstraFinalAfternoon2400/Nineteen/VerifyEven276.py'],31:['Hybrid/Check31.py']}[p]})
    def domain(k,what,where):bykey[k].append({'kind':'scoped necessary condition / certificate set','scope':what,'reference':where})
    domain((3,856),'E3: external Euler exponent 1, s>0; m<=1001 excluded, all 59118 cells. Additional source-order and period cuts only in stated domains.','E/EulerSource.md')
    domain((31,268),'v_3229=102: H (#ordinary exponents >=4) >=5; 3-free H>=15.','D/H4/FinalTheorem.md')
    domain((31,268),'Partial inside/outer Euler coordinates; not a whole fiber.','Lattice/README.md')
    domain((11,16),'f=52 requires alpha=1 and i=18..33 for the intersection of the published cuts; not a list of realizable numbers.','Lattice/README.md')
    domain((11,18),'f=46 anonymous overlap; i>=34 excluded, low depth not exhausted.','Lattice/README.md')
    domain((19,276),'at f=28 complete subfibers v_U=8,12; other anonymous and ordinary-source conditions have separate scopes.','Hybrid/StateReplay.py')
    for k in [(7,4),(7,6),(7,24)]:domain(k,'Transplant of a different key\'s forest after recalculating root ownership; not claimed historically disjoint.','B/Cross.py')
    domain((7,12),'At Q^42 and v173=6 or 10, conditional tails, not the first fiber.','B/Phase2.md')
    domain((19,432),'Weighted two-target masks for f=6,12,14,16 (mask=1 inside, 2 outside, 3 both); structured residual is a relaxation.','Dual432.py')
    for f in (6,12,14,16):bykey[19,432][-1].setdefault('tables',[]).append(f'Pivots/dual432-{f}.json')
    for k in subjects:
        z=tuple(map(int,k.split(':')));domain(z,'Complete arithmetic masks for the named first-pivot exponents; 2 rows are alpha=1 and alpha>=5. Omitted first exponents remain unaffected.','Pivots/'+k.replace(':','-')+'.json')
    return {'status':'INCOMPLETE_FRONTIER','frozenMain':'e9e164c2790cb203181592acf4382df5c959a789','legacyLedgerEntries':dict(Counter(x['Status'] for x in hist)),'legacyLedgerIsUnmodified':True,'newFullKeys':[{'key':[19,222],'status':'VERIFIED_FULL','arithmetic':'F/Full19.py','scope':'19^222 exactly; first canonical root; all Euler roles; no additional condition','terminals':[[1,22,2,2401],[1,22,16,2407],[18,2,10,2405],[18,22,6,2411],[18,22,10,2402]],'independentReview':'F/Full19.md'}], 'newClosedShards':closed,'projection':{'total':old['TotalShards'],'closed':old['TotalShards']-len(s),'open':len(s),'singleton':sum(len(v)==1 for v in s.values()),'keys':len(keys),'shardRemainders':s},'methodScopedResults':[{'key':list(k),'status':'VERIFIED_CONDITIONAL','records':v} for k,v in sorted(bykey.items()) if v], 'domainMatrix':'Matrix/Current.json','baselineMatrix':'Matrix/Rows.json','counting':'No global disjoint-count assertion for overlapping condition, coordinate, terminal, congruence-class, and necessary-condition packets. Do not add their sizes to the historic 867.'}
if __name__=='__main__':
    if not __debug__:raise ValueError('do not disable checks')
    target=H/'Results.json';v=make()
    if sys.argv[1:]==['--write']:target.write_text(json.dumps(v,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
    elif sys.argv[1:] or load(target)!=v:raise ValueError('overlay differs')
    print('PASS research overlay:',{k:v for k,v in v['projection'].items() if k!='shardRemainders'})
