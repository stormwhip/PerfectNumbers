import sys, struct
IDX=r"\\wsl.localhost\\Ubuntu\\home\\storm\\opn\\facts.idx"
DAT=r"\\wsl.localhost\\Ubuntu\\home\\storm\\opn\\facts.dat"
MASK=(1<<64)-1
def hash128(s):
    a=14695981039346656037
    b=(1099511628211 ^ 0x9e3779b97f4a7c15)
    for c in s.encode():
        a^=c; a=(a*1099511628211)&MASK
        b^=c; b=(b*0xbf58476d1ce4e5b9)&MASK
        b^= (b>>31)
    return a,b
IDXSZ=32
class Bank:
    def __init__(self,idx=IDX,dat=DAT):
        self.fi=open(idx,'rb'); self.fd=open(dat,'rb')
        self.fi.seek(0,2); self.n=self.fi.tell()//IDXSZ
    def entry(self,k):
        self.fi.seek(k*IDXSZ); buf=self.fi.read(IDXSZ)
        h1,h2,off,ln=struct.unpack('<QQQI',buf[:28]); return h1,h2,off,ln
    def lookup(self,key):
        h1,h2=hash128(key); lo,hi=0,self.n
        while lo<hi:
            mid=(lo+hi)//2
            e=self.entry(mid)
            if (e[0],e[1])<(h1,h2): lo=mid+1
            else: hi=mid
        out=[]
        k=lo
        while k<self.n:
            hh1,hh2,off,ln=self.entry(k)
            if (hh1,hh2)!=(h1,h2): break
            self.fd.seek(off); data=self.fd.read(ln)
            out.extend(x.decode() for x in data.split(b' ') if x)
            k+=1
        return out
if __name__=='__main__':
    b=Bank()
    print('groups',b.n)
    for key in [sys.argv[1], sys.argv[2]] if len(sys.argv)>2 else ["11 17"]:
        print(key,'->',b.lookup(key))
