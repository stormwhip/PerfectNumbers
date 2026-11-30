"""Discover additional small factors in six hard Q6 assignments without altering the sealed f24 inputs."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent));import Factor as f
U=2894007317630785053815399944343291
if __name__=='__main__':
 ds=[3,5,7,9,11,13];jobs=[(U,d,int(f.s.cyclotomic_poly(d,f.x).subs(f.x,U))) for d in ds];out=dict(f.cf.ThreadPoolExecutor(2).map(f.work,jobs));Path(__file__).with_name('SixBank.json').write_text(json.dumps(out,indent=1)+'\n')
