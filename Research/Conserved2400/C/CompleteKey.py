"""Strict canonical 7:486 complete-key receipt. Default replays all 538 new/remaining cells from both stages. --cold additionally rebuilds the historical raw pair domains, validated root-order exceptional paths and all old closure overlays from 1517 to 538. --join is only a structural check plus the final two whole cells, NOT a replay of all leaves."""
from pathlib import Path
import sys,json,hashlib,argparse,subprocess
H=Path(__file__).resolve().parent;S=H/'Phase2';sys.path[:0]=[str(S),str(H)];import Delta as DD;import Receipt as CK # Receipt is the phase-1 receipt, not a cutoff estimator.
from LastCell import complete230
from Support import supported,B,R

def record(p,h):
 b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==h;return json.loads(b)
def verify(full=True,cold=False):
 assert __debug__ and not sys.flags.optimize;sys.set_int_max_str_digits(0)
 if cold:subprocess.run([sys.executable,'-I','-S','-B',str(H/'History486.py')],check=True)
 old=record(H/'Result.json','527e9d1fb2fcb86cb5e3b0140e699ffa664120da92d622c6405027f530fff2a7');d=record(S/'Delta7.json','92b6f272b339b9aca0eaab6981a255b3c9a2707614330c65be9794fe3dfa2adb');assert old==CK.build();raw={f'{i},{j}' for i,j in json.loads((R/'UnifiedEvening2400/TwoPivots/Ledger.json').read_bytes())['open']['7']};six={'6,50','44,24','4,50','50,8','44,20','16,40'};univ=set(CK.state_rows());early=set(old['closed']);mid=set(d['closed']);last={'2,2','2,30'}
 assert len(raw)==544 and six<=raw and univ==raw-six and len(univ)==538 and len(early)==136 and len(mid)==400 and not early&mid and last==set(d['left']) and not (early|mid)&last and early|mid|last==univ and set(old['left'])==mid|last
 if full:
  CK.check(early,old)
  for n,(mode,f) in d['closed'].items():DD.check(n,mode,f);print('PASS phase2',n,mode,flush=True)
 first=supported('2,2',[],[],mode='spec23',head=64,refine=True,plain=True);assert first[0]=='cut' and first[1]==2413 and first[2]=='unreserved';print('PASS entire (2,2)',first,flush=True)
 lastmask=complete230();print('PASS entire (2,30)',lastmask,flush=True);print('CLOSED canonical 7:486: 538 = 136 + 400 + 2, remaining 0;',('full new receipts' if full else 'join + last two only'),('and historical cold' if cold else ''),flush=True)
 return sorted(univ),lastmask
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--cold',action='store_true');parser.add_argument('--join',action='store_true');a=parser.parse_args();verify(not a.join,a.cold)
