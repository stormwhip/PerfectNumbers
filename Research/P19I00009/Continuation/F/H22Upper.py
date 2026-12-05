"""Cold h22 upper primary branches; finite exact complement."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H22 import setup,evaluate,F,P


def check():
    assert __debug__
    rows,sp=setup();assert sp['spectrum']==[2,4,6,8,10] and sp['first_unaffordable']==23
    result={}
    for h in (6,8,10):
        a=evaluate(rows,h,P,F);assert a['closed'];result[h]=a['floor'];print(json.dumps(dict(scope=[12,22,P,h],**a)),flush=True)
    assert result=={6:2732,8:3062,10:3409}
    return dict(scope=[12,22],split=sp,closed_heights=[6,8,10],bank=result,remaining=[2,4],closed=False)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
