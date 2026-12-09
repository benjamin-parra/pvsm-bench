// PVSM sobre el arnés compartido. La única línea propia es la llamada a ordenar.
#include "PVSM.hpp"
#include "bench_common.h"

#ifndef PVSM_BUILD_TAG
#define PVSM_BUILD_TAG "desconocido"
#endif

template <std::size_t B>
static Item* sort_with(Item* in, Item* out, std::size_t n) { PVSM::sort<B>(in, out, n); return out; }

int main(int argc, char** argv) {
    BenchArgs a{};
    if (!bench_setup(a, argc, argv)) return 2;
    omp_set_num_threads(a.threads);

    auto call = [&](Item* in, Item* out, std::size_t n, int, unsigned B) -> Item* {
        // B = 0 -> auto-fit: PVSM elige el numero de buckets por si mismo
        // (internal::autoBucketCount, a partir de N, hilos y L3). Es la ruta que
        // el paper deberia usar, porque un B fijo no vale: el optimo se mueve con
        // el numero de hilos.
        if (B == 0) { PVSM::sort(in, out, n); return out; }
        switch (B) {
            case 4:   return sort_with<4>(in, out, n);
            case 8:   return sort_with<8>(in, out, n);
            case 16:  return sort_with<16>(in, out, n);
            case 32:  return sort_with<32>(in, out, n);
            case 64:  return sort_with<64>(in, out, n);
            case 128: return sort_with<128>(in, out, n);
            default:  std::fprintf(stderr, "B debe ser 4/8/16/32/64/128\n"); std::exit(2);
        }
    };

    if (getenv("BENCH_HEADER")) bench_header();
    bench_run(a, "pvsm", PVSM_BUILD_TAG, call);
    bench_teardown(a);
    return 0;
}
