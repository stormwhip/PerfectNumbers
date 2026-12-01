// Independent exhaustive scan: no sieve, no GMP, no primality assumption on a candidate.
// Test all q=1+2*d*k for Phi_d(a) == 0 mod q, using exact unsigned 128-bit products.
// On all surviving candidates test Phi_d(a) modulo den*q by Horner
// summation, without modular inverses or cancellation modulo a composite.
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <string>
#if defined(_OPENMP)
#include <omp.h>
#endif
using U=std::uint64_t;
using Wide=__uint128_t;
static U modpow(U x,U n,U m) {U r=1;for(;n;n>>=1) {if(n&1)r=(Wide)r*x%m;if(n>1)x=(Wide)x*x%m;}return r;}
static Wide mulmod(Wide x,Wide y,Wide m){
    if(m<=UINT64_MAX)return x*y%m;
    Wide out=0;
    for(;y;y>>=1){if(y&1){out+=x;if(out>=m)out-=m;} if(y>1){x+=x;if(x>=m)x-=m;}}
    return out;
}
static Wide series(Wide x,U d,Wide m){Wide v=1; for(U i=1;i<d;++i){v=mulmod(v,x,m)+1;if(v==m)v=0;}return v;}
int main(int argc,char**argv){
    if(argc!=7)return 2;
    U d=std::stoull(argv[2]),den=std::stoull(argv[3]),R=std::stoull(argv[4]),seconds=std::stoull(argv[5]),workers=std::stoull(argv[6]);
    if(d<3||d>10000||d%2==0||den==0||R<2||R>1000000000000ULL||!seconds||seconds>86400||workers<1||workers>8)return 2;
    for(U p=3;p*p<=d;p+=2)if(d%p==0)return 2;
    const std::string a=argv[1]; Wide base=0;
    if(a.empty()||a.size()>38)return 2;
    for(char c:a){if(c<'0'||c>'9')return 2;base=base*10+c-'0';}
    if(base<2)return 2;
    // Check exact divisibility and then exceptional prime divisors of the quotient.
    if(den>1 && series(base%den,d,den)!=0)return 2;
    for(U e : {2ULL,(unsigned long long)d}) {
        const Wide m=(Wide)den*e;
        if(series(base%m,d,m)==0) return 3;
    }
    const U K=(R-1)/(2*d), block=131072;
    const auto until=std::chrono::steady_clock::now()+std::chrono::seconds(seconds);
    std::atomic<U> hit(0), done(0);std::atomic<bool> timeout(false);
    #pragma omp parallel for schedule(dynamic,1) num_threads(workers)
    for(U lo=1;lo<=K;lo+=block){
        if(timeout.load(std::memory_order_relaxed)||hit.load(std::memory_order_relaxed))continue;
        if(std::chrono::steady_clock::now()>=until){timeout=true;continue;}
        U end=std::min(K+1,lo+block);
        for(U k=lo;k<end;++k){
            U q=2*d*k+1, a0=base%q;
            if(modpow(a0,d,q)!=1)continue; // necessary even when q is composite
            // For a surviving q check Phi_d(a) ≡ 0 (mod den*q). This is
            // equivalent to q | Phi_d(a)/den and avoids all modular inverses.
            const Wide m=(Wide)den*q;
            if(series(base%m,d,m)==0){hit=q;break;}
        }
        done+=end-lo;
    }
    if(hit){std::cout<<"DIVISOR "<<hit<<'\n';return 4;}
    if(timeout||done!=K){std::cout<<"TIMEOUT done="<<done<<" of "<<K<<'\n';return 5;}
    std::cout<<"INDEPENDENT_ROUGH base="<<a<<" d="<<d<<" den="<<den<<" R="<<R<<" scanned="<<done<<'\n';
}
