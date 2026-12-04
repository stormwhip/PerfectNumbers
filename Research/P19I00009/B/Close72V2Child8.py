"""Cold replay of the complete exact h72 primary 2 / secondary 8 exclusion."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H72V2Child8Roles import main as placements
from H72V2Child8Carrier import run as carrier

if __name__=='__main__':
    assert __debug__
    z=placements()
    assert z==dict(h=72,primary_height=2,secondary_height=8,closed=False)
    result=carrier()
    assert result['status']=='COMPLETE' and result['closed'] and not result['remaining']
    assert result['stats']['order_shapes']==3898 and result['work']==140526
    print(json.dumps(dict(h=72,primary_height=2,secondary_height=8,closed=True,carrier=result)),flush=True)
