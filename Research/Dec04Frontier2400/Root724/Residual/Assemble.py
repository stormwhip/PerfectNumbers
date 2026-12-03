"""Compile discovery records and ECPP subjects into a third/fourth split packet."""
import argparse,json
from pathlib import Path
import sys

H=Path(__file__).resolve().parent


def main():
    sys.set_int_max_str_digits(0)
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('f',type=int);a.add_argument('g',type=int);a.add_argument('q',type=int)
    a.add_argument('--include',type=int,nargs=2,action='append',default=[],metavar=('E','R'))
    a.add_argument('--nested',type=int,nargs=4,action='append',default=[],metavar=('E','R','K','S'))
    a.add_argument('--deeper',type=int,nargs=6,action='append',default=[],metavar=('E','R','K','S','L','T'))
    a.add_argument('--finish',action='store_true');args=a.parse_args()
    f,g,q=args.f,args.g,args.q; w=H/'Work'; tag=f'{f}-{g}'
    if args.finish:
        d=json.loads((w/f'packet{tag}.json').read_bytes())
        for s in (w/f'cert{tag}.ecpp').read_text().splitlines():
            ch=json.loads(s);d['ecpp'][str(ch[0][0])]=ch
        require=set(d.pop('need'))-set(map(int,d['ecpp']))
        if require:raise ValueError(f'unproved subjects: {require}')
        (H/f'Third{tag}.json').write_text(json.dumps(d,indent=2)+'\n',encoding='ascii')
        return
    chains={}; missing=set()
    def cases(file):
        raw=json.loads(file.read_bytes())
        for leaf in raw.values():
            chains.update(leaf.pop('ecpp')); missing.update(leaf.pop('missing'))
        return raw
    leaves=cases(w/f'r{tag}.json')
    for e,r in args.include:
        if str(e) in leaves:raise ValueError('overlapping third child')
        leaves[str(e)]={'pivot':r,'cases':cases(w/f'r{tag}-{q}-{e}-{r}.json')}
    for e,r,k,s in args.nested:
        parent=leaves[str(e)]
        if parent['pivot']!=r or str(k) in parent['cases']:raise ValueError('overlapping fourth child')
        parent['cases'][str(k)]={'pivot':s,'cases':cases(w/f'r{tag}-{q}-{e}-{r}-{k}-{s}.json')}
    for e,r,k,s,l,t in args.deeper:
        parent=leaves[str(e)]['cases'][str(k)]
        if parent['pivot']!=s or str(l) in parent['cases']:raise ValueError('overlapping fifth child')
        parent['cases'][str(l)]={'pivot':t,'cases':cases(w/f'r{tag}-{q}-{e}-{r}-{k}-{s}-{l}-{t}.json')}
    # Reuse already certified subjects from the immutable Novel source.
    old=json.loads((H.parent/'Novel'/f'Split{f}.json').read_bytes())
    for p in list(missing):
        if str(p) in old['ecpp']:chains[str(p)]=old['ecpp'][str(p)]
    need=sorted(missing-set(map(int,chains)))
    print(tag,len(leaves),len(chains),[len(str(n)) for n in need],flush=True)
    (w/f'packet{tag}.json').write_text(json.dumps({'first':f,'second':g,'pivot':q,'cases':leaves,
                                                  'ecpp':chains,'need':need}),encoding='ascii')
    (w/f'cert{tag}.gp').write_text(''.join(f'print(primecert({n}))\n' for n in need)+'quit\n',encoding='ascii')


if __name__=='__main__':main()
