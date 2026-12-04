// Exact bounded scan of potential odd-valuation factors in one cyclotomic progression.
#include <gmpxx.h>
#include <algorithm>
#include <cassert>
#include <iostream>
using Z=mpz_class;
int main(){
  Z n; unsigned long step,bound;
  while(std::cin>>n>>step>>bound){
    assert(n>1 && (step==38 || step==14 || step==98) && bound>step && bound<=10000000001UL);
    unsigned long a=step+1, tested=0, divisors=0;
    for(;a<bound;a+=step){
      ++tested;
      if(!mpz_divisible_ui_p(n.get_mpz_t(),a))continue;
      ++divisors;
      Z q=n; unsigned val=0;
      while(mpz_divisible_ui_p(q.get_mpz_t(),a)){
        mpz_divexact_ui(q.get_mpz_t(),q.get_mpz_t(),a); ++val;
      }
      if(val%2)break;
    }
    std::cout<<step<<' '<<tested<<' '<<divisors<<' '<<std::min(a,bound)<<'\n';
  }
  assert(std::cin.eof());
}
