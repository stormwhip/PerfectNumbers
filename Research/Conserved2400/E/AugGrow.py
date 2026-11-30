"""Experimental, independent output directory; never overwrite frozen Growth-X receipts."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent));from FinalAug import add;import Grow as g
if __name__=='__main__':
 orig=g.configure;g.configure=lambda *x:(orig(*x),add());g.H=g.H/'Aug';g.H.mkdir(exist_ok=True);k=int(sys.argv[1]);g.main(22,k)
