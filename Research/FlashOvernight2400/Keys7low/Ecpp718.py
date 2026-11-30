"""Generate ECPP chains (Atkin-Goldwasser-Kilian, class-number-one CM) for the two large D(8)
prime factors that are absent from the frozen packet books.  Discovery tool uses sympy; every
produced chain is replayed by the stdlib verifier NightSevenForest/Release/PrimeCheck.level."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path.insert(0, str(R / 'AstraFinalAfternoon2400/Overnight31Two'))
sys.path.insert(0, str(R / 'Session20261126'))
sys.path.insert(0, str(R / 'NightSevenForest/Release'))
import EcppGen  # noqa: E402
import PrimeCheck as pc  # noqa: E402

TARGETS = [
    4540293851866981912800361,
    98867374588631237202876642762313,
]


def main():
    out = {}
    for n in TARGETS:
        rows = EcppGen.make_chain(n, verbose=True)
        assert rows, n
        cur = n
        for row in rows:
            assert row[0] == cur
            cur = pc.level(*row)
        assert pc.prime64(cur)
        out[str(n)] = rows
        print('chain ok', len(str(n)), 'digits depth', len(rows), flush=True)
    (HERE / 'certs').mkdir(exist_ok=True)
    (HERE / 'certs' / 'ecpp718_new.json').write_text(
        json.dumps(out, separators=(',', ':')), encoding='utf-8')
    print('wrote certs/ecpp718_new.json')


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    main()
