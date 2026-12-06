"""Check strict forest exclusions only on canonical f12 leaves or exact forced descendants."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
P19 = HERE.parents[1]
R = P19.parent
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400' / 'Overnight7ThirtyFour'), str(R / 'ProofTreeV22')]
from Recheck import C, exact_absence_bound
from BigPrime import PrimeRegistry

CELLS = [2, 4, 6, 8, 10, 30, 40]
T = (19**31-1)//18
B = 10**2400
H40CUT = [12, 40, 854308671269, 13]


def canonical():
    sys.path.insert(0, str(P19 / 'Continuation'))
    from RemainingObligations import paths
    f = json.loads((P19 / 'LocalFrontier.json').read_bytes())
    assert f['key'] == [19, 30] and f['seconds_remaining']['12'] == [*CELLS, 42]
    a = [s for s in paths(f) if s[0] == 12 and s[1] in CELLS]
    b = json.loads((P19 / 'RemainingObligations.json').read_bytes())
    assert a == [r['scope'] for r in b['rows'] if r['scope'][0] == 12 and r['scope'][1] in CELLS]
    assert H40CUT in a
    return [s for s in a if s != H40CUT]


def verify(packet):
    assert __debug__ and packet['key'] == [19, 30]
    frozen = canonical()
    ss = set(map(tuple, frozen))
    from BigPrime import MAX_SUBJECTS
    subjects = sorted(packet['ecpp'], key=int)
    registry = {}
    for i in range(0, len(subjects), MAX_SUBJECTS):
        keys = subjects[i:i+MAX_SUBJECTS]
        reg = PrimeRegistry({k: packet['ecpp'][k] for k in keys})
        registry.update({int(k): reg for k in keys})
    sys.path.insert(0, str(P19 / 'Continuation' / 'F'))
    from H42DoubleTails import K
    K.H.setup()
    stock = K.H.O.owner_registry()
    from functools import cache
    @cache
    def auth(p):
        return registry[p](p) if p in registry else stock(p)
    K.H.O.owner_registry = lambda: auth
    touched = set()
    proofs = {}
    @cache
    def compatible(prefix, prime):
        rows = dict(prefix)
        return frozenset(K.H.F.E.split(rows, prime))
    def state_for(scope):
        assert scope[:2] in [[12, h] for h in CELLS] and len(scope) % 2 == 0
        rows = K.seed(scope[1])
        assert rows == {19: 30, T: 12, 130027: scope[1]}
        for p, e in zip(scope[2::2], scope[3::2]):
            assert p not in rows and auth(p) and e in compatible(tuple(rows.items()), p), scope
            rows[p] = e
            if str(p) in packet['ecpp']:
                touched.add(p)
        return rows
    for z in packet['cases']:
        scope = z['scope']
        assert any(tuple(scope[:n]) in ss for n in range(4, len(scope)+1, 2)), scope
        st = C.State(list(state_for(scope).items()))
        assert not st.conflict
        roots, edges, head = (z['forest'][k] for k in ('roots', 'owners', 'head'))
        assert 1 <= head <= 1024
        touched.update(q for q in [*roots, *(q for q, _ in edges)] if str(q) in packet['ecpp'])
        C.validate_forest(st, roots, edges, head, auth)
        a = C.Forest(st, roots, edges, head).lower()[0]
        b = exact_absence_bound(list(st.rows.items()), roots, edges, head, st.bad, B)
        assert a == b and a > B and len(str(a))-1 == z['floor'], scope
        assert tuple(scope) not in proofs
        proofs[tuple(scope)] = dict(scope=scope, closed=True, floor=z['floor'])
    axes = {}
    for ax in packet.get('axes', []):
        scope, q = ax['scope'], ax['owner']
        assert any(tuple(scope[:n]) in ss for n in range(4, len(scope)+1, 2)), scope
        rows = state_for(scope)
        assert q not in rows and auth(q)
        if str(q) in packet['ecpp']:
            touched.add(q)
        cut = K.Z.exact_split(rows, q, ax['spectrum'])
        assert tuple(scope) not in axes
        axes[tuple(scope)] = cut
    import subprocess
    from concurrent.futures import ThreadPoolExecutor
    built = [(str(e), [12, 40, 854308671269, e]) for e in (6, 8, 10)]
    built.append(('quartic-linear', [12, 40, 854308671269, 4, 2381199103376877204150795161, 1]))
    built.append(('direct', None))
    built.append(('h8', None))
    h8decic = (12, 8, 101704394863, 10)
    if h8decic in axes:
        built.append(('h8-decic-linear', [*h8decic, 854308671269, 1]))
    h40p16 = [12, 40, 854308671269, 16, 17970716453, 2]
    has_p16 = tuple(h40p16) in axes
    h40p1 = [12, 40, 854308671269, 1, 28476955709, 12]
    has_p1 = tuple(h40p1) in axes
    if has_p16:
        built.append(('p16-last', None))
    if has_p1:
        built.append(('p1-last', None))
    def cold(item):
        mode, scope = item
        if mode == 'h8' or mode.startswith('h8-'):
            script, args = 'H8Covers.py', [mode[3:]] if mode.startswith('h8-') else []
        else:
            script, args = 'H40Covers.py', [mode]
        cmd = [sys.executable, '-I', '-S', '-B', '-X', 'int_max_str_digits=0', str(HERE / script), *args]
        return scope, json.loads(subprocess.check_output(cmd))
    with ThreadPoolExecutor(max_workers=4) as pool:
        checks = list(pool.map(cold, built))
    checked = [(w['scope'], w) for s, z in checks for w in (z if s is None else [z])]
    assert all(z['scope'] == s for s, z in checks if s is not None)
    assert [tuple(s[3::2]) for s, z in checked[4:14]] == [(1, 4), (1, 10), (1, 18), (1, 22), (1, 30), (12, 16), (12, 18), (16, 1), (16, 12), (16, 16)]
    expected8 = [[12, 8, 101704394863, 28, 854308671269, e] for e in [4, 10]]
    if h8decic in axes:
        expected8.append([*h8decic, 854308671269, 1])
    expected16 = [[*h40p16, 2658631688650753, e] for e in (4, 10)] if has_p16 else []
    expected1 = [[*h40p1, 17970716453, e] for e in (2, 4)] if has_p1 else []
    assert [s for s, z in checked[14:]] == expected8 + expected16 + expected1
    for scope, z in checked:
        def check_tree(node, path):
            assert node['scope'] == path and node['closed'] is True
            if 'split' in node:
                ax = node['split']
                assert ax['spectrum'] == sorted(set(ax['spectrum'])) and max(ax['spectrum']) < ax['first_unaffordable']
                assert len(ax['spectrum']) == len(node['leaves'])
                for h, child in zip(ax['spectrum'], node['leaves']):
                    check_tree(child, [*path, ax['owner'], h])
        assert any(tuple(scope[:n]) in ss for n in range(4, len(scope)+1, 2)) and tuple(scope) not in proofs
        check_tree(z, scope)
        proofs[tuple(scope)] = dict(scope=scope, closed=True, proof=f'H{scope[1]}Covers.py')
    # These abundance cuts share the plane's authenticated rows and owners.
    from Close22 import abundant
    arith = [[12, 2, 854308671269, e] for e in (1, 9)]
    arith6 = [[12, 6, 854308671269, e] for e in (5, 9)]
    hints6 = (17970716453, 854308671269, 28476955709, 41, 181, 241, 1151, 405041871821, 1007644211159, 255318596209, 25745632823)
    arith.extend(arith6)
    arith.append([12, 40, 854308671269, 1, 28476955709, 2, 114425992166053993, 2])
    h40deep = [12, 40, 854308671269, 2, 40043070799, 2, 3531409562053, 2, 45680782032831108670831, 4]
    if tuple(h40deep[:-2]) in axes:
        arith.append(h40deep)
    h8deep = [12, 8, 101704394863, 18, 151977626987475100967, 2, 118573398406968395076037231925203, 2]
    if tuple(h8deep[:-2]) in axes:
        arith.append(h8deep)
    a8, p8, u8 = 101704394863, 854308671269, 144232309759160937258468896734463
    v8 = 357327444123283055312762163240945366199150593274813763072145914469493423451406517365616631191234377945721
    arith8 = [([12, 8, a8, 16, p8, 1], u8, [2, 4]), ([12, 8, a8, 16, p8, 4], u8, [2]),
              ([12, 8, a8, 12, p8, 10], v8, [2]),
              ([12, 8, a8, 12, p8, 4], 2381199103376877204150795161, [1, 6]),
              ([12, 8, a8, 2, p8, 12], 25745632823, [6]),
              ([12, 8, a8, 12, p8, 8, 40043070799, 2], 3531409562053, [2]),
              ([12, 8, a8, 12, p8, 2, 40043070799, 2], 3531409562053, [2]),
              ([12, 8, a8, 12, p8, 12, 25745632823, 6], 3117548924441575264488315602300677616710249, [2]),
              ([12, 8, a8, 12, p8, 12, 25745632823, 12], 17970716453, [4])]
    arith8.extend([([12, 8, a8, i, p8, 1], 28476955709, js) for i, js in (
        (2, [2, 4, 6, 10, 18]), (12, [2, 4, 6, 10, 12, 18, 22, 30]))])
    h8_hints = (3299, 28476955709, 227393, 1781363, 72226309, 4872809107, 17970716453, 41, 181, 241, 1151, 405041871821,
                1007644211159, 255318596209, 3531409562053, 12923, 1483, 307, 251774004997, 13344739774297225351, 11, 71, 61381, 1080360781,
                2706355961, 199, 13729, 3478883, 73582981, 79, 2003, 17696135185559)
    for parent, owner, exponents in arith8:
        if tuple(parent) in axes:
            assert axes[tuple(parent)]['owner'] == owner
            arith.extend([*parent, owner, e] for e in exponents)
    stock_hints24 = (17970716453, 405041871821, 3531409562053, 25745632823, 28476955709, 41, 181, 241, 1151, 71, 61381,
                     1080360781, 227393, 1781363, 72226309, 4872809107, 43, 163, 1129461476161, 11, 24809, 114425992166053993)
    h2_add = (1126053575371, 445626594111665531, 463, 2225389598577576397)
    h4_add = (17970716453, 10547564603406781, 188612356267930018001, 42795121230769, 2423928601, 47, 9738653,
              211, 429998488198219, 41, 101, 181, 2208601, 19, 61, 103, 5449, 3570169, 1838358438403)
    h2_square = [12, 2, p8, 2, 40043070799]
    h2_square_hints = (5, 31, 61, 12923, 1483, 6841, 43283, 3659, 83, 7, 37, 67,
                       2658631688650753, 1056041622061, 2408777440302676551625326521, 216206456519,
                       21621577, 101273, 1585009, 38371, 232571, 305761, 11090991332131, 5139030800958085467391,
                       298212800939509, 362777293505131, 17927599992695293012731085413530644227188758717,
                       45680782032831108670831, 19, 45627691978919, 2003590789724758156981804477, 92564779610839,
                       18253, 2731, 327259925929, 708324146687, 10162123659377)
    h2_sq2 = [*h2_square, 2, 3531409562053]
    h2_sq8 = [*h2_square, 8, 3531409562053]
    h2_late_hints = (
        2, 3, 5, 7, 11, 19, 23, 31, 37, 41, 61, 67, 73, 89, 109, 137, 359, 617, 661, 823, 1129, 1201, 4969,
        6361, 30763, 37441, 66523, 99961, 521483, 1354841, 1829119, 4429463, 5588647, 6059773, 25328167, 271033471,
        2495919779, 2529567889, 61455284311, 134102620909, 216206456519, 409027573991, 823184669941, 1056041622061,
        4737591117709, 6999931633801, 15007827317771, 93571338470989, 2658631688650753, 9193025609099077,
        47177140798630841, 4402022862938098483, 1783745703410531807773, 1006078974039309673299931,
        3683145933184520721139643, 19367587416434482156091707, 2408777440302676551625326521,
        13236224571748397020439847082681, 18582299755204921664728544255772871, 1603930252948101124720445343347919829897,
        26097597105189068378777843011583113883179826312761873473133549,
        707606550337001468056510585986428386026984978649575770016912374502840517744729,
        61615317335061869720693075056998463442675763559679632246254950644855534811889291346121,
    )
    h2_eighteen = [12, 2, p8, 18, 142542766844869]
    h2_eighteen_hints = (5, 31, 61, 12923, 1483, 6841, 43283, 3659, 83, 7, 37, 67, 2658631688650753,
                         1056041622061, 2408777440302676551625326521, 216206456519, 110881, 18364961, 16000393,
                         423290444174107214989, 29, 9052010513582352821, 13, 79, 313, 572292241, 198822986779,
                         1961657, 26297024915979526453, 444609299879888756135859063179, 7433, 2385528964591229,
                         577, 211, 1457168055487)
    h4_more = (11, 9431, 29, 244889, 3593507, 85786386659, 23, 881, 3037, 24443, 7549, 9796856615863, 2, 7,
               163, 53, 109, 13, 15258892471, 157769997733, 1140682823163349, 25127, 48447167, 97, 641, 5989601,
               113, 82349, 290822407, 62624418360337441, 859, 4093, 800792203)
    h4_dec = [12, 4, 10547564603406781, 12, 13172964901276821941]
    h10_eight = [12, 10, 1533581097468486062252155831669, 1, 7531790042701, 8]
    h10_add = (7, 239, 655448557, 93680410885447, 3, 24963079, 29, 149, 509, 19, 73, 17791, 52647409, 602219346661, 1281604243678043611)
    a24 = [([12, 2, p8, 4], 2381199103376877204150795161, [1, 4]), ([12, 2, p8, 10], v8, [4]),
           ([12, 4, 10547564603406781, 1], 753397471671913, [14, 20, 26]), (h10_eight, 757490175088009819, [4, 6, 12]),
           ([*h4_dec, 1], 534313494819373, [4]), ([*h4_dec, 4], 11750793297074686803972629234406297502370165462942354889643361, [1]),
           ([12, 2, p8, 4, 2381199103376877204150795161, 6], 405041871821, [4]),
           ([12, 6, p8, 4, 2381199103376877204150795161, 6], 405041871821, [1]),
           ([12, 2, p8, 4, 2381199103376877204150795161, 6, 405041871821, 1], 17970716453, [2, 4]),
           ([12, 6, p8, 4, 2381199103376877204150795161, 1], 3834570250630255311991, [2, 4]),
           ([12, 6, p8, 4, 2381199103376877204150795161, 4], 6430027599768624444153404299331874080354516331176601749575983767614172164813555586421586749982821490107609521, [1]),
           ([12, 2, p8, 28, 8738230751143715369, 1], 30526588439, [6]), ([12, 2, p8, 10, v8, 2], 1129461476161, [2]),
           ([*h2_eighteen, 1], 17970716453, [2, 4]), ([*h2_eighteen, 10, 106389820762839630941, 4], 17970716453, [2, 4]),
           ([*h2_square, 6], 243874902800824132301969276300415559788605636651, [4]),
           ([*h2_sq2, 1], 17970716453, [2, 4]), ([*h2_sq2, 2], 45680782032831108670831, [4]),
           ([*h2_sq2, 4], 5139030800958085467391, [4]), ([*h2_sq8, 2], 45680782032831108670831, [4]),
           ([*h2_sq8, 4], 5139030800958085467391, [4]),
           ([*h2_sq2, 2, 45680782032831108670831, 2], 1783745703410531807773, [4]),
           ([*h2_sq2, 2, 45680782032831108670831, 6], 93571338470989, [4, 6]),
           ([*h2_sq8, 2, 45680782032831108670831, 6], 93571338470989, [6]),
           ([*h2_sq8, 2, 45680782032831108670831, 2, 1783745703410531807773, 2], 19367587416434482156091707, [20])]
    for parent, owner, exponents in a24:
        if tuple(parent) in axes:
            assert axes[tuple(parent)]['owner'] == owner
            arith.extend([*parent, owner, e] for e in exponents)
    for scope in arith:
        rows = state_for(scope)
        if scope in arith6:
            extra = hints6
        elif scope[:-2] in [s for s, _, _ in arith8]:
            extra = h8_hints
        elif scope[:-2] in [s for s, _, _ in a24]:
            extra = (*stock_hints24, *({2: h2_add, 10: h10_add}.get(scope[1], ())))
        else:
            extra = ()
        if scope[1] == 2 and scope[3] == 18:
            extra += h2_eighteen_hints
        if scope[1] == 2 and scope[3] == 2:
            extra += h2_square_hints
            if len(scope) >= 14:
                extra += h2_late_hints
        if scope[1] == 4 and scope[3] == 12:
            extra = (*h4_add, *h4_more)
        if scope[1] in (2, 6) and scope[3] == 4 and len(scope) >= 8:
            extra += (5, 61, 1931, 8132438471, 70901, 888091, 133303, 1013044657, 40323708941517740383,
                      421, 6347940106285779877, 200797, 3833833, 213112749163, 34499, 3834570250630255311991,
                      7, 37, 67, 2658631688650753, 1056041622061, 2408777440302676551625326521)
        a, _ = abundant(rows, (*K.H.F.HINTS, *extra))
        assert a.numerator > 2 * a.denominator and tuple(scope) not in proofs, ('abundance cut', scope)
        proofs[tuple(scope)] = dict(scope=scope, closed=True, proof='abundance')
    deep40 = [
        ([12, 40, 854308671269, 12, 25745632823, 6, 3117548924441575264488315602300677616710249, 2], 17970716453, {2: 'abundance', 4: 'carrier_3'}),
        ([12, 40, 854308671269, 2, 40043070799, 16], 251774004997, {1: 'fixed_euler'}),
        ([12, 8, 101704394863, 12, 854308671269, 12], 25745632823, {18: 'carrier_4'}),
        ([12, 8, 101704394863, 12, 854308671269, 18], 142542766844869, {4: 'carrier_4', 6: 'carrier_4', 10: 'carrier_3'}),
        ([12, 4, 10547564603406781, 1], 753397471671913, {e: 'fixed_euler' for e in (22, 24, 28, 30, 36)}),
        ([12, 4, 10547564603406781, 6], 47480487207031454683266437102188981504294814463321706738857709105907367325802756278564315624703, {4: 'carrier_3'}),
        ([12, 4, 10547564603406781, 16, 181459362019648417, 1], 429998488198219, {6: 'fixed_euler'}),
        ([*h4_dec, 1], 534313494819373, {10: 'fixed_euler', 16: 'fixed_euler'}),
        ([*h4_dec, 2], 33505889996190591086983776978238237, {6: 'carrier_4', 10: 'screen_3'}),
        ([12, 4, 10547564603406781, 18], 2434663930417, {10: 'carrier_3', 18: 'screen_3', 22: 'screen_3', 30: 'screen_3'}),
        ([12, 4, 10547564603406781, 22], 42795121230769, {1: 'fixed_euler', 4: 'carrier_3', 6: 'carrier_3', 10: 'screen_3', 12: 'screen_3'}),
        ([12, 6, p8, 10], v8, {4: 'screen_3'}),
        ([12, 6, p8, 24], 2381199103376877204150795161, {6: 'carrier_3'}),
        ([12, 6, p8, 28], 8738230751143715369, {1: 'fixed_euler', 10: 'screen_3'}),
        ([12, 6, p8, 30], 42519913954237, {1: 'fixed_euler', 4: 'carrier_3', 6: 'carrier_3'}),
        ([12, 6, p8, 16], 3120977874560951876768877836740029986972350670882454246016639028396568201283483437607844422623416198842194462034169039334649647344827473251, {2: 'carrier_4'}),
        ([12, 6, p8, 22], 52242964150479759946757685299, {6: 'carrier_3'}),
        ([12, 6, p8, 4, 2381199103376877204150795161, 6, 405041871821, 6], 106280114143018863069980313679, {6: 'carrier_4'}),
        (h10_eight, 757490175088009819, {16: 'fixed_euler'}),
        ([*h2_square, 40], 17970716453, {4: 'carrier_3'}),
        ([*h2_sq2, 2], 45680782032831108670831, {16: 'carrier_4'}),
        ([*h2_sq2, 18], 17970716453, {16: 'carrier_3'}),
        ([*h2_sq2, 30], 45627691978919, {2: 'carrier_3'}),
        ([*h2_eighteen, 18], 17970716453, {2: 'carrier_3', 4: 'carrier_3', 16: 'screen_3'}),
        ([*h2_eighteen, 10, 106389820762839630941, 1], 2385528964591229, {2: 'fixed_euler', 6: 'fixed_euler'}),
        ([*h2_eighteen, 10, 106389820762839630941, 2], 475721755075335861149995525762129, {2: 'carrier_4'}),
        ([*h2_eighteen, 10, 106389820762839630941, 10], 17970716453, {4: 'screen_3'}),
        ([*h2_eighteen, 4, 412839019467111533946217457515271333266798367551605278861, 1], 444609299879888756135859063179, {6: 'fixed_euler'}),
        ([*h2_eighteen, 4, 412839019467111533946217457515271333266798367551605278861, 1,
          444609299879888756135859063179, 2, 17970716453, 2], 2658631688650753, {4: 'fixed_euler'}),
        ([12, 2, p8, 22], 52242964150479759946757685299, {6: 'carrier_3'}),
        ([12, 2, p8, 28], 8738230751143715369, {10: 'screen_3'}),
        ([12, 2, p8, 30], 42519913954237, {1: 'fixed_euler', 6: 'carrier_3'}),
        ([12, 2, p8, 30, 42519913954237, 2], 9777091278848437, {4: 'carrier_3'}),
        ([12, 2, p8, 16, 445626594111665531, 2], 233083253088717313, {12: 'carrier_3'}),
        ([12, 2, p8, 10, v8, 2], 1129461476161, {16: 'carrier_4'}),
    ]
    for parent, owner, reasons in deep40:
        if tuple(parent) not in axes:
            continue
        assert axes[tuple(parent)]['owner'] == owner
        for exponent, reason in reasons.items():
            scope = [*parent, owner, exponent]
            assert tuple(scope) not in proofs
            if scope[1] == 8:
                extra = (17970716453, 1007644211159, 255318596209, 405041871821, 3531409562053, 12923, 1483, 307,
                         251774004997, 13344739774297225351, 11, 181, 241, 1151, 11, 71, 61381, 1080360781)
                if scope[5] == 18:
                    extra += (2706355961, 199, 13729, 3478883, 73582981, 79, 2003, 17696135185559)
            elif scope[1] in (2, 4, 6, 10):
                extra = (*stock_hints24, *({2: h2_add, 10: h10_add}.get(scope[1], ())))
                if scope[1] == 2 and (scope[3] == 16 or len(scope) == 10 and scope[3] == 30):
                    extra += (5, 61, 1931, 8132438471, 70901, 888091, 133303, 1013044657, 40323708941517740383,
                              106280114143018863069980313679, 421, 6347940106285779877, 281, 17267309, 24018733,
                              26833, 61638750937, 9777091278848437)
                if scope[1] == 2 and scope[3] == 18:
                    extra += h2_eighteen_hints
                if scope[1] == 2 and scope[3] == 2:
                    extra += h2_square_hints
                if scope[1] == 2 and scope[3] == 22:
                    extra += (70901, 888091, 52242964150479759946757685299)
                if scope[1] == 4 and scope[3] != 1:
                    extra = (*h4_add, *h4_more) if scope[3] in (12, 18) else h4_add
                if scope[1] == 6 and scope[3] in (16, 22):
                    extra += (1126053575371, 445626594111665531)
                if scope[1] == 6 and scope[3] == 4:
                    extra += (*h2_add, 5, 61, 1931, 8132438471, 70901, 888091, 133303, 1013044657,
                              40323708941517740383, 106280114143018863069980313679, 421, 6347940106285779877)
            else:
                extra = (17970716453, 251774004997, 103, 307, 7, 37, 67, 2658631688650753, 41, 1056041622061)
            z = K.Z.close_leaf(state_for(scope), scope, (*K.H.F.HINTS, *extra))
            assert z['scope'] == scope and z['closed'], (scope, z)
            proofs[tuple(scope)] = dict(scope=scope, closed=True, proof=z['why'])
    seen = []
    def walk(scope):
        key = tuple(scope)
        if key in proofs:
            seen.append(proofs.pop(key))
            return
        if key in axes:
            a = axes.pop(key)
            if not a['spectrum']:
                # An authenticated unpaid owner has no affordable compatible height.
                seen.append(dict(scope=scope, closed=True, proof='empty_owner_spectrum'))
            for e in a['spectrum']:
                yield from walk([*scope, a['owner'], e])
            return
        yield scope
    remaining = [p for s in frozen for p in walk(s)]
    assert not proofs and not axes, ('unreachable proof paths', list(proofs)[:4], list(axes)[:4])
    assert touched == set(map(int, packet['ecpp'])), ('unused prime certificates', sorted(set(map(int, packet['ecpp'])) - touched)[:4])
    whole = [h for h in CELLS if not any(p[1] == h for p in remaining)]
    return dict(key=[19, 30], scope=[12], initial=frozen, whole_cells=whole, remaining=remaining, cuts=seen)


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--packet', type=Path, default=HERE / 'PlaneForest.json')
    args = ap.parse_args()
    print(json.dumps(verify(json.loads(args.packet.read_bytes())), sort_keys=True))
