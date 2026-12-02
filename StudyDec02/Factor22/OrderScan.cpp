// Exhaustive trial division in the proven order-23 residue class.
// g++ -O3 -std=c++17 OrderScan.cpp -o /tmp/order-scan; /tmp/order-scan 100000000000
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>
using U=uint64_t;
int main(int argc,char**argv){
 if(argc!=2)return 2; const U limit=std::stoull(argv[1]),base=3349427;
 if(limit<461 || limit>1000000000000ULL)return 2;
 // Independently verify the two exceptional primes: 461 has valuation 1
 // in Phi_23(base), and 23 does not divide the cyclotomic value.
 auto phiMod=[&](U m){U y=0;for(int j=0;j<23;j++)y=(y*base+1)%m;return y;};
 if(phiMod(461*461)!=3*461 || phiMod(23)==0 || std::gcd(base-1,23UL)!=1)return 2;
 U root=std::sqrt((long double)limit);while((root+1)*(root+1)<=limit)++root;while(root*root>limit)--root;
 std::vector<char> isp(root+1,1);std::vector<U> primes;
 for(U z=2;z<=root;z++)if(isp[z]){primes.push_back(z);for(U i=z*z;i<=root;i+=z)isp[i]=0;}
 struct Mark{U q,k;};std::vector<Mark> marks;
 for(auto q:primes){if(46%q==0)continue;U t=1;while((t*q)%46!=1)t++;U k=(t*q-1)/46; while(46*k+1<q*q)k+=q; marks.push_back({q,k});}
 U count=0,known=0,top=(limit-1)/46,last=0;bool success=false;const U seg=1<<19;std::vector<char> live(seg);auto t=std::chrono::steady_clock::now();auto cpu=std::clock();
 for(U l=1;l<=top;l+=seg){U h=std::min(top+1,l+seg);std::fill(live.begin(),live.begin()+(h-l),1);
  for(auto &a:marks){for(;a.k<h;a.k+=a.q)live[a.k-l]=0;}
  for(U i=0;i<h-l;i++)if(live[i]){U p=46*(l+i)+1;count++;last=p;auto mul=[&](U a,U b){return U(((__uint128_t)a*b)%p);};
   U a=base%p;if(a<2)continue;U a2=mul(a,a),a4=mul(a2,a2),a5=mul(a4,a),a10=mul(a5,a5),a11=mul(a10,a),a22=mul(a11,a11);if(mul(a22,a)!=1)continue;
   if(p==461){known++;continue;} std::cout<<"factor "<<p<<'\n';success=true;}
 }
 std::cout<<"bound "<<limit<<" prime_candidates "<<count<<" last "<<last<<" removed461 "<<known<<" CPU "<<double(std::clock()-cpu)/CLOCKS_PER_SEC<<" wall "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count()<<" new "<<success<<'\n';return known!=1;
}
