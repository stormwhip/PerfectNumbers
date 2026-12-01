// Exhaustively certify no prime factor <= R of Phi_d(base)/den.
// Uses exact GMP modular reduction and a segmented sieve for q=1+2d*k.
// Compile on a 64-bit Unix build: g++ -O3 -std=c++17 Rough.cpp -lgmp -o Rough
#include <gmp.h>
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>
using U=unsigned long;
static_assert(sizeof(U)>=8, "64-bit unsigned long is required");
int main(int argc,char **argv) {
    if(argc!=6) {std::cerr<<"Usage: rough base d den R seconds\n"; return 2;}
    const U d=std::stoul(argv[2]), den=std::stoul(argv[3]), R=std::stoul(argv[4]), secs=std::stoul(argv[5]);
    if (d<3 || d>10000 || d%2==0 || den==0 || R<2 || R>100000000000UL || secs==0 || secs>86400) return 2;
    for(U p=3;p*p<=d;p+=2) if(d%p==0) return 2;
    const auto until=std::chrono::steady_clock::now()+std::chrono::seconds(secs);
    mpz_t n,a,t;mpz_inits(n,a,t,nullptr);
    if(mpz_set_str(a,argv[1],10)!=0 || mpz_cmp_ui(a,2)<0) return 2;
    mpz_pow_ui(n,a,d); mpz_sub_ui(n,n,1);mpz_sub_ui(t,a,1);
    if(!mpz_divisible_p(n,t)) return 2;
    mpz_divexact(n,n,t);
    if(!mpz_divisible_ui_p(n,den))return 2;
    mpz_divexact_ui(n,n,den);
    if(mpz_cmp_ui(n,1)<=0 || mpz_divisible_ui_p(n,2) || mpz_divisible_ui_p(n,d))return 3;
    const U mod=2*d, K=(R-1)/mod, S=1UL<<20;
    U H=1;while((H+1)*(H+1)<=R)++H;
    std::vector<bool> composite(H+1);
    std::vector<U> ps, first;
    for(U p=2;p<=H;++p) if(!composite[p]) {
        if(p*p<=H) for(U j=p*p;j<=H;j+=p)composite[j]=true;
        if(mod%p==0) continue;
        // Compute k = -mod^{-1} mod p by extended Euclidean algorithm.
        long z=0,y=1,oldr=(long)p,r=(long)(mod%p);
        while(r) {long q=oldr/r, nxt=oldr-q*r;oldr=r;r=nxt;nxt=z-q*y;z=y;y=nxt;}
        if(oldr!=1) return 4;
        long signedk=(-z)%(long)p;
        U k=(signedk<0)?signedk+p:signedk;
        // Do not strike p itself; all composite multiples have a prime <= sqrt(q).
        const U kmin=(p*p-1+mod-1)/mod;
        if(k<kmin) k+=((kmin-k+p-1)/p)*p;
        ps.push_back(p);first.push_back(k);
    }
    std::vector<unsigned char> strike(S);
    std::uint64_t count=0;
    for(U lo=1;lo<=K;lo+=S) {
        if(std::chrono::steady_clock::now()>=until) {std::cout<<"TIMEOUT completed only through k="<<lo-1<<"\n";return 5;}
        const U hi=std::min(K+1,lo+S);
        std::fill(strike.begin(),strike.begin()+(hi-lo),0);
        for(U i=0;i<ps.size();++i) {
            U k=first[i];if(k>=hi)continue;
            for(;k<hi;k+=ps[i])strike[k-lo]=1;
            first[i]=k;
        }
        for(U k=lo;k<hi;++k) if(!strike[k-lo]) {
            ++count;const U q=1+mod*k;
            if(mpz_divisible_ui_p(n,q)) {std::cout<<"FACTOR "<<q<<"\n"; return 6;}
        }
    }
    std::cout<<"ROUGH base="<<argv[1]<<" d="<<d<<" den="<<den<<" R="<<R<<" K="<<K<<" primes="<<count<<"\n";
    mpz_clears(n,a,t,nullptr);
}
