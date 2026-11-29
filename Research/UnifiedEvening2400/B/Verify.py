"""Offline replay of both new complete first fibers, not a full-key certificate."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import First18,Split10,Abundance10

def main():
    assert __debug__ and '--make' not in sys.argv
    First18.replay(); Split10.main(); Abundance10.core()
    assert sorted(set(Split10.old['open'])-{10,18})==[1,4,6,16,22,24,28,30]
    print('PASS (7,34) new firsts 10,18; cumulative 70/78 after inherited 68/78; exact residual 1,4,6,16,22,24,28,30; no full key or shard closure.')
if __name__=='__main__':main()
