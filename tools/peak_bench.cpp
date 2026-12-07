// peak_bench.cpp — measured peak of SIMD compare-exchange throughput (the "peak FLOPs" of the sorting roofline).
// One compare-exchange of two vectors = vpmin + vpmax = one comparison per lane. 16 independent register pairs hide the latency, so the
// loop is throughput-bound. Reports G comparisons/s for 1 thread and for T threads (each pinned by the caller with OMP_PROC_BIND).
//   peak_bench <threads> <seconds>      ->  csv: type,isa,threads,gcomp_per_s
#include <immintrin.h>
#include <omp.h>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <chrono>
#include <vector>
#if defined(__AVX512F__)
using V32 = __m512i; constexpr int L32 = 16, L64 = 8; const char* ISA = "avx512";
#define VCON "+v"
static inline V32 mn32(V32 a, V32 b) { return _mm512_min_epu32(a, b); } static inline V32 mx32(V32 a, V32 b) { return _mm512_max_epu32(a, b); }
static inline V32 mn64(V32 a, V32 b) { return _mm512_min_epu64(a, b); } static inline V32 mx64(V32 a, V32 b) { return _mm512_max_epu64(a, b); }
static inline V32 mk(uint64_t s) { return _mm512_set1_epi64((long long)s); }
#else
using V32 = __m256i; constexpr int L32 = 8, L64 = 4; const char* ISA = "avx2";
#define VCON "+x"
static inline V32 mn32(V32 a, V32 b) { return _mm256_min_epu32(a, b); } static inline V32 mx32(V32 a, V32 b) { return _mm256_max_epu32(a, b); }
static inline V32 mn64(V32 a, V32 b) { return _mm256_blendv_epi8(a, b, _mm256_cmpgt_epi64(a, b)); }   // no native u64 min on AVX2 (signed compare proxy)
static inline V32 mx64(V32 a, V32 b) { return _mm256_blendv_epi8(b, a, _mm256_cmpgt_epi64(a, b)); }
static inline V32 mk(uint64_t s) { return _mm256_set1_epi64x((long long)s); }
#endif
template <bool W64>
static double run(double seconds, int threads) {
    std::vector<double> rate(threads);
    #pragma omp parallel num_threads(threads)
    {
        const int t = omp_get_thread_num();
        V32 a[8], b[8];
        for (int i = 0; i < 8; ++i) { a[i] = mk(0x9E3779B97F4A7C15ull * (i + 1 + t)); b[i] = mk(0xD1B54A32D192ED03ull * (i + 3 + t)); }
        uint64_t iters = 0; const auto t0 = std::chrono::steady_clock::now(); double el = 0;
        do {
            for (int r = 0; r < 4096; ++r) {
                #pragma GCC unroll 8
                for (int i = 0; i < 8; ++i) {
                    V32 lo = W64 ? mn64(a[i], b[i]) : mn32(a[i], b[i]);
                    V32 hi = W64 ? mx64(a[i], b[i]) : mx32(a[i], b[i]);
                    asm volatile("" : VCON(lo), VCON(hi));            // opaque to the optimiser (no instructions): the min/max below really run every iteration
                    a[i] = lo; b[i] = hi;                         // dependent across iterations; 8 independent chains
                }
            }
            iters += 4096;
            el = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        } while (el < seconds);
        for (int i = 0; i < 8; ++i) asm volatile("" : VCON(a[i]), VCON(b[i]));
        const double comps = double(iters) * 8 * (W64 ? L64 : L32);          // 8 pairs x lanes comparisons per iteration
        rate[t] = comps / el;
    }
    double tot = 0; for (double r : rate) tot += r;
    return tot / 1e9;
}
int main(int argc, char** argv) {
    const int T = argc > 1 ? std::atoi(argv[1]) : 1; const double s = argc > 2 ? std::atof(argv[2]) : 2.0;
    std::printf("type,isa,threads,gcomp_per_s\n");
    for (int th : {1, T}) { if (th == 1 && T == 1 && th != 1) continue; std::printf("u32,%s,%d,%.2f\nu64,%s,%d,%.2f\n", ISA, th, run<false>(s, th), ISA, th, run<true>(s, th)); if (T == 1) break; }
}
