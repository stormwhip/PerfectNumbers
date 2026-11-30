"""Discovery of four-head last Q=1 with its true forced next coordinate."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent));from Grow import main
if __name__=='__main__':
 f,k,p,j=map(int,sys.argv[1:]);main(f,k,(p,j))
