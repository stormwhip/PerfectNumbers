// Exact refinement of GridPrefilter31.cpp for 1 <= k <= kmax <= 16000000.
// Build: c++ -std=c++20 -O2 -Wall -Wextra -Werror GridSieveWide.cpp -lgmp -o GridSieveWide
#include <charconv>
#include <cstdint>
#include <gmp.h>
#include <iostream>
#include <string_view>
#include <vector>

namespace {
using U32 = std::uint32_t;
using I64 = std::int64_t;

U32 inverse(U32 a, U32 p) {
    I64 x = 0, y = 1, r = p, s = a;
    while (s) {
        const I64 q = r / s, t = r - q*s, z = x - q*y;
        r = s; s = t; x = y; y = z;
    }
    return r == 1 ? static_cast<U32>((x % p + p) % p) : 0;
}

template <class Integral>
bool natural(const std::string_view s, Integral& n) {
    const auto res = std::from_chars(s.data(), s.data()+s.size(), n);
    return res.ec == std::errc{} && res.ptr == s.data()+s.size();
}

struct Integers {
    mpz_t m, q, e, fermat, two;
    Integers() { mpz_inits(m,q,e,fermat,two,nullptr); }
    ~Integers() { mpz_clears(m,q,e,fermat,two,nullptr); }
};
}

int main(int argc, char** argv) {
    if (argc != 3 && argc != 4) return 2;
    unsigned long n;
    U32 limit = 1000000;
    if (!natural(argv[2], n) || n == 0 || n > 16000000 ||
        (argc == 4 && (!natural(argv[3], limit) || limit < 3 || limit > 1000000))) return 2;
    Integers z;
    if (mpz_set_str(z.m, argv[1], 10)) return 2;
    mpz_mul_ui(z.m,z.m,2);
    // All candidates strictly exceed every screening prime, even at k=1.
    if (mpz_cmp_ui(z.m,static_cast<unsigned long>(limit)+1) <= 0) return 2;
    mpz_set_ui(z.two,2);
    std::vector<unsigned char> composite(limit+1), removed((n+1)/2);
    auto mark = [&](U32 p, U32 k) {
        if (k%2 == 0) k += p;
        for (std::size_t i=(k-1)/2; i<removed.size(); i+=p) removed[i]=1;
    };
    for (auto p : {7u,11u,19u,31u,3229u}) mark(p,0);
    for (U32 p=3; p<=limit; p+=2) {
        if (composite[p]) continue;
        if (p<=limit/p) {
            for (U32 i=p*p; i<=limit; i+=2*p) composite[i]=1;
        }
        const auto a=static_cast<U32>(mpz_fdiv_ui(z.m,p));
        if (a==0) continue;
        const auto k=inverse(a,p);
        if (!k || (static_cast<std::uint64_t>(a)*k)%p!=1) return 3;
        mark(p,k);
    }
    std::size_t n_pre=0, n_post=0;
    for (std::size_t i=0; i<removed.size(); ++i) {
        if (removed[i]) continue;
        ++n_pre;
        const unsigned long k=2*i+1;
        mpz_mul_ui(z.q,z.m,k);
        mpz_sub_ui(z.q,z.q,1);
        mpz_sub_ui(z.e,z.q,1);
        mpz_powm(z.fermat,z.two,z.e,z.q);
        if (mpz_cmp_ui(z.fermat,1)==0) { ++n_post; std::cout << k << '\n'; }
    }
    std::cerr << n_pre << ' ' << n_post << '\n';
    std::cout << "COMPLETE " << n << '\n';
    return std::cout.good() ? 0 : 4;
}
