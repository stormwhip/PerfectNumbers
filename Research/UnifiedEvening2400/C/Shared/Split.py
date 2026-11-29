from Abund import *
from math import gcd

def child(P,p):
    s=C.State(P);m=s.D
    assert m%p==0
    f=0
    while m%p==0:m//=p;f+=1
    u=s.D//m; answers=[]
    while s.base*p**f<=B*u:
        if not f%2 or (p%4==1 and f%4==1 and not s.fixed_euler):
            w=C.State(P+[[p,f]])
            if not w.conflict and w.base<=B:answers.append(f)
        f+=1
    return answers

def scan(label,q):
    d=json.loads((CWD/(label+'.json')).read_bytes());P=d['rows']; domain=child(P,q);live=[]
    for f in domain:
        v,w=reprice(d,P+[[q,f]])
        if v<=B: live.append((f,len(str(v))-1))
    print(label,q,'domain',len(domain),'remaining',live,flush=True)
if __name__=='__main__':sys.set_int_max_str_digits(0);scan(sys.argv[1],int(sys.argv[2]))
