"""Replay the exact h6 primary-one, secondary-four complement without arguments."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Verify import HERE,read,verify

if __name__=='__main__':
    out=verify(read(HERE/'Packet.json'),read(HERE.parent/'Frontier.json'))
    out['initial']=out['initial_scopes']
    out['remaining']=out['remaining_scopes']
    print(json.dumps(out,sort_keys=True))
