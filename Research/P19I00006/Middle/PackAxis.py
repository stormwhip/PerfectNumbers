"""Discovery: pack exact satellite forests. Proving a case is a separate step."""
import gzip
import json
from pathlib import Path
import sys

H=Path(__file__).resolve().parent
for entry in sys.argv[1:]:
    p,e=map(int,entry.split(':'))
    data=json.loads((H.parent/'Small'/'Work'/f'12.axis{p}.{e}.json').read_bytes())
    assert (data['t'],data['axis'],data['e'])==(12,p,e)
    del data['witness']
    out=(json.dumps(data,sort_keys=True,separators=(',',':'))+'\n').encode('ascii')
    (H/f'T12-{p}-{e}.json.gz').write_bytes(gzip.compress(out,mtime=0))
