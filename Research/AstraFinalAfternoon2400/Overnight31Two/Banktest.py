import subprocess
inp="331 283\n72048099209171 3\n331 193\n"
p=subprocess.run(["wsl","-e","/mnt/e/PerfectNumbers/Research/AstraFinalAfternoon2400/Overnight31Two/qbank","/home/storm/opn/"],input=inp,capture_output=True,text=True,timeout=600)
print("RC",p.returncode)
print("OUT",repr(p.stdout[:500]))
print("ERR",repr(p.stderr[:300]))
