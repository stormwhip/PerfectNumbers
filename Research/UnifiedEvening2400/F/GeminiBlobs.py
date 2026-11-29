"""Replay byte-pinned review from Git objects under an ephemeral, scope-local directory."""
import subprocess,tempfile,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2];commit='e9e164c2790cb203181592acf4382df5c959a789'
with tempfile.TemporaryDirectory(dir=P) as tmp:
    for name in ('Certificates.json','Submitted.py','ReviewVerify.py'):
        data=subprocess.check_output(['git','show',f'{commit}:Research/GeminiFrontier/November28/{name}'],cwd=ROOT)
        (Path(tmp)/name).write_bytes(data)
    subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(Path(tmp)/'ReviewVerify.py')],cwd=ROOT,check=True)
