"""Confirm 12 role-specific supports really cover every no-five assumption; no duplicate counting."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from Endpoint import *
from itertools import combinations
keys={17,23,29,37,41};assert len(cells)==12
for k in range(6):
 for row in combinations(keys,k):
  s=set(row);idx=[i for i,c in enumerate(cells) if set(c['present'])<=s and not s.intersection(c['absent_extra'])];assert len(idx)==1,(row,idx)
assert all(set(c['present'])<=keys and set(c['absent_extra'])<=(keys|{5}) and 5 in c['absent_extra'] for c in cells)
if __name__=='__main__':print('PASS 32 assignments partitioned into twelve no-five supports')
