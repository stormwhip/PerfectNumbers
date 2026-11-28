#include <zlib.h>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <algorithm>
#include <iostream>
#include <fstream>
#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>

struct IdxEntry { uint64_t h1, h2, offset; uint32_t len; };

static inline void hash128(const char* s, size_t n, uint64_t& h1, uint64_t& h2) {
    uint64_t a = 14695981039346656037ULL;
    uint64_t b = 1099511628211ULL ^ 0x9e3779b97f4a7c15ULL;
    for (size_t i = 0; i < n; ++i) {
        uint8_t c = (uint8_t)s[i];
        a ^= c; a *= 1099511628211ULL;
        b ^= c; b *= 0xbf58476d1ce4e5b9ULL; b ^= (b >> 31);
    }
    h1 = a; h2 = b;
}

int main(int argc, char** argv) {
    std::string dir = argc > 1 ? argv[1] : "/home/storm/opn/";
    int fd_idx = open((dir + "facts.idx").c_str(), O_RDONLY);
    int fd_dat = open((dir + "facts.dat").c_str(), O_RDONLY);
    if (fd_idx < 0 || fd_dat < 0) { std::cerr << "open failed\n"; return 1; }
    struct stat st;
    if (fstat(fd_idx, &st) < 0) return 1;
    size_t idxsize = st.st_size;
    const IdxEntry* idx = (const IdxEntry*)mmap(nullptr, idxsize, PROT_READ, MAP_PRIVATE, fd_idx, 0);
    if (fstat(fd_dat, &st) < 0) return 1;
    size_t datsize = st.st_size;
    const char* dat = (const char*)mmap(nullptr, datsize, PROT_READ, MAP_PRIVATE, fd_dat, 0);
    if (idx == MAP_FAILED || dat == MAP_FAILED) { std::cerr << "mmap failed\n"; return 1; }
    size_t cnt = idxsize / sizeof(IdxEntry);
    std::string line;
    while (std::getline(std::cin, line)) {
        while (!line.empty() && (line.back() == '\r' || line.back() == ' ')) line.pop_back();
        if (line.empty()) continue;
        uint64_t h1, h2;
        hash128(line.data(), line.size(), h1, h2);
        size_t lo = 0, hi = cnt;
        while (lo < hi) {
            size_t mid = (lo + hi) / 2;
            const IdxEntry& e = idx[mid];
            if (e.h1 < h1 || (e.h1 == h1 && e.h2 < h2)) lo = mid + 1;
            else hi = mid;
        }
        std::cout << line << " =>";
        bool any = false;
        while (lo < cnt && idx[lo].h1 == h1 && idx[lo].h2 == h2) {
            const char* s = dat + idx[lo].offset;
            const char* end = s + idx[lo].len;
            while (s < end) {
                while (s < end && *s == ' ') ++s;
                const char* t = s;
                while (t < end && *t != ' ') ++t;
                if (t > s) { std::cout << ' ' << std::string(s, t - s); any = true; }
                s = t;
            }
            ++lo;
        }
        if (!any) std::cout << " MISS";
        std::cout << "\n" << std::flush;
    }
    return 0;
}
