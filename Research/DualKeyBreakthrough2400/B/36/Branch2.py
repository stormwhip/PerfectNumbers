"""Port the per-source compulsory-block reserve to three exact 398581 branches."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));import Tariff as M
root=M.H

def setup(h):
    m=M;m.idx=h+1;m.p=398581;m.rows=((3,6),(1093,2),(m.p,h));fix,odd,m.X,S,m.D,bl=m.get_context(m.rows);assert bl==[m.D] and m.D==m.sig(m.p,h);m.cap=h-m.vp(S,m.p);m.H=root/f'R{h}';m.H.mkdir(exist_ok=True)

def main(h,f,mode):
    setup(h)
    if mode=='gen':
        sys.path.insert(0,str(root.parent/'Tools/py'))
    M.check(f,mode)
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);main(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3] if len(sys.argv)>3 else 'verify')
