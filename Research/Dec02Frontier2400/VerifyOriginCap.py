"""Compose frozen Origin.md residues with the new small Euler exclusions."""
import argparse
import json
import sys
from hashlib import sha256
from pathlib import Path

# Python -I deliberately excludes the script directory, so explicitly
# expose only the verifier directory for the two sibling imports.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from VerifyOrigin85 import verify as verify_fermat
from VerifyOrigin29 import verify as verify_29


def require(ok):
    if not ok:
        raise ValueError('frozen origin input or exact union changed')


def verify(theory):
    # AlphaTail12.json is the frozen exhaustive q<=1000 table; OriginFive
    # tightens the q=5,17 fibers without touching the other rows. The
    # analytic q>1000 tail in Origin.md is a separate previous proof.
    def frozen(name, digest):
        data = (theory/name).read_bytes().replace(b'\r\n', b'\n')
        require(sha256(data).hexdigest() == digest)
        return json.loads(data)

    tail = frozen('AlphaTail12.json', '6ee4bac235bc835226b06ad5241792c232802216b384a3f25a567ce31f27e20e')
    fermat = {int(q): aa for q, aa in frozen('OriginFive.json', '7433d6af27e3161d7178b20160c1283b0dac60982c27aef27482451174b92a64').items()}
    require(tail['reserve'] == 12 and tail['large_q_cut'] == 57)
    require(fermat == {5: [1,13,21,25,33,37,45,57,61,73,81,85], 17: [1,13,21]})
    table = {int(q): set(aa) for q, aa in tail['small_q_live'].items()}
    require(set(fermat) <= table.keys() and all(set(aa) <= table[q] for q, aa in fermat.items()))
    for q, aa in fermat.items():
        table[q] = set(aa)
    require(max(a for aa in table.values() for a in aa) == 85)
    verified = verify_fermat()
    require({(q,a) for q,a,b in verified} == {(5,73),(5,81),(5,85),(17,21)})
    require({b for q,a,b in verified if (q,a)==(17,21)} == {'h=4','h>=6'})
    for q,a in {(q,a) for q,a,b in verified}:
        table[q].remove(a)
    # All original entries at 29 were <=77, as needed by the verifier's range.
    require(max(table[29]) == 77 and max(a for aa in table.values() for a in aa) == 77)
    table[29] &= set(verify_29()[1])
    bound = max(53, max(a for aa in table.values() for a in aa))
    require(bound == 61)
    top = sorted(q for q, aa in table.items() if bound in aa)
    require(top == [5,29,53])
    return bound, top


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('theory', type=Path, help='frozen Theory directory containing AlphaTail12.json and OriginFive.json')
    a = parser.parse_args()
    bound, top = verify(a.theory)
    print('PASS origin alpha <=', bound, '; q at boundary =', top)
