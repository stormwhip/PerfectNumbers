"""Targeted high-stage factoring of the exact f18:g6 compulsory Phi7 residual."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from subprocess import TimeoutExpired,run
import sys
from time import perf_counter
from sympy import isprime

P=1459180622460730357595416187071631
N=sum(P**k for k in range(7))//(43*71*129641)
HERE=Path(__file__).resolve().parent
GP='/home/storm/opt/p19-tools/usr/bin/ecm'
LIB='/home/storm/opt/p19-tools/usr/lib/x86_64-linux-gnu'
# Explicit much higher stage 2, distinct curve families / start points, and
# p-1/-p+1 preloading the order 7 known for prime divisors of Phi7.
PLANS=[('ecm', ['-sigma','0:9127353','-c','56','-one','550000','6500000000'], 100),
       ('ecm', ['-sigma','1:23051973','-c','56','-one','550000','6500000000'], 100),
       ('ecm', ['-sigma','2:523195067','-c','56','-one','550000','6500000000'], 100),
       ('ecm', ['-sigma','3:5901521','-c','56','-one','550000','6500000000'], 100),
       ('p-1', ['-pm1','-go','7','-x0','3','7000000','22000000000'], 100),
       ('p+1', ['-pp1','-x0','17','7000000','22000000000'], 100)]


def attempt(plan):
    mode,args,secs=plan; tick=perf_counter()
    command=['wsl','-d','Ubuntu','--','timeout',str(secs),'env',f'LD_LIBRARY_PATH={LIB}',GP,'-v','-maxmem','192',*args]
    try:
        cp=run(command,input=f'{N}\n',text=True,capture_output=True,timeout=secs+5)
        stdout,stderr,status=cp.stdout,cp.stderr,cp.returncode
    except TimeoutExpired as exc:
        stdout=(exc.stdout or b'').decode('utf-8','replace');stderr=(exc.stderr or b'').decode('utf-8','replace');status='host timeout'
    import re
    vals={int(t) for t in re.findall(r'\b\d{6,}\b',stdout)}
    pieces=sorted(q for q in vals if 1<q<N and N%q==0)
    facts={q for q in pieces if isprime(q)}|{N//q for q in pieces if isprime(N//q)}
    return {'mode':mode,'arguments':args,'timeout':secs,'status':status,'wall_seconds':round(perf_counter()-tick,3),
            'pieces':pieces,'prime_hints':sorted(facts),'stage1_prints':stdout.count('Step 1 took'),
            'stage2_prints':stdout.count('Step 2 took'),'output_tail':stdout[-1800:],'stderr':stderr[-1000:]}


if __name__=='__main__':
    assert sum(P**k for k in range(7))%(43*71*129641)==0 and N.bit_length()==633 and not isprime(N)
    out=HERE/'EighteenSixStageReceipt.json'; assert not out.exists()
    report={'bits':N.bit_length(),'residual':N,'attempts':[]}
    with ThreadPoolExecutor(max_workers=6) as pool:
        for row in pool.map(attempt,PLANS):
            report['attempts'].append(row);print(row,flush=True)
    out.write_text(json.dumps(report,indent=2)+'\n',encoding='ascii')
