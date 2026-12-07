// merge_bench.cpp — K-way merge study: VMM::merge against the other ways to turn K sorted runs into one sorted
// output, ONE configuration per process, same CSV schema as pvsm_bench (so stats.py reads it unchanged).
//
//   merge_bench --algo vmm --type u32 --dist K64 --n 16777216 --reps 5 --warmup 2 --seed 0 --csv out.csv
//
// Input: n random keys, each assigned to one of K runs uniformly at random (run lengths are multinomial, i.e. unequal,
// like the bucket pieces phase 3 of PVSM produces on uniform keys); every run is sorted before the timer starts.
// `--dist K<k>` carries K. One thread, always. The timed call writes the merged result into `out`.
//
// Algorithms (all out of place, result in `out`):
//   vmm             VMM::merge (SIMD merge tree, the kernel PVSM uses)
//   gnu_multiway    __gnu_parallel::multiway_merge, sequential_tag (libstdc++ loser-tree multiway merge)
//   tournament      std::priority_queue of run heads
//   pairwise        log2 K passes of std::merge, ping-pong between `out` and one scratch buffer
//   re_sort_vqsort  copy the runs contiguous, then hwy::VQSort the whole
//   re_sort_timsort copy the runs contiguous, then gfx::timsort (adaptive: it detects the K runs)
//   concat_copy     the copy alone (floor of both re-sorts)
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <functional>
#include <map>
#include <queue>
#include <span>
#include <string>
#include <utility>
#include <vector>

#include <parallel/algorithm>          // pulls in merge.h (__merge_advance) and multiway_merge.h
#include <parallel/multiway_merge.h>
#include <hwy/contrib/sort/vqsort.h>

#include "PVSM.hpp"
#include "gfx/timsort.hpp"
#include "generators.hpp"
#include "report.hpp"
#include "timing.hpp"

namespace {
using namespace bench;

template <class T>
struct Ctx {
    std::vector<T> base;                // the K sorted runs, one after the other
    std::vector<std::size_t> off;       // run r = base[off[r], off[r+1])
    std::size_t K = 0, n = 0;
    VMM::Runs<T> runs;                  // spans over `base`, for VMM::merge
    std::vector<std::pair<T*, T*>> seqs;   // for the libstdc++ multiway merge (needs non-const pointers)
    std::vector<T> scratch;             // pairwise only
};

template <class T>
using MergeFn = void (*)(Ctx<T>&, T*);

template <class T>
void run_vmm(Ctx<T>& c, T* out) { VMM::merge(c.runs, out); }

template <class T>
void run_gnu(Ctx<T>& c, T* out) {
    auto seqs = c.seqs;   // multiway_merge advances the iterator pairs it is given: pass a fresh copy every call
    __gnu_parallel::multiway_merge(seqs.begin(), seqs.end(), out, c.n, std::less<T>(), __gnu_parallel::sequential_tag());
}

template <class T>
void run_tournament(Ctx<T>& c, T* out) {
    using E = std::pair<T, std::size_t>;
    std::vector<std::size_t> cur(c.off.begin(), c.off.end() - 1);
    std::priority_queue<E, std::vector<E>, std::greater<>> pq;
    for (std::size_t r = 0; r < c.K; ++r) if (cur[r] < c.off[r + 1]) pq.push({c.base[cur[r]], r});
    std::size_t o = 0;
    while (!pq.empty()) {
        const auto [v, r] = pq.top(); pq.pop();
        out[o++] = v;
        if (++cur[r] < c.off[r + 1]) pq.push({c.base[cur[r]], r});
    }
}

template <class T>
void run_pairwise(Ctx<T>& c, T* out) {
    std::vector<std::size_t> b = c.off, nb;
    std::size_t passes = 0; for (std::size_t k = c.K; k > 1; k = (k + 1) / 2) ++passes;
    if (passes == 0) { std::copy(c.base.begin(), c.base.end(), out); return; }
    const T* src = c.base.data();
    T* dst = (passes % 2 == 1) ? out : c.scratch.data();   // the last pass lands in `out`
    for (std::size_t p = 0; p < passes; ++p) {
        nb.assign(1, 0);
        for (std::size_t i = 0; i < b.size() - 1; i += 2) {
            const std::size_t lo = b[i], mid = b[i + 1], hi = (i + 2 < b.size()) ? b[i + 2] : b[i + 1];
            if (i + 2 < b.size()) std::merge(src + lo, src + mid, src + mid, src + hi, dst + lo);
            else std::copy(src + lo, src + mid, dst + lo);   // odd run out: carried over
            nb.push_back(hi);
        }
        b.swap(nb);
        src = dst;
        dst = (dst == out) ? c.scratch.data() : out;
    }
}

template <class T>
void run_concat(Ctx<T>& c, T* out) { std::memcpy(out, c.base.data(), c.n * sizeof(T)); }
template <class T>
void run_resort_vq(Ctx<T>& c, T* out) { run_concat(c, out); hwy::VQSort(out, c.n, hwy::SortAscending()); }
template <class T>
void run_resort_tim(Ctx<T>& c, T* out) { run_concat(c, out); gfx::timsort(out, out + c.n); }

template <class T>
MergeFn<T> find(const std::string& a) {
    if (a == "vmm") return run_vmm<T>;
    if (a == "gnu_multiway") return run_gnu<T>;
    if (a == "tournament") return run_tournament<T>;
    if (a == "pairwise") return run_pairwise<T>;
    if (a == "re_sort_vqsort") return run_resort_vq<T>;
    if (a == "re_sort_timsort") return run_resort_tim<T>;
    if (a == "concat_copy") return run_concat<T>;
    return nullptr;
}

template <class T>
int run(const std::map<std::string, std::string>& o) {
    const std::string algo = o.at("--algo"), type = o.at("--type"), dist = o.at("--dist");
    const std::uint64_t n = std::stoull(o.at("--n")), seed = o.count("--seed") ? std::stoull(o.at("--seed")) : 0;
    const int reps = std::stoi(o.at("--reps")), warmup = std::stoi(o.at("--warmup"));
    if (dist.size() < 2 || dist[0] != 'K') { std::fprintf(stderr, "--dist must be K<k>\n"); return 2; }
    const std::size_t K = std::stoull(dist.substr(1));
    const MergeFn<T> fn = find<T>(algo);
    if (!fn) { std::fprintf(stderr, "unknown algorithm %s\n", algo.c_str()); return 3; }
    if (K < 2 || n < K) { std::fprintf(stderr, "need 2 <= K <= n\n"); return 2; }

    Ctx<T> c; c.K = K; c.n = n;
    std::vector<std::uint32_t> which(n);
    c.off.assign(K + 1, 0);
    for (std::size_t i = 0; i < n; ++i) { which[i] = std::uint32_t(hash64(i ^ ((seed + 7) * 0x9E3779B97F4A7C15ull)) % K); ++c.off[which[i] + 1]; }
    for (std::size_t r = 0; r < K; ++r) c.off[r + 1] += c.off[r];
    c.base.resize(n);
    {   // keys: uniform bits of hash64; distribute, then sort every run (outside the timer)
        std::vector<std::size_t> pos(c.off.begin(), c.off.end() - 1);
        for (std::size_t i = 0; i < n; ++i) {
            const std::uint64_t h = hash64(i + (seed + 1) * 0xD1B54A32D192ED03ull);
            T v; if constexpr (sizeof(T) == 4) { const std::uint32_t x = std::uint32_t(h); std::memcpy(&v, &x, 4); } else std::memcpy(&v, &h, 8);
            c.base[pos[which[i]]++] = v;
        }
    }
    for (std::size_t r = 0; r < K; ++r) if (c.off[r + 1] - c.off[r] > 0) hwy::VQSort(c.base.data() + c.off[r], c.off[r + 1] - c.off[r], hwy::SortAscending());
    for (std::size_t r = 0; r < K; ++r) {
        c.runs.push_back(std::span<T>(c.base.data() + c.off[r], c.off[r + 1] - c.off[r]));
        c.seqs.push_back({c.base.data() + c.off[r], c.base.data() + c.off[r + 1]});
    }
    if (algo == "pairwise") c.scratch.resize(n);
    const Fingerprint expected = fingerprint(c.base.data(), n, 1);
    GuardedBuffer<T> out(n);

    struct Rep { std::int64_t ns; long nivcsw, minflt; bool ok, full; Digest d; long long energy_uj; };
    const RaplPackage rapl;
    bool have_ref = false; Digest ref{};
    auto one_rep = [&]() -> Rep {
        const long cs0 = involuntary_switches(), pf0 = minor_faults();
        const long long e0 = rapl.read();
        const auto t0 = Clock::now();
        fn(c, out.data());
        const auto t1 = Clock::now();
        const long long e1 = rapl.read();
        const long cs1 = involuntary_switches(), pf1 = minor_faults();
        bool ok = out.guard_intact();
        const bool full = !have_ref;
        if (full) ok = ok && (algo == "concat_copy" || is_sorted_ascending(out.data(), n, 1)) && fingerprint(out.data(), n, 1) == expected;   // the copy alone is not sorted
        const Digest d = output_digest(out.data(), n, 1);
        if (full) { ref = d; have_ref = ok; } else ok = ok && d == ref;
        return {elapsed_ns(t0, t1), cs1 - cs0, pf1 - pf0, ok, full, d, rapl.delta(e0, e1)};
    };
    std::vector<Rep> rr;
    for (int w = 0; w < warmup; ++w) if (!one_rep().ok) { std::fprintf(stderr, "warm-up produced wrong output\n"); return 1; }
    for (int r = 0; r < reps; ++r) rr.push_back(one_rep());

    const Meta meta = collect_meta();
    CsvWriter csv(o.at("--csv"));
    bool all_ok = true; std::vector<double> ms;
    for (int r = 0; r < reps; ++r) {
        csv.write(meta, Row{algo, type, dist, false, false, double(K), n, seed, 1, warmup, r, 0, rr[r].ns, rr[r].nivcsw, rr[r].ok, rr[r].full,
                            rr[r].d.sumHash, rr[r].d.rotatedXorHash, 0, rr[r].minflt, peak_rss_kb(), rr[r].energy_uj, std::string()});
        all_ok = all_ok && rr[r].ok; ms.push_back(double(rr[r].ns) * 1e-6);
    }
    const Summary s = summarize(ms);
    std::fprintf(stderr, "%-16s %-4s %-6s n=%-11llu median %9.3f ms  min %.3f  %.3f ns/elem  %s\n", algo.c_str(), type.c_str(), dist.c_str(),
                 (unsigned long long)n, s.median, s.min, s.median * 1e6 / double(n), all_ok ? "ok" : "WRONG OUTPUT");
    return all_ok ? 0 : 1;
}
}  // namespace

int main(int argc, char** argv) {
    std::map<std::string, std::string> o;
    for (int i = 1; i < argc; ++i) {
        const std::string k = argv[i];
        if (k == "--version") { std::printf("git=%s src_sha256=%s versions=%s\n", PVSM_BENCH_GIT, PVSM_BENCH_SRC_SHA256, PVSM_BENCH_VERSIONS); return 0; }
        if (k == "--list") {   // same format as pvsm_bench --list: type algo placement kind
            for (const char* t : {"u32", "u64"})
                for (const char* a : {"vmm", "gnu_multiway", "tournament", "pairwise", "re_sort_vqsort", "re_sort_timsort", "concat_copy"})
                    std::printf("%-6s %-14s %-12s %s\n", t, a, "out-of-place", "sequential");
            return 0;
        }
        if (i + 1 >= argc) { std::fprintf(stderr, "missing value for %s\n", k.c_str()); return 2; }
        if (k == "--threads") { ++i; continue; }          // accepted for run_matrix.py; the study is single-threaded
        o[k] = argv[++i];
    }
    for (const char* need : {"--algo", "--type", "--dist", "--n", "--reps", "--warmup", "--csv"})
        if (!o.count(need)) { std::fprintf(stderr, "missing %s\n", need); return 2; }
    const std::string& t = o["--type"];
    if (t == "u32") return run<std::uint32_t>(o);
    if (t == "u64") return run<std::uint64_t>(o);
    std::fprintf(stderr, "type must be u32 or u64\n");
    return 2;
}
