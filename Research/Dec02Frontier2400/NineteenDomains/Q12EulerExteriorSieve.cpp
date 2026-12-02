// Exhaust exact admissible odd t with composite witnesses or surviving Fermat.
#include <chrono>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
#include <gmpxx.h>
using u64=std::uint64_t;
int main(int argc,char**argv){
 if(argc!=5)return 2;
 const u64 a=std::stoull(argv[1]),b=std::stoull(argv[2]),P=std::stoull(argv[3]),sec=std::stoull(argv[4]);
 if(a<1||a>b||b>100000000||P<100||P>10000000||!sec)return 2;
 std::string in;std::cin>>in;
 if(in.empty()||in.size()>1000||in.find_first_not_of("0123456789")!=in.npos)return 2;
 const mpz_class M(in);if(M<P+2||M%2!=0)return 2;
 const u64 lo=a+(a%2==0),n=lo<=b?(b-lo)/2+1:0,off=lo/2;
 const auto start=std::chrono::steady_clock::now();
 std::vector<unsigned char> sieve(P+1),bad(n);
 for(u64 p=2;p<=P;++p)if(!sieve[p]){
  for(u64 k=p*p;k<=P;k+=p)sieve[k]=1;
  u64 r=mpz_fdiv_ui(M.get_mpz_t(),p);if(!r)continue;
  u64 x=(2*r)%p,v=1,y=(1+p-r)%p;
  for(u64 e=p-2;e;e>>=1,x=x*x%p)if(e&1)v=v*x%p;
  for(u64 i=(v*y%p+p-off%p)%p;i<n;i+=p)bad[i]=1;
 }
 const mpz_class two=2;mpz_class z,e,w;u64 total=0,fermat=0,left=0;
 for(u64 i=0;i<n;++i){
  if((i&0x7fff)==0&&std::chrono::steady_clock::now()-start>std::chrono::seconds(sec))return 3;
  const u64 t=lo+2*i;if(t%19==0)continue;
  ++total;if(bad[i])continue;
  ++fermat;z=M*t-1;e=z-1;mpz_powm(w.get_mpz_t(),two.get_mpz_t(),e.get_mpz_t(),z.get_mpz_t());
  if(w==1){++left;std::cout<<t<<'\n';}
 }
 std::cout<<"PASS "<<a<<" "<<b<<" "<<total<<" "<<fermat<<" "<<left<<'\n';
}
