"""Split surviving pairs adaptively on one exact new compelled ordinary/Euler root."""
import json,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import Build as E
import math
# Candidate enumeration uses complete prefix product bound plus precomputed root-subtree costs for the other roots.
def main():
    cert=json.loads((H/'Certificate.json').read_text());live=json.loads((H/'Live.json').read_text());res={}; all_edges=set();qr={};total=0
    for b,rr in live.items():
        res[b]=[];paths={(a,c):(k,[cert['edges'][x] for x in kk]) for a,c,k,kk,_ in cert['rows'][b]}
        for i,j,v in rr:
            k,ed=paths[i,j];s=E.state(b,[E.A,E.Y],[i,j]);F=E.C.Forest(s,k,ed,cert['head']);base=F.base
            tabs=[]
            for z in sorted(k,reverse=True)[:12]:
                # bound ignoring all edges below z: bare z^e, outgoing residuals charged if outside whole vertex set.
                vals=[F.node(q,F.c[q],0) for q in k if q!=z]; qs=[q for q in k if q!=z];other=base*math.prod(vals);allow=other
                if not s.fixed_euler:allow=min([other]+[other//a*F.node(q,F.c[q],1) for q,a in zip(qs,vals)])
                cand=[];e=F.c[z];size=z**e
                while allow*size<=E.B:
                    if s.possible(z,e,F.c[z]):
                        ss=E.C.sig_odd(z,e);v0=E.C.nonsupport(ss,F.U)*size
                        if (other if e%2 else allow)*v0<=E.B:cand.append(e)
                    e+=1;size*=z
                tabs.append((len(cand),-z,z,cand))
            _,_,z,cand=min(tabs);rec=[];active=[]
            for e in cand:
                (K,edges,bits),v,w=E.bound(b,[E.A,E.Y,z],[i,j,e]);all_edges.update(map(tuple,edges));rec.append([e,K,edges,bits]);
                if v<=E.B:active.append(e)
            res[b].append([i,j,z,cand,rec,active]);total+=len(active)
        print('split',b,len(rr),'live pairs',sum(bool(x[-1]) for x in res[b]),'triples',sum(len(x[-1]) for x in res[b]),flush=True)
    ed=sorted(all_edges);ids={e:i for i,e in enumerate(ed)}
    for rr in res.values():
        for _,_,_,_,rows,_ in rr:
            for row in rows:row[2]=[ids[tuple(e)] for e in row[2]]
    (H/'Split.json').write_text(json.dumps(dict(edges=ed,rows=res),separators=(',',':'))+'\n');(H/'SplitExtra.json').write_text(json.dumps(E.aux,separators=(',',':'))+'\n');(H/'SplitHints.json').write_text(json.dumps(sorted(E.queries)));print(total,'open triples',len(E.queries),'queries')
if __name__=='__main__':main()
