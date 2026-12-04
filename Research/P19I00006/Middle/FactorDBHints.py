"""Optional discovery: fetch recorded factors of local scratch sigma cofactors.

No remote status is treated as evidence. Divisibility is checked here; Growth
checks primality and every final certificate is tested without this script.
"""
from argparse import ArgumentParser
from pathlib import Path
import json
from time import sleep
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen

H=Path(__file__).resolve().parent
S=H.parents[2]/'.v22-local'/'p19-screen'
W=H.parent/'Small'/'Work'


def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('tags', nargs='+')
    for key in ap.parse_args().tags:
        assert all(c in '0123456789-' for c in key) and key[0].isdigit()
        src=int((S/f'phi{key}.ecm').read_text(encoding='ascii'))
        try:
            url='https://factordb.com/api?'+urlencode({'query':str(src)})
            with urlopen(url,timeout=12) as response:
                data=json.loads(response.read(20000))
        except (URLError, TimeoutError) as err:
            print(key, 'OPEN: lookup failed', err,flush=True)
            continue
        got={int(f) for f,e in data.get('factors',[]) if 1<int(f)<src and src%int(f)==0 and type(e) is int and e>0}
        print(key, 'verified divisors', sorted(got),flush=True)
        if got:
            fp=S/f'phi{key}.ecm.result'
            old=set(map(int,fp.read_text().split())) if fp.exists() else set()
            fp.write_text(' '.join(map(str,sorted(old|got)))+'\n',encoding='ascii')
            if '-' in key:
                p,e=key.split('-')
                hint=W/f'ecm.{p}.{e}'
                old=set(map(int,hint.read_text().split())) if hint.exists() else set()
                hint.write_text(' '.join(map(str,sorted(old|got)))+'\n',encoding='ascii')
        sleep(1)


if __name__=='__main__':
    main()
