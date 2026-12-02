// Exact only: eliminate an exterior Euler candidate by small factor or Fermat base 2.
// Print all survivors, without asserting primality. Uses GMP integer arithmetic.
#include <chrono>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
#include <gmpxx.h>
using u64=std::uint64_t;
int main(int argc,char **argv){
 if(argc!=6)return 2;
 u64 first=std::stoull(argv[1]),last=std::stoull(argv[2]),r=std::stoull(argv[3]);
 u64 exact_limit=std::stoull(argv[4]),seconds=std::stoull(argv[5]);
 if(!first||first>last||r<1||r>13||r%2==0||last>1000000000||exact_limit<1000||exact_limit>10000000||!seconds)return 2;
 std::string s;std::cin>>s;
 if(s.empty()||s.find_first_not_of("0123456789")!=s.npos||s.size()>1000)return 2;
 mpz_class M(s); if(M<=exact_limit||M%7==0)return 2;
 if((M*r)%7!=2)return 2;
 auto start=std::chrono::steady_clock::now();
 std::vector<unsigned char> sieve(exact_limit+1),bits;
 std::vector<std::pair<u64,u64>> residues;
 for(u64 p=2;p<=exact_limit;++p)if(!sieve[p]){
   for(u64 j=p*p;j<=exact_limit;j+=p)sieve[j]=1;
   if(p==2||p==7)continue;
   u64 a=mpz_fdiv_ui(M.get_mpz_t(),p);
   if(!a)continue;
   u64 d=(a*(14%p))%p;
   u64 b=(1+p-(a*(r%p))%p)%p;
   // Fermat inverse computed only after deterministic Eratosthenes seed.
   u64 t=1;for(u64 e=p-2;e;e>>=1,d=d*d%p)if(e&1)t=t*d%p;
   residues.emplace_back(p,t*b%p);
 }
 u64 lo=first+(r+14-first%14)%14;
 if(lo>last){std::cout<<"PASS "<<first<<" "<<last<<" 0 0 0\n";return 0;}
 u64 count=(last-lo)/14+1,k0=(lo-r)/14,k1=k0+count;
 if(count>100000000)return 2;
 bits.resize(count);
 for(auto [p,y]:residues){u64 x=k0+(y+p-k0%p)%p;for(;x<k1;x+=p)bits[x-k0]=1;}
 const mpz_class two=2;mpz_class N,e,z;u64 eligible=0,fermat=0,remain=0;
 for(u64 i=0;i<count;++i){
  if((i&0x7fff)==0 && std::chrono::steady_clock::now()-start>std::chrono::seconds(seconds))return 3;
  const u64 mul=lo+14*i;
  if(mul%19==0)continue;
  ++eligible;
  if(bits[i])continue;
  N=M*mul-1;e=N-1;mpz_powm(z.get_mpz_t(),two.get_mpz_t(),e.get_mpz_t(),N.get_mpz_t());++fermat;
  if(z==1){std::cout<<mul<<'\n';++remain;}
 }
 std::cout<<"PASS "<<first<<" "<<last<<" "<<eligible<<" "<<fermat<<" "<<remain<<"\n";
}
