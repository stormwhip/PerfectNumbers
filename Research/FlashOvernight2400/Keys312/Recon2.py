"""Recon2: stored (31,2) whole-first forests under the frozen Compose recurrence.

Read-only on frozen files.  Appends one line per (file, head) to Recon2.log.
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE.parents[1]
REPO = HERE.parents[2]
sys.path.insert(0, str(RES / 'Nov25' / 'Compose'))
import Compose as C

W = RES / 'AstraFinalAfternoon2400' / 'Overnight31Two' / 'Work'
TARGETS = (4, 6, 130, 150, 172, 178, 192, 222, 240, 250, 280, 282)


def floor10(n):
    return len(str(n)) - 1


def main():
    heads = [int(x) for x in sys.argv[1:]] or [1024]
    log = open(HERE / 'Recon2.log', 'a', encoding='utf8')
    for h in TARGETS:
        fp = W / f'Best{h}.json'
        if not fp.exists():
            log.write(f'{h} NOFILE\n')
            log.flush()
            continue
        d = json.loads(fp.read_bytes())
        roots = [int(q) for q in d['roots']]
        owners = [tuple(int(y) for y in e) for e in d['owners']]
        s = C.State([(31, 2), (331, h)])
        rec = d['head']
        for head in sorted(set(heads) | {rec}):
            t = time.time()
            try:
                lo = C.Forest(s, roots, {q: z for q, z in owners}, head).lower()[0]
                fl = floor10(lo)
            except Exception as e:  # noqa: BLE001
                fl = f'ERR:{type(e).__name__}:{e}'
            log.write(f'{h} head={head} roots={len(roots)} owners={len(owners)} floor={fl} rec={d["digits"]} sec={round(time.time()-t,1)}\n')
            log.flush()
    log.write('DONE\n')
    log.close()


if __name__ == '__main__':
    assert __debug__
    main()
