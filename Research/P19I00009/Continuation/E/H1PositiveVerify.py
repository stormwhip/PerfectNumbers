"""Verify full compulsory-five covers at v3=52,58,60, and separately all v3=66."""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H1Positive66 as E


def run():
    assert __debug__
    from H1Ordinary5 import run as five
    heights=(52,58,60)
    fixed_spectra=five(heights)
    a,b,c=E.receipt((58,60,66))
    assert [a,b,c]==json.loads((HERE/'H1Positive66Receipt.json').read_bytes())
    d=E.run(52)
    _,expected=json.loads((HERE/'H1Positive4852Receipt.json').read_bytes())
    assert d==expected
    by_h={r['scope'][-1]:r for r in (a,b,d)}
    for spectrum in fixed_spectra:
        h=spectrum['scope'][-1]
        r=by_h[h]; live=[x['v5'] for x in r['results']]
        assert spectrum['scope']==r['scope']==[18,1,h]
        assert live==spectrum['open'] and all(x['closed'] for x in r['results'])
    assert c['scope']==[18,1,66] and [x['v5'] for x in c['results']]==[6,10,12]
    assert all(x['closed'] for x in c['results'])
    return dict(closed_v3=list(heights),h66_additional_closed_v5=[6,10,12],counts=[len(by_h[h]['results']) for h in heights])


if __name__=='__main__':
    print(json.dumps(run(),sort_keys=True,separators=(',',':')))
