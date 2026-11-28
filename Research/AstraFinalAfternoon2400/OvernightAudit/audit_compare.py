"""Audit comparison: reconcile independent audit recomputations with the overnight certificate
and fact-check the REPORT's numerical claims.  Reads only audit outputs and the certificate."""

import json, re, sys
from pathlib import Path
sys.set_int_max_str_digits(0)
HERE = Path(__file__).resolve().parent
PKT = HERE.parents[0] / 'Overnight19-46'
OUT = {}


def load(name):
    return json.load(open(HERE / name))


def main():
    cert = json.load(open(PKT / 'certificate.json'))
    s1 = load('audit_stage1.json')
    q12 = load('q12_audit.json')
    joint = load('joint_audit_merged.json')
    children = load('children_audit.json')

    checks = {}
    # --- certificate vs audit: domains, forced, q12, joint ---
    checks['domains_A6'] = cert['domains']['A6'] == s1['domains']['A6']
    checks['domains_A10'] = cert['domains']['A10'] == s1['domains']['A10']
    checks['domains_D'] = cert['domains']['D'] == s1['domains']['D']
    checks['overflow'] = cert['domains']['first_overflow'] == s1['domains']['overflow']
    checks['forced_q6'] = cert['forced']['small_factors_sigma_q6'] == s1['forced']['sigma_q6']
    checks['forced_q10'] = cert['forced']['small_factors_sigma_q10'] == s1['forced']['sigma_q10']
    checks['forced_q12'] = cert['forced']['small_factors_sigma_q12'] == s1['forced']['sigma_q12']
    cert_pairs = {tuple(p) for p in cert['q12_levels']['pairs']}
    audit_pairs = {tuple(p) for p in q12['pairs']}
    checks['q12_pairs_exact'] = cert_pairs == audit_pairs
    checks['q12_counts'] = (cert['q12_levels']['price_failers'], cert['q12_levels']['source_failers'],
                            cert['q12_levels']['outside_possible'], cert['q12_levels']['no_outside'],
                            len(cert_pairs)) == (q12['price_fail'], q12['source_fail'],
                                                 q12['outside'], q12['no_out'], len(audit_pairs))
    cert_ex = {(r['f'], r['g']) for r in cert['joint_exclusions']}
    audit_ex = {tuple(int(x) for x in k) for k in joint['excluded']}
    checks['joint_set_exact'] = cert_ex == audit_ex
    checks['children_13_recomputed'] = len(children) >= 13 and all(
        children[k]['VgtB'] for k in children if ',' in k and 'secs' not in k)

    # --- explicit algebraic form: with no price exceptions V = X*M ---
    Q = 70169234660105574400577005075855017842743056666917902427141
    A6 = 2247860239402417332211
    D = 1252106774386973
    B = 10**2400
    direct = set()
    for f in range(2, 29, 2):
        for g in range(2, 35, 2):
            XM = 19**92 * Q**16 * A6**(2*f - 1) * D**(2*g - 1)
            if XM > B:
                direct.add((f, g))
    checks['no_price_exceptions_all_238'] = all(v == 0 for v in joint['E_counts'].values())
    checks['excluded_equals_XM_over_B'] = direct == audit_ex
    checks['row_f2_alive'] = joint['row_f2'] == list(range(2, 35, 2))
    checks['col_g2_alive'] = joint['col_g2'] == list(range(2, 29, 2))

    # --- fact-check the REPORT obstruction-map numbers ---
    report = (PKT / 'REPORT.md').read_text(encoding='utf-8')
    claims = {}
    claims['slack_claim_10pow2'] = bool(re.search(r'10\^2 to ~?10\^35', report))
    claims['slack_actual_min_log10'] = q12['slack']['min_log10']
    claims['slack_actual_max_log10'] = q12['slack']['max_log10']
    claims['slack_below_1e6_actual'] = q12['slack']['below_1e6']
    claims['slack_below_1e6_claim'] = '2 of the 141' in report or 'just 2' in report
    claims['report_claims_no_closure'] = ('does **not** close' in report
                                          and 'no key or shard is closed' in report.lower())
    claims['report_says_81'] = '81 of the 238' in report
    claims['report_says_157'] = '157' in report
    claims['cert_statement_no_closure'] = 'Does NOT close' in cert['statement']
    # q^12 level set must equal the documented ranges
    expected_pairs = {(a, 6) for a in range(7, 47)} | {(a, j) for j in (7, 8, 9) for a in range(0, 47)} \
        | {(a, 10) for a in range(0, 41)}
    claims['q12_pairs_match_documented_ranges'] = expected_pairs == audit_pairs
    c11 = (HERE.parents[2] / 'Research/Night2400/C11/README.md').read_text(encoding='utf-8',
                                                                           errors='replace')
    claims['c11_22_of_36_and_82_of_92'] = ('22 of 36' in c11 and '82 of 92' in c11)
    checks['obstruction_claims'] = claims

    # --- vacuity inspection of the audited verifier ---
    ver = (PKT / 'verify_certificate.py').read_text(encoding='utf-8')
    inspection = {
        'rederives_domains': 'def dom(' in ver and 'assert L6 ==' in ver,
        'reruns_price_per_pair': ver.count('price([(19, 46), (Q, 6), (A6, f), (D, g)]') >= 1,
        'asserts_81_count': "len(excl) == 81" in ver,
        'redoes_trial_division': 'small_factors(phi_q(6)' in ver,
        'recomputes_q12_564': 'product(*(range(c + 1) for p, c, w in Qv))' in ver,
        'shares_price_kernel_with_builder': 'from Price46 import' in ver,
        'q12_skip_flag': '--no-q12' in ver,
    }
    OUT['checks'] = checks
    OUT['vacuity_inspection'] = inspection
    OUT['q12_interior_vectors'] = q12['interior_vectors']
    OUT['q12_price_E'] = q12['E']
    OUT['children'] = {k: v for k, v in children.items() if k != 'seconds'}
    json.dump(OUT, open(HERE / 'audit_compare.json', 'w'), indent=1)
    for k, v in checks.items():
        print('CHECK', k, '=', v)
    print('REPORT slack claim 10^2..10^35 present:', claims['slack_claim_10pow2'],
          '| actual range 10^%.2f..10^%.2f' % (claims['slack_actual_min_log10'],
                                               claims['slack_actual_max_log10']))
    print('interior-window vectors:', q12['interior_vectors'],
          '| q12 price E entries:', q12['E'])
    print('vacuity:', inspection)


if __name__ == '__main__':
    main()
