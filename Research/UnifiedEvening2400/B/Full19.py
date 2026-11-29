"""Exact cover of the five inherited open endpoints; all five must replay.
Use the parent accepted arithmetic for complements, not their old numerical floors.
"""
import sys,subprocess,json,hashlib,gzip
from pathlib import Path
H=Path(__file__).resolve().parent; O=H.parents[1]/'AstraFinalAfternoon2400/Overnight19222';R=H.parents[2]

def main():
    assert __debug__ and len(sys.argv)==1
    hashes=json.loads((H/'Full19Hashes.json').read_bytes()); files={'Nineteen.py'}|{'Nineteen'+k+s+'.json' for k in ['Edges','Chains'] for s in ['','1','2','3','4']};assert set(hashes)==files
    for k,v in hashes.items():assert hashlib.sha256((H/k).read_bytes()).hexdigest()==v,k
    raw=(O/'Overnight19222.json.gz').read_bytes();assert hashlib.sha256(raw).hexdigest()=='11caf3a22e894ddd669cd454fa8b1f3aa0e864894bd48ba17dd2760e49dd831b'
    triple=[tuple(h for _,h in r['prefix'][1:]) for r in json.loads(gzip.decompress(raw))['branches']]; assert triple==[(1,22,2),(1,22,16),(18,2,10),(18,22,6),(18,22,10)]
    flags=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0'];subprocess.run(flags+[str(O/'VerifyBounds19222.py')],check=True)
    for i in range(1,6):subprocess.run(flags+[str(H/'Nineteen.py'),str(i)],check=True)
    frontier=json.loads((O.parent/'OpenFrontier.json').read_bytes()); assert frontier['KeyToShards']['19,222']==['P19_I00046'] and frontier['ShardRemainders']['P19_I00046']==[[19,222]]
    print('PASS complete canonical (19,222), all five inherited endpoints are strictly impossible; singleton P19_I00046 emptied.')
if __name__=='__main__':main()
