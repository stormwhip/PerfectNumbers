"""Harvest assessment shards, certify winning cells with the frozen kernel, and write the
final Keys7low deliverables: certs/, Residual7low.json, Summary.json, accepted index.

Run after AssessRange shards finish:
  python -I -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys7low/AssembleLow.py
"""
import glob
import json
import sys
import time
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(Path(r'E:\PerfectNumbers\Research\Session20261126')))
from PivotCheck import C, B, exact_leaf     # noqa: E402
from Bank7low import bank, Book             # noqa: E402
from AssessLow import transplant, fixed_key  # noqa: E402

BASELINE = '4793cb5a3b215cb25e11f051a7e8c4a1281b7575'
INHERITED = {4: [337, 338, 340, 342, 344, 345], 6: [317, 318, 320, 321, 322, 324, 325],
             10: [], 24: [76, 84, 86]}


def recon():
    return json.loads((HERE / 'ReconLow.json').read_text())


def inherited_set(e, rec):
    if e == 16:
        return set(rec['packs']['7x16']['covered']) | set(rec['packs']['7x16']['gemini'])
    return set(INHERITED[e])


def digits(n):
    return len(str(n)) - 1


def certify_cell(e, f, head, bk, book):
    pivot, _dom = fixed_key(e)
    P = [(7, e), (pivot, f)]
    s = C.State(P)
    assert not s.conflict
    roots, edge = transplant(s, bk, book, head)
    C.validate_forest(s, roots, edge, head, book.prime)
    a = C.Forest(s, roots, edge, head).lower()[0]
    b = exact_leaf(P, roots, edge, head)
    assert min(a, b) > B, ('not strict', e, f, a, b)
    ecpp = {str(q): bk['ecpp'][str(q)] for q in book.used_ecpp}
    pock = {str(q): bk['pock'][str(q)] for q in book.used_pock}
    return dict(key=[7, e], pivot=int(pivot), first=int(f), prefix=[[7, e], [pivot, f]],
                head=int(head), roots=[int(q) for q in roots],
                owners=[[int(q), int(z)] for q, z in edge],
                ecpp=ecpp, pock=pock, compose_bits=a.bit_length(), leaf_bits=b.bit_length(),
                bound_digits=int(min(digits(a), digits(b))),
                source='transplant-bank+true-small-divisors')


def growth_cert(path, bk, book):
    out = json.loads(Path(path).read_text())
    P = [tuple(x) for x in out['P']]
    s = C.State(P)
    ecpp = dict(bk['ecpp'])
    ecpp.update(out['ecpp'])
    b2 = Book(ecpp, bk['pock'])
    roots, owners = out['roots'], [tuple(x) for x in out['owners']]
    C.validate_forest(s, roots, owners, out['head'], b2.prime)
    a = C.Forest(s, roots, owners, out['head']).lower()[0]
    b = exact_leaf(P, roots, owners, out['head'])
    if min(a, b) <= B:
        return None
    e = P[0][1]
    f = P[1][1]
    used = {str(q): b2.ecpp[str(q)] for q in b2.used_ecpp}
    usedp = {str(q): b2.pock[str(q)] for q in b2.used_pock}
    return dict(key=[7, e], pivot=int(P[1][0]), first=int(f),
                prefix=[[int(p), int(h)] for p, h in P], head=int(out['head']),
                roots=[int(q) for q in roots],
                owners=[[int(q), int(z)] for q, z in owners],
                ecpp=used, pock=usedp, compose_bits=a.bit_length(), leaf_bits=b.bit_length(),
                bound_digits=int(min(digits(a), digits(b))), source='growth-new-roots')


def main():
    assert __debug__
    rec = recon()
    t0 = time.time()
    wins = {}
    errs = []
    for path in sorted(glob.glob(str(HERE / 'assess_*_*_*.json'))):
        data = json.loads(Path(path).read_text())
        for r in data:
            if r.get('win'):
                wins.setdefault(r['e'], set()).add(r['f'])
            elif 'error' in r:
                errs.append(r)
    growth = {}
    for path in sorted(glob.glob(str(HERE / 'grow_*_*.json'))):
        name = Path(path).name
        try:
            e = int(name.split('_')[1])
            f = int(name.split('_')[2].split('.')[0])
        except Exception:
            continue
        growth.setdefault(e, set()).add(f)
    print('harvest wins', {k: sorted(v) for k, v in wins.items()},
          'growth', growth, 'errors', len(errs), flush=True)
    bk = bank()
    book = Book(bk['ecpp'], bk['pock'])
    certdir = HERE / 'certs'
    certdir.mkdir(exist_ok=True)
    for old in certdir.glob('*.json'):
        old.unlink()
    accepted = []
    by_key = {}
    for e in sorted(wins):
        for f in sorted(wins[e]):
            cert = certify_cell(e, f, 128, bk, book)
            path = certdir / ('%d_%d.json' % (e, f))
            path.write_text(json.dumps(cert, separators=(',', ':')))
            accepted.append(dict(file='certs/' + path.name, key=[7, e], first=f,
                                 bound_digits=cert['bound_digits'],
                                 compose_bits=cert['compose_bits'],
                                 leaf_bits=cert['leaf_bits'],
                                 sha256=sha256(path.read_bytes()).hexdigest()))
            by_key.setdefault(e, []).append(f)
            print('CERT (7,%d) f=%d floor 10^%d' % (e, f, cert['bound_digits']), flush=True)
    for e in sorted(growth):
        for f in sorted(growth[e]):
            path = HERE / ('grow_%d_%d.json' % (e, f))
            cert = growth_cert(path, bk, book)
            if cert is None:
                print('growth cert not strict', e, f, flush=True)
                continue
            outp = certdir / ('%d_%d.json' % (e, f))
            outp.write_text(json.dumps(cert, separators=(',', ':')))
            accepted.append(dict(file='certs/' + outp.name, key=[7, e], first=f,
                                 bound_digits=cert['bound_digits'],
                                 compose_bits=cert['compose_bits'],
                                 leaf_bits=cert['leaf_bits'],
                                 sha256=sha256(outp.read_bytes()).hexdigest()))
            by_key.setdefault(e, []).append(f)
            print('CERT growth (7,%d) f=%d floor 10^%d' % (e, f, cert['bound_digits']), flush=True)
    # deliverables
    (certdir / 'accepted.json').write_text(json.dumps(accepted, separators=(',', ':')))
    res = dict(baseline=BASELINE, generated=time.strftime('%Y-%m-%dT%H:%M:%S'),
               keys={}, packs=rec['packs'])
    for e_str, info in rec['keys'].items():
        e = int(e_str)
        if e not in (4, 6, 10, 16, 24):
            continue
        domain = info['domain']
        inh = inherited_set(e, rec)
        new = sorted(set(by_key.get(e, [])))
        assert not (set(new) & inh)
        remaining = sorted(set(domain) - inh - set(new))
        gaps = {str(r['f']): r['gap_bits'] for r in info['rows']}
        res['keys'][e_str] = dict(e=e, pivot=info['pivot'], A_fac=info['A_fac'],
                                  direct=info['direct'], tail=info['tail'], domain=domain,
                                  gap_bits=gaps, inherited_closed=sorted(inh),
                                  new_closed=new, remaining=remaining)
    (HERE / 'Residual7low.json').write_text(json.dumps(res, separators=(',', ':')))
    summary = dict(
        name='Keys7low', status='NON_CLOSED',
        keys=[[7, e] for e in (16, 24, 4, 6, 10)],
        before={'direct_first_domains': {str(e): rec['keys'][str(e)]['direct'] for e in
                                         (4, 6, 10, 16, 24)},
                'inherited_closed': {str(e): sorted(inherited_set(e, rec)) for e in
                                     (4, 6, 10, 16, 24)}},
        after={'new_exact_cells': {str(e): sorted(by_key.get(e, [])) for e in sorted(by_key)},
               'remaining': {str(e): res['keys'][str(e)]['remaining'] for e in
                             ('4', '6', '10', '16', '24')}},
        newClosed={str(e): sorted(by_key.get(e, [])) for e in sorted(by_key)},
        residual={str(e): len(res['keys'][str(e)]['remaining']) for e in
                  ('4', '6', '10', '16', '24')},
        certificates=[a['file'] for a in accepted],
        verifier='Verify7low.py',
        verify_cmd='python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys7low/Verify7low.py',
        verified_by='author-replay (pending final run)', notes=(
            'Exact first-pivot domains rebuilt for (7,4),(7,6),(7,10),(7,16),(7,24) from '
            'child_domain/geometric sums; frozen Seven16 pack bookkeeping replayed; each new '
            'exact cell certified by Compose.Forest.lower>B and exact_leaf>B with deterministic '
            'or ECPP prime proofs. No whole key is claimed closed. (7,24)+(7,4) share P7_I00002; '
            '(7,16)=P7_I00006, (7,6)=P7_I00003, (7,10)=P7_I00004.'),
        elapsed_seconds=round(time.time() - t0, 1))
    (HERE / 'Summary.json').write_text(json.dumps(summary, indent=1, ensure_ascii=False))
    # Proof.md tables
    rows = []
    for a in accepted:
        e = a['key'][1]
        rows.append('| (7,%d) | `%d` | %d | %d | %d | %s |'
                    % (e, a['first'], a['compose_bits'], a['leaf_bits'], a['bound_digits'],
                       a['file'].split('/')[-1]))
    table = ('每格列：键、首枢轴精确指数、Compose 下界 bit、exact_leaf 下界 bit、floor log10、证书。\n\n'
             '| 键 | f | Compose bits | leaf bits | floor | cert |\n|---|---:|---:|---:|---:|---|\n'
             + '\n'.join(rows)) if rows else '本轮未产出通过双递推的整格新证书。'
    rrows = []
    for e in ('4', '6', '10', '16', '24'):
        k = res['keys'][e]
        rrows.append('| (7,%d) | %d | %d | %d | %d | %d |'
                     % (int(e), k['direct'], len(k['inherited_closed']), len(k['new_closed']),
                        len(k['remaining']),
                        min((k['gap_bits'][str(f)] for f in k['remaining']), default=-1)))
    rtable = ('| 键 | 直接首域 | 继承已闭 | 本轮新闭 | 余域 | 余域最小裸 bit 缺口 |\n'
              '|---|---:|---:|---:|---:|---:|\n' + '\n'.join(rrows))
    proof = (HERE / 'Proof.md').read_text(encoding='utf-8')
    proof = proof.replace('NEWCELLS_TABLE', table).replace('RESIDUAL_TABLE', rtable)
    (HERE / 'Proof.md').write_text(proof, encoding='utf-8')
    prog = ['# Keys7low progress', '',
            '状态 `NON_CLOSED`；基线 `%s`。' % BASELINE, '',
            '- 精确首域重建：(7,4) 231、(7,6) 235、(7,10) 97、(7,16) 91、(7,24) 43。',
            '- 继承已闭：(7,4) 6、(7,6) 7、(7,10) 0、(7,16) 47、(7,24) 3。',
            '- 本轮新闭精确格：%s' % {e: sorted(by_key.get(e, [])) for e in sorted(by_key)},
            '- 余域：%s' % {e: len(res['keys'][e]['remaining']) for e in ('4', '6', '10', '16', '24')},
            '- 验证器：`Verify7low.py`（stdlib + 冻结核，逐证书双递推）。',
            '- 整键均未闭合；即使 (7,24) 闭合也 +0 片（与 (7,4) 共片 P7_I00002）。']
    (HERE / 'Progress.md').write_text('\n'.join(prog) + '\n', encoding='utf-8')
    print('WROTE Residual7low.json Summary.json Proof.md Progress.md certs %d in %.1fs'
          % (len(accepted), time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
