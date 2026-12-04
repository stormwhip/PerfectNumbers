"""Strict abundancy contradiction for the fixed h48 primary Euler fifth power."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H48PaidHigh import fixed_five

if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true',required=True);ap.parse_args()
    print(json.dumps(fixed_five(),sort_keys=True),flush=True)
