"""List the exact q order before scalar prices, with each q's checked disposition."""
import csv
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Replay import history
from Census import records


def main():
    assert __debug__
    history()  # Require agreement with the frozen exact census.
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(('h','alpha','q_rank','q','census_disposition'))
    for doc in records():
        all_q=[(q,key) for key in ('scalar','historical-fermat','open') for q in doc[key]]
        assert len({q for q,_ in all_q})==len(all_q)=={102:90,108:65}[doc['h']]
        for rank,(q,status) in enumerate(sorted(all_q),1):
            out.writerow((doc['h'],doc['alpha'],rank,q,status))


if __name__=='__main__': main()
