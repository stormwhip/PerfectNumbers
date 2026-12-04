"""Canonical fail-closed replay: previous h22 lemma -> 87 finite scopes -> union."""
from hashlib import sha256
from pathlib import Path
import gzip,json,runpy,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import Overlay as O

def main():
 assert __debug__
 canonical=O.C.load(H/'Receipt.json');assert set(canonical['inputs'])=={'H22Next/Packet.json.gz','H22Support/Minimal.json.gz'};ds=[]
 for rel in ('H22Next/Packet.json.gz','H22Support/Minimal.json.gz'):
  raw=(H.parent/rel).read_bytes();assert sha256(raw).hexdigest()==canonical['inputs'][rel],rel;ds.append(json.loads(gzip.decompress(raw),object_pairs_hook=O.C.unique))
 runpy.run_path(str(H.parent/'H22/Replay.py'),run_name='__main__')
 result=O.merge(*ds);assert result['proved'] and result['remaining_count']==0 and not result['overlay_open'];scopes=[(b,p[0][1]) for b,p in result['closed_overlay_prefixes'] if len(p)==1];assert len(scopes)==len(result['closed_overlay_prefixes']) and sorted(scopes)==[('3',e) for e in (6,12,18,22)]
 assert result['baseline_open']==canonical['baseline_open'] and result['counts']==canonical['overlay_nodes'];assert result['entries']==4
 print(json.dumps(dict(h=22,proved=True,initial_scopes=87,pre_overlay_open=result['baseline_open'],closed_overlay_scopes=scopes,remaining=0,input_sha256=canonical['inputs'])))
if __name__=='__main__':main()
