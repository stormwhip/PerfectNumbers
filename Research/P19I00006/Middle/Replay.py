"""Cold replay every selected complete middle first fiber separately."""
import argparse
import json
from pathlib import Path
import runpy

H = Path(__file__).resolve().parent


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
        replay(H/f'P19f{t}.forest.json.gz', t)
    print(json.dumps({'newly_closed_middle_selected': requested or sorted(found),
                      'unselected_or_without_certificate': sorted(set(scope)-set(requested or found))}))


if __name__=='__main__':
    main()
