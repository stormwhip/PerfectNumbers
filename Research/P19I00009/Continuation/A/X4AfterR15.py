"""Reproduce once each exact arithmetic packet added after r15 (05101ee1)."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4SexticThirteen import run as thirteen
from X4SexticTen import run as ten
from X4SexticEight import run as eight
from X4SexticFive import run as five
from X4SexticThree import run as three


def run(cold):
    p=Path(__file__).resolve().parent;steps=[]
    for name,proof in (('Thirteen',thirteen),('Ten',ten),('Eight',eight),('Five',five),('Three',three)):
        z=proof(cold);f=json.loads((p/f'X4Sextic{name}Receipt.json').read_bytes());assert dict(z,cold=False)==f
        if steps:assert set(z['sextic_remaining'])<set(steps[-1]['remaining'])
        steps.append(dict(packet=name,remaining=z['sextic_remaining']))
    return dict(after='05101ee1',key=z['key'],budget_exponent=z['budget_exponent'],cold=cold,scope=z['scope'],sextic_owner=z['sextic_owner'],steps=steps,sextic_remaining=z['sextic_remaining'],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');args=p.parse_args();print(json.dumps(run(args.cold),sort_keys=True))
