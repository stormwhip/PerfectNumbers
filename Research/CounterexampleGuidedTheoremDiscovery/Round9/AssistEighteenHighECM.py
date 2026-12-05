"""One bounded ECM pass on mandatory f18 g12/16 cyclotomic remainders."""
from concurrent.futures import ThreadPoolExecutor
from subprocess import run
import sys
from sympy import isprime
from AssistEighteenSearch import HERE,C,rows_at,store
from SevenEcm import ECM,LIB


def one(g):
    q,h=rows_at(g)[-1]
    old={'12':443*1254553,'16':103*613}[g]; n=C.sigma(q,h)//old
    assert n*old==C.sigma(q,h)
    cmd=['wsl','-d','Ubuntu','--','timeout','75','env',f'LD_LIBRARY_PATH={LIB}',ECM,'-q','-c','150','42000']
    cp=run(cmd,input=f'{n}\n',text=True,capture_output=True,timeout=80)
    for word in cp.stdout.split():
        if word.isdecimal():
            v=int(word)
            if 1<v<n and n%v==0 and isprime(v):
                n//=v
                rest=[n] if isprime(n) else []
                print(g,v,rest,flush=True)
                return f'{q},{h}',[v,*rest]
    print(g,'no proper prime label',cp.returncode,flush=True)
    return f'{q},{h}',[]

if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    with ThreadPoolExecutor(max_workers=2) as pool:
        out=dict(pool.map(one,('12','16')))
    store(HERE/'AssistEighteenHighMandatoryFactors.json',out)
