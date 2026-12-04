// Deterministic finite-window kernel, with optional certified emitter-order masks.
// The masked caller must bind windows and masks via Exterior48Masked.py.
// A Fermat pass is only a candidate; failure is a proof of compositeness.
#include <gmpxx.h>
#include <algorithm>
#include <cassert>
#include <iostream>
#include <numeric>
#include <sstream>
#include <string>
#include <vector>
using Z=mpz_class;
using U=unsigned long;
Z power(const Z& p,U n){Z r;mpz_pow_ui(r.get_mpz_t(),p.get_mpz_t(),n);return r;}
Z modpow(const Z& p,const Z& n,const Z& m){Z r;mpz_powm(r.get_mpz_t(),p.get_mpz_t(),n.get_mpz_t(),m.get_mpz_t());return r;}
Z sig(const Z& p,U n){return (power(p,n+1)-1)/(p-1);}
Z gcd(const Z& a,const Z& b){Z r;mpz_gcd(r.get_mpz_t(),a.get_mpz_t(),b.get_mpz_t());return r;}
std::vector<U> primes(U lim){std::vector<U> r;for(U i=3;i<=lim;i+=2){bool prime=true;for(U p:r){if(p*p>i)break;if(i%p==0){prime=false;break;}}if(prime)r.push_back(i);}return r;}
U mod_ui(const Z& a,U p){return mpz_fdiv_ui(a.get_mpz_t(),p);}
int main(){
    const Z T("243270318891483838103593381595151809701"), S=42409, B=power(10,2400);
    const std::vector<Z> blocks{sig(19,30),sig(T,18),sig(S,48)};
    const Z X=power(19,30)*power(T,18)*power(S,48), all=blocks[0]*blocks[1]*blocks[2];
    const Z D=all/gcd(all,X), prepaid=X*D;
    Z maxblock=*std::max_element(blocks.begin(),blocks.end());
    Z maxoverlap=1;
    for(U i=0;i<blocks.size();++i)for(U j=0;j<i;++j)maxoverlap=std::max(maxoverlap,gcd(blocks[i],blocks[j]));
    const auto small=primes(10000);
    std::string line;
    while(std::getline(std::cin,line)){
         if(line.empty())continue;
         std::istringstream in(line);
         U j,v;Z lo,hi;
         assert(bool(in>>j>>v>>lo>>hi));
         std::vector<U> order_mask;
         for(U p;in>>p;){
             assert(p>=3 && p%2==1 && p<=10000 && (order_mask.empty() || order_mask.back()<p));
             order_mask.push_back(p);
         }
         assert(in.eof());
        assert(j<=17 && v<=47 && lo>=1 && hi>=lo && lo%2==1 && hi%2==1 && hi-lo<=2000000);
        const Z step=2*power(T,j)*power(S,v), q0=step*lo-1;
        assert(q0>10000);
        const bool confined=(2*prepaid*q0*q0>=3*B && q0*q0>maxblock && q0>maxoverlap);
        const Z count=(hi-lo)/2+1;
        U n=count.get_ui(),tests=0,fermats=0,emitters=0,unsettled=0;
        std::vector<bool> sieve(n);
        for(U p:small){
          const Z a=2*step, mod=p, c=1-step*lo; Z inverse;
          if(!mpz_invert(inverse.get_mpz_t(),a.get_mpz_t(),mod.get_mpz_t()))continue;
          for(U i=mod_ui(c*inverse,p);i<n;i+=p)sieve[i]=true;
        }
        std::vector<bool> allowed;
        if(!order_mask.empty()){
          assert(confined);
          allowed.resize(n);
          // The Python proof binder supplies a complete list of possible
          // divisors of d=ord_q(r); a prime q has at least one p|q-1.
          for(U p:order_mask){
            assert(std::binary_search(small.begin(),small.end(),p));
            const Z a=step, mod=p, c=2-step*lo; Z inverse;
            if(!mpz_invert(inverse.get_mpz_t(),a.get_mpz_t(),mod.get_mpz_t()))continue;
            // step·(2i+lo)-2≡0, and 2 is invertible at odd p.
            U first=mod_ui(c*inverse,p);
            if(first%2==1)first+=p;
            for(U i=first/2;i<n;i+=p)allowed[i]=true;
          }
        }
        for(U i=0;i<n;++i){
            if(sieve[i] || (!allowed.empty() && !allowed[i]))continue;
            Z k=lo+2*i;
            if(k%T==0 || k%S==0)continue;
            Z q=step*k-1;
            if(q<=3 || gcd(q,D)!=1)continue; // this whole layer requires exterior q
            ++tests;
            if(modpow(2,q-1,q)!=1)continue;
            ++fermats;
            if(!confined){++unsettled;continue;}
            // q is exterior, so an ordinary nonfixed row necessarily emits q.
            // If its base r is exterior too, then r^h>2q/3 independently of D.
            // If r>=q lies in D, the checked guards imply v_r(D)=1, so
            // r^(h-1)>=q also makes the case exceed B. Consequently r<q, r|D.
            bool open=false;
            const Z cap=B/(X*q);
            for(U d=3;power(3,d-1)<=cap;d+=2){
                if(mod_ui(q,d)!=1)continue;
                Z g=0;
                for(U b=2;b<256 && !g;++b){
                    const Z z=modpow(b,(q-1)/d,q);
                    if(modpow(z,d,q)!=1)continue;
                    bool good=true;
                    for(U t=1;t<d;++t)if(d%t==0 && modpow(z,t,q)==1){good=false;break;}
                    if(good)g=z;
                }
                if(!g){open=true;++unsettled;break;}
                Z r=1;
                for(U a=1;a<d;++a){
                    r=r*g%q;
                    if(std::gcd(a,d)!=1 || r<3 || r%2==0 || D%r!=0 || gcd(X,r)!=1 || power(r,d-1)>cap)continue;
                    // Primality is not assumed at a candidate open emitter.
                    open=true;++emitters;break;
                }
                if(open)break;
            }
        }
        std::cout<<j<<' '<<v<<' '<<n<<' '<<tests<<' '<<fermats<<' '<<emitters<<' '<<unsettled<<'\n';
    }
    assert(std::cin.eof());
}
