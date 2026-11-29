// Sieve ONLY 3-supplying factors of Phi_857(3): t=1 mod 10284 and Phi_3(t) is F-free.
// Montgomery REDC certified by invariant T+m*n=0 mod 2^64, exact only n<2^62.
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <vector>
using U=std::uint64_t; using W=unsigned __int128;
static inline U red(W t,U n,U ni){U m=U(t)*ni;W v=t+W(m)*n;U x=U(v>>64);return x>=n?x-n:x;}
static inline bool divides(U n){U u=1;for(int j=0;j<6;++j)u*=2-n*u;const U ni=-u;
 U one=U((W(1)<<64)%n),p=one+one+one;if(p>=n)p-=n;if(p>=n)p-=n;
 U b=p;for(int i=8;i>=0;--i){b=red(W(b)*b,n,ni);if((857>>i)&1)b=red(W(b)*p,n,ni);}return b==one;}
U pw(U a,U b,U m){U v=1;for(;b;b>>=1){if(b&1)v=W(v)*a%m;a=W(a)*a%m;}return v;}
int main(int argc,char**argv){if(argc!=3)return 2;U first=std::stoull(argv[1]),last=std::stoull(argv[2]);constexpr U D=10284,S=1<<19,L=100000;
 if(first<1||first>last||last>((U(1)<<62)-2)/D)return 2;
 for(U n=3;n<5000;n+=2)if(divides(n)!=(pw(3,857,n)==1))return 3;
 std::vector<unsigned char> sieve(L+1,1),live(S);std::vector<U> primes,rs;for(U q=2;q<=L;++q)if(sieve[q]){for(U j=q*q;j<=L;j+=q)sieve[j]=0;if(D%q){primes.push_back(q);rs.push_back(q-pw(D,q-2,q));}}
 U count=0;for(U b=first;b<=last;b+=S){U n=std::min(S,last-b+1);std::fill_n(live.begin(),n,1);
 for(U k=0;k<primes.size();++k){U q=primes[k];U a=b+(rs[k]+q-b%q)%q;if(1+D*a==q)a+=q;for(;a<b+n;a+=q)live[a-b]=0;}
 for(U j=0;j<n;++j)if(live[j]){U t=1+D*(b+j);bool ok=true;for(U f:{7,13,19,31}){U a=t%f;if((a*a+a+1)%f==0){ok=false;break;}}if(!ok)continue;++count;if(divides(t)){std::cerr<<"possible t "<<t<<"\n";return 1;}}}
 std::cout<<"PASS-SUPPLIER "<<first<<" "<<last<<" "<<(1+D*last)<<" "<<count<<"\n";return 0;}
