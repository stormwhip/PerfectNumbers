"""Quick release gate. This checks publication and ledger scope, not number theory."""
from pathlib import Path
from hashlib import sha256
import json,subprocess,sys,gzip
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(H))
from Verify import GROUPS
BASE='e9e164c2790cb203181592acf4382df5c959a789'

def run():
    if not __debug__:raise ValueError('assertions required')
    doc=json.loads((H/'Results.json').read_bytes());f=doc['newFullKeys'];assert [v['key'] for v in f]==[[19,222],[19,276]] and all(v['status']=='VERIFIED_FULL' for v in f)
    assert len(doc['projection']['shardRemainders'])==39 and doc['newClosedShards']==['P19_I00046','P19_I00057']
    # Exact bytes: changing both a certificate and its local editable digest table
    # must not silently lower the announced acceptance scope.
    assert sha256((H/'B/Accepted.json').read_bytes()).hexdigest()=='4f111874eed59f7a35c2cea914d50f37380ebfd268377516e1509c11893c1079'
    for v in f:
        assert (H/v['arithmetic'].split()[0]).is_file() and (H/v['independentReview']).is_file()
        if 'sha256' in v:assert sha256((H/v['newPacket']).read_bytes()).hexdigest()==v['sha256']
    for name,ls in GROUPS.items():
        if not ls:raise ValueError(name)
        for cmd in ls:assert (H/cmd.split()[0]).is_file(),cmd
    for entry in doc['methodScopedResults']:
        for rec in entry['records']:
            if 'reference' in rec:assert (H/rec['reference']).is_file(),rec['reference']
            for cmd in rec.get('replay',[]):assert (H/cmd.split()[0]).is_file(),cmd
    for k in ('Research/AstraFinalAfternoon2400/OpenFrontier.json','Research/AstraFinalAfternoon2400/Results.json'):
        assert subprocess.check_output(['git','rev-parse',f'{BASE}:{k}'],cwd=R)==subprocess.check_output(['git','rev-parse',f'HEAD:{k}'],cwd=R)
    print('PASS publication metadata, proof paths, immutable legacy ledgers, and two exact singleton projections')
if __name__=='__main__':run()
