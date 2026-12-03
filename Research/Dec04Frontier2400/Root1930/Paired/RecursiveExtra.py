"""Additional h6 root-coordinate allowlist for the frozen Recursive6 verifier. Cold mode needs no Work inputs."""
from pathlib import Path
import sys,hashlib
D=Path(__file__).resolve().parent;f=D/'Recursive6.py';src=f.read_text();assert __debug__ and sys.argv[1] in ('KGe10x6','KGe16x2','KGe16x16','KGe16x18');src=src.replace("('KGe4x6','KGe12x1','KGe12x12','KGe16x1')","('KGe10x6','KGe16x2','KGe16x16','KGe16x18')").replace("['T','M','P','L','G','F','H']","['T','M','P','L','G','F','H','N','Y','V','R','I']");assert src!=f.read_text()
if '--make' in sys.argv:
 src=src.replace("if make:\n for p", "if make:\n for tab,code in [('Tail106Domain','N'),('N106Fifth','Y'),('N106Sixth','V'),('Y12NDomain','V'),('Next16Domain','R'),('E16ExtremeDomain','I')]:tabs.append((json.loads((W/(tab+'.json')).read_bytes()),code))\n for p",1).replace("['K4X','Silver'","['Six106','Selective','Fifth106','SC4','Four106','S106','S106b','More16','Rare16','Tail10','Hint','K4X','Silver'")
exec(compile(src,str(f),'exec'))
