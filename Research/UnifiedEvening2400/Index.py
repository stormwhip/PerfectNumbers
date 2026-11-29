"""Create/check this branch's research overlay. No mining and no new legacy ledger rows."""
from pathlib import Path
from collections import Counter
import json,sys
H=Path(__file__).resolve().parent
A=H.parent/'AstraFinalAfternoon2400'

def load(p):return json.loads(p.read_bytes())
def make():
    old=load(A/'OpenFrontier.json'); hist=load(A/'Results.json')['Entries']; ks={tuple(z) for vv in old['ShardRemainders'].values() for z in vv};assert len(ks)==50
    full=[[19,222],[19,276]];accepted=set(map(tuple,full));s={k:[x for x in vv if tuple(x) not in accepted] for k,vv in old['ShardRemainders'].items()};closed=[k for k,vv in s.items() if not vv];s={k:v for k,v in s.items() if v};keys=sorted(set(map(tuple,(v for vv in s.values() for v in vv))));assert accepted.isdisjoint(keys) and len(ks)==len(keys)+len(accepted) and closed==['P19_I00046','P19_I00057']
    bykey={k:[] for k in ks};N=load(H/'Matrix/EulerOdd/Net.json'); extras={'11:4':[137],'13:4':[101,105]}
    subjects=load(H/'PivotInputs.json')['subjects']
    for k,rows in N.items():
        p,e=map(int,k.split(':'));ev=rows['even'];od=rows['odd']+extras.get(k,[]);assert len(set(ev+od))==len(ev+od)
        if k in subjects:t=subjects[k][0]
        else:raise ValueError(k)
        bykey[p,e].append({'kind':'complete first fibers','pivot':t,'even':ev,'odd':sorted(od),'replay':['F/BatchAudit.py','Matrix/EulerOdd/Check.py','Matrix/EulerOdd/SurplusAudit.py','Matrix/EulerOdd/Child105.py']})
    for p,e,f in [(7,34,[10,18,28,30]),(11,48,[2,8,10,18,22,28,30]),(19,432,[1,12,14]),(31,2,[172,280])]:
        bykey[p,e].append({'kind':'complete first fibers','pivot':{7:77192844961,11:100641220283951395639601683,19:11842464881317660217,31:331}[p],'values':f,'replay':{7:['B/All.py'],11:['B/All.py'],19:['A/VerifyAll.py'],31:['Hybrid/Check31.py','F/Nested31.py']}[p]})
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
    domain((3,856),'E3 both source roles: all 44 complete depths 680..723 excluded; interior remaining s=724..856, exterior s=732..856 under this test.','E/Deep3/Result.json')
    domain((19,358),'967/968 two-pivot cells excluded. The grid emits six deep paths at (2,2); the exact abundance test RemainingSix.py excludes their z=2 family, leaving z=12 and the final v463 in {2,4,8} with all listed ancestors.','TwoPivots/Ledger.json')
    bykey[19,358][-1]['replay']=['TwoPivots/VerifyAll.py','RemainingSix.py']
    bykey[19,358][-1]['postAbundanceRemaining']={'cell':[2,2],'exactPrefix':[[8584856467150423,12],[324645287203809159386654709300291800177,2],[211954071644251,18],[184495308458869,2],[1873,2]],'lastPivot':463,'lastExponents':[2,4,8]}
    domain((7,486),'68 further distinct cells beyond 905/1517; 544 remain.','TwoPivots/Ledger.json')
    domain((19,432),'The compact witness packs leave 5 exact descendants under f=6, 7 under f=16; f=1,12,14 have none.','A/Accepted.json')
    domain((3,12),'A/B: H>=6 and at least 40/55 units from actual ordinary squares; C: H>=4. No whole terminal closure.','Lattice/SmallKeys/README.md')
    for k in [(3,6),(3,12),(3,856),(11,4),(11,6),(11,16),(11,18),(11,48),(7,4),(7,6),(7,24),(7,34),(13,4),(13,6),(13,8)]:domain(k,'Low-count ordinary high-base restrictions; canonical absences and per-key roles required.','D/README.md')
    domain((31,268),'H>=5; if 3 is absent H>=17; if H=5 then 3^4 divides N. Other completed scopes and provenance in the cited evidence.','D/README.md')
    return {'status':'INCOMPLETE_FRONTIER','frozenMain':'e9e164c2790cb203181592acf4382df5c959a789','legacyLedgerEntries':dict(Counter(x['Status'] for x in hist)),'legacyLedgerIsUnmodified':True,'newFullKeys':[{'key':[19,222],'status':'VERIFIED_FULL','arithmetic':'F/Full19.py','scope':'19^222 exactly; first canonical root; all Euler roles; no additional condition','terminals':[[1,22,2,2401],[1,22,16,2407],[18,2,10,2405],[18,22,6,2411],[18,22,10,2402]],'independentReview':'F/Full19.md'},{'key':[19,276],'status':'VERIFIED_FULL','scope':'19^276 exactly; all completions, all Euler roles; no additional condition','arithmetic':'F/Full276.py --history','newPacket':'Hybrid/Tree276.json.gz','sha256':'6e2db9a6b5c85f5eec058e6e3e05fdb1a643dd936793f9a098e690c93e6627da','newTerminalCounts':{'integerForest':315,'overabundance':53,'forcedForbiddenCollision':6},'independentReview':'F/Full276.md','historicalInterface':'Frozen 64/70 first-fiber packet; f=1,18 overlays; Q=1,5,6 and U Euler+upper ordinary children. New arithmetic independently cold replayed.'}], 'newClosedShards':closed,'projection':{'total':old['TotalShards'],'closed':old['TotalShards']-len(s),'open':len(s),'singleton':sum(len(v)==1 for v in s.values()),'keys':len(keys),'shardRemainders':s},'methodScopedResults':[{'key':list(k),'status':'VERIFIED_CONDITIONAL','records':v} for k,v in sorted(bykey.items()) if v], 'domainMatrix':'Matrix/Current.json','baselineMatrix':'Matrix/Rows.json','counting':'No global disjoint-count assertion for overlapping condition, coordinate, terminal, congruence-class, and necessary-condition packets. Do not add their sizes to the historic 867.'}
if __name__=='__main__':
    if not __debug__:raise ValueError('do not disable checks')
    target=H/'Results.json';v=make()
    if sys.argv[1:]==['--write']:target.write_text(json.dumps(v,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
    elif sys.argv[1:] or load(target)!=v:raise ValueError('overlay differs')
    print('PASS research overlay:',{k:v for k,v in v['projection'].items() if k!='shardRemainders'})
