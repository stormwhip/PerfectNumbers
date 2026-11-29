"""Cold replay of all registered B results; discoveries and scores are not imported."""
import sys,json,subprocess,gzip,hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
H=Path(__file__).resolve().parent

def main():
    assert __debug__ and len(sys.argv)==1
    m=json.loads((H/'Accepted.json').read_bytes());assert set(m)=={'hashes','extra34','seven12','tail7','cube6','whole','eleven48'}
    for k,v in m['hashes'].items():assert hashlib.sha256((H/k).read_bytes()).hexdigest()==v,k
    scopes={fld:m[fld] for fld in m if fld!='hashes'}
    assert m['extra34']==sorted(set(m['extra34'])) and set(m['extra34'])<={1,4,6,16,22,24,28,30}
    assert m['seven12']==sorted(set(m['seven12'])) and set(m['seven12'])<={2,6,8,12,18,20,28,30,36,66,70,72,78,82,88,96,100,102,106,126}
    assert m['tail7']==[2,6,10] and m['cube6']==sorted(set(m['cube6'])) and all(8<=k<172 and k%2==0 for k in m['cube6'])
    assert m['eleven48']==sorted(set(m['eleven48'])) and set(m['eleven48'])<={2,4,8,10,12,16,18,22,28,30}
    for pre,fmt,field in [('More34-','More34-{}.json.gz','extra34'),('Seven-','Seven-12-2-{}.json.gz','seven12'),('Tail7-','Tail7-{}.json.gz','tail7'),('CubeFinal/','CubeFinal/j6k{}.json.gz','cube6'),('Slim/','Slim/F{}.json.gz','eleven48')]:
        assert {k for k in m['hashes'] if k.startswith(pre)}=={fmt.format(i) for i in scopes[field]},field
    flags=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0']; cold=lambda file,*args:subprocess.run(flags+[str(H/file)]+list(map(str,args)),check=True)
    jobs=[('Verify.py',),('Cross.py',),('Full19.py',)]+[('More34.py',f) for f in m['extra34']]+[('Seven12.py',12,2,k) for k in m['seven12']]+[('Tail7.py',j) for j in m['tail7']]+[('CubeRows.py',6,k) for k in m['cube6']]+[('Eleven48.py',f) for f in m['eleven48']]+[('Whole.py',p,h) for p,h in m['whole']]
    with ThreadPoolExecutor(max_workers=3) as runner:list(runner.map(lambda cmd:cold(*cmd),jobs))
    open34={1,4,6,10,16,18,22,24,28,30}-{10,18,*m['extra34']}
    openL={2,6,8,12,18,20,28,30,36,66,70,72,78,82,88,96,100,102,106,126}-set(m['seven12'])
    print('ALL PASS: (7,34) open',sorted(open34),'(7,12) Q12/T2/L open',sorted(openL),'other verified keys',m['whole'],flush=True)
if __name__=='__main__':main()
