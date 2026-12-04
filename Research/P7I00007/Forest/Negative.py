"""Mutation checks performed entirely in memory; leave the frozen packet intact."""
import hashlib,json,sys
from pathlib import Path
from unittest.mock import patch
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
import Replay
original=Path.read_bytes
packet=H/'Grown.json';source=json.loads(original(packet)); sha=hashlib.sha256

def test(label,modify,repin=True):
    blob=json.loads(json.dumps(source));modify(blob);data=json.dumps(blob).encode()
    def modified_read(path):return data if path==packet else original(path)
    def modified_sha(s):return sha(original(packet).replace(b'\r\n',b'\n')) if repin and s==data else sha(s)
    with patch.object(Path,'read_bytes',modified_read),patch.object(Replay,'sha256',modified_sha):
        try:Replay.replay()
        except (AssertionError,ValueError,KeyError):print('correctly rejected',label);return
    raise AssertionError('accepted '+label)
if __name__=='__main__':
    assert __debug__
    test('modified digest',lambda d:d.update(seen=[]),False)
    test('duplicate owner',lambda d:d['edges'].append(d['edges'][0]))
    test('cyclic owner',lambda d:d['edges'][0].__setitem__(1,d['edges'][0][0]))
    test('composite label',lambda d:d['edges'].append([9,419]))
    test('forged Pocklington witness',lambda d:d['pock']['398705110304867085721'][0].__setitem__(2,1))
    test('missing conditional critical edge',lambda d:d['edges'].remove([398705110304867085721,Replay.SAT]))
