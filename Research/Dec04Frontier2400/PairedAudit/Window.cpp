// Exact order obstruction, written independently of OrderProof. No 'probably prime' gate.
#include <gmpxx.h>
#include <cassert>
#include <algorithm>
#include <numeric>
#include <iostream>
#include <vector>
using Z=mpz_class; using U=unsigned long;
Z power(U p,U a){Z r;mpz_ui_pow_ui(r.get_mpz_t(),p,a);return r;}
Z modpow(const Z& x,const Z& e,const Z& m){Z r;mpz_powm(r.get_mpz_t(),x.get_mpz_t(),e.get_mpz_t(),m.get_mpz_t());return r;}
int main(int argc,char** argv){assert(argc==2);U exp=std::stoul(argv[1]);assert(exp>=518&&exp<=537);
 Z A=(power(31,269)-1)/(30*3229),C=(power(3229,103)-1)/3228,X=power(31,268)*power(3229,102),B=power(10,2400),limit=power(10,exp);
 U i,j;while(std::cin>>i>>j){assert(i>=1&&i<=268&&j>=1&&j<=101);Z step=2*power(31,i)*power(3229,j);Z lower=step-1,mx=limit/step;
 assert(mx>=1&&mx<=1500000&&lower>A&&lower>C&&lower>6001&&2*(X*A*C)*lower*lower>3*B);U K=mx.get_ui();
 std::vector<bool> composite(K+1);for(U p=3;p<10000;p+=2){bool prime=true;for(U t=3;t*t<=p;t+=2)if(!(p%t)){prime=false;break;}if(!prime)continue;
 U a=mpz_fdiv_ui(step.get_mpz_t(),p);if(!a)continue;Z inv;int ok=mpz_invert(inv.get_mpz_t(),Z(a).get_mpz_t(),Z(p).get_mpz_t());assert(ok);for(U h=inv.get_ui();h<=K;h+=p)composite[h]=true;}
 U survived=0;for(U k=1;k<=K;k+=2){if(composite[k]||std::gcd(k,7UL*11*19*31*3229)!=1)continue;Z q=k*step-1;if(modpow(2,q-1,q)!=1)continue;++survived;
 // A putative emitter r divides A or C, hence 1e8<r<q. Its nontrivial odd order d has r^(d-1)*X*q<=B.
 Z cost=X*q*power(100000001,2);for(U d=3;cost<=B;d+=2,cost*=power(100000001,2)){
 if(mpz_fdiv_ui(q.get_mpz_t(),d)!=1)continue;
 Z g=0;for(U a=2;a<=255&&!g;++a){Z u=modpow(a,(q-1)/d,q);if(modpow(u,d,q)!=1)continue;bool exact=true;for(U t=1;t<d;++t)if(!(d%t)&&modpow(u,t,q)==1){exact=false;break;}if(exact)g=u;}
 if(g==0){std::cerr<<"NO_GENERATOR "<<i<<' '<<j<<' '<<k<<' '<<d<<'\n';return 2;}
 Z u=1;for(U t=1;t<d;++t){u=(u*g)%q;if(std::gcd(t,d)==1 && u>100000000 && ((A%u)==0||(C%u)==0)){std::cerr<<"UNRESOLVED "<<i<<' '<<j<<' '<<k<<' '<<d<<' '<<u<<'\n';return 3;}}
 }}std::cout<<i<<' '<<j<<' '<<K<<' '<<survived<<std::endl;}
}
