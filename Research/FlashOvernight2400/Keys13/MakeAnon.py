"""Register the current frozen anonymous-key (13,612)/(13,618) window bounds as
cited residuals (not re-proved in this packet) with file digests bridging the
citations.  Writes ResidualAnonymous.json under Keys13/.
"""
import json
from hashlib import sha256
from pathlib import Path

H = Path(__file__).resolve().parent
ROOT = H.parents[2]
R = ROOT / 'Research'
FILES = {
    'HighLinear.md': R / 'AstraFinalAfternoon2400/ElevenThirteen/HighLinear.md',
    'Thin618.md': R / 'AstraFinalAfternoon2400/ElevenThirteen/Thin618.md',
    'ThinGeneral.md': R / 'AstraFinalAfternoon2400/ElevenThirteen/ThinGeneral.md',
    'NativeLarge.md': R / 'AstraFinalAfternoon2400/ElevenThirteen/NativeLarge.md',
    'Endpoint534.md': R / 'AstraFinalAfternoon2400/ElevenThirteen/Endpoint534.md',
    'Root13GeneralWindowReceipt.md':
        R / 'AstraFinalAfternoon2400/Audit/Root13GeneralWindowReceipt.md',
    'FinalReceipt.md':
        R / 'AstraFinalAfternoon2400/ElevenThirteen/FinalReceipt.md',
}


def digest(path):
    return sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()


out = {
    'name': 'Keys13 anonymous single-block keys (13,612),(13,618)',
    'status': 'NON_CLOSED',
    'scope': ('Anonymous cyclotomic block A=Phi_613(13)/Phi_619(13); only the '
              'high Euler 13-supply windows v_13(q+1) are bounded. Necessary '
              'conditions only; no factorization or squarefreeness of A is '
              'assumed in the cited proofs.'),
    'new_this_session': {'(13,612)': [], '(13,618)': []},
    'cited_frozen_bounds': {
        '(13,612)': {'linear_euler_supply_s_max': 535,
                     'stronger_reported_pending': 534,
                     'source': 'ThinGeneral.md; NativeLarge.md (pending integration)',
                     'receipt': 'Audit/Root13GeneralWindowReceipt.md'},
        '(13,618)': {'linear_euler_supply_s_max': 532,
                     'source': 'HighLinear.md; Thin618.md; ThinGeneral.md',
                     'receipt': 'Audit/Root13GeneralWindowReceipt.md'},
    },
    'cited_file_sha256': {name: digest(path) for name, path in FILES.items()},
    'notes': ('This packet did NOT advance the anonymous keys: no new s window, '
              'emitter cross-check or EMIT-SQUARE increment is claimed. The '
              'numbers above are citations to frozen accepted receipts; they '
              'are not re-proved here and are not full-key or shard closures.'),
}
(H / 'ResidualAnonymous.json').write_bytes(
    json.dumps(out, indent=1, sort_keys=True).encode())
print('wrote ResidualAnonymous.json', flush=True)
