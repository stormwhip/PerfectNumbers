// Exact two-residue indexed CRT join: primary counts and output multiplicity are preserved.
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
 const U M=in(),lo=in(),hi=in(),nx=in(),ny=in(),ns=in();if(lo>hi||hi>=M||nx>16000000||ny>16000000||ns<2||ns>100)return 2;
 std::vector<Filter> fs;
 for(size_t j=0;j<ns;++j){U p=in(),c=in();if(p<2||p>1000000||c>=p)return 3;Filter f{unsigned(p),std::vector<bool>(size_t(p)),{}};
   for(size_t i=0;i<c;++i){U r=in();if(r>=p||f.allowed[size_t(r)])return 3;f.allowed[size_t(r)]=true;f.classes.push_back(unsigned(r));}fs.push_back(std::move(f));}
 const auto &f=fs[0], &g=fs[1];if(f.p>2000||g.p>2000||size_t(f.p)*g.p>3500000)return 3;
 // Store second residues beside the first bucket, lowering divisions per pair;
 // estimate versus a sparse two-level join, whose queries grow as |F1|*|F2|.
 std::vector<U> ys;ys.reserve(size_t(ny));for(size_t i=0;i<ny;++i){U y=in();if(y>=M)return 4;ys.push_back(y);}
 std::sort(ys.begin(),ys.end());if(std::adjacent_find(ys.begin(),ys.end())!=ys.end())return 4;
 std::vector<std::vector<U>> bucket(f.p);std::vector<std::vector<unsigned>> sec(f.p);
 for(U y:ys){unsigned k=unsigned(y%f.p);bucket[k].push_back(y);sec[k].push_back(unsigned(y%g.p));}
 U candidates=0,tested=0;
 for(size_t i=0;i<nx;++i){U x=in();if(x>=M)return 4;
  unsigned f0=unsigned(x%f.p),g0=unsigned(x%g.p);
  for(U w:{U(0),M}){if(hi+w<x)continue;U a=lo+w>x?lo+w-x:0,b=hi+w-x;
    auto low=std::lower_bound(ys.begin(),ys.end(),a),high=std::upper_bound(low,ys.end(),b);candidates+=high-low;if(low==high)continue;
    unsigned off=f0+f.p-unsigned(w%f.p);if(off>=f.p)off-=f.p;
    unsigned off2=g0+g.p-unsigned(w%g.p);if(off2>=g.p)off2-=g.p;
    for(unsigned r:f.classes){unsigned k=r+f.p-off;if(k>=f.p)k-=f.p;auto &v=bucket[k];auto &s=sec[k];
      auto first=std::lower_bound(v.begin(),v.end(),a),end=std::upper_bound(first,v.end(),b);
      auto ii=size_t(first-v.begin()),last=size_t(end-v.begin());
      for(;ii<last;++ii){unsigned t=off2+s[ii];if(t>=g.p)t-=g.p;if(!g.allowed[t])continue;
        U n=x+v[ii]-w;bool ok=true;for(size_t j=2;j<fs.size();++j){auto &z=fs[j];if(!z.allowed[unsigned(n%z.p)]){ok=false;break;}}if(ok){++tested;out(n);std::cout.put('\n');}}
    }
  }
 }
 std::string extra;if(std::cin>>extra)return 5;std::cout<<"COMPLETE ";out(candidates);std::cout.put(' ');out(tested);std::cout<<'\n';return std::cout.good()?0:6;
}catch(const std::exception &e){std::cerr<<e.what()<<'\n';return 7;}}
