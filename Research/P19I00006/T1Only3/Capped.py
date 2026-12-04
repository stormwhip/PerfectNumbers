"""Restricted Compose forest for optional discovery, with checked receiver caps."""
from math import gcd

CAPS={3262949:28,16842464147039939:14}


def install(C):
    class CappedForest(C.Forest):
        def node(self,z,h,m):
            if z not in CAPS:
                return super().node(z,h,m)
            if not self.s.fixed_euler:
                raise ValueError('receiver caps require exact Euler Q^1')
            key=z,h,m
            if key in self.memo:
                return self.memo[key]
            if m==1:
                ans=self.node(z,h,0)
                self.memo[key]=ans
                if self.log is not None:self.log[key]=0
                return ans
            assert m==0
            f=h+h%2
            best=C.B+1
            choice=None
            count=0
            cap=CAPS[z]
            while f<=cap and count<self.head:
                size=z**f
                if size>=best:break
                if C.permitted(z,f,self.s.bad):
                    count+=1
                    S=C.sig_odd(z,f)
                    rem=C.nonsupport(S,self.U)
                    value=size*rem
                    active=[]
                    live=gcd(S,self.U2[z])
                    for q in self.kids[z] if live>1 else ():
                        if live%q:continue
                        a=C.valuation(S,q)
                        value*=self.node(q,a,0)
                        active.append((q,a))
                    if value<best:best,choice=value,(f,rem,active,None)
                f+=2
            if count>=self.head and f<=cap and z**f<best:
                best,choice=z**f,(f,0,[],None)
            self.memo[key]=best
            if self.log is not None:self.log[key]=choice
            return best
    C.Forest=CappedForest
