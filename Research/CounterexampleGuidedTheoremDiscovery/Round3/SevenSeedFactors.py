"""Discovery only: merge divisibility-checked sigma fact banks across trials."""
import argparse
from pathlib import Path
import sys
from SevenSearch import C,HERE,read,store
from sympy import isprime


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('files',type=Path,nargs='*')
    a=p.parse_args()
    src=a.files or sorted(HERE.glob('SevenFactors*.json'))
    bank={}; label=set(); transferred=0
    for path in src:
        for key,seq in read(path).items():
            z,e=map(int,key.split(',')); sig=C.sigma(z,e)
            dest=bank.setdefault(key,set())
            for q in seq:
                if q>2 and sig%q==0 and (q in label or isprime(q)):
                    dest.add(q); label.add(q)
    # Promote exact sub-index factors to any stored multiple and harvest known
    # higher-index factors in the reverse direction by exact divisibility.
    owners={}
    for key in bank:
        z,e=map(int,key.split(','))
        owners.setdefault(z,{})[e+1]=key
    for z,indices in owners.items():
        common=set().union(*(bank[k] for k in indices.values()))
        for h,key in indices.items():
            size=len(bank[key]); s=C.sigma(z,h-1)
            bank[key].update(q for q in common-bank[key] if s%q==0)
            transferred+=len(bank[key])-size
    out={k:sorted(v) for k,v in sorted(bank.items()) if v}
    store(HERE/'SevenSharedFactors.json',out)
    print(f'{len(src)} files, {len(out)} exact sigma entries, {len(label)} distinct hints, {transferred} transferred edges')


if __name__=='__main__':
    main()
