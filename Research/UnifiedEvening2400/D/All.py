"""Default full **accepted claims** replay. No optional discovery, historical duplicate runs or network. Isolated subprocesses prevent graph cache mutation; use -I -S -B. Does not write outside the pack."""
from pathlib import Path
import sys,subprocess
if not __debug__:raise RuntimeError('must not disable assertions')
P=Path(__file__).resolve().parent
# Recompute ROOT3's economical prior mask in memory or compare exact bytes after the deterministic producer; known file is rewritten with identical bytes.
steps=['Verify.py','H4/Seal.py','H4/DeepSieve.py','H4/Final29.py','H4/FiveHighSeal.py','H4/FinalFiveTwo.py','H4/Last73.py','H4/NoThreeRankPlus.py','H4/General3High.py','H4/Root3Six.py','H4/OtherKeys.py','H4/PairRows.py','H4/AcceptedHashes.py']
for s in steps:
 print('REPLAY',s,flush=True);subprocess.run([sys.executable,'-u','-I','-S','-B',str(P/s)],check=True)
print('PASS: 31x268 requires H>=5; H=5 requires 3 high and exactly one unpriced A-returner; 3-free H>=17. Canonical 3 with 3 high requires H>=3. Additional finite canonical 7/11/13 claims as in linked report. No whole-key delta.')
