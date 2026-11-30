"""31:268 unresolved ordered-coordinate envelopes; no existential witnesses are asserted."""
from pathlib import Path
import json,sys
v=Path(__file__).resolve().parent;D=json.loads((v.parent/'B/Rebate.json').read_bytes())['remaining_by_exact_alpha'];grid={(i,j) for i in range(269) for j in range(102)};dp={(i,j) for i,j in grid if i*j};ax=grid-dp-{(0,0)};qcap=10**592
w=json.loads((v.parent/'Theory/OrderSlit.json').read_bytes());wins=set(map(tuple,w['order_only']+w['already_fermat']));raw={x for x in dp if 2*31**x[0]*3229**x[1]-1>=qcap};surv=dp-raw-wins;onceaxis={x for x in ax if 2*31**x[0]*3229**x[1]-1<qcap};highaxis={(i,0) for i in range(1,22)}|{(0,j) for j in range(1,10)};high=set(tuple(x) for v0 in D.values() for x in v0);assert high<=surv and highaxis<=onceaxis
if __name__=='__main__':print('for alpha=1, double pos',len(surv),'single axis',len(onceaxis),'zero',1,'\nalpha>=5: double pos',len(high),'exact layers',list(map(len,D.values())),'single axis',len(highaxis),'zero',1,'\nall alpha projection',len(surv|onceaxis|{(0,0)}));assert len(dp)==27068 and len(ax)==369
