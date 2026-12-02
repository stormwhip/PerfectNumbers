// Exact sieve of the progression 1+26*k. Arguments: k_start k_end seconds.
// The Python verifier supplies Z=Phi13(q) and proves all factors lie here.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using u64=std::uint64_t;
using wide=unsigned __int128;
int main(int argc,char **argv){
 if(argc!=4)return 2;
 u64 a=std::stoull(argv[1]),b=std::stoull(argv[2]),sec=std::stoull(argv[3]);
 if(a<1||a>b||b>780000000000ull||!sec)return 2;
 std::string z,q;std::cin>>z>>q;
 auto parse=[](const std::string &s){
  std::vector<u64> v;
  if(s.empty()||s.size()>10000||s.find_first_not_of("0123456789")!=s.npos)return v;
  for(size_t i=0;i<s.size();){size_t n=i?9:(s.size()-1)%9+1;u64 x=0;for(size_t t=0;t<n;++t)x=x*10+(s[i++]-'0');v.push_back(x);}
  return v;
 };
 auto Q=parse(q),Z=parse(z);if(Q.empty()||Z.empty())return 2;
 u64 max=26*b+1,s=0;while((s+1)*(s+1)<=max)++s;
 std::vector<unsigned char> comp(s+1,0);
 struct P{u64 p,r,next;}; std::vector<P> v;
 for(u64 p=2;p<=s;++p)if(!comp[p]){
  for(u64 j=p*p;j<=s;j+=p)comp[j]=1;
  if(p==2||p==13)continue;
  // 26r+1 divisible by p, unique r modulo p. Invert p mod 26.
  u64 m=1;while((m*p)%26!=1)++m;
  u64 r=(m*p-1)/26; if(r>=p || (26*r+1)%p)return 2;
  v.push_back({p,r,0});
 }
 const u64 width=1ull<<22;std::vector<unsigned char> sieve(width);
 const auto start=std::chrono::steady_clock::now();u64 tested=0;
 for(u64 low=a;low<=b;low+=width){
  if(std::chrono::steady_clock::now()-start>std::chrono::seconds(sec))return 3;
  u64 stop=std::min(b+1,low+width),end=26*(stop-1)+1;
  std::fill(sieve.begin(),sieve.begin()+(stop-low),0);
  for(auto &t:v){
   if(t.p*t.p>end)break; // A composite has a smaller prime factor.
   u64 k=t.next;
   if(!k){u64 min_k=std::max(low,(t.p*t.p+24)/26);k=min_k+(t.r+t.p-min_k%t.p)%t.p;}
   for(;k<stop;k+=t.p)sieve[k-low]=1;
   t.next=k;
  }
  for(u64 k=low;k<stop;++k)if(!sieve[k-low]){
   u64 p=26*k+1;++tested;
   auto mod=[&](const std::vector<u64> &x){u64 r=0;for(u64 y:x)r=(wide(r)*1000000000ull+y)%p;return r;};
   auto mul=[&](u64 x,u64 y){return u64(wide(x)*y%p);};
   u64 x=mod(Q),y=mul(x,x),u=mul(y,y),w=mul(u,u);
   if(mul(mul(w,u),x)==1 && mod(Z)==0){std::cout<<"DIVISOR "<<p<<" "<<k<<"\n";return 4;}
  }
 }
 std::cout<<"PASS "<<a<<" "<<b<<" "<<tested<<"\n";
}
