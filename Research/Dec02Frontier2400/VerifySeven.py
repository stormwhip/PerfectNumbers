"""Replay conditional (7,12) certificates and compute their exact residual coverage."""
import gzip
import hashlib
import importlib.util
import json
from math import prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BASELINE = 'b432094fc9f9811f2a35c4e36bad1884f19ba519'
PUBLIC = {'7x12:42,10,48#16', '7x12:42,10,96#4'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_json(path):
    def unique(items):
        result = {}
        for k, value in items:
            require(k not in result, f'Duplicate JSON key {k}')
            result[k] = value
        return result
    raw = gzip.decompress(path.read_bytes()) if path.suffix == '.gz' else path.read_bytes()
    return json.loads(raw, object_pairs_hook=unique)


def import_file(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check_pock(records):
    for n, rec in records.items():
        n = int(n)
        fs = [(int(q), int(e)) for q, e in rec['factors']]
        require(all(1 < q < n and e > 0 and e <= n.bit_length() for q, e in fs)
                and len(fs) == len({q for q, _ in fs}) and (n - 1) % prod(q**e for q, e in fs) == 0,
                f'Invalid Pocklington factors for {n}')


def derived_bans(v, rows):
    st = v.IndepState(rows)
    used = set(st.rows)
    num = prod(v.sigma(q, f) for q, f in rows)
    den = prod(q**f for q, f in rows)
    candidates = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43)
    for q in candidates:
        if q not in used and st.D % q == 0:
            f = 2 if q % 4 == 3 or st.fixed_euler else 1
            num *= v.sigma(q, f)
            den *= q**f
            used.add(q)
    return tuple(q for q in candidates if q not in used and q not in (7, 19) and num * (q + 1) > 2 * den * q)


def check(repo, packet):
    if not __debug__:
        raise RuntimeError('Proof verification requires assertions; do not run with -O')
    seven = repo / 'Research/GeminiMorning2400/Key7x12'
    app = repo / 'Research/GeminiAppRevision20261201'
    require(packet['baseline'] == BASELINE, 'Unexpected baseline commit label')
    for p, digest in ((seven / 'Residual4.json', packet['residual_sha256']),
                      (app / 'Certificates.json', packet['public_bundle_sha256'])):
        # Match the repository's LF blob even when Git autocrlf is enabled.
        require(hashlib.sha256(p.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == digest,
                f'Historical hash mismatch: {p.name}')
    sys.path.insert(0, str(seven))
    import Verify7x12 as v
    bank = read_json(seven / 'Certs/PrimeBank7x12.json')
    public = read_json(app / 'Certificates.json')
    check_pock(bank['pocklington'])
    check_pock(public['pocklington_new'])
    old_ec_add = v.ec_add
    def checked_ec_add(a, b, coeff, n):
        if a is not None and b is not None and a[0] == b[0] and (a[1]-b[1]) % n and (a[1]+b[1]) % n:
            raise ValueError('Invalid equal-x curve addition in composite modulus')
        return old_ec_add(a, b, coeff, n)
    v.ec_add = checked_ec_add
    prefixes = v.space()
    rem = read_json(seven / 'Residual4.json')['remaining']
    cells = {f'7x12:{tag}#{h}': prefixes[tag] + [(int(fibre['pivot']), h)]
             for tag, fibre in rem.items() if fibre is not None for h in fibre['exponents']}
    claimed = set(packet['claims'])
    require(PUBLIC <= cells.keys() and claimed <= cells.keys() and not (claimed & PUBLIC),
            'Claim not a new frozen exact cell')
    prim = v.IndepPrimes(bank['ecpp'], bank['pocklington'], v.K712.checker())
    for cid, entry in sorted(packet['claims'].items()):
        rows = cells[cid]
        proof = entry['proof']
        require(entry['kind'] in ('scheduler', 'experiment'), f'Invalid certificate kind for {cid}')
        if 'r' in proof:
            require(entry['kind'] == 'experiment', f'Unexpected split for {cid}')
            v.verify_split_712(prim, rows, proof, 'r', 'cells', cid)
        else:
            roots = list(map(int, proof['roots']))
            edges = [tuple(map(int, pair)) for pair in proof['owners']]
            absent = derived_bans(v, rows) if entry['kind'] == 'scheduler' else tuple(proof['absent'])
            fl, _ = v.verify_dual_forest(prim, rows, roots, edges, proof['head'], absent, cid)
            require(fl == proof['floor'], f'Floor mismatch for {cid}')
        print('PASS', cid, flush=True)
    import_file(app / 'Verify.py', 'PublicRevision').verify_parent_closures_712(public, repo)
    expanded = {}
    completed = []
    unexpanded = []
    for tag, fibre in sorted(rem.items()):
        if fibre is None:
            unexpanded.append(tag)
            continue
        wanted = [h for h in fibre['exponents'] if f'7x12:{tag}#{h}' not in claimed | PUBLIC]
        if wanted:
            expanded[tag] = wanted
        else:
            completed.append(tag)
    return dict(new_cells=len(claimed), public_cells=sorted(PUBLIC), complete_parents=completed,
                remaining_expanded=expanded, unexpanded_parents=unexpanded,
                remaining_cells=sum(map(len, expanded.values())),
                complete_key_domain=not (expanded or unexpanded))


def main():
    if not __debug__:
        raise SystemExit('Proof verification requires assertions; do not run with -O')
    sys.set_int_max_str_digits(0)
    report = check(HERE.parents[1], read_json(HERE / 'SevenCertificates.json.gz'))
    require(report == read_json(HERE / 'SevenCoverage.json'), 'Published coverage does not match arithmetic replay')
    print(f'PASS coverage: {report["new_cells"]} new cells; {report["remaining_cells"]} expanded cells remain; '
          f'{len(report["unexpanded_parents"])} unexpanded parents remain', flush=True)


if __name__ == '__main__':
    main()
