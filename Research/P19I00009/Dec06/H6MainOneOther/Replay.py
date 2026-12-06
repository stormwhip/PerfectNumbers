"""Cold-check the 67 main-height-one leaves outside secondary height four."""
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    result = subprocess.check_output([sys.executable, '-I', '-S', '-B', '-X', 'int_max_str_digits=0',
                                      str(HERE.parent/'H6Tail.py'), str(HERE/'Packet.json')])
    z = json.loads(result)
    assert len(z['initial']) == 67
    print(json.dumps(z, sort_keys=True))
