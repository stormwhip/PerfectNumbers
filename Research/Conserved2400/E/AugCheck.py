"""Verify a dedicated f22 lower-head witness with the distinct final factor pool. Original bank and accepted certificates remain immutable."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent));from FinalAug import add,H
import GrowCheck as G
if __name__=='__main__':
 assert __debug__;G.configure('NextBank.json','NextChains.json');add();G.H=H/'Aug'
 for k in list(map(int,sys.argv[1:])) or [1,4,8]:G.verify(22,k)
