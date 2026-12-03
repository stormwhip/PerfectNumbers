// Independent finite c7 join. Python supplies Garner digits (NOT the producer's weighted CRT).
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using U=uint64_t; using Wide=__uint128_t;
struct Layer { U p, head, inv; std::vector<U> digits; };
template<class F> void walk(const std::vector<Layer>& layers,size_t level,U x,F& leaf){
 if(level==layers.size()){leaf(x);return;}
 const auto& l=layers[level]; const U base=x%l.p;
 for(auto r:l.digits){const U k=((r+l.p-base)*l.inv)%l.p;walk(layers,level+1,x+l.head*k,leaf);}
}
int main(){ U a,b,inverse,lowQ,lowR,highQ,highR;std::cin>>a>>b>>inverse>>lowQ>>lowR>>highQ>>highR;
 assert(a&&b&&a<(1ULL<<62)&&b<(1ULL<<62)&&Wide(a)*inverse%b==1&&lowR<a&&highR<a&&highQ<b);
 std::vector<Layer> layers[3]; U n[3]={1,1,1};
 for(int g=0;g<3;++g){size_t count;std::cin>>count;U head=1; for(size_t i=0;i<count;++i){Layer l{};size_t d;std::cin>>l.p>>l.inv>>d;l.head=head;assert(d&&d<l.p&&l.p<1000000);l.digits.resize(d);for(auto& r:l.digits){std::cin>>r;assert(r<l.p);}assert(std::is_sorted(l.digits.begin(),l.digits.end())&&std::adjacent_find(l.digits.begin(),l.digits.end())==l.digits.end()); if(g<2){assert((head%l.p)*l.inv%l.p==1);head*=l.p;n[g]*=d;}layers[g].push_back(l);}if(g<2)assert(head==(g?b:a));}
 assert(std::cin && n[0]<=100000000 && n[1]+65538+4096<=20000000);
 std::vector<U> table;table.reserve(n[1]);auto resident=[&](U y){table.push_back(U(Wide(y)*inverse%b));};walk(layers[1],0,0,resident);
 std::sort(table.begin(),table.end());assert(table.size()==n[1]&&std::adjacent_find(table.begin(),table.end())==table.end());
 unsigned shift=0;while((b>>shift)>=65536)++shift;U bins=(b>>shift)+1;
 std::vector<unsigned> index(bins+1);for(U i=0;i<=bins;++i)index[i]=unsigned(std::lower_bound(table.begin(),table.end(),i<<shift)-table.begin());
 U primary=0,secondary=0,visits=0;auto streamed=[&](U x){++visits;U k0=lowQ+(x<lowR);if(!highQ&&x>highR)return;U k1=highQ-(x>highR);if(k1<k0)return;
 const U s=U(Wide(x)*inverse%b);auto inspect=[&](U lo,U hi){auto bound=[&](U v){U i=v>>shift;return std::lower_bound(table.begin()+index[i],table.begin()+index[i+1],v);};auto start=bound(lo),stop=hi==b-1?table.end():bound(hi+1);primary+=stop-start;assert(primary<=100000000);
 for(auto it=start;it!=stop;++it){U k=(*it+b-s)%b;assert(k0<=k&&k<=k1);Wide z=Wide(a)*k+x;bool pass=true;for(const auto& l:layers[2])if(!std::binary_search(l.digits.begin(),l.digits.end(),U(z%l.p))){pass=false;break;}if(pass){++secondary;std::cout<<"N "<<k<<' '<<x<<'\n';}}};
 U lo=(k0+s)%b,hi=(k1+s)%b;if(lo<=hi)inspect(lo,hi);else{inspect(lo,b-1);inspect(0,hi);}};
 walk(layers[0],0,0,streamed);assert(visits==n[0]);std::cout<<"END "<<primary<<' '<<secondary<<' '<<visits<<' '<<table.size()<<'\n';
}
