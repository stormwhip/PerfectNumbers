"""Version-neutral calculator for masked candidate pairs: exact physical negative-support oracle to remove all named-named configurations for each inspected finite roster."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from FinalTriads import get_pairs
from collections import Counter

def main():
 for role,rows in get_pairs():
  total=sum(map(len,rows.values())); upper_named=sum(len([s for s in S if r and s]) for r,S in rows.items());
  print(role,total,'ordered named-only block',upper_named,'optional lower corner unresolved',len(rows[0]),'both anonymous?',0 in rows[0]);
if __name__=='__main__':main()
