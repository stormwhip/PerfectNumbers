"""Adaptive full-cover refinement; no trial candidate loss at the count cap."""
from pathlib import Path
import sys,math,json,time
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import Build as E
class Search:
    def __init__(self):self.edges=[];self.ids={};self.open=[];self.nodes=0
    def compress(self,edges):
        out=[]
        for q,z in edges:
            if (q,z) not in self.ids:self.ids[q,z]=len(self.edges);self.edges.append([q,z])
            out.append(self.ids[q,z])
        return out
    def node(self,b,axes,js,desc,bound,depth):
        k,ed,bits=desc;out=[k,self.compress(ed),bits,None,[]]; self.nodes+=1
        if bound>E.B:return out
        if depth<=0:self.open.append([b,axes,js,bits]);return out
        s=E.state(b,axes,js);F=E.C.Forest(s,k,ed,E.head);tabs=[]
        for z in sorted(k,reverse=True)[:15]:
            if z in axes:continue
            qs=[q for q in k if q!=z]; vals=[F.node(q,F.c[q],0) for q in qs];ordinary=F.base*math.prod(vals);allow=ordinary
            if not s.fixed_euler:allow=min([ordinary]+[ordinary//a*F.node(q,F.c[q],1) for q,a in zip(qs,vals)])
            cand=[];e=F.c[z];size=z**e
            while allow*size<=E.B:
                if s.possible(z,e,F.c[z]):
                    sig=E.C.sig_odd(z,e);cost=E.C.nonsupport(sig,F.U)*size
                    if (ordinary if e%2 else allow)*cost<=E.B:cand.append(e)
                e+=1;size*=z
            tabs.append((len(cand),-z,z,cand))
        if not tabs:self.open.append([b,axes,js,bits]);return out
        _,_,z,cand=min(tabs);out[3]=z;rr=out[4]
        for e in cand:
            a=axes+[z];j=js+[e];s,v,_=E.bound(b,a,j);rr.append([e,self.node(b,a,j,s,v,depth-1)])
        return out

def main():
    cert=json.loads((H/'Certificate.json').read_text());live=json.loads((H/'Live.json').read_text());depth=int(sys.argv[1]) if len(sys.argv)>1 else 2;store=Search();out={};start=time.time()
    for b,rr in live.items():
        out[b]=[];table={(i,j):(k,[cert['edges'][t] for t in ed],bits) for i,j,k,ed,bits in cert['rows'][b]}
        for i,j,bits in rr:
            old=len(store.open);out[b].append([i,j,store.node(b,[E.A,E.Y],[i,j],table[i,j],E.B,depth)]);print(b,i,j,'open',len(store.open)-old,'nodes total',store.nodes,'sec',round(time.time()-start),flush=True)
            (H/'Deep.json').write_text(json.dumps(dict(edges=store.edges,rows=out,live=store.open),separators=(',',':'))+'\n');(H/'DeepHints.json').write_text(json.dumps(sorted(E.queries)));(H/'DeepExtra.json').write_text(json.dumps(E.aux,separators=(',',':')));(H/'DeepProve.json').write_text(json.dumps(sorted(E.pq)))
    (H/'Deep.json').write_text(json.dumps(dict(edges=store.edges,rows=out,live=store.open),separators=(',',':'))+'\n')
if __name__=='__main__':main()
