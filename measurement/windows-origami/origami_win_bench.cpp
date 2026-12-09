// Origami sobre el MISMO arnés. Se llama a su API pública (sort_single_thread /
// sort_multi_thread), que es lo que su propio README indica; el algoritmo, los
// kernels y config.h quedan intactos. No se usa su bench_sort.cpp para que la
// disciplina de medición y los datos sean idénticos a los de PVSM.
//
// kway_buf: EXACTAMENTE los 256 MB que reserva el harness original de Origami,
// ni un byte más. Un hilo puede escribir más de los 8 MB de su franja
// (kway_buf + t*MB(8)) y apoyarse en la cola sobrante, así que cambiar el
// tamaño cambia su comportamiento. Esto impone su techo de 32 hilos
// (256 MB / 8 MB), que se reporta como limitación en vez de parchearse.
#include "origami/commons.h"
#include "origami/utils.h"
#include "origami/merge_utils.h"
#include "origami/sorter.h"

// Name written in the impl column of the CSV. A sorter.h with the multithread fix (patches/) defines ORIGAMI_MULTITHREAD_FIX, so its rows are named "origami_fix"
// and rows of the fixed and the unmodified program cannot be mixed up.
#ifndef ORIGAMI_IMPL
#ifdef ORIGAMI_MULTITHREAD_FIX
#define ORIGAMI_IMPL "origami_fix"
#else
#define ORIGAMI_IMPL "origami"
#endif
#endif
#ifdef min
#undef min
#endif
#ifdef max
#undef max
#endif

// El arnes ordena EXACTAMENTE el tipo que Origami tiene configurado. Origami fija
// `Itemtype` (y su tabla de tuning) desde -DKEY_TYPE en config.h, asi que se toma
// de ahi en vez de declararlo por separado: no hay forma de que se desincronicen.
#define BENCH_ITEM Itemtype
#include "bench_common.h"

#ifndef PVSM_BUILD_TAG
#define PVSM_BUILD_TAG "desconocido"
#endif

int main(int argc, char** argv) {
    BenchArgs a{};
    if (!bench_setup(a, argc, argv)) return 2;

    const ui n_threads = (ui)a.threads;
    const ui min_k     = a.param;
    // n_cores es parametro de la API de Origami, no un detalle. Reparte la
    // afinidad como coreid = 2*t para t < n_cores, y (t % n_cores)*2 + 1 para el
    // resto. Con n_cores = nucleos FISICOS y n_threads = 2*n_cores el mapeo cubre
    // exactamente las CPUs 0..n_threads-1; con n_cores = n_threads llega hasta la
    // CPU 2*(n_threads-1) y se sale de un cpuset ajustado.
    // Sexto argumento opcional; por defecto n_threads (comportamiento anterior).
    const ui n_cores = (argc > 6) ? (ui)atoi(argv[6]) : n_threads;
    if (n_cores > n_threads) {
        std::fprintf(stderr, "n_cores (%u) debe ser <= n_threads (%u): sort_multi_thread "
                             "lanza n_cores hilos en un array de n_threads\n", n_cores, n_threads);
        return 2;
    }

    // MB(256), exactamente lo que reserva su harness (bench_sort.cpp:54), que fija
    // esa constante sin mirar KEY_TYPE. Se comprobo que basta tambien para i64
    // (correcto hasta 8 hilos con 256 y con 512 MB), asi que NO se toca: el
    // sorted_ok=0 que veiamos en i64 no venia de aqui sino del signo de las claves
    // (ver PORTING-NOTES). ORIGAMI_KWAY_MB queda como sonda para re-comprobarlo
    // sin recompilar.
    Item* kway = nullptr;
    std::size_t kway_bytes = 0;
    if (n_threads > 1 || min_k > 2) {
        const char* mb = getenv("ORIGAMI_KWAY_MB");
        const int   n  = mb ? atoi(mb) : 0;
        kway_bytes = (std::size_t)(n > 0 ? n : 256) << 20;
        kway = (Item*)big_alloc(kway_bytes);
    }
    auto reset = [&] { if (kway) std::memset(kway, 0, kway_bytes); };

    auto call = [&](Item* in, Item* out, std::size_t n, int t, unsigned k) -> Item* {
        if (t == 1)
            return origami_sorter::sort_single_thread<Item, Regtype>(in, out, in + n, n, k, kway);
        return origami_sorter::sort_multi_thread<Item, Regtype>(in, out, n, (ui)t, n_cores, k, kway);
    };

    if (getenv("BENCH_HEADER")) bench_header();
    bench_run(a, ORIGAMI_IMPL, PVSM_BUILD_TAG, call, reset);
    bench_teardown(a);
    if (kway) big_free(kway);
    return 0;
}
