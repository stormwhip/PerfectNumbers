// Exact interval search on q = 1 + 2*d*k for divisors of an input block.
#include <gmp.h>
#include <algorithm>
#include <chrono>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using U=unsigned long;
static_assert(sizeof(U)==8);
int main(int argc,char**argv){
 if(argc!=5)return 2;
 U d=std::stoul(argv[1]),lo=std::stoul(argv[2]),hi=std::stoul(argv[3]),sec=std::stoul(argv[4]);
 if(d<3||d>10000||d%2==0||lo<2||hi<lo||hi>1000000000000UL||sec==0||sec>7200)return 2;
 for(U p=2;p*p<=d;++p) if(d%p==0)return 2;
 std::string nstr; if(!(std::cin>>nstr))return 2;
 mpz_t n; mpz_init(n); if(mpz_set_str(n,nstr.c_str(),10)!=0||mpz_cmp_ui(n,1)<=0)return 2;
 auto deadline=std::chrono::steady_clock::now()+std::chrono::seconds(sec);
 U mod=2*d,k0=(lo-1+mod-1)/mod,k1=(hi-1)/mod;
 U H=1;while((H+1)*(H+1)<=hi)++H;
 std::vector<bool> comp(H+1);std::vector<U> primes,next;
 for(U p=2;p<=H;++p)if(!comp[p]){
  if(p*p<=H)for(U v=p*p;v<=H;v+=p)comp[v]=true;
  if(mod%p==0)continue;
  long last=0,cur=1,a=p,b=mod%p;
  while(b){long q=a/b, t=a-q*b;a=b;b=t;t=last-q*cur;last=cur;cur=t;}
  if(a!=1)return 3;
  long res=(-last)%static_cast<long>(p);U k=res<0?res+p:res;
  U bound=std::max(k0,(p*p-1+mod-1)/mod);
  if(k<bound)k+=((bound-k+p-1)/p)*p;
  primes.push_back(p);next.push_back(k);
 }
 constexpr U block=1<<20; std::vector<unsigned char> marks(block);U tested=0;
 for(U k=k0;k<=k1;k+=block){
  if(std::chrono::steady_clock::now()>=deadline){std::cout<<"TIMEOUT "<<k<<'\n';return 4;}
  U end=std::min(k1+1,k+block); std::fill(marks.begin(),marks.begin()+(end-k),0);
  for(U i=0;i<primes.size();++i){U j=next[i]; if(j>=end)continue;
   for(;j<end;j+=primes[i])marks[j-k]=1;
   next[i]=j;
  }
  for(U j=k;j<end;++j)if(!marks[j-k]){++tested;U q=1+mod*j;
   if(mpz_divisible_ui_p(n,q)){std::cout<<"FACTOR "<<q<<'\n';return 5;}
  }
 }
 std::cout<<"PASS "<<d<<' '<<lo<<' '<<hi<<' '<<k0<<' '<<k1<<' '<<tested<<'\n';mpz_clear(n);
}
