"""Replay every committed summary, checking complete stdout as structured data."""
import sys,json,subprocess
from pathlib import Path
BASE=Path(__file__).resolve().parent
pairs=[('Replay','Tables'),('HighEuler','High'),('SquarePairs','Squares'),('SquareFull','Full'),('AllOrders','Orders'),('OrderFull','AllFull'),('Transfer','Fourth'),('SubCube','SubCube'),('Profiles','Profiles'),('Unnamed','Unnamed'),('ForestParity','ForestParity'),('Negative31','Negative31'),('Role29','Role29'),('E29One','E29One')]
if __name__=='__main__':
    assert __debug__
    for code,cert in pairs:
        if sys.argv[1:] and code not in sys.argv[1:]:continue
        a=subprocess.run([sys.executable,'-I','-S','-B',str(BASE/(code+'.py'))],capture_output=True,check=True)
        assert json.loads(a.stdout)==json.loads((BASE/(cert+'.json')).read_text()),code
        print('OK',code,flush=True)
