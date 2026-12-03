"""Cold original h6 pair composition with the proven local 5/7 restrictions incorporated in every joint price."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));src=(D/'RecursivePartialCore.py').read_text();src=src.replace("('KGe4x6','KGe12x1','KGe12x12','KGe16x1')","('KGe16x2','KGe16x16','KGe16x18')").replace("['T','M','P','L','G','F','H']","['T','M','P','L','G','F','H','N','R','B','I','D']").replace('from BigPrime import PrimeRegistry','from BigPrime import PrimeRegistry\nfrom BanCost import cost').replace("f'{k}Recursive.json.gz'","f'{k}Partial.json.gz'")
if '--make' in sys.argv:
 src=src.replace("if make:\n for p", "if make:\n for tab,code in [('Next16Domain','R'),('E16ExtremeDomain','I'),('Tail106Domain','N'),('SixteenFinalDomain','B'),('SixteenLastDomain','D')]:\n  if (W/(tab+'.json')).exists():tabs.append((json.loads((W/(tab+'.json')).read_bytes()),code))\n for p",1).replace("['K4X','Silver'","['Clean162','X137','SC4','Selective','Rare16','More16','S161','Tail10','Hint','K4X','Silver'").replace("hint=W/f'{name}RichCost.json';caps=[]","hint=W/f'{name}BanCost.json';caps=[]\n  old=W/f'{name}RichCost.json'\n  if old.exists():caps.append(json.loads(old.read_bytes()))")
exec(compile(src,str(D/'RecursivePartialCore.py'),'exec'))
