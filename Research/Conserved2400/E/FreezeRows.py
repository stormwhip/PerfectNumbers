"""Light membership and file-integrity replay of the E release bundle, not a substitute for the full designated entrypoints."""
from pathlib import Path
import sys,json,hashlib
H=Path(__file__).resolve().parent
def stable(path):
 raw=path.read_bytes()
 if path.suffix in ('.json','.py','.txt','.jsonl','.md'):raw=raw.replace(b'\r\n',b'\n')
 return hashlib.sha256(raw).hexdigest()
if __name__=='__main__':
 assert __debug__;m=json.loads((H/'Manifest.json').read_bytes());repo=H.parents[2];assert all((H/p).is_file() for p in m['files_to_stage']);assert all(stable(H/p)==sha for p,sha in m['proof_sha256'].items());assert all(stable(repo/p)==sha for p,sha in m['exact_existing_repository_inputs'].items());print('PASS hash/location (not arithmetic):',len(m['proof_sha256']),'local proof files and',len(m['exact_existing_repository_inputs']),'historical input files',flush=True)
