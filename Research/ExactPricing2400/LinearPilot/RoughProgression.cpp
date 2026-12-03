// Exact segmented prime-divisor scan within 1 mod 2*ell; unsigned 128-bit remainder.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using U=uint64_t;
using W=__uint128_t;
static U inverse(U a,U p){long long x=0,y=1,b=p,c=a;while(c){long long k=b/c,t=b-k*c;b=c;c=t;t=x-k*y;x=y;y=t;}const auto P=static_cast<long long>(p);return U((x%P+P)%P);}
int main(){
 U ell,lo,hi; std::string decimal,extra;
 if(!(std::cin>>ell>>lo>>hi>>decimal)||std::cin>>extra||ell<3||ell>1000||ell%2==0||lo>hi||hi>100000000000000ULL||decimal.empty())return 2;
 U mod=2*ell;if(lo<=mod)return 2;
 U H=0,limit=10000001;while(H+1<limit){U m=H+(limit-H)/2;if(m*m<=hi)H=m;else limit=m;}
 if(H>=lo)return 2;
 // Store exact base-2^64 words; decimal carry and division use 128 bits.
 std::vector<U> z(1);for(char c:decimal){if(c<'0'||c>'9')return 2;W carry=c-'0';for(auto &w:z){carry+=10*W(w);w=U(carry);carry>>=64;}if(carry)z.push_back(U(carry));}
 if(z.size()==1&&z[0]<2)return 2;
 std::vector<unsigned char> comp(H+1);std::vector<unsigned> prime;std::vector<U> next;
 U start=(lo+mod-2)/mod,end=(hi-1)/mod;
 for(U p=3;p<=H;p+=2)if(!comp[p]){
   if(p*p<=H)for(U n=p*p;n<=H;n+=2*p)comp[n]=1;
   if(mod%p==0)continue;
   U r=(p-inverse(mod%p,p))%p;
   U first=start+(r+p-start%p)%p;
   prime.push_back(unsigned(p));next.push_back(first);
 }
 U tested=0;constexpr U S=1<<20;std::vector<unsigned char> mark(S);
 for(U a=start;a<=end;a+=S){
   U b=std::min(a+S,end+1);std::fill(mark.begin(),mark.begin()+(b-a),0);
   for(size_t i=0;i<prime.size();++i){U n=next[i];for(;n<b;n+=prime[i])mark[n-a]=1;next[i]=n;}
   for(U k=a;k<b;++k)if(!mark[k-a]){
     U q=mod*k+1,r=0;++tested;
     for(auto i=z.rbegin();i!=z.rend();++i)r=U(((W(r)<<64)|*i)%q);
     if(!r){std::cout<<"DIVISOR "<<q<<'\n';return 3;}
   }
 }
 std::cout<<"COMPLETE "<<tested<<'\n';return 0;
}
