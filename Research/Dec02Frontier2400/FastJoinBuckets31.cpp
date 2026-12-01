// Exact CRT join with a separately indexed first additional modulus.
#include <algorithm>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using U=__uint128_t;
constexpr U LIM=(U(1)<<126)-1;
U in(){std::string s;if(!(std::cin>>s))throw std::runtime_error("missing input");U n=0;for(char c:s){if(c<'0'||c>'9'||n>(LIM-(c-'0'))/10)throw std::runtime_error("invalid input");n=n*10+(c-'0');}return n;}
void out(U n){if(n>=10)out(n/10);std::cout.put('0'+unsigned(n%10));}
struct Filter{unsigned p;std::vector<bool> allowed;std::vector<unsigned> classes;};
int main(){try{
 const U M=in(),lo=in(),hi=in(),nx=in(),ny=in(),ns=in();if(lo>hi||hi>=M||nx>16000000||ny>16000000||ns==0||ns>100)return 2;
 std::vector<Filter> fs;
 for(size_t j=0;j<ns;++j){U p=in(),c=in();if(p<2||p>1000000||c>=p)return 3;Filter f{unsigned(p),std::vector<bool>(size_t(p)),{}};
   for(size_t i=0;i<c;++i){U r=in();if(r>=p||f.allowed[size_t(r)])return 3;f.allowed[size_t(r)]=true;f.classes.push_back(unsigned(r));}fs.push_back(std::move(f));}
 const auto &f=fs.front();if(f.p>20000)return 3;
 std::vector<U> ys;ys.reserve(size_t(ny));for(size_t i=0;i<ny;++i){U y=in();if(y>=M)return 4;ys.push_back(y);}
 std::sort(ys.begin(),ys.end());if(std::adjacent_find(ys.begin(),ys.end())!=ys.end())return 4;
 std::vector<std::vector<U>> bucket(f.p);for(U y:ys)bucket[unsigned(y%f.p)].push_back(y);
 U candidates=0,tested=0;
 for(size_t i=0;i<nx;++i){U x=in();if(x>=M)return 4;
  for(U w:{U(0),M}){if(hi+w<x)continue;U a=lo+w>x?lo+w-x:0,b=hi+w-x;
    auto low=std::lower_bound(ys.begin(),ys.end(),a),high=std::upper_bound(low,ys.end(),b);candidates+=high-low;if(low==high)continue;
    unsigned offset=unsigned(x%f.p)+f.p-unsigned(w%f.p);if(offset>=f.p)offset-=f.p;
    for(unsigned r:f.classes){unsigned k=r+f.p-offset;if(k>=f.p)k-=f.p;auto &v=bucket[k];
      auto first=std::lower_bound(v.begin(),v.end(),a),end=std::upper_bound(first,v.end(),b);
      for(;first!=end;++first){U n=x+*first-w;bool ok=true;for(size_t j=1;j<fs.size();++j){auto &g=fs[j];if(!g.allowed[unsigned(n%g.p)]){ok=false;break;}}if(ok){++tested;out(n);std::cout.put('\n');}}
    }
  }
 }
 std::string extra;if(std::cin>>extra)return 5;std::cout<<"COMPLETE ";out(candidates);std::cout.put(' ');out(tested);std::cout.put('\n');return std::cout.good()?0:6;
}catch(const std::exception &e){std::cerr<<e.what()<<'\n';return 7;}}
