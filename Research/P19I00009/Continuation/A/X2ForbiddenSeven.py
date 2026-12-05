"""An inherited absence on x2, not shared by the x28 branch."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H6Parent import parent


def check():
    z=parent(2,2);assert 7 in z['bans'];p=9163816273;assert (719850697**2+719850697+1)%(p*18848953)==0
    cut=[5,17,29,41,53];assert all(((p**(e+1)-1)//(p-1))%7==0 for e in cut)
    return dict(scope=z['scope'],owner=p,excluded=cut,forced=7,absent=7)


if __name__=='__main__':print(json.dumps(check()))
