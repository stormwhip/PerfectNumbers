"""Cold replay every selected complete middle first fiber separately."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy

H = Path(__file__).resolve().parent
DIGESTS = {
    10:'8a29f8f6815c54458092532bf86246b367ec58235add9473fcbbbf4193bcc966',
    13:'f4f4337857c598650e64b7393b98dc46919a95a4396240d78c20e824926fd6c1',
    17:'c57aa7b9dec3fcbff8a82ecba3dce9012cb8b968159216d3ac899cc58c25158c',
    20:'845533aad2379c30e65727868492af12ed04b6efe49ab1904bf2e948bb7a5e56',
    22:'f8a1c3ff37c271040d46a970a06daf2bd36c29e92f755644178cc3336dcac622',
    24:'ae4627bb418224f2b2533949f9addc8973b098ab71fa941dfd16e097ed685500',
    25:'b80b6baba44953127f1459666665bcdf779e943502d20a41bc68effc78fecc26',
    26:'a794dcfb791021c2cdc59a092e2705a59a6e1999c3d67c637990a4b03ada9397',
    28:'226747a9facf0e45f14ffbdc91b413c435564ead482d87290df9d821ab0ede77',
}


def main():
    assert __debug__
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('t', type=int, nargs='*')
    requested = a.parse_args().t
    replay = runpy.run_path(str(H.parent/'Small/Replay.py'))['verify_forest']
    scope = (10,12,13,16,17,18,20,22,24,25,26,28)
    found = {t for t in scope if (H/f'P19f{t}.forest.json.gz').exists()}
    for t in requested or sorted(found):
        assert t in found
        file = H/f'P19f{t}.forest.json.gz'
        assert sha256(file.read_bytes()).hexdigest()==DIGESTS[t]
        replay(file, t)
    print(json.dumps({'newly_closed_middle_selected': requested or sorted(found),
                      'unselected_or_without_certificate': sorted(set(scope)-set(requested or found))}))


if __name__=='__main__':
    main()
