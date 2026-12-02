// Exact necessary source mass prescreen, exact sieve, then GMP Fermat.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
#include <gmpxx.h>
using U=std::uint64_t; using W=unsigned __int128;
int main(int argc,char**av){
 if(argc!=5)return 2;
 U a=std::stoull(av[1]),b=std::stoull(av[2]),P=std::stoull(av[3]),sec=std::stoull(av[4]);
 if(a<1||a>b||b>2000000000ull||b-a>20000000||P<1000||P>10000000||!sec)return 2;
 std::string ms,cs;std::cin>>ms>>cs;
 if(ms.empty()||ms.size()>1000||ms.find_first_not_of("0123456789")!=ms.npos||cs.empty()||cs.size()>29||cs.find_first_not_of("0123456789")!=cs.npos)return 2;
 const mpz_class M(ms);if(M<P+2||M%2!=0)return 2;
 W C=0;for(char c:cs)C=10*C+(c-'0');if(!C)return 2;
 const auto now=std::chrono::steady_clock::now();
 U l=a+(a%2==0),n=l<=b?(b-l)/2+1:0,off=l/2;
 std::vector<unsigned char> sieve(P+1),bad(n);
 U sq=1;while((sq+1)*(sq+1)<=b)++sq;if(P<sq)return 2;
 std::vector<U> primes;
 for(U p=2;p<=P;++p)if(!sieve[p]){
   for(U k=p*p;k<=P;k+=p)sieve[k]=1;
   if(p==2)continue;
   if(p<=sq)primes.push_back(p);
   U r=mpz_fdiv_ui(M.get_mpz_t(),p);if(!r)continue;
   U x=(2*r)%p,v=1,y=(1+p-r)%p;
   for(U e=p-2;e;e>>=1,x=x*x%p)if(e&1)v=v*x%p;
   for(U i=(v*y%p+p-off%p)%p;i<n;i+=p)bad[i]=1;
 }
 // For each unmarked t, strip all factors <= sqrt(b), storing its even completion.
 std::vector<std::uint32_t> rest(n);
 std::vector<U> square(n);
 std::vector<unsigned char> possible(n);
 for(U i=0;i<n;++i)if(!bad[i]&&(l+2*i)%19){rest[i]=l+2*i;square[i]=1;}
 for(U p:primes){
   U i=((p-1)/2+p-off%p)%p;
   for(;i<n;i+=p)if(rest[i]){
      U x=rest[i],d=1,e=0;
      do{x/=p;d*=p;++e;}while(x%p==0);
      rest[i]=x;square[i]*=d*(e%2?p:1);
   }
 }
 for(U i=0;i<n;++i)if(rest[i]){
   U t=l+2*i;W ts=W(t)*t, r=rest[i];
   if(r>1)square[i]*=U(r*r);
   // All downstream checks use C strictly greater than B/(XZR(M-1)^2).
   if(W(square[i])<=3*C/(2*ts))possible[i]=1;
   if(!possible[i]&&r>1&&(r*(r-2)+1)*W(square[i]/U(r*r))<=r*C/ts)possible[i]=1;
 }
 for(U p:primes){
   U i=((p-1)/2+p-off%p)%p;
   for(;i<n;i+=p)if(rest[i]&&!possible[i]){
      U t=l+2*i,x=t,d=1,e=0;
      do{x/=p;d*=p;++e;}while(x%p==0);
      if((W(d)*(p-2)+1)*(square[i]/(d*(e%2?p:1)))<=W(p)*C/(W(t)*t))possible[i]=1;
   }
 }
 const mpz_class two=2;mpz_class z,e,w;U total=0,div=0,price=0,F=0,S=0;
 for(U i=0;i<n;++i){
  if((i&0x7fff)==0&&std::chrono::steady_clock::now()-now>std::chrono::seconds(sec))return 3;
  U t=l+2*i;if(t%19==0)continue;
  ++total;if(bad[i]){++div;continue;}
  if(!possible[i]){++price;continue;}
  z=M*t-1;e=z-1;mpz_powm(w.get_mpz_t(),two.get_mpz_t(),e.get_mpz_t(),z.get_mpz_t());
  if(w==1){++S;std::cout<<t<<'\n';}else ++F;
 }
 std::cout<<"PASS "<<a<<" "<<b<<" "<<total<<" "<<div<<" "<<price<<" "<<F<<" "<<S<<'\n';
}
