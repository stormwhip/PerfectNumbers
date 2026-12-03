"""Promote only whole exact V22 trees; regenerate ECPP candidates if needed."""
from hashlib import sha256
import json
import re
import subprocess
import sys

from Replay import HERE,R,AXES,seed,domain,Verify,load_registry
from BigPrime import _decimal_json_subjects


def gen(n):
    work=HERE/'Work'
    digest=sha256(str(n).encode('ascii')).hexdigest()
    cache=work/f'{digest}.ecpp'
    if cache.exists(): return json.loads(cache.read_bytes())
    script=work/f'{digest}.gp'
    script.write_text(f'print(primecert({n}))\nquit\n',encoding='ascii')
    repo=R.parent
    gp=HERE.parent/'LowKeys/Work/pari/usr/bin/gp'
    raw=subprocess.run(['wsl','-d','Ubuntu','--',gp.relative_to(repo).as_posix(),'-s','256M','-fq',
                        script.relative_to(repo).as_posix()],cwd=repo,check=True,capture_output=True,timeout=80).stdout
    rows=json.loads(raw)
    cache.write_bytes(raw)
    return rows


def main():
    work=HERE/'Work'
    regpath=HERE/'Registry.json'
    registry=json.loads(regpath.read_bytes()) if regpath.exists() else {'schema':'V22ECPP1','ecpp':{}}
    vals={q:set(domain(q)[0]) for q in AXES}
    jobs=[]
    for log in work.glob('Q*.log'):
        if 'status=CLOSED_UNVERIFIED' not in log.read_text(encoding='ascii'): continue
        m=re.fullmatch(r'Q(\d+)F(\d+)(?:\.[a-z]+)?',log.stem)
        assert m,log
        q,f=map(int,m.groups()); assert f in vals[q]
        jobs.append((q,f,log.with_suffix('.v22')))
    for q,f,path in sorted(jobs,key=lambda j:(j[:2],j[2].stat().st_size)):
        dst=HERE/'Certificates'/f'Q{q}F{f}.v22'
        text=path.read_text(encoding='ascii')
        if dst.exists() and len(text)>=len(dst.read_text(encoding='ascii')): continue
        ns=sorted({int(m) for m in re.findall(r'\b[0-9]{20,}\b',text) if int(m)>=2**64 and m not in registry['ecpp']})
        try:
            new=_decimal_json_subjects({str(n):gen(n) for n in ns})
            temp=work/'Registry.tentative.json'
            nxt={'schema':'V22ECPP1','ecpp':registry['ecpp']|new}
            temp.write_text(json.dumps(nxt,indent=2)+'\n',encoding='ascii')
            result=Verify.verify_summary(seed(q,f),text,registry=load_registry(temp),collect_open=False)
            assert result.proved and not result.open_leaves
        except (ValueError,OSError,AssertionError,subprocess.SubprocessError) as ex:
            print(q,f,path.name,'not accepted:',repr(ex),flush=True)
            continue
        if new: regpath.write_bytes(temp.read_bytes())
        registry=nxt
        dst.write_text(text,encoding='ascii',newline='\n')
        print(q,f,'PROVED',result.closed_leaves,result.operators,flush=True)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    main()
