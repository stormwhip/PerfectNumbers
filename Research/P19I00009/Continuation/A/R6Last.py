"""Extend explicit square-tree paths only; never assume sigma cofactors prime."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));import R6SquareCover as M
T=1667705092986290716753
I=5939032180996523833129304281
O=108670724474081966620781760881
B={T:(65474140951,),I:(234225578673727,),O:(288649,2959273,12173459),75804776953922305307:(37902388476961152653,),37902388476961152653:(1155519899267,)}
EX=(T,I,O,75804776953922305307,105477643849,21589,2501687655589,2138349634417,5077,350677,1125217,468884681)
U8=629766791629621225449099222259
B.update({U8:(394213138004445750217,),394213138004445750217:(14515830270619,),861366708505405966807:(3000589978033,)})
EX=(*EX,U8,861366708505405966807)
def install():
 M.F.BOOK2.update(B);M.F.H2=tuple(sorted(set((*M.F.H2,*EX))));M.PATHS.update({(2,2,2,2):T,(2,8):U8});M.PATHS.pop((12,),None)
def check(path):
 install();r,s,ax=M.setup();r[M.F.P]=2;s=s+[M.F.P,2];p=()
 for h in path:
  q=M.PATHS[p];assert h in M.F.exact_split(r,q,M.F.E.split(r,q))['spectrum'];r[q]=h;s=s+[q,h];p=p+(h,)
 return M.F.walk(r,s,M.PATHS[p]);
if __name__=='__main__':print(json.dumps(check(tuple(map(int,sys.argv[1:])))))
