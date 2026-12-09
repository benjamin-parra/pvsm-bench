// Arnés de medición COMPARTIDO por los dos binarios. Ninguno de los dos
// implementa su propia disciplina: cargan el mismo blob, cronometran igual y
// emiten el mismo CSV. Lo único que cambia entre ellos es la llamada a ordenar.
//
//   <bench> <datos.u32> <n_pow> <threads> <param> [reps]
//
// n = 2^n_pow claves tomadas del prefijo del blob (n debe ser potencia de dos:
// Origami lo exige por el log2 del árbol de merge).
#pragma once
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <type_traits>
#include <string>
#include <vector>
#include "pvsm_generators.hpp"   // the SAME generators as pvsm-bench (PBBS hash64); lets both OSes sort identical inputs

#ifdef _WIN32
#include <windows.h>
static void* big_alloc(std::size_t n) { return VirtualAlloc(NULL, n, MEM_RESERVE | MEM_COMMIT, PAGE_READWRITE); }
static void  big_free(void* p)        { VirtualFree(p, 0, MEM_RELEASE); }
static void  host_name(char* b, int n){ DWORD s = n; if (!GetComputerNameA(b, &s)) std::snprintf(b, n, "?"); }
#else
#include <unistd.h>
static void* big_alloc(std::size_t n) { return std::aligned_alloc(1 << 16, ((n + 65535) / 65536) * 65536); }
static void  big_free(void* p)        { std::free(p); }
static void  host_name(char* b, int n){ if (gethostname(b, n)) std::snprintf(b, n, "?"); }
#endif

// El tipo de clave es un parametro de COMPILACION, no de plantilla, porque en
// Origami lo es: config.h fija `Itemtype` y toda su tabla de tuning (_P1_NREG,
// _P1_N, _MT_L1_BUFF_N...) a partir de #define KEY_TYPE. Un binario por tipo es
// su modo de uso, no una limitacion nuestra. El bench de Origami define
// BENCH_ITEM = Itemtype para que las dos mitades no puedan desincronizarse.
#ifndef BENCH_ITEM
#define BENCH_ITEM std::uint32_t
#endif
using Item  = BENCH_ITEM;
using Clock = std::chrono::steady_clock;

struct BenchArgs {
    const char* path; unsigned n_pow; int threads; unsigned param; int reps;
    std::size_t n;
    double setup_ms;                // parseo + carga del blob + reservas
    bool gen = false;               // path = "gen:<dist>:<seed>": claves generadas con bench::generate (sin fichero)
    std::uint64_t seed = 0;
    std::uint64_t fp_sum = 0, fp_xr = 0;   // huella del multiconjunto de la entrada

    Item *master, *work, *out;      // out lleva holgura: origami desborda a propósito
    static constexpr std::size_t SLACK = (1u << 20);
};

// Carga el prefijo de 2^n_pow claves del blob. Devuelve false si no alcanza.
inline bool bench_setup(BenchArgs& a, int argc, char** argv) {
    const auto t_setup0 = Clock::now();
    if (argc < 5) { std::fprintf(stderr, "uso: %s <datos.u32> <n_pow> <threads> <param> [reps]\n", argv[0]); return false; }
    a.path = argv[1]; a.n_pow = (unsigned)atoi(argv[2]);
    a.threads = atoi(argv[3]); a.param = (unsigned)atoi(argv[4]);
    a.reps = argc > 5 ? atoi(argv[5]) : 5;
    a.n = (std::size_t)1 << a.n_pow;

    const std::size_t bytes = a.n * sizeof(Item);
    a.master = (Item*)big_alloc(bytes);
    a.work   = (Item*)big_alloc(bytes);
    a.out    = (Item*)big_alloc(bytes + BenchArgs::SLACK * sizeof(Item));
    if (!a.master || !a.work || !a.out) { std::fprintf(stderr, "alloc fallo\n"); return false; }

    if (std::strncmp(a.path, "gen:", 4) == 0) {   // gen:<dist>:<seed>  (e.g. gen:uniform:4)
        const std::string spec(a.path + 4);
        const auto c = spec.rfind(':');
        a.gen = true; a.seed = c == std::string::npos ? 0 : std::strtoull(spec.c_str() + c + 1, nullptr, 10);
        std::vector<Item> v(a.n);
        bench::generate<Item>(bench::parse_dist(c == std::string::npos ? spec : spec.substr(0, c)), a.seed, v);
        std::memcpy(a.master, v.data(), bytes);
    } else {
        std::FILE* f = std::fopen(a.path, "rb");
        if (!f) { std::fprintf(stderr, "no puedo abrir %s\n", a.path); return false; }
        if (std::fread(a.master, sizeof(Item), a.n, f) != a.n) {
            std::fprintf(stderr, "%s no tiene 2^%u claves\n", a.path, a.n_pow); std::fclose(f); return false;
        }
        std::fclose(f);
    }
    for (std::size_t i = 0; i < a.n; ++i) {       // huella del multiconjunto: suma y xor de hash64(bits)
        std::uint64_t bits = 0; std::memcpy(&bits, &a.master[i], sizeof(Item));
        const std::uint64_t h = bench::hash64(bits); a.fp_sum += h; a.fp_xr ^= h;
    }
    std::memset(a.out, 0, bytes + BenchArgs::SLACK * sizeof(Item));
    a.setup_ms = std::chrono::duration<double, std::milli>(Clock::now() - t_setup0).count();
    return true;
}

// Instante UTC con milisegundos, para marcar el comienzo de la medición.
inline void utc_now(char* buf, std::size_t cap) {
    const auto now = std::chrono::system_clock::now();
    const std::time_t t = std::chrono::system_clock::to_time_t(now);
    const auto ms = std::chrono::duration_cast<std::chrono::milliseconds>(
                        now.time_since_epoch()).count() % 1000;
    char base[32];
    std::strftime(base, sizeof base, "%Y-%m-%dT%H:%M:%S", std::gmtime(&t));
    std::snprintf(buf, cap, "%s.%03dZ", base, (int)ms);
}

// Nombre del tipo para el CSV, deducido del propio Item: asi no hay un macro
// aparte que pueda mentir sobre con que se compilo el binario.
inline const char* item_name() {
    if (std::is_floating_point<Item>::value) return sizeof(Item) == 4 ? "f32" : "f64";
    const bool s = std::is_signed<Item>::value;
    switch (sizeof(Item)) {
        case 1:  return s ? "i8"  : "u8";
        case 2:  return s ? "i16" : "u16";
        case 4:  return s ? "i32" : "u32";
        default: return s ? "i64" : "u64";
    }
}

inline void bench_header() {
    std::printf("impl,build,dtype,host,data,n,threads,param,setup_ms,t_begin_utc,rep,ms,ns_per_elem,sorted_ok,t_rep_utc,fp_ok,seed,out_digest_a,out_digest_b\n");
}

// Ejecuta reps veces y emite UNA FILA POR REPETICIÓN, sin promediar: que el
// análisis decida después entre mediana, mínimo o cuartiles.
// `reset` se invoca antes de cada pasada, SIEMPRE fuera del cronómetro, para el
// estado auxiliar que la implementación exija limpio (Origami necesita su
// kway_buf a cero antes de cada llamada; su propio harness hace lo mismo).
template <class SortFn, class ResetFn>
void bench_run(const BenchArgs& a, const char* impl, const char* build,
               SortFn&& sort_once, ResetFn&& reset) {
    char host[256]; host_name(host, sizeof host);
    const char* data = std::strrchr(a.path, '/');
    data = data ? data + 1 : a.path;
    const std::size_t bytes = a.n * sizeof(Item);

    // El arranque ya terminó: a partir de aquí empieza la medición.
    char t_begin[40]; utc_now(t_begin, sizeof t_begin);
    if (getenv("BENCH_VERBOSE"))
        std::fprintf(stderr, "[%s] arranque %.1f ms; midiendo %s n=2^%u T=%d param=%u reps=%d\n",
                     t_begin, a.setup_ms, impl, a.n_pow, a.threads, a.param, a.reps);

    // Repetición de calentamiento SIN cronometrar: la primera pasada paga la
    // creación del equipo de hilos de OpenMP y el primer toque de páginas.
    std::memcpy(a.work, a.master, bytes);
    std::memset(a.out, 0, bytes);
    reset();
    (void)sort_once(a.work, a.out, a.n, a.threads, a.param);

    for (int r = 0; r < a.reps; ++r) {
        std::memcpy(a.work, a.master, bytes);           // restaurar, fuera del cronómetro
        std::memset(a.out, 0, bytes);
        reset();

        auto s = Clock::now();
        Item* res = sort_once(a.work, a.out, a.n, a.threads, a.param);
        double ms = std::chrono::duration<double, std::milli>(Clock::now() - s).count();

        const bool ok = std::is_sorted(res, res + a.n);
        // verification outside the timer: multiset fingerprint of the output against the input's, and the
        // position-sensitive digest of pvsm-bench (equal digests across machines = bit-identical sorted outputs)
        std::uint64_t fs = 0, fx = 0, da = 0, db = 0;
        for (std::size_t i = 0; i < a.n; ++i) {
            std::uint64_t bits = 0; std::memcpy(&bits, &res[i], sizeof(Item));
            const std::uint64_t h = bench::hash64(bits); fs += h; fx ^= h;
            const std::uint64_t g = bench::hash64(bits ^ (std::uint64_t(i) * 0x9E3779B97F4A7C15ull));
            da += g; const unsigned k = unsigned(i & 31); db ^= (g << k) | (g >> ((64 - k) & 63));
        }
        const bool fp_ok = (fs == a.fp_sum && fx == a.fp_xr);
        char t_rep[40]; utc_now(t_rep, sizeof t_rep);

        std::printf("%s,%s,%s,%s,%s,%zu,%d,%u,%.3f,%s,%d,%.4f,%.4f,%d,%s,%d,%llu,%llu,%llu\n",
                    impl, build, item_name(), host, data, a.n, a.threads, a.param,
                    a.setup_ms, t_begin, r,
                    ms, ms * 1e6 / (double)a.n, ok ? 1 : 0, t_rep, fp_ok ? 1 : 0,
                    (unsigned long long)a.seed, (unsigned long long)da, (unsigned long long)db);
        std::fflush(stdout);
    }
}

template <class SortFn>
void bench_run(const BenchArgs& a, const char* impl, const char* build, SortFn&& sort_once) {
    bench_run(a, impl, build, sort_once, [] {});
}

inline void bench_teardown(BenchArgs& a) { big_free(a.master); big_free(a.work); big_free(a.out); }
