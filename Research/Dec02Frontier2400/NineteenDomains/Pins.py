"""Generate or strictly replay pinned q^6 inherited proof dependencies."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from FrozenCore import *
from hashlib import sha256

CORE=(
 'Research/Night2400/C11/DeepLeaves.json.gz',
 'Research/Night2400/B/Balance.py',
 'Research/FinalNight2400/TenNext/Verify46.py',
 'Research/FinalNight2400/TenNext/VerifyAlternate.py',
 'Research/FinalNight2400/TenNext/VerifyDOne.py',
 'Research/FinalNight2400/TenNext/D1Primes.json',
 'Research/FinalNight2400/TenNext/D1Scout.json',
 'Research/FinalNight2400/TenNext/Price46.py',
 'Research/Night2400/InteriorPrice.py',
 'Research/FinalNight2400/Ten/Weighted.py',
 'Research/DualKeyBreakthrough2400/F/Forest238.json',
 'Research/FlashOvernight2400/Batch/certs/cert46_q6_closed.json',
 'Research/AstraFinalAfternoon2400/Overnight1946/Certificate.json',
 'Research/Conserved2400/C/Phase2/Other46.py',
 'Research/Conserved2400/C/Phase2/Q46.json',
 'Research/Conserved2400/C/Phase2/EmitGraph.py',
 'Research/Conserved2400/C/Phase2/EmitCerts.json',
 'Research/Conserved2400/C/Phase2/V3.json',
 'Research/Conserved2400/C/Phase2/TraceEC.json',
 'Research/Conserved2400/C/Phase2/MaskEC.json',
 'Research/Conserved2400/C/Phase2/M230EC.json',
 'Research/Conserved2400/C/Phase2/BraceEC.json',
 'Research/Conserved2400/C/Phase2/ECGraph.py',
 'Research/Conserved2400/C/Phase2/EC.json',
 'Research/Conserved2400/C/Phase2/PublicHints.json',
 'Research/Nov25/Compose/Compose.py',
 'Research/RootFiveNext/PrimeCheck.py',
 'Research/NightLowRoute/Release/ForestReplay.py',
 'Research/Session20261126/PivotCheck.py',
 'Research/FlashOvernight2400/Keys1930/Lib.py',
)+tuple(f'Research/Conserved2400/C/Phase2/LoopEC{k}.json' for k in range(2,25))

OWN=('Certificates.json','GrowthCertsV2.json','Q6Final.json.gz')

def data():
    def stamp(p):
        raw=p.read_bytes()
        if p.suffix in ('.py','.json','.md','.txt'):
            raw=raw.replace(b'\r\n',b'\n')
        return sha256(raw).hexdigest()
    p={k:stamp(REPO/k) for k in CORE}
    q={k:stamp(HERE/k) for k in OWN}
    return dict(baseline='b432094fc9f9811f2a35c4e36bad1884f19ba519',frozen=p,ours=q)

def verify():
    d=data();assert d==load(HERE/'Q6Pins.json')
    print('PASS pinned immutable inputs:',len(d['frozen']),'frozen paths +',len(d['ours']),'new proof data hashes',flush=True)

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled for proof replay')
    p=HERE/'Q6Pins.json'
    if '--create' in sys.argv:p.write_text(json.dumps(data(),indent=2,sort_keys=True)+'\n',encoding='utf8')
    verify()
