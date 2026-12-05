"""Cold verify both exact h42 subproofs and require an empty complement."""
import json,sys
from pathlib import Path
from time import perf_counter
HERE=Path(__file__).resolve().parent;R=HERE.parent
sys.path.insert(0,str(R/'Round6'))
from LowTwo import verify

def main():
 t=perf_counter(); roster=(('Round10','TwoEulerNestedPacket.json'),('Round11','EulerFortyTwoPacket.json')); receipts=[]
 for d,p in roster:
  x=verify(R/d/p); assert x['key']==[7,24] and x['first']==2; receipts.append(x)
 top=[x['cases']['1'] for x in receipts]; assert all(n['pivot']==18041773231 for n in top)
 axes=[x['closed_children']['42'] for x in top]; scope=lambda n:(n['pivot'],n['bare_tail'],n['original_domain'],n['narrowed_domain'],n['bans'])
 assert scope(axes[0])==scope(axes[1]) and axes[0]['pivot']==87184830590537963263
 assert axes[0]['remaining']==[4,6]
 left=sorted(set(axes[0]['remaining'])&set(axes[1]['remaining'])); assert left==[]
 print(json.dumps({'key':[7,24],'first':2,'second':1,'third':42,'whole_third':True,'whole_second':False,'whole_first':False,'open':left,
    'sources':[{'path':f'{d}/{p}','sha256':r['sha256']}for (d,p),r in zip(roster,receipts)],'seconds':round(perf_counter()-t,3)},indent=2))
if __name__=='__main__':main()
