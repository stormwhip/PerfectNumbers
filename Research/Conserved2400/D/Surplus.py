"""Certify a disjoint small-row premium above the union price. Exact rational (binary scaled)."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import Abundance as A
from fractions import Fraction as F
from functools import cache
from math import isqrt
import argparse

def vp(n,p):
 k=0
 while n%p==0:n//=p;k+=1
 return k

def calc(a,b,K,unpaid=0):
 # charge row input/both axes price ratio; cap product at 10^K.
 # For a large unenumerated r or h we need a rigorous envelope for cost and count.
 # Instead enumerate true exponents of all small rows while bounding mass (not surplus) by N/L.
 # To be feasible, first certify T-small mass^b / (target supply)^a >= 10^(Kb)
 # whenever mass >10^J. The height cap of T small and h <=5000 gives two per-base caps;
 # global supply priced at exponent? Most rows only rare residues; bound loss per r against half powers.
 pass
