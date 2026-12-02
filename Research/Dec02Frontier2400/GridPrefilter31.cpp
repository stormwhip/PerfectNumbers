// Exact segmented necessary tests for q=2*m*k-1 in the Euler window.
#include <gmp.h>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <numeric>
#include <vector>

int main(int argc,char** argv) {
    if(argc!=3) return 2;
    mpz_t m,b,q,e,z;
    mpz_inits(m,b,q,e,z,nullptr);
    if(mpz_set_str(m,argv[1],10)!=0 || mpz_sgn(m)<=0 || mpz_set_str(b,argv[2],10)!=0 || !mpz_fits_ulong_p(b)) return 2;
    const unsigned long maximum=mpz_get_ui(b);
    if(maximum<1 || maximum>std::numeric_limits<unsigned long>::max()/2-1) return 2;
    mpz_mul_ui(m,m,2);
    if(mpz_cmp_ui(m,1000)<=0) return 2;
    std::vector<unsigned> small, ineligible;
    for(unsigned p=3;p<1000;p+=2) {
        bool prime=true;
        for(unsigned r:small) {
            if(r*r>p) break;
            if(p%r==0){prime=false;break;}
        }
        if(prime) small.push_back(p);
    }
    auto add=[&](unsigned p,unsigned k) {
        if(k%2==0)k+=p;
        ineligible.push_back(p);ineligible.push_back((k-1)/2);
    };
    for(auto p: {7u,11u,19u,31u,3229u}) add(p,0);
    for(unsigned p:small) {
        unsigned rem=mpz_fdiv_ui(m,p);
        if(!rem) continue;
        unsigned k=1;
        while(rem*k%p!=1) ++k;
        add(p,k);
    }
    constexpr size_t block=1u<<17;
    std::vector<uint8_t> removed(block);
    const unsigned long n=(maximum+1)/2;
    mpz_set_ui(b,2);
    for(unsigned long lo=0; lo<n; lo+=block) {
        const auto length=static_cast<size_t>(std::min<unsigned long>(block,n-lo));
        std::fill(removed.begin(),removed.begin()+length,0);
        for(size_t i=0;i<ineligible.size();i+=2) {
            unsigned p=ineligible[i],r=ineligible[i+1];
            for(size_t j=(r+p-lo%p)%p;j<length;j+=p) removed[j]=1;
        }
        for(size_t j=0;j<length;++j) {
            if(removed[j]) continue;
            const unsigned long k=2*(lo+j)+1;
            mpz_mul_ui(q,m,k);mpz_sub_ui(q,q,1);mpz_sub_ui(e,q,1);
            mpz_powm(z,b,e,q);
            if(mpz_cmp_ui(z,1)==0) std::cout<<k<<'\n';
        }
    }
    mpz_clears(m,b,q,e,z,nullptr);
    if(!std::cout.good()) return 3;
    std::cout<<"COMPLETE "<<maximum<<'\n';
    return std::cout.good()?0:3;
}
