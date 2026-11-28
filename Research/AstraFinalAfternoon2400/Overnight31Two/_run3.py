import sys, json
sys.path.insert(0,"Research/AstraFinalAfternoon2400/Overnight31Two")
import BankBuild as BB
BB.BANK=BB.Bank(); keys=BB.load_cert_keys()
res={280:[3,341895312739,72048099209171],282:[3,1830611537],4:[3,5,37861,63601]}
out={}
for h,roots in res.items():
    b=BB.Builder(h,roots,keys,budget=5000,depth=20)
    val,head,closed=b.run(rounds=60,timelimit=900)
    out[h]={'digits':len(str(val))-1,'closed':closed,'nodes':len(b.parent),'head':head,
            'roots':list(b.roots),'owners':sorted([q,z] for q,z in b.parent.items())}
    print(json.dumps({k:v for k,v in out[h].items() if k!='owners'}),flush=True)
json.dump(out,open("Research/AstraFinalAfternoon2400/Overnight31Two/bank_runs.json","w"))
BB.BANK.close()
