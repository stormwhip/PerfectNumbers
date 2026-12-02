// Stream an exact interval join of two canonical, weighted CRT lists.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using U = __uint128_t;
constexpr U LIM = (U(1)<<126)-1;
U input(){ std::string s; if(!(std::cin>>s))throw std::runtime_error("missing input"); U n=0; for(char c:s){ if(c<'0'||c>'9'||n>(LIM-(c-'0'))/10)throw std::runtime_error("invalid or oversized integer");n=n*10+(c-'0'); }return n; }
void output(U n){ if(n>=10)output(n/10); std::cout.put('0'+unsigned(n%10)); }
int main(){
  try {
    const U M=input(),lo=input(),hi=input(),nx=input(),ny=input(),ns=input();
    if(lo>hi||hi>=M||nx>16000000||ny>16000000||ns>100) return 2;
    struct S{ unsigned p;std::vector<bool> ok; };std::vector<S> filters;
    for(size_t i=0;i<ns;++i){
      U pp=input(), count=input();if(pp<2||pp>1000000||count>=pp)return 3;
      unsigned p=unsigned(pp);S t{p,std::vector<bool>(p)};
      for(size_t j=0;j<count;++j){U k=input();if(k>=p||t.ok[size_t(k)])return 3;t.ok[size_t(k)]=true;}
      filters.push_back(std::move(t));
    }
    std::vector<U> ys; ys.reserve(size_t(ny));
    for(size_t j=0;j<ny;++j){U y=input();if(y>=M)return 4;ys.push_back(y);}
    std::sort(ys.begin(),ys.end());if(std::adjacent_find(ys.begin(),ys.end())!=ys.end())return 4;
    U candidates=0,tested=0;
    for(size_t j=0;j<nx;++j){
      const U x=input();if(x>=M)return 4;
      for(U wrap:{U(0),M}){
        if(hi+wrap<x) continue;
        auto a=std::lower_bound(ys.begin(),ys.end(),lo+wrap>x?lo+wrap-x:0);
        auto b=std::upper_bound(a,ys.end(),hi+wrap-x);
        candidates+=b-a;
        for(;a!=b;++a){
          const U n=x+*a-wrap; bool ok=true;
          for(const auto& filt:filters){ if(!filt.ok[unsigned(n%filt.p)]){ok=false;break;} }
          if(ok){ output(n);std::cout.put('\n');++tested; }
        }
      }
    }
    std::string extra;if(std::cin>>extra)return 5;
    std::cout<<"COMPLETE "; output(candidates); std::cout<<' '; output(tested); std::cout<<'\n';
    return std::cout.good()?0:6;
  } catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 7;}
}
