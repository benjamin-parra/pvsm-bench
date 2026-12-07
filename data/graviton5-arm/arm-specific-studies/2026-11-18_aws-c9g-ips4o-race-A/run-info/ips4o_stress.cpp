// ips4o_stress.cpp: sort the same data again and again with ips4o::parallel::sort and check every output independently of the harness.
// A wrong output is described: first unsorted index, number of unsorted neighbours and whether the multiset of keys is preserved.
//   ips4o_stress <u32|u64> <uniform|normal> <n> <threads> <iterations> <seed>
// Build (same IPS4o commit as the harness, 08a5b92):  g++ -std=c++20 -O3 -fopenmp -D_REENTRANT -I<ips4o>/include ips4o_stress.cpp -ltbb
#include <ips4o.hpp>
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <string>
#include <vector>

static inline std::uint64_t mix(std::uint64_t x) { x += 0x9e3779b97f4a7c15ull; x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ull; x = (x ^ (x >> 27)) * 0x94d049bb133111ebull; return x ^ (x >> 31); }

template <class T>
static int run(const std::string& dist, std::size_t n, int threads, int iters, std::uint64_t seed) {
    std::vector<T> base(n), work(n);
    std::mt19937_64 g(seed);
    if (dist == "uniform") { for (auto& x : base) x = static_cast<T>(g()); }
    else {
        const double mid = (double)std::numeric_limits<T>::max() / 2, sd = mid / 4;
        std::normal_distribution<double> d(mid, sd);
        for (auto& x : base) { double v = d(g); if (v < 0) v = 0; if (v > (double)std::numeric_limits<T>::max()) v = (double)std::numeric_limits<T>::max(); x = static_cast<T>(v); }
    }
    std::uint64_t sum = 0, xr = 0; for (T x : base) { std::uint64_t h = mix((std::uint64_t)x); sum += h; xr ^= h; }
    int bad = 0;
    for (int it = 0; it < iters; ++it) {
        std::memcpy(work.data(), base.data(), n * sizeof(T));
        ips4o::parallel::sort(work.begin(), work.end(), std::less<>{}, threads);
        std::size_t first = n, unsorted = 0;
        for (std::size_t i = 1; i < n; ++i) if (work[i - 1] > work[i]) { if (first == n) first = i; ++unsorted; }
        std::uint64_t s2 = 0, x2 = 0; for (T x : work) { std::uint64_t h = mix((std::uint64_t)x); s2 += h; x2 ^= h; }
        const bool perm = (s2 == sum && x2 == xr);
        if (unsorted || !perm) {
            ++bad;
            std::printf("WRONG it=%d first_unsorted=%zu (%.3f of n) unsorted_pairs=%zu multiset_preserved=%d\n", it, first, first == n ? 1.0 : (double)first / n, unsorted, (int)perm);
            std::fflush(stdout);
        }
    }
    std::printf("RESUMEN n=%zu T=%d dist=%s iterations=%d wrong=%d\n", n, threads, dist.c_str(), iters, bad);
    return bad ? 1 : 0;
}

int main(int argc, char** argv) {
    if (argc < 7) { std::fprintf(stderr, "usage: %s <u32|u64> <uniform|normal> <n> <threads> <iterations> <seed>\n", argv[0]); return 2; }
    const std::string type = argv[1], dist = argv[2];
    const std::size_t n = std::strtoull(argv[3], nullptr, 10);
    const int threads = std::atoi(argv[4]), iters = std::atoi(argv[5]);
    const std::uint64_t seed = std::strtoull(argv[6], nullptr, 10);
    return type == "u32" ? run<std::uint32_t>(dist, n, threads, iters, seed) : run<std::uint64_t>(dist, n, threads, iters, seed);
}
