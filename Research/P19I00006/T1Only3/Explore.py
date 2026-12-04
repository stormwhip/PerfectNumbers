"""Isolated discovery for t=1, with 3 present and 5 absent."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
S=HERE.parent/'Small'
sys.path.insert(0,str(S))
import Grow
from Capped import install
Grow.WORK=HERE/'Work'
install(Grow.C)
if __name__=='__main__':
    branch='yes3not5'
    for flag,choice in (('--neither','not35'),('--only5','yes5not3')):
        if flag in sys.argv:
            sys.argv.remove(flag)
            branch=choice
    sys.argv[1:1]=['1','--branch',branch]
    Grow.main()
