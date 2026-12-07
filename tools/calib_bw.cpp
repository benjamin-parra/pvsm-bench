// calib_bw.cpp — known-traffic kernels to calibrate the DRAM counters (perf stat -a) used by the roofline.
//   calib_bw read|copy|copynt <threads> <GiB> <passes>
//   read    : every thread sums its slice of one array, `passes` times   -> exactly passes x GiB of DRAM reads, no writes
//   copy    : regular vector stores src->dst (RFO expected: reads src + dst lines, writes dst)
//   copynt  : non-temporal stores src->dst (reads src only, writes dst)
// The array is far larger than the L3, so every pass streams from DRAM. Prints bytes/second of the pass loop.
#include <immintrin.h>
#include <omp.h>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
int main(int argc, char** argv) {
    const std::string mode = argc > 1 ? argv[1] : "read"; const int T = argc > 2 ? std::atoi(argv[2]) : 1;
    const double gib = argc > 3 ? std::atof(argv[3]) : 2.0; const int passes = argc > 4 ? std::atoi(argv[4]) : 5;
    const size_t n = size_t(gib * (1ull << 30)) / 8;                                  // uint64 elements
    uint64_t* a = static_cast<uint64_t*>(aligned_alloc(64, n * 8)); uint64_t* b = mode == "read" ? nullptr : static_cast<uint64_t*>(aligned_alloc(64, n * 8));
    #pragma omp parallel for num_threads(T) schedule(static)
    for (size_t i = 0; i < n; ++i) { a[i] = i; if (b) b[i] = 0; }                      // first touch, outside the measured loop
    volatile uint64_t sink = 0; uint64_t acc = 0;
    const auto t0 = std::chrono::steady_clock::now();
    for (int p = 0; p < passes; ++p) {
        #pragma omp parallel num_threads(T) reduction(+ : acc)
        {
            const size_t per = n / T, lo = omp_get_thread_num() * per, hi = lo + per;
            if (mode == "read") { __m512i v = _mm512_setzero_si512(); for (size_t i = lo; i + 8 <= hi; i += 8) v = _mm512_add_epi64(v, _mm512_load_si512(a + i)); acc += _mm512_reduce_add_epi64(v); }
            else if (mode == "copy") { for (size_t i = lo; i + 8 <= hi; i += 8) _mm512_store_si512(b + i, _mm512_load_si512(a + i)); }
            else { for (size_t i = lo; i + 8 <= hi; i += 8) _mm512_stream_si512((__m512i*)(b + i), _mm512_load_si512(a + i)); _mm_sfence(); }
        }
    }
    const double el = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count(); sink = acc;
    const double bytes = double(n) * 8 * passes; std::printf("%s,%d,%.2f GiB x %d passes,%.3f s,%.1f GB/s of source reads\n", mode.c_str(), T, gib, passes, el, bytes / el / 1e9);
}
