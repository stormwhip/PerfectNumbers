import sys
sys.path.insert(0,"Research/AstraFinalAfternoon2400/Overnight31Two")
import BankBuild as BB
BB.BANK=BB.Bank()
keys=BB.load_cert_keys()
import json
res={280:[3,341895312739,72048099209171]}
for h,roots in res.items():
    b=BB.Builder(h,roots,keys,budget=5000,depth=20)
    val,head,closed=b.run(rounds=40,timelimit=600)
    print(json.dumps({'h':h,'digits':len(str(val))-1,'closed':closed,'nodes':len(b.parent),'head':head,'bank':BB.BANK.calls}))
BB.BANK.close()
