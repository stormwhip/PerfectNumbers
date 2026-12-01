// Stream the exact two-list join; bucket the sorted second list by first modulus.
#include <algorithm>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using U=__uint128_t;
constexpr U LIM=(U(1)<<126)-1;
U in(){ std::string s; if(!(std::cin>>s))throw std::runtime_error("missing input"); U n=0; for(char c:s){if(c<'0'||c>'9'||n>(LIM-(c-'0'))/10)throw std::runtime_error("invalid input");n=n*10+(c-'0');}return n; }
void out(U n){if(n>=10)out(n/10);std::cout.put('0'+unsigned(n%10));}
struct Filter{ unsigned p; std::vector<bool> allowed; std::vector<unsigned> residues; };
int main(){try{
  const U M=in(),lo=in(),hi=in(),nx=in(),ny=in(),ns=in();
  if(lo>hi||hi>=M||nx>16000000||ny>16000000||ns==0||ns>100)return 2;
  std::vector<Filter> filters;
  for(size_t i=0;i<ns;++i){U p=in(),c=in();if(p<2||p>1000000||c>=p)return 3;
    Filter f{unsigned(p),std::vector<bool>(size_t(p)),{}};
    for(size_t j=0;j<c;++j){U r=in();if(r>=p||f.allowed[size_t(r)])return 3;f.allowed[size_t(r)]=true;f.residues.push_back(unsigned(r));}
    filters.push_back(std::move(f));}
  const auto &first=filters.front();if(first.p>5000)return 3;
  std::vector<U> ys;ys.reserve(size_t(ny));
  for(size_t i=0;i<ny;++i){U y=in();if(y>=M)return 4;ys.push_back(y);}
  std::sort(ys.begin(),ys.end());if(std::adjacent_find(ys.begin(),ys.end())!=ys.end())return 4;
  // Cache each residue once; division is no longer in the innermost rejection loop.
  std::vector<unsigned> ymod;ymod.reserve(ys.size());for(U y:ys)ymod.push_back(unsigned(y%first.p));
  U candidates=0,tested=0;
  for(size_t i=0;i<nx;++i){U x=in();if(x>=M)return 4;
    for(U w:{U(0),M}){if(hi+w<x)continue;
      auto a=std::lower_bound(ys.begin(),ys.end(),lo+w>x?lo+w-x:0);
      auto b=std::upper_bound(a,ys.end(),hi+w-x);candidates+=b-a;
      unsigned shift=unsigned((x+M-w)%first.p),p=first.p;
      unsigned drop=unsigned(M%p);shift=shift>=drop?shift-drop:shift+p-drop;
      for(size_t j=size_t(a-ys.begin()),end=size_t(b-ys.begin());j<end;++j){
        unsigned residue=shift+ymod[j];if(residue>=p)residue-=p;if(!first.allowed[residue])continue;
        U n=x+ys[j]-w;bool hit=true;
        for(size_t v=1;v<filters.size();++v){auto &f=filters[v];if(!f.allowed[unsigned(n%f.p)]){hit=false;break;}}
        if(hit){out(n);std::cout.put('\n');++tested;}
      }
    }
  }
  std::string trailing;if(std::cin>>trailing)return 5;
  std::cout<<"COMPLETE ";out(candidates);std::cout.put(' ');out(tested);std::cout.put('\n');return std::cout.good()?0:6;
}catch(const std::exception &e){std::cerr<<e.what()<<'\n';return 7;}}
