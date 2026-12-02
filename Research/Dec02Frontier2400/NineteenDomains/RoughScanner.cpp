// Exact progression trial division to a specified bound; no probable primality.
// Build: g++ -O3 -std=c++17 q12_rough.cpp -o q12_rough
// Usage: echo <positive decimal value> | ./q12_rough <R> <modulus> <seconds>
// The trusted Python verifier first proves all possible prime factors in scope
// have the form 1+modulus*k (and separately excludes the exceptional primes).
#include <algorithm>
#include <array>
#include <charconv>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using u64=uint64_t;
using u128=unsigned __int128;
int main(int argc,char **argv) {
  if(argc!=6)return 2;
  u64 R=std::stoull(argv[1]), M=std::stoull(argv[2]), sec=std::stoull(argv[3]);
  u64 order=std::stoull(argv[4]), k0=std::stoull(argv[5]);
  if(R<3 || R>(1ull<<41) || M<2 || !sec || !order || !k0)return 2;
  std::string s,zstr; std::cin>>s>>zstr;
  if(s.empty() || s.size()>10000 || s.find_first_not_of("0123456789")!=s.npos || zstr.empty() || zstr.size()>1000 || zstr.find_first_not_of("0123456789")!=zstr.npos)return 2;
  // Proven exact 10^9-limb Horner reduction (used only for rare
  // candidates passing the independent modular-order test).
  std::vector<u64> words;
  for(size_t i=0;i<s.size();) {
    size_t k=i?9:(s.size()-1)%9+1;
    u64 v=0;
    for(size_t j=0;j<k;++j)v=10*v+s[i++]-'0';
    words.push_back(v);
  }
  std::vector<u64> base;
  for(size_t i=0;i<zstr.size();) {
    size_t k=i?9:(zstr.size()-1)%9+1; u64 v=0;
    for(size_t j=0;j<k;++j)v=10*v+zstr[i++]-'0';
    base.push_back(v);
  }
  auto start=std::chrono::steady_clock::now();
  u64 K=(R-1)/M;
  for(u64 k=k0;k<=K;++k) {
    if((k&0xfffff)==0 && std::chrono::steady_clock::now()-start>std::chrono::seconds(sec)) {
      std::cerr<<"timeout after "<<k-1<<" candidates\n";return 3;
    }
    u64 p=1+M*k,r=0;
    auto reduce=[&](const std::vector<u64> &v) {
      u64 rem=0;
      if(p<=18446744073ull) for(u64 z:v) rem=(rem*1000000000ull+z)%p;
      else for(u64 z:v) rem=(u128(rem)*1000000000ull+z)%p;
      return rem;
    };
    // A divisor of Phi_order(base) divides base^order−1. This exact
    // filter also holds for composite progression terms.
    u64 b=reduce(base),v=1;
    if(p<=4294967296ull) {
      for(u64 e=order;e;e>>=1,b=(b*b)%p)if(e&1)v=(v*b)%p;
    } else {
      for(u64 e=order;e;e>>=1,b=(u128(b)*b)%p)if(e&1)v=(u128(v)*b)%p;
    }
    if(v!=1)continue;
    r=reduce(words);
    if(!r){std::cout<<"DIVISOR "<<p<<" "<<k<<"\n";return 4;}
  }
  std::cout<<"PASS "<<R<<" "<<M<<" "<<k0<<" "<<K<<"\n";
}
