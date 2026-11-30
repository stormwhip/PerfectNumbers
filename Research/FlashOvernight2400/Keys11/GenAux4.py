"""Emit the two-row graft for the (11,48) v_t=4 auxiliary bound (aux48_4.json)."""
import sys, json
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
sys.path.insert(0, str(H.parents[1] / 'DualKeyBreakthrough2400/B'))
import Cell48
from Cell48 import C, T, K

R4 = K[4]
P4 = (14359861, 2883384765783861777726991, R4)


def main():
    s, roots, edges, head = Cell48.graft([(11, 48), (T, 4)], head=96)
    extra_roots = [q for q in P4 if q not in s.rows and q not in s.bad and s.D % q == 0]
    roots = sorted(set(roots) | set(extra_roots))
    rec = dict(first=4, pivot=R4, roots=roots, owners=[[q, z] for q, z in edges], head=head)
    (H / 'certs' / 'aux48_4.json').write_text(json.dumps(rec, separators=(',', ':')) + '\n')
    print('aux48_4 roots', roots, 'edges', len(edges), flush=True)


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    main()
