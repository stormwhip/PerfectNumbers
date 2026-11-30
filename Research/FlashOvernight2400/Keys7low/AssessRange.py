"""Parallel shard assessment of transplantable forests over a key's direct domain."""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(Path(r'E:\PerfectNumbers\Research\Session20261126')))
from AssessLow import assess_cell, fixed_key              # noqa: E402
from Bank7low import bank, Book                           # noqa: E402

if __name__ == '__main__':
    assert __debug__
    e, k, n = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    head = int(sys.argv[4]) if len(sys.argv) > 4 else 128
    pivot, dom = fixed_key(e)
    if e == 24:
        inherited = {76, 84, 86}
    elif e == 16:
        rec = json.loads((HERE / 'ReconLow.json').read_text())
        inherited = set(rec['packs']['7x16']['covered']) | set(rec['packs']['7x16']['gemini'])
    else:
        inherited = {317, 318, 320, 321, 322, 324, 325} if e == 6 else set()
    # (7,4): inherited closed set from UnifiedEvening2400/B Cross packet
    if e == 4:
        inherited = {337, 338, 340, 342, 344, 345}
    todo = sorted((f for f in dom if f not in inherited), reverse=True)
    mine = todo[k::n]
    bk = bank()
    book = Book(bk['ecpp'], bk['pock'])
    out = []
    t0 = time.time()
    for f in mine:
        try:
            r = assess_cell(e, pivot, f, head=head, bk=bk, book=book)
        except Exception as ex:
            r = dict(e=e, f=f, error=type(ex).__name__ + ':' + str(ex)[:150])
            print('ERR', f, r['error'], flush=True)
        out.append(r)
        (HERE / ('assess_%d_%d_%d.json' % (e, k, n))).write_text(json.dumps(out, separators=(',', ':')))
    wins = [r['f'] for r in out if r.get('win')]
    print('DONE e=%d shard=%d/%d cells=%d wins=%d %s secs=%.0f'
          % (e, k, n, len(out), len(wins), wins, time.time() - t0), flush=True)
