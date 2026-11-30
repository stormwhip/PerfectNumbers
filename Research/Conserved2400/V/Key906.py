"""Independent complete 7:906 replay. Prior exact uniform lemmas and PR19 must already hold.
Executes actual finite-domain arithmetic; a candidate receipt is never a closure credential.
Pure stdlib, no transcript-as-input, no writes or git mutation. Quick subset not labelled key PASS.
"""
from pathlib import Path
import sys,subprocess
H=Path(__file__).resolve().parent
LANES=[('FifthCheck.py',),('LinearCheck.py',),('LinearCheck.py','out',32),('SmallCheck.py',),('LinearCheck.py','out',115,3),('ColorCheck.py',),('OrderedCheck.py',),('OrderedCheck.py','--three'),('ColorPremium.py',360),('OrderedTail.py',),('RoleCheck.py',),('SlitCheck.py',),('InteriorSquare.py',1,360),('InteriorSquare.py',2,240),('ThreeSquareCheck.py',0),('ThreeSquareCheck.py',1),('ThreeSquareCheck.py',2)]

def run():
    for f,*args in LANES:
        print('RUN',f,*args,flush=True);subprocess.run([sys.executable,'-B','-X','int_max_str_digits=0',str(H/f),*map(str,args)],check=True)
    sys.path.insert(0,str(H));from Project import project
    z=project([(7,906)]);assert z['closed_open_keys_singletons_links']==[3036,36,45,28,49] and z['new_closed_shards']==['P7_I00154']
    print('PASS CONDITIONAL ON FROZEN INPUT LEMMAS: (7,906) all roles -> P7_I00154',flush=True)
if __name__=='__main__':
    if not __debug__:raise SystemExit('require assertions')
    run()
