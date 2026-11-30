"""Offline staged proof-dependency manifest. Lists E-local recursive dependencies and concrete repository prerequisites; does not stage or change git."""
from pathlib import Path
import json,hashlib,sys
H=Path(__file__).resolve().parent
D={
 'Probe.py':[],'Quick.py':[],'Mask.py':['Probe.py'],'AllHeads.py':['Mask.py'],'Support.py':['AllHeads.py'],'FourGrid.py':['AllHeads.py'],'Union.py':['FourGrid.py','Support.py','FourGrid.txt','AxisQ.txt','SplitCells.txt'],'Reroot.py':['AllHeads.py','Mask.py','Support.py','Union.py','Factors.json','Chains.json'],
 'Single42.py':['Quick.py'],'Tail.py':['Probe.py'],'SingleTree.py':['Tail.py','Single42.py'],'SingleVerify.py':['Single42.py','Tail.py','SingleTree.py','SingleTree.txt'],'Shortlist.py':['AllHeads.py','Quick.py','Single42.py','Support.py','Axis.json','Additional.json'],
 'GrowCheck.py':['Reroot.py','NextBank.json','NextChains.json'],'ZLast.py':['Reroot.py','ZChain.json','NextBank.json','NextChains.json'],
 'Whole24.py':['Union.py','Reroot.py'],'Whole46.py':['Reroot.py','Quick.py','Shortlist.py','GrowCheck.py','ZLast.py','Axis.json','Additional.json','NextBank.json','NextChains.json']+[f'Growth-6-{k}.json' for k in [2,4,6,8,10,12]]+[f'Growth-4-{k}.json' for k in [10,16]]+[f'Growth-4-1-28526906523160405601-{k}.json' for k in [2,4,10,12,18]],
 'SingleGrowCheck.py':['Reroot.py','Single42.py','SingleVerify.py','NextBank.json','NextChains.json'],
}
ROOTS={'whole24':('Whole24.py','--all'), 'whole46':('Whole46.py',''), 'stage1-axes':('Shortlist.py',''), 'singleton':('SingleVerify.py','--full')}
def deps(p):return sorted({p}|{v for child in D.get(p,[]) for v in deps(child)})
def emit():
 roots=dict(ROOTS);rolls=[]
 if (H/'CertifiedRest.json').exists():
  rest=json.loads((H/'CertifiedRest.json').read_bytes());D['CertifiedRest.py']=['GrowCheck.py','SingleGrowCheck.py','Shortlist.py','SingleVerify.py','CertifiedRest.json']+[f'Growth-{f}-{k}.json' for f,ks in rest.items() for k in ks];roots['further-disjoint']=('CertifiedRest.py','')
 groups={k:{'command':f'python -I -S -B -X int_max_str_digits=0 Research/Conserved2400/E/{p}'+(' '+arg if arg else ''),'local_dependency_closure':deps(p)} for k,(p,arg) in roots.items()}
 proof=set().union(*(set(g['local_dependency_closure']) for g in groups.values())); docs=['Report.md','Publish.py','Manifest.json','AcceptedReceipt.txt','ExtraReceipt.txt','AcceptedTail.txt','GrowPass4.txt','GrowPassMore.txt','GrowPassLast.txt','WholeQ2.txt','FirstQ1.txt','Exact44.txt','Exact41.txt','ZLast.txt','Last.txt','Quick.txt','SevenTwelve.txt','Single42.txt','SingleTree.txt','Tail.txt','Whole24Receipt.txt','Whole46Receipt.txt','Last.py','SplitCells.py','AxisQ.py']
 doc={'path_base':'Research/Conserved2400/E','entrypoints':groups,'proof_files':sorted(proof),'evidence_and_documentation':sorted(set(docs)),'files_to_stage':sorted(proof|set(docs)),'proof_sha256':{p:hashlib.sha256((H/p).read_bytes()).hexdigest() for p in sorted(proof)},'historical_prerequisites':['Research/JointFrontier2400/Agents/D including frozen GridReceipt.jsonl, Deep.py, Scan.py, Leaf.py','Research/UnifiedEvening2400/B/Cross.py, Split10.py, First18.py, Seven12.py, and Tail7-{2,6,10}.json.gz','Research/AstraFinalAfternoon2400/Overnight7ThirtyFour including sealed donor and Recheck, Seven including VerifyForest, Full48Eight; Nov25/Compose and Session20261126/PivotCheck (existing committed modules and their frozen prime-checker dependencies)'],'scope':'Earlier historical 72/78 firsts and 71/321 second-axis exclusions, plus seven Q rows old under f24, are prerequisites, not claimed here. This manifest concerns new offline work only.'};(H/'Manifest.json').write_text(json.dumps(doc,indent=1,ensure_ascii=False)+'\n',encoding='utf8');print('stage',len(doc['files_to_stage']),'proof',len(proof),flush=True)
if __name__=='__main__':emit()
