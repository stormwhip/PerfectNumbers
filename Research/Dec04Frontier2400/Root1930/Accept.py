"""Promote only complete stock V22 outcomes (PARI discovers, verifier certifies)."""
from hashlib import sha256
import json
import re
import subprocess
import sys
from pathlib import Path

from Replay import HERE, R, seed, cases, load_registry, Verify, _decimal_json_subjects


def gen(n):
    w=HERE/'Work'
    digest=sha256(str(n).encode('ascii')).hexdigest()
    dst=w/f'{digest}.ecpp'
    if dst.exists(): return json.loads(dst.read_bytes())
    f=w/f'{digest}.gp'
    f.write_text(f'print(primecert({n}))\nquit\n',encoding='ascii')
    gp=HERE.parent/'LowKeys/Work/pari/usr/bin/gp'
    repo=R.parent
    raw=subprocess.run(['wsl','-d','Ubuntu','--',gp.relative_to(repo).as_posix(),'-s','256M','-fq',
                        f.relative_to(repo).as_posix()],cwd=repo,check=True,capture_output=True,timeout=80).stdout
    data=json.loads(raw)
    dst.write_bytes(raw)
    return data


def main():
    w=HERE/'Work'
    path=HERE/'Registry.json'
    d=json.loads(path.read_bytes())
    reg=load_registry(path)
    *_,rs=cases(reg)
    cand=[]
    for p in w.glob('F*.log'):
        if 'status=CLOSED_UNVERIFIED' in p.read_text(encoding='ascii'):
            p=p.with_suffix('.v22')
            f,*hs=map(int,p.name.split('.')[0][1:].split('_'))
            h=hs[0] if hs else None
            if h is not None: assert (f,h) in rs
            cand.append((f,h,p))
    for f,h,p in sorted(cand,key=lambda x:(x[0],x[1] or 0,x[2].stat().st_size)):
        name=p.name.split('.')[0]
        dest=HERE/'Certificates'/f'{name}.v22'
        if dest.exists() and dest.stat().st_size<=p.stat().st_size: continue
        if h is not None and (HERE/'Certificates'/f'F{f}.v22').exists(): continue
        text=p.read_text(encoding='ascii')
        pending={m for m in re.findall(r'\b[0-9]{20,}\b',text) if int(m)>=2**64 and m not in d['ecpp']}
        try:
            extra=_decimal_json_subjects({m:gen(int(m)) for m in sorted(pending,key=int)})
            new={'schema':'V22ECPP1','ecpp':d['ecpp']|extra}
            tmp=w/'TentativeRegistry.json'
            if extra:
                tmp.write_text(json.dumps(new,indent=2)+'\n',encoding='ascii')
                check=load_registry(tmp)
            else: check=reg
            result=Verify.verify_summary(seed(f,h),text,registry=check,collect_open=False)
            assert result.proved
        except (OSError,ValueError,AssertionError,subprocess.SubprocessError) as err:
            print(name,'REJECTED',repr(err),flush=True)
            continue
        if extra:
            path.write_bytes(tmp.read_bytes()); d=new; reg=check
        dest.write_text(text,encoding='ascii',newline='\n')
        print(name,'PROVED',result.closed_leaves,result.operators,flush=True)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    main()
