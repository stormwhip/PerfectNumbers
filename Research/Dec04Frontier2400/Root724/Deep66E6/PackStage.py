"""Discovery: reduce the chosen local search records to an explicit packet."""
from pathlib import Path
import argparse,json,sys
H=Path(__file__).resolve().parent


def main():
    sys.set_int_max_str_digits(0)
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--finish',action='store_true');args=a.parse_args()
    w=H/'Work'
    if args.finish:
        d=json.loads((w/'packet.json').read_bytes())
        for line in (w/'cert.ecpp').read_text().splitlines():
            rs=json.loads(line);d['ecpp'][str(rs[0][0])]=rs
        (H/'Split2551.json').write_text(json.dumps(d,indent=2)+'\n',encoding='ascii');return
    old=json.loads((H.parent/'Deep66/E1.json').read_bytes()); book=old['ecpp'].copy()
    src=w/'find66-595311860829152636957-6-2551.json'
    obj=json.loads(src.read_bytes()); seen=set(); cases={}
    for e,data in obj.items():
        if e=='14':continue
        leaf=data['forest'];cases[e]=leaf;book.update(data['book']);seen.update(leaf['roots']);seen.update(q for q,_ in leaf['owners'])
    cases['14']={'abundance':[3,5,13]}
    pr={q for q in seen if q>=2**64};chains={str(q):book[str(q)] for q in pr if str(q) in book}
    missing=sorted(pr-set(map(int,chains))); print('cases',sorted(map(int,cases)),'missing',list(map(lambda p:len(str(p)),missing)))
    (w/'packet.json').write_text(json.dumps({'pivot':2551,'cases':cases,'ecpp':chains}),encoding='ascii')
    (w/'cert.gp').write_text(''.join(f'print(primecert({q}))\n' for q in missing)+'quit\n',encoding='ascii')

if __name__=='__main__':main()
