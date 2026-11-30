"""Seal only ECPP rows usable by bounded labelled forest; certificate rows are discovery data, never assumed prime."""
from pathlib import Path
import json,sys,gzip
from collections import defaultdict
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Root31Bank import fetch,maps,R

def run():
 db=fetch(HERE/'Root31Bank.json');by=defaultdict(list);Z={}
 for q,k in db.items():by[k].append(q)
 for j,(fp,qs) in enumerate(by.items()):
  ms=maps(fetch(R/fp))
  for q in qs:
   rows=next(v[q] for v in ms if q in v and isinstance(v[q],list) and v[q] and isinstance(v[q][0],list) and len(v[q][0])==5 and str(v[q][0][0])==q);Z[q]=rows
 f=HERE/'Root31Library.json.gz';f.write_bytes(gzip.compress(json.dumps(Z,separators=(',',':')).encode(),mtime=0));print('sealed',len(Z),f.stat().st_size)
if __name__=='__main__':run()
