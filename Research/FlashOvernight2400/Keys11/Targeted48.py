"""Targeted ECM/ECPP growth for a single stubborn (11,48) cell (discovery only)."""
import sys, json, time
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
sys.path.insert(0, str(H.parents[1] / 'DualKeyBreakthrough2400/B'))
sys.path.insert(0, str(H.parents[1] / 'AstraFinalAfternoon2400/Overnight31Two'))
import Cell48
from Cell48 import C, T, B, K
from FastForest import FastForest
sys.path.insert(0, str(H.parents[1] / 'AstraFinalAfternoon2400/Overnight7ThirtyFour'))
from FactorOracle import factor_partial


def make_chain_safe(q):
    try:
        from EcppGen import make_chain
        rows = make_chain(int(q), maxdepth=40)
        if rows:
            return rows
    except Exception:
        pass
    return None


def main():
    sys.set_int_max_str_digits(0)
    f, h = int(sys.argv[1]), int(sys.argv[2])
    rounds = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    d = json.loads((H / 'Work' / f'grow_{f}_{h}.json').read_bytes())
    s = C.State([(11, 48), (T, f), (K[f], h)])
    roots = [int(x) for x in d['roots']]
    owners = [(int(q), int(z)) for q, z in d['owners']]
    book = {}
    ff = FastForest(s, roots, owners, 96, record=True)
    v, mark = ff.lower()
    print('TARGET', f, h, 'start floor', len(str(v)) - 1, flush=True)
    for rnd in range(rounds):
        if v > B:
            print('CLOSED', f, h, 'floor', len(str(v)) - 1, 'rounds', rnd, flush=True)
            (H / 'Work' / f'grow_{f}_{h}.json').write_text(json.dumps(
                dict(f=f, h=h, floor=len(str(v)) - 1, roots=roots,
                     owners=[[q, z] for q, z in ff.owners.items()], head=96),
                separators=(',', ':')) + '\n')
            if book:
                (H / 'Work' / f'ecpp_extra_{f}_{h}.json').write_text(
                    json.dumps({str(k): v for k, v in book.items()}, separators=(',', ':')) + '\n')
            return
        wit = list(ff.witness(mark))
        new = []
        for z, fe, Cv in wit:
            if Cv <= 1:
                continue
            fac = factor_partial(Cv, 20.0)
            S = None
            for q in fac:
                if q < 3 or q in ff.V or q in s.rows or q in s.bad or s.D % q == 0:
                    continue
                if q < 2 ** 64:
                    if not C.pc.prime64(q):
                        continue
                else:
                    if str(q) not in book:
                        ch = make_chain_safe(q)
                        if not ch:
                            continue
                        book[str(q)] = ch
                        print('  ECPP generated', q, flush=True)
                if S is None:
                    S = C.sig_odd(z, fe)
                if S % q == 0:
                    new.append((q, z))
        for q, z in new:
            ff.add_owner(q, z)
        v, mark = ff.lower()
        print(' ROUND', rnd, 'floor', len(str(v)) - 1, 'added', len(new),
              'ecpp', len(book), flush=True)
        if not new:
            break
    (H / 'Work' / f'ecpp_extra_{f}_{h}.json').write_text(
        json.dumps({str(k): v for k, v in book.items()}, separators=(',', ':')) + '\n')
    print('END', f, h, 'floor', len(str(v)) - 1, 'closed', v > B, flush=True)


if __name__ == '__main__':
    main()
