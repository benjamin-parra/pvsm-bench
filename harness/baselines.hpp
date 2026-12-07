// baselines.hpp — registry of the sort implementations under test.
//
// Every implementation is wrapped in an adapter with one signature:
//
//     void sort(T* input, T* output, std::size_t keyCount);
//
// `in` holds the input. In-place algorithms leave the result in `in`;
// out-of-place algorithms write it to `out` and may scratch `in`. `Algo::in_place`
// tells the harness which buffer to verify. Both buffers hold keyCount elements plus a
// guard zone (timing.hpp) and are allocated and touched before timing starts.
//
// Threads are a process-wide setting: main() calls set_threads() once, before
// any threading runtime starts. Sequential algorithms (parallel == false) are
// only ever run with threads == 1 (main enforces it).
//
// To add a baseline: write its adapter inside `#if PVSM_BENCH_HAVE_<X>`, add one
// line to registry<T>(), and add the option PVSM_BENCH_<X> to CMakeLists.txt.
// main.cpp does not change.
#pragma once

#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <memory>
#include <stdexcept>
#include <string>
#include <type_traits>
#include <vector>

#include <omp.h>
#if defined(__linux__)
#include <sys/mman.h>
#endif

#include <array>
#include <chrono>
#include <utility>
#include "PVSM.hpp"                      // the algorithm of the paper (cmake/FetchPVSM.cmake)
#include <hwy/contrib/sort/vqsort.h>     // vqsort ships with PVSM's own dependency
#if PVSM_BENCH_HAVE_IPS2RA
#include <ips2ra.hpp>                      // IPS2Ra (BSD-2): in-place parallel radix sort, integer keys
#endif
#if PVSM_BENCH_HAVE_DTS
#include <parlay/integer_sort.h>           // DovetailSort (MIT; carries its own modified ParlayLib: separate binary)
#endif
#ifdef PVSM_BENCH_HAVE_SKA
#include "adapters/ska_sort.hpp"          // Skarupke's ska_sort (Boost license), vendored
#endif

#if PVSM_BENCH_HAVE_PSTL
#include <execution>
#endif
#if PVSM_BENCH_HAVE_GNUPAR
#include <parallel/algorithm>            // libstdc++ parallel mode, called explicitly (no -D_GLIBCXX_PARALLEL)
#endif
#if PVSM_BENCH_HAVE_TBB
#include <tbb/parallel_sort.h>
#endif
#if PVSM_BENCH_HAVE_TBB || (PVSM_BENCH_HAVE_PSTL && !defined(_MSC_VER))
#define PVSM_BENCH_TBB_CONTROL 1
#include <tbb/global_control.h>          // also caps libstdc++'s std::execution backend
#endif
#if PVSM_BENCH_HAVE_IPS4O
#include <ips4o.hpp>
#endif
#if PVSM_BENCH_HAVE_SVEQS
#include "sortSVE.hpp"                   // Bramas' SVE quicksort (MIT), int and double only
#endif
#if PVSM_BENCH_HAVE_PARLAY
#include <parlay/primitives.h>
#endif
#if PVSM_BENCH_HAVE_BOOST
#include <boost/sort/sort.hpp>
#endif
#if PVSM_BENCH_HAVE_ORIGAMI
#include "origami/commons.h"
#include "origami/utils.h"
#include "origami/merge_utils.h"
#include "origami/sorter.h"
#endif

namespace bench {

inline int g_threads = 1;

inline void set_threads(int threadCount) {
    g_threads = threadCount;
    omp_set_num_threads(threadCount);  // PVSM, x86-simd-sort (OpenMP), IPS4o (OpenMP pool)
    // PVSM >= 0.1.0 resolves its Profile (threads, cache sizes -> the auto B) once per
    // process. Given > environment: a PVSM_THREADS in the environment cannot override
    // --threads. Also starts PVSM's OpenMP team here, outside every timed region.
    PVSM::init({.threads = static_cast<std::size_t>(threadCount)});
#if PVSM_BENCH_TBB_CONTROL
    static tbb::global_control cap(tbb::global_control::max_allowed_parallelism, threadCount);
#endif
#if PVSM_BENCH_HAVE_PARLAY || PVSM_BENCH_HAVE_DTS
    // ParlayLib reads this once, when its scheduler starts (first parlay call).
    const std::string threadCountText = std::to_string(threadCount);
#ifdef _WIN32
    _putenv_s("PARLAY_NUM_THREADS", threadCountText.c_str());
#else
    setenv("PARLAY_NUM_THREADS", threadCountText.c_str(), 1);
#endif
#endif
}

template <class T>
struct Algo {
    const char* name;
    void (*sort)(T* input, T* output, std::size_t keyCount);
    bool in_place;   // result in `input` (true) or in `output` (false)
    bool parallel;   // honours set_threads(); false = single-threaded algorithm
    // Optional hook run before every rep, OUTSIDE the timed region (V-res: give the output pages back).
    void (*prepare)(T* input, T* output, std::size_t keyCount) = nullptr;
    // false: the call leaves a partial result (traffic experiment: block sort only), so the output is not verified.
    bool verifiable = true;
};

// Give the whole pages of [address, address + bytes) back to the OS so that the next touch faults them in again.
// Used by the V-res variant: the first touch of the output then happens inside the timed sort.
inline void release_pages(void* address, std::size_t bytes) {
#if defined(__linux__)
    const std::uintptr_t pageSize     = 4096;
    const std::uintptr_t startAddress = reinterpret_cast<std::uintptr_t>(address);
    const std::uintptr_t firstPage    = (startAddress + pageSize - 1) & ~(pageSize - 1);
    const std::uintptr_t endPage      = (startAddress + bytes) & ~(pageSize - 1);
    if (endPage > firstPage) madvise(reinterpret_cast<void*>(firstPage), endPage - firstPage, MADV_DONTNEED);
#else
    (void)address; (void)bytes;
#endif
}

#if PVSM_BENCH_HAVE_X86SIMDSORT
// Defined in adapters/x86simdsort.cpp, compiled once without and once with
// OpenMP (see the comment in that file).
#define PVSM_XSS_DECL(T) void xss_seq(T*, std::size_t); void xss_omp(T*, std::size_t);
PVSM_XSS_DECL(std::uint32_t) PVSM_XSS_DECL(std::int32_t) PVSM_XSS_DECL(float)
PVSM_XSS_DECL(std::uint64_t) PVSM_XSS_DECL(std::int64_t) PVSM_XSS_DECL(double)
#undef PVSM_XSS_DECL
#endif

#if PVSM_BENCH_HAVE_ORIGAMI
// Origami (GPLv3, not bundled): u32 only, and its multi-thread path requires
// n >= 2^21 (below that it deadlocks). Its scratch buffers are allocated on
// the first call (absorbed by the warm-up) and its result is copied to `out`.
inline void origami_u32(std::uint32_t* input, std::uint32_t* output, std::size_t keyCount) {
    if (keyCount < (std::size_t{1} << 21)) throw std::domain_error("origami needs n >= 2^21");
    static std::vector<std::uint32_t> origamiOutput;
    static std::vector<std::uint32_t> kwayBuffer;
    origamiOutput.resize(keyCount + (1u << 20));
    kwayBuffer.assign(std::size_t(g_threads) * (8u << 20) / sizeof(std::uint32_t), 0);
    const std::uint32_t* sortedResult = origami_sorter::sort_multi_thread<std::uint32_t, Regtype>(
        input, origamiOutput.data(), keyCount, (ui)g_threads, (ui)g_threads, (ui)4, kwayBuffer.data());
    std::memcpy(output, sortedResult, keyCount * sizeof(std::uint32_t));
}
#endif


// Per-phase wall time of PVSM (ns): block sort, pivot selection, partitioning, bucket offsets, merge. Written by the
// pvsm_phases algorithm; main.cpp zeroes it before each timed call and records it. All zero for every other algorithm.
inline std::array<std::int64_t, 5> g_phase_ns{};

// The pipeline of PVSM::sort<B> (include/PVSM.hpp), phase by phase, with a clock between phases. Same objects, same order;
// only the timestamps are new. Each phase ends in a barrier, so wall-clock deltas are the phase times.
#ifdef PVSM_BENCH_HAVE_SKA
// ska_sort_copy leaves the result in the scratch buffer or in the input depending on the parity of its passes.
template <class T>
void ska_copy_sort(T* input, T* output, std::size_t keyCount) {
    if (!ska_sort_copy(input, input + keyCount, output)) std::copy(input, input + keyCount, output);
}
// Phase 1 of PVSM with ska_sort_copy as the per-block sort (the "ska fallback" experiment): same quotient split as
// PVSM::detail::blockSortPhase; the scratch for each block is the matching slice of `output`, which is idle until the merge.
template <std::size_t B, class T>
auto ska_block_sort_phase(T* input, T* output, std::size_t keyCount) {
    auto blocks = PVSM::detail::makeArray<B>([=](std::size_t blockIndex) -> PVSM::detail::Block<T> {
        return {input + blockIndex * keyCount / B, (blockIndex + 1) * keyCount / B - blockIndex * keyCount / B};
    });
    #pragma omp parallel for schedule(static)
    for (std::int64_t blockIndex = 0; blockIndex < std::int64_t(B); ++blockIndex) {
        const auto block   = blocks[std::size_t(blockIndex)];
        T*         scratch = output + (block.data() - input);
        if (ska_sort_copy(block.data(), block.data() + block.size(), scratch)) std::copy(scratch, scratch + block.size(), block.data());
    }
    return blocks;
}
#endif

// Output copy for the streaming-merge experiment: `nonTemporal` writes the 64-byte aligned middle of the destination with non-temporal stores
// (no read of the destination lines) and the unaligned head and tail with plain stores; otherwise a plain memcpy.
template <class T>
inline void copy_out(T* destination, const T* source, std::size_t keyCount, bool nonTemporal) {
    if (!nonTemporal) { std::memcpy(destination, source, keyCount * sizeof(T)); return; }
    namespace hn = hwy::HWY_NAMESPACE;
    const hn::ScalableTag<T> d;
    const std::size_t laneCount = hn::Lanes(d);
    std::size_t index = 0;
    while (index < keyCount && (reinterpret_cast<std::uintptr_t>(destination + index) & 63u) != 0) { destination[index] = source[index]; ++index; }
    for (; index + laneCount <= keyCount; index += laneCount) hn::Stream(hn::LoadU(d, source + index), d, destination + index);
    for (; index < keyCount; ++index) destination[index] = source[index];
    hwy::FlushStream();
}

// OutputMode: 0 = VMM::merge straight into the output (the paper's PVSM); 1 = the same tree through MergeStream into a cached chunk that is
// then copied to the output with plain stores (control); 2 = the same, copied with non-temporal stores.
template <std::size_t B, class T, bool Ska = false, bool Resort = false, int OutputMode = 0>
void pvsm_phases_sort(T* input, T* output, std::size_t keyCount) {
    namespace hn = hwy::HWY_NAMESPACE;
    namespace mergeDetail = hwy::HWY_NAMESPACE::vmm::detail;
    using Clock = std::chrono::steady_clock;
    const auto elapsedNanoseconds = [](Clock::time_point start, Clock::time_point end) { return std::int64_t(std::chrono::duration_cast<std::chrono::nanoseconds>(end - start).count()); };
    if (keyCount < B * B) { PVSM::sort<B>(input, output, keyCount); g_phase_ns = {}; return; }
    const hn::ScalableTag<T> d;
    const auto startTime = Clock::now();
    auto blocks = [&] {
#ifdef PVSM_BENCH_HAVE_SKA
        if constexpr (Ska) return ska_block_sort_phase<B>(input, output, keyCount);
        else
#endif
        return PVSM::detail::blockSortPhase(PVSM::detail::Count<B>{}, input, keyCount);
    }();
    const auto afterBlockSort = Clock::now();
    auto pivots = PVSM::detail::pivotSelectionPhase(blocks);
    const auto afterPivots = Clock::now();
    auto runs = PVSM::detail::partitioningPhase(blocks, pivots);
    const auto afterPartitioning = Clock::now();
    auto offsets = PVSM::detail::bucketOffsetsPhase(runs);
    const auto afterOffsets = Clock::now();
    PVSM::detail::parallelFor<PVSM::detail::Schedule::Dynamic>(PVSM::detail::Count<B>{}, [&](std::size_t bucketIndex) {
        if constexpr (Resort) {   // experiment: concatenate the B runs of this bucket into `output`, then VQSort them in place
            T*          destination  = output + offsets[bucketIndex];
            std::size_t writtenCount = 0;
            for (std::size_t blockIndex = 0; blockIndex < B; ++blockIndex) {
                const auto run = runs[blockIndex][bucketIndex];
                std::memcpy(destination + writtenCount, run.data(), run.size() * sizeof(T));
                writtenCount += run.size();
            }
            hwy::VQSort(destination, writtenCount, hwy::SortAscending());
            return;
        }
        std::vector<mergeDetail::RunSpan<hn::ScalableTag<T>>> spans(B);
        for (std::size_t blockIndex = 0; blockIndex < B; ++blockIndex) {
            const auto run = runs[blockIndex][bucketIndex];
            spans[blockIndex] = {run.data(), run.data() + run.size()};
        }
        if constexpr (OutputMode != 0) {
            constexpr std::size_t chunkSize = 16384;   // elements per chunk: 64 KiB (u32) or 128 KiB (u64), well inside L2
            mergeDetail::MergeStream<hn::ScalableTag<T>> stream(d, std::move(spans));
            std::vector<T> stageBuffer(chunkSize + 256);
            T* destination = output + offsets[bucketIndex];
            for (;;) {
                const std::size_t pulledCount = stream.pull(stageBuffer.data(), chunkSize);
                if (pulledCount == 0) break;
                copy_out(destination, stageBuffer.data(), pulledCount, OutputMode == 2);
                destination += pulledCount;
            }
            return;
        }
        mergeDetail::merge(d, std::move(spans), output + offsets[bucketIndex]);
    });
    const auto afterMerge = Clock::now();
    g_phase_ns = {elapsedNanoseconds(startTime, afterBlockSort), elapsedNanoseconds(afterBlockSort, afterPivots), elapsedNanoseconds(afterPivots, afterPartitioning),
                  elapsedNanoseconds(afterPartitioning, afterOffsets), elapsedNanoseconds(afterOffsets, afterMerge)};
}
// Traffic experiment: only the first phase of PVSM::sort<B> (each of the B blocks sorted in place in `input`), so that the DRAM
// traffic of the block sort can be measured apart from the rest. The output is partial and is not verified (verifiable = false).
template <std::size_t B, class T>
void pvsm_block_only(T* input, T*, std::size_t keyCount) {
    auto blocks = PVSM::detail::blockSortPhase(PVSM::detail::Count<B>{}, input, keyCount);
    asm volatile("" : : "r"(&blocks) : "memory");
}
template <class T>
void pvsm_block_auto(T* input, T* output, std::size_t keyCount) {
    const std::size_t buckets = PVSM::detail::activeProfile().bucketsFor<T>(keyCount);
    [&]<std::size_t... PowerIndex>(std::index_sequence<PowerIndex...>) {
        (void)(... || ((std::size_t{2} << PowerIndex) == buckets ? (pvsm_block_only<(std::size_t{2} << PowerIndex), T>(input, output, keyCount), true) : false));
    }(std::make_index_sequence<std::bit_width(PVSM::detail::MAX_AUTO_BUCKETS) - 1>{});
}

template <class T, bool Ska = false, bool Resort = false, int OutputMode = 0>
void pvsm_phases_auto(T* input, T* output, std::size_t keyCount) {
    const std::size_t buckets = PVSM::detail::activeProfile().bucketsFor<T>(keyCount);
    if (buckets <= 1) { PVSM::sort(input, output, keyCount); g_phase_ns = {}; return; }
    [&]<std::size_t... PowerIndex>(std::index_sequence<PowerIndex...>) {
        (void)(... || ((std::size_t{2} << PowerIndex) == buckets ? (pvsm_phases_sort<(std::size_t{2} << PowerIndex), T, Ska, Resort, OutputMode>(input, output, keyCount), true) : false));
    }(std::make_index_sequence<std::bit_width(PVSM::detail::MAX_AUTO_BUCKETS) - 1>{});
}

template <class T>
std::vector<Algo<T>> registry() {
    std::vector<Algo<T>> algorithms;

    // PVSM (the paper). Out of place: `in` is scratched, the result is in `out`.
    // V-pre (primary): `out` is allocated and touched before timing; only the sort is timed.
    algorithms.push_back({"pvsm", +[](T* input, T* output, std::size_t keyCount) { PVSM::sort(input, output, keyCount); }, false, true});
    // Fig. 3: same pipeline as "pvsm" with a clock between the phases (phase_ns column).
    algorithms.push_back({"pvsm_phases", +[](T* input, T* output, std::size_t keyCount) { pvsm_phases_auto(input, output, keyCount); }, false, true});
    // Post hoc experiment (output stores): same pipeline, merge through MergeStream with a cached chunk copied out with plain stores
    // (pvsm_sreg, control) or non-temporal stores (pvsm_snt). x86 only.
    algorithms.push_back({"pvsm_sreg", +[](T* input, T* output, std::size_t keyCount) { pvsm_phases_auto<T, false, false, 1>(input, output, keyCount); }, false, true});
    algorithms.push_back({"pvsm_snt", +[](T* input, T* output, std::size_t keyCount) { pvsm_phases_auto<T, false, false, 2>(input, output, keyCount); }, false, true});
    // Traffic experiment: block-sort phase only, same B rule (see pvsm_block_only). Run it with the traffic scripts, not for timing.
    algorithms.push_back({"blockonly", +[](T* input, T* output, std::size_t keyCount) { pvsm_block_auto(input, output, keyCount); }, true, true, nullptr, false});
#ifdef PVSM_BENCH_HAVE_SKA
    // Experiment: PVSM whose per-block sort is ska_sort_copy; and ska_sort_copy alone (single thread, out of place).
    algorithms.push_back({"pvsm_ska", +[](T* input, T* output, std::size_t keyCount) { pvsm_phases_auto<T, true>(input, output, keyCount); }, false, true});
    // Experiment: PVSM whose merge phase is "copy the runs contiguous + VQSort" instead of VMM::merge (the re-sort the merge study found faster at large K).
    algorithms.push_back({"pvsm_resort", +[](T* input, T* output, std::size_t keyCount) { pvsm_phases_auto<T, false, true>(input, output, keyCount); }, false, true});
    algorithms.push_back({"ska_copy", +[](T* input, T* output, std::size_t keyCount) { ska_copy_sort(input, output, keyCount); }, false, false});
#endif
    // V-res: identical call, but `out` loses its pages before every rep (prepare), so the first
    // touch (page faults) is paid inside the timed sort, as for a caller that has no buffer yet.
    // No copy-back: PVSM is out of place and is reported as such.
    algorithms.push_back({"pvsm_res", +[](T* input, T* output, std::size_t keyCount) { PVSM::sort(input, output, keyCount); }, false, true,
                 +[](T*, T* output, std::size_t keyCount) { release_pages(output, keyCount * sizeof(T)); }});
    // Same call under another name: the A/A control (two identical algorithms, run as different cells).
    algorithms.push_back({"pvsm_aa", +[](T* input, T* output, std::size_t keyCount) { PVSM::sort(input, output, keyCount); }, false, true});
    // Explicit bucket count B (H4: the automatic B against the oracle). 512 only for 4-byte keys:
    // sort<512, 8-byte> needs ~8.4 MB of stack.
#define PVSM_BENCH_B(B) \
    algorithms.push_back({"pvsm_b" #B, +[](T* input, T* output, std::size_t keyCount) { PVSM::sort<B>(input, output, keyCount); }, false, true});
    PVSM_BENCH_B(32) PVSM_BENCH_B(64) PVSM_BENCH_B(128) PVSM_BENCH_B(256)
    if constexpr (sizeof(T) <= 4) { PVSM_BENCH_B(512) }
#undef PVSM_BENCH_B

#if PVSM_BENCH_HAVE_IPS2RA
    // IPS2Ra: radix, in place, UNSIGNED integers only (its default key extractor asserts it). Thread count: the OpenMP team.
    if constexpr (std::is_unsigned_v<T>)
        algorithms.push_back({"ips2ra", +[](T* input, T*, std::size_t keyCount) { ips2ra::parallel::sort(input, input + keyCount); }, true, true});
    // Secondary: the same sorter object is reused, so its buffers are built once, as for ips4o_reuse and for the output buffer of PVSM.
    if constexpr (std::is_unsigned_v<T>)
        algorithms.push_back({"ips2ra_reuse", +[](T* input, T*, std::size_t keyCount) {
            static auto sorter = ips2ra::parallel::make_sorter<T*>(g_threads);
            sorter(input, input + keyCount);
        }, true, true});
#endif
#if PVSM_BENCH_HAVE_PARLAY
    // ParlayLib's integer sort ("PLIS" of Dong et al.): stable MSD radix, in place on the interface, unsigned keys.
    if constexpr (std::is_unsigned_v<T>)
        algorithms.push_back({"parlay_intsort", +[](T* input, T*, std::size_t keyCount) { parlay::integer_sort_inplace(parlay::make_slice(input, input + keyCount), [](T key) { return key; }); }, true, true});
#endif
#if PVSM_BENCH_HAVE_DTS
    // DovetailSort (Dong, Dhulipala, Gu, Sun, PPoPP'24): parallel MSD integer sort with heavy-key detection; unsigned keys.
    if constexpr (std::is_unsigned_v<T>)
        algorithms.push_back({"dtsort", +[](T* input, T*, std::size_t keyCount) { parlay::integer_sort_inplace2(parlay::make_slice(input, input + keyCount), [](T key) { return key; }); }, true, true});
#endif
    // Calibration only: does nothing. With --dist sorted the (already sorted) input passes verification, so the traffic measured around
    // a run is the harness' own (restoring the input and digesting the output) and can be subtracted in the roofline.
    algorithms.push_back({"noop", +[](T*, T*, std::size_t) {}, true, true});
    algorithms.push_back({"std_sort", +[](T* input, T*, std::size_t keyCount) { std::sort(input, input + keyCount); }, true, false});
    algorithms.push_back({"vqsort", +[](T* input, T*, std::size_t keyCount) { hwy::VQSort(input, keyCount, hwy::SortAscending()); }, true, false});

#if PVSM_BENCH_HAVE_PSTL
    algorithms.push_back({"std_par", +[](T* input, T*, std::size_t keyCount) { std::sort(std::execution::par_unseq, input, input + keyCount); }, true, true});
#endif
#if PVSM_BENCH_HAVE_GNUPAR
    // OpenMP multiway mergesort of libstdc++ parallel mode (same family as PVSM; uses g_threads via the tag).
    algorithms.push_back({"gnu_parallel", +[](T* input, T*, std::size_t keyCount) {
        __gnu_parallel::sort(input, input + keyCount, __gnu_parallel::multiway_mergesort_tag(unsigned(g_threads))); }, true, true});
#endif
#if PVSM_BENCH_HAVE_TBB
    algorithms.push_back({"tbb", +[](T* input, T*, std::size_t keyCount) { tbb::parallel_sort(input, input + keyCount); }, true, true});
#endif
#if PVSM_BENCH_HAVE_IPS4O
    algorithms.push_back({"ips4o", +[](T* input, T*, std::size_t keyCount) { ips4o::parallel::sort(input, input + keyCount, std::less<>{}, g_threads); }, true, true});
    // Secondary (pre-registration 6.5): the same sorter object is reused, so its buffers are built once.
    algorithms.push_back({"ips4o_reuse", +[](T* input, T*, std::size_t keyCount) {
        static auto sorter = ips4o::parallel::make_sorter<T*>(g_threads);
        sorter(input, input + keyCount);
    }, true, true});
#endif
#if PVSM_BENCH_HAVE_PARLAY
    algorithms.push_back({"parlay", +[](T* input, T*, std::size_t keyCount) { parlay::sort_inplace(parlay::make_slice(input, input + keyCount)); }, true, true});
#endif
#if PVSM_BENCH_HAVE_BOOST
    algorithms.push_back({"boost_bis", +[](T* input, T*, std::size_t keyCount) { boost::sort::block_indirect_sort(input, input + keyCount, g_threads); }, true, true});
#endif
#if PVSM_BENCH_HAVE_X86SIMDSORT
    if constexpr (sizeof(T) >= 4) {
        algorithms.push_back({"xss", +[](T* input, T*, std::size_t keyCount) { xss_seq(input, keyCount); }, true, false});
        algorithms.push_back({"xss_omp", +[](T* input, T*, std::size_t keyCount) { xss_omp(input, keyCount); }, true, true});
    }
#endif
#if PVSM_BENCH_HAVE_SVEQS
    // SVE-QS (Bramas, PeerJ CS 2021): in-place vectorized quicksort for SVE, vector-length agnostic; supports int (32 bit) and double only.
    // sveqs = its OpenMP task-queue parallel version (SortOmpPartition); sveqs_seq = one thread. Pilot baseline, outside the protocol.
    if constexpr (std::is_same_v<T, std::int32_t> || std::is_same_v<T, double>) {
        algorithms.push_back({"sveqs", +[](T* input, T*, std::size_t keyCount) { SortSVE::SortOmpPartition<T, std::size_t>(input, keyCount); }, true, true});
        algorithms.push_back({"sveqs_seq", +[](T* input, T*, std::size_t keyCount) { SortSVE::Sort<T, std::size_t>(input, keyCount); }, true, false});
    }
#endif
#if PVSM_BENCH_HAVE_ORIGAMI
    if constexpr (std::is_same_v<T, std::uint32_t>)
        algorithms.push_back({"origami", &origami_u32, false, true});
#endif
    return algorithms;
}

}  // namespace bench
