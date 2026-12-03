"""Default prints live residuals; --all runs independent checkers (Linux, C++17 and GMP). No discovery."""
from pathlib import Path
import sys,json,subprocess,argparse
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from Frontier import compute,PRICES
from RefundGrid import run as independent
L=H.parent/'Root1930/LeadCells';LP=H.parents[1]/'ExactPricing2400/LinearPilot'

def jobs():
    seq=[['Inventory.py'],['Domains.py'],['Controls.py'],['Stock.py'],['F2.py'],['PairPrice.py',*[f'{f}:{h}' for f,hs in PRICES.items() for h in hs]],['Owners.py'],['SplitOwner.py',*[L/f'Split/F{f}_{h}.json' for f,h in [(12,96),(1,70),(18,54),(18,52),(18,36),(18,50),(18,30)]]],['Satellite.py',L/'Satellite/F1_68.json'],['Forest.py',L/'Forest/F1_62.json',L/'Forest/F18_21.json'],['JointSplits.py','12:80'],['Many.py'],[L.parent/'Paired/KCheck.py'],['UnionH6.py','2'],[L.parent/'Paired/Complete4.py'],['OriginAxis.py'],['NetProjection.py'],[H.parent/'LinearWide/Paired/NetGrid.py','--K','100','--prove','--workers','2'],*[ [H.parent/'LinearWide/Paired/NetBudget.py',str(k),'--prior',str(p)] for k,p in [(120,100),(130,120),(135,130)] ],[H.parent/'LinearWide/Paired/NetBudget.py','140','--prior','135'],[H.parent/'LinearWide/Paired/Rebates.py'],['Bounded.py','140','2'],['C7.py'],['Supplier.py',LP/'Budget148Q536Corrected.json'],['Tiles535.py'],[LP/'Integer535.py','--compare',LP/'Budget148Q535.json'],['Interior.py'],['SparseAxis.py'],['Windows.py','537'],['Windows.py','536'],['Windows.py','535']];return seq

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--all',action='store_true');ap.add_argument('--list',action='store_true');a=ap.parse_args();assert __debug__
    loc=H.parent/'LinearWide/Paired';blocks=H.parent/'HighBlocks';latest=[[loc/'NetBudget.py','150','--prior','130'],[H.parents[1]/'CHGN2400/Verify.py'],[blocks/'VerifyJoint.py'],[blocks/'FullReserve7.py'],['Reserve7.py'],[blocks/'FullReserve5.py'],['Reserve5.py','103','269'],['Grid7.py','150','5'],['MassBridge.py','170','525'],[LP/'MassTrial.py','170','525','--compare',LP/'Budget170Q525.json'],['Windows.py','525'],['Windows.py','520'],['DualCensus.py'],[LP/'FinalMass180.py'],[LP/'Dual520.py','180','520','--compare',LP/'Scope180Q520.json']]
    if a.all or a.list:
        for path,*args in jobs()+latest:
            argv=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(H/path),*map(str,args)];print('RUN',*argv,flush=True)
            if a.all:subprocess.run(argv,cwd=H,check=True)
    if a.list:return
    from JoinLocations import compute as join
    z=join(150,520,150,True,5);assert (z['positive'],z['axis'],z['A'],z['C'])==(19758,241,0,0)
    print(json.dumps(dict(status='OPEN',second=compute(),linear=z)))
if __name__=='__main__':main()
