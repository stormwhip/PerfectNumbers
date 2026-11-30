"""Offline file integrity manifest for Full.py, including its optional historical arithmetic. Normalize text line endings for Windows Git checkout portability. Compression bytes are checked verbatim."""
from pathlib import Path
import json,hashlib,sys,zipfile
H=Path(__file__).resolve().parent;R=H.parents[1];root=R.parent
sets={
 'Conserved2400/A':'Full.py Full.md Archive.py Handoff.md Proof.md FinalSquare.md Linear.md Ordered.md Emitters.md Check.py CheckLinear.py CheckSmall.py ThreeDeep.py ThreeSquare.py OrderCheck.py NoThree.py ColorForest.py linout32.json linout115from3.json linin0.json linout0.json small13.json small97.json Ordnet220-3.json Ordnet160-*.json Color360-*.json prime.json ec.json in.json out.json',
 'Conserved2400/Lead':'Color.py Color.md Theta.py InteriorPremium.py',
 'Conserved2400/F':'FinalNorm.py Slit7.py Reciprocal.py Low7.py Norm7.py',
 'JointFrontier2400':'Seven.md Seven21.py Seven9.py Seven13.json Seven9.json.gz',
 'LiteratureBreakthrough2400':'SevenEuler.md LargeRoots.md',
 'RootFiveNext':'PrimeCheck.py',
 'FinalNight2400/AuditNext':'*906.py *906.md *906.json.gz SquareEmitter.py SquareEmitter.md',
 'FinalNight2400/Nineteen':'Sparse906.py Sparse906.json.gz ProofSparse906.md SparseWindows.py VerifyLattice.py Audit906.md',
 'FinalNight2400/SparseSeven':'VerifyPatterns.py VerifyThreeFactors.py AllSupport.py PrimitiveSupport.py SieveUpper.py ThreeFactors.md AllSupport.md PrimitiveSupport.md SieveUpper.md'}
def files():
 fs=set()
 for directory,patterns in sets.items():
  for patt in patterns.split():
   a=list((R/directory).glob(patt));assert a,(directory,patt);fs.update(a)
 return sorted(fs)
def norm(p):
 b=p.read_bytes();return b if p.suffix=='.gz' else b.replace(b'\r\n',b'\n')
def build():
 return {p.relative_to(root).as_posix():hashlib.sha256(norm(p)).hexdigest() for p in files()}
if __name__=='__main__':
 if not __debug__:raise SystemExit('requires assertions')
 path=H/'FullManifest.json';h=build()
 if '--freeze' in sys.argv:path.write_text(json.dumps(h,indent=1,sort_keys=True)+'\n',encoding='utf8')
 else:assert json.loads(path.read_text(encoding='utf8'))==h
 if '--zip' in sys.argv:
  z=H/'Seven906-Offline.zip'
  with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as fp:
   for f in [*files(),path]:fp.writestr(f.relative_to(root).as_posix(),norm(f))
 print('PASS offline 7:906 replay manifest',len(h),'files')
