"""Promote complete stock proofs at the pinned residual coordinates."""
from hashlib import sha256
import json
import re
import subprocess
import sys
from Replay import HERE,V,batches,label,seed,verify_summary,load_registry
from BigPrime import _decimal_json_subjects


def gen(n):
    w=HERE/'Work'; digest=sha256(str(n).encode('ascii')).hexdigest()
    cache=w/(digest+'.ecpp')
    if cache.exists(): return json.loads(cache.read_bytes())
    script=w/(digest+'.gp');script.write_text(f'print(primecert({n}))\nquit\n',encoding='ascii')
    repo=V.parents[1];gp=HERE.parent/'LowKeys/Work/pari/usr/bin/gp'
    raw=subprocess.run(['wsl','-d','Ubuntu','--',gp.relative_to(repo).as_posix(),'-s','256M','-fq',
                        script.relative_to(repo).as_posix()],cwd=repo,check=True,capture_output=True,timeout=110).stdout
    rows=json.loads(raw);cache.write_bytes(raw);return rows


def main():
    sys.set_int_max_str_digits(0)
    w=HERE/'Work'; rp=HERE/'Registry.json'
    reg=json.loads(rp.read_bytes()) if rp.exists() else {'schema':'V22ECPP1','ecpp':{}}
    batch=int(sys.argv[1]); assert 1<=batch<=len(batches())
    for coord in sorted(batches()[batch-1]):
        name=label(*coord);dst=HERE/'Certificates'/(name+'.v22')
        jobs=sorted((p.with_suffix('.v22') for p in w.glob(name+'*.log')
                     if p.stem.split('.')[0]==name and b'status=CLOSED_UNVERIFIED' in p.read_bytes()),
                    key=lambda p:p.stat().st_size)
        for path in jobs:
            text=path.read_text(encoding='ascii')
            if dst.exists() and len(text)>=len(dst.read_text(encoding='ascii')): continue
            ns=sorted({int(m) for m in re.findall(r'\b[0-9]{20,}\b',text) if int(m)>=2**64 and m not in reg['ecpp']})
            try:
                new=_decimal_json_subjects({str(n):gen(n) for n in ns})
                nxt={'schema':'V22ECPP1','ecpp':reg['ecpp']|new}
                stage=w/'Registry.tentative.json';stage.write_text(json.dumps(nxt,indent=2)+'\n',encoding='ascii')
                result=verify_summary(seed(*coord),text,registry=load_registry(stage),collect_open=False)
                assert result.proved and not result.open_leaves
            except (ValueError,OSError,AssertionError,subprocess.SubprocessError) as ex:
                print(path.name,'not accepted:',repr(ex),flush=True);continue
            if new:rp.write_bytes(stage.read_bytes())
            reg=nxt;dst.write_text(text,encoding='ascii',newline='\n')
            print(name,'PROVED',result.closed_leaves,result.operators,flush=True)


if __name__=='__main__':main()
