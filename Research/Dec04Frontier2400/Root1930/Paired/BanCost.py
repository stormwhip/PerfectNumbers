"""Apply proven h6 abundance exclusions while computing owner returns and rebates, never presupposing canonical bans."""
from pathlib import Path
import sys,math
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'LeadCells'));import ManyTargets as T;import H6LocalBans as L
from functools import cache
@cache
def theorem():return L.run()['whole_h6_forbids']==5
plain=T.ratio
def admissible_ratio(r,h,targets,gaps,rows,out):
 assert theorem() and rows.get(19)==30 and rows.get(T.R.T)==2 and rows.get(T.R.SECOND[2])==6
 z=T.R.C.sigma(r,h);V=out*z
 if r==5 or V%5==0 or (r==7 or V%7==0) and V%27==0:return None
 return plain(r,h,targets,gaps,rows,out)
def cost(rows,targets,hints=()):
 T.ratio=admissible_ratio
 try:return T.cost(rows,targets,hints=hints)
 finally:T.ratio=plain
