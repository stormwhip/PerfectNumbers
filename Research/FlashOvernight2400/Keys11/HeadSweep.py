"""Head sweep on saved best forests of the last stubborn (11,48) cells."""
import sys, json, time
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
sys.path.insert(0, str(H.parents[1] / 'DualKeyBreakthrough2400/B'))
import Cell48
from Cell48 import C, T, B, K
sys.path.insert(0, str(H.parents[1] / 'AstraFinalAfternoon2400/Overnight31Two'))
from FastForest import FastForest

CELLS = [(12, 2), (12, 4), (12, 6)]


def main():
    sys.set_int_max_str_digits(0)
    f = int(sys.argv[1]); h = int(sys.argv[2])
    d = json.loads((H / 'Work' / f'grow_{f}_{h}.json').read_bytes())
    s = C.State([(11, 48), (T, f), (K[f], h)])
    roots = [int(x) for x in d['roots']]
    owners = [(int(q), int(z)) for q, z in d['owners']]
    print('cell', f, h, 'edges', len(owners), flush=True)
    for head in (96, 128, 160, 192, 256):
        t0 = time.time()
        ff = FastForest(s, roots, owners, head)
        v, mark = ff.lower()
        print(' head', head, 'floor', len(str(v)) - 1, 'CLOSED' if v > B else 'open',
              'sec', round(time.time() - t0, 1), flush=True)
        if v > B:
            (H / 'Work' / f'head_{f}_{h}.json').write_text(json.dumps(
                dict(f=f, h=h, head=head, roots=roots,
                     owners=[[q, z] for q, z in owners]), separators=(',', ':')) + '\n')
            break


if __name__ == '__main__':
    main()
