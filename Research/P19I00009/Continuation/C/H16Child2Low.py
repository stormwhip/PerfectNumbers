"""h16 38011 low exact leaves with additional full authenticated outputs."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Child2 as A

F={8:(3,3,19,31,37,619,1321,2161,7219,51481,4171231,8111287),
   10:(67,89,1989989,530626448350175894753541545938745123),
   16:(64179665549,74925999253873,3949391220413285403616090875228308696819958309301),
   18:(381099111515840747,72001377266497005399018656801535316603745480575272006839763914207),
   22:(139,1249030434834213616853,4866412521779044931575508357,67798358497070870510269343182531332137236562397887)}
E=(8,10,16,18,22,26,32)


def run(*,carrier=None,interior=None,details=False):
    d=json.loads((HERE/'H16Child2LowPrimes.json').read_bytes())
    return A.run(carrier=carrier,interior=interior,details=details,subset=E,extras=F,extra_primes=d)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--carrier',type=int);ap.add_argument('--details',action='store_true');a=ap.parse_args()
    print(json.dumps(run(carrier=a.carrier,details=a.details),indent=2))
