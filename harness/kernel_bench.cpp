// kernel_bench.cpp — pair (b) of the portability study at the kernel level: one binary SIMD merger written three ways
// with the SAME loop, so the only difference is how the vector operations are expressed.
//
//   kernel_bench --algo bin_hwy --type u32 --dist K2 --n 16777216 --reps 5 --warmup 2 --seed 0 --csv out.csv
//
// Input: two sorted runs of n/2 keys each (n a multiple of 2W), each followed by one block of the maximum value of the type
// (so the loop needs no end checks). One thread. The timed call merges the two runs into `out`.
//
// Algorithms (all out of place):
//   vmm            VMM::merge, the production kernel of PVSM (Highway, with end handling): context, not a pair member
//   bin_hwy        the simple loop with Highway operations and the library's RSwapAD network (what PVSM runs)
//   bin_hwy_shuf   the same loop and network with Highway, but partners obtained with in-lane shuffles instead of one general permutation
//   bin_intr       the same loop with AVX-512 intrinsics, a direct translation of the Highway network (vpermd + masked min)
//   bin_intr_opt   the same loop with AVX-512 intrinsics as an expert would write it (in-lane shuffles instead of vpermd)
// The intrinsic variants exist only when compiled with AVX-512F (they are absent from --list otherwise).
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <limits>
#include <cstring>
#include <map>
#include <span>
#include <string>
#include <utility>
#include <vector>

#if defined(__ARM_NEON)
#include <arm_neon.h>
#define PVSM_BENCH_HAVE_NEON 1
#endif
#if defined(__ARM_FEATURE_SVE2) && defined(__ARM_FEATURE_SVE_BITS) && __ARM_FEATURE_SVE_BITS == 128
#include <arm_sve.h>
#define PVSM_BENCH_HAVE_SVE128 1
#endif
#if defined(__AVX512F__)
#include <immintrin.h>
#define PVSM_BENCH_HAVE_INTR 1
#endif

#include "PVSM.hpp"
#include "generators.hpp"
#include "report.hpp"
#include "timing.hpp"

namespace {
using namespace bench;
namespace hn = hwy::HWY_NAMESPACE;

template <class T>
struct MergeInput {
    std::vector<T> firstRun, secondRun;   // each run followed by one sentinel block
    std::size_t firstRunSize  = 0;
    std::size_t secondRunSize = 0;
    VMM::Runs<T> runs;
};

// ---- the shared loop ----------------------------------------------------------------------------------------------
template <class T>
inline void routeToSmallerHead(const T*& loadFrom, const T*& otherRun) {   // loadFrom <- the run with the smaller head, branch-free (xor mask)
    const std::uintptr_t addressDifference = reinterpret_cast<std::uintptr_t>(loadFrom) ^ reinterpret_cast<std::uintptr_t>(otherRun);
    const std::uintptr_t swapMask          = std::uintptr_t(0) - std::uintptr_t(*otherRun < *loadFrom);
    loadFrom = reinterpret_cast<const T*>(reinterpret_cast<std::uintptr_t>(loadFrom) ^ (addressDifference & swapMask));
    otherRun = reinterpret_cast<const T*>(reinterpret_cast<std::uintptr_t>(otherRun) ^ (addressDifference & swapMask));
}

template <class T, class Operations>
void mergeSimple(MergeInput<T>& input, T* output) {
    constexpr std::size_t laneCount = Operations::laneCount;
    const T*          firstCursor   = input.firstRun.data();
    const T*          secondCursor  = input.secondRun.data();
    const std::size_t blockCount    = (input.firstRunSize + input.secondRunSize) / laneCount;
    if (*secondCursor < *firstCursor) std::swap(firstCursor, secondCursor);
    auto carry = Operations::reverse(Operations::load(firstCursor));   // the laneCount largest keys in flight, descending
    firstCursor += laneCount;
    const T* loadFrom = firstCursor;
    const T* otherRun = secondCursor;
    routeToSmallerHead(loadFrom, otherRun);
    for (std::size_t blockIndex = 1; blockIndex < blockCount; ++blockIndex) {
        auto block = Operations::load(loadFrom);
        loadFrom += laneCount;
        Operations::network(block, carry);                              // block <- laneCount smallest (ascending), carry <- laneCount largest (descending)
        Operations::store(output, block);
        output += laneCount;
        routeToSmallerHead(loadFrom, otherRun);
    }
    Operations::store(output, Operations::reverse(carry));
}

// ---- Highway operations --------------------------------------------------------------------------------------------
template <class T>
struct HighwayOperations {
    using D = hn::ScalableTag<T>;
    using V = hn::Vec<D>;
    static constexpr std::size_t laneCount = HWY_MAX_LANES_D(D);
    static V    load(const T* address)       { return hn::LoadU(D(), address); }
    static void store(T* address, V vector)  { hn::StoreU(vector, D(), address); }
    static V    reverse(V vector)            { return hn::Reverse(D(), vector); }
    static void network(V& block, V& carry)  { hwy::HWY_NAMESPACE::vmm::detail::RSwapAD(block, carry); }
};

// ---- Highway operations with in-lane shuffles --------------------------------------------------------------------------
// Same network, but the compare-exchange partner of each lane comes from the cheap fixed shuffles Highway offers (swap lanes inside a
// 128-bit block, swap adjacent blocks, swap the two halves) instead of one general lane permutation per half-cleaner stage.
template <class T>
struct HighwayShuffleOperations : HighwayOperations<T> {
    using D = typename HighwayOperations<T>::D;
    using V = typename HighwayOperations<T>::V;
    static constexpr std::size_t laneCount = HighwayOperations<T>::laneCount;
    template <std::size_t Stride>
    static V partnerOf(V vector) {
        constexpr std::size_t lanesPerBlock = 16 / sizeof(T);   // lanes per 128-bit block
        if constexpr (Stride < lanesPerBlock) {
            if constexpr (sizeof(T) == 4) { if constexpr (Stride == 1) return hn::Shuffle2301(vector); else return hn::Shuffle1032(vector); }
            else return hn::Shuffle01(vector);
        } else if constexpr (Stride == lanesPerBlock) {
            return hn::SwapAdjacentBlocks(vector);
        } else {
            return hn::ConcatLowerUpper(D(), vector, vector);   // Stride = laneCount/2 on 512-bit vectors: swap the two halves
        }
    }
    template <std::size_t Stride, bool Ascending>
    static V halfCleaner(V vector) {
        const D                       d;
        const hn::RebindToUnsigned<D> du;
        using TU = hn::TFromD<decltype(du)>;
        const auto strideBit   = hn::And(hn::Iota(du, 0), hn::Set(du, TU(Stride)));
        const auto takesMinimum = Ascending ? hn::RebindMask(d, hn::Eq(strideBit, hn::Zero(du))) : hn::RebindMask(d, hn::Ne(strideBit, hn::Zero(du)));
        const V    partnerVector = partnerOf<Stride>(vector);
        return hn::MaskedMinOr(hn::Max(vector, partnerVector), takesMinimum, vector, partnerVector);
    }
    template <std::size_t Stride, bool Ascending>
    static void bitonicMerge(V& vector) { if constexpr (Stride != 0) { vector = halfCleaner<Stride, Ascending>(vector); bitonicMerge<Stride / 2, Ascending>(vector); } }
    static void network(V& block, V& carry) {
        V mins = hn::Min(block, carry);
        V maxs = hn::Max(block, carry);
        bitonicMerge<laneCount / 2, true>(mins);
        bitonicMerge<laneCount / 2, false>(maxs);
        block = mins;
        carry = maxs;
    }
};

#ifdef PVSM_BENCH_HAVE_NEON
// ---- NEON intrinsics (u32, 128-bit vectors: the vector length of Graviton5's SVE2) ----------------------------------------
// The same loop and network written the way an expert writes it for 4 lanes: reverse = rev64 + ext, partners = rev64 (Stride 1) and ext (Stride 2),
// min/max of each lane pair and a bitwise select. No table lookup.
struct Neon32Operations {
    using T = std::uint32_t;
    using V = uint32x4_t;
    static constexpr std::size_t laneCount = 4;
    static V    load(const T* address)      { return vld1q_u32(address); }
    static void store(T* address, V vector) { vst1q_u32(address, vector); }
    static V    reverse(V vector)           { return vextq_u32(vrev64q_u32(vector), vrev64q_u32(vector), 2); }
    template <std::size_t Stride, bool Ascending>
    static V halfCleaner(V vector) {
        const V partnerVector = (Stride == 1) ? vrev64q_u32(vector) : vextq_u32(vector, vector, 2);
        // lanes whose stride bit is clear keep the minimum when ascending, the maximum when descending
        alignas(16) static constexpr std::uint32_t strideOneMask[4] = {~0u, 0u, ~0u, 0u};   // Stride = 1: lanes 0 and 2 have bit 0 clear
        alignas(16) static constexpr std::uint32_t strideTwoMask[4] = {~0u, ~0u, 0u, 0u};   // Stride = 2: lanes 0 and 1 have bit 1 clear
        const V keepsMinimumMask = vld1q_u32(Stride == 1 ? strideOneMask : strideTwoMask);
        const V minimums         = vminq_u32(vector, partnerVector);
        const V maximums         = vmaxq_u32(vector, partnerVector);
        return Ascending ? vbslq_u32(keepsMinimumMask, minimums, maximums) : vbslq_u32(keepsMinimumMask, maximums, minimums);
    }
    template <bool Ascending>
    static V bitonicMerge(V vector) { return halfCleaner<1, Ascending>(halfCleaner<2, Ascending>(vector)); }
    static void network(V& block, V& carry) {
        const V mins = vminq_u32(block, carry);
        const V maxs = vmaxq_u32(block, carry);
        block = bitonicMerge<true>(mins);
        carry = bitonicMerge<false>(maxs);
    }
};

// ---- NEON, second version for u32: the blend after min/max is a permutation (trn / combine), no mask and no select ------------------------
struct Neon32PermuteOperations {
    using T = std::uint32_t;
    using V = uint32x4_t;
    static constexpr std::size_t laneCount = 4;
    static V    load(const T* address)      { return vld1q_u32(address); }
    static void store(T* address, V vector) { vst1q_u32(address, vector); }
    static V    reverse(V vector)           { const V reversedPairs = vrev64q_u32(vector); return vextq_u32(reversedPairs, reversedPairs, 2); }
    template <std::size_t Stride, bool Ascending>
    static V halfCleaner(V vector) {
        if constexpr (Stride == 1) {
            const V partnerVector = vrev64q_u32(vector);
            const V minimums      = vminq_u32(vector, partnerVector);
            const V maximums      = vmaxq_u32(vector, partnerVector);
            return Ascending ? vtrn1q_u32(minimums, maximums) : vtrn1q_u32(maximums, minimums);   // (min01, max01, min23, max23)
        } else {
            const V partnerVector = vextq_u32(vector, vector, 2);
            const V minimums      = vminq_u32(vector, partnerVector);
            const V maximums      = vmaxq_u32(vector, partnerVector);
            return Ascending ? vcombine_u32(vget_low_u32(minimums), vget_high_u32(maximums)) : vcombine_u32(vget_low_u32(maximums), vget_high_u32(minimums));
        }
    }
    template <bool Ascending>
    static V bitonicMerge(V vector) { return halfCleaner<1, Ascending>(halfCleaner<2, Ascending>(vector)); }
    static void network(V& block, V& carry) {
        const V mins = vminq_u32(block, carry);
        const V maxs = vmaxq_u32(block, carry);
        block = bitonicMerge<true>(mins);
        carry = bitonicMerge<false>(maxs);
    }
};

// ---- NEON for u64 (2 lanes): NEON has no 64-bit unsigned min/max, so each one is a compare and a select --------------------------------------
struct Neon64Operations {
    using T = std::uint64_t;
    using V = uint64x2_t;
    static constexpr std::size_t laneCount = 2;
    static V    load(const T* address)      { return vld1q_u64(address); }
    static void store(T* address, V vector) { vst1q_u64(address, vector); }
    static V    reverse(V vector)           { return vextq_u64(vector, vector, 1); }
    static V    minimum(V first, V second)  { return vbslq_u64(vcgtq_u64(first, second), second, first); }
    static V    maximum(V first, V second)  { return vbslq_u64(vcgtq_u64(first, second), first, second); }
    template <bool Ascending>
    static V bitonicMerge(V vector) {
        const V partnerVector = vextq_u64(vector, vector, 1);
        const V minimums      = minimum(vector, partnerVector);
        const V maximums      = maximum(vector, partnerVector);
        return Ascending ? vcombine_u64(vget_low_u64(minimums), vget_high_u64(maximums)) : vcombine_u64(vget_low_u64(maximums), vget_high_u64(minimums));
    }
    static void network(V& block, V& carry) {
        const V mins = minimum(block, carry);
        const V maxs = maximum(block, carry);
        block = bitonicMerge<true>(mins);
        carry = bitonicMerge<false>(maxs);
    }
};
#endif

#ifdef PVSM_BENCH_HAVE_SVE128
// ---- SVE2 ACLE at 128 bits: svext / svrevw for the partners, svsel with a constant predicate, svmin / svmax (also for 64 bits) ---------------
struct Sve32Operations {
    using T = std::uint32_t;
    using V = svuint32_t;
    static constexpr std::size_t laneCount = 4;
    static V    load(const T* address)      { return svld1_u32(svptrue_b32(), address); }
    static void store(T* address, V vector) { svst1_u32(svptrue_b32(), address, vector); }
    static V    reverse(V vector)           { return svrev_u32(vector); }
    template <std::size_t Stride, bool Ascending>
    static V halfCleaner(V vector) {
        const svbool_t allLanes        = svptrue_b32();
        const V        partnerVector   = (Stride == 1) ? svreinterpret_u32_u64(svrevw_u64_x(svptrue_b64(), svreinterpret_u64_u32(vector))) : svext_u32(vector, vector, 2);
        const svbool_t takesMinimum    = (Stride == 1) ? svdupq_n_b32(true, false, true, false) : svdupq_n_b32(true, true, false, false);
        const V        minimums        = svmin_u32_x(allLanes, vector, partnerVector);
        const V        maximums        = svmax_u32_x(allLanes, vector, partnerVector);
        return Ascending ? svsel_u32(takesMinimum, minimums, maximums) : svsel_u32(takesMinimum, maximums, minimums);
    }
    template <bool Ascending>
    static V bitonicMerge(V vector) { return halfCleaner<1, Ascending>(halfCleaner<2, Ascending>(vector)); }
    static void network(V& block, V& carry) {
        const svbool_t allLanes = svptrue_b32();
        const V        mins     = svmin_u32_x(allLanes, block, carry);
        const V        maxs     = svmax_u32_x(allLanes, block, carry);
        block = bitonicMerge<true>(mins);
        carry = bitonicMerge<false>(maxs);
    }
};

struct Sve64Operations {
    using T = std::uint64_t;
    using V = svuint64_t;
    static constexpr std::size_t laneCount = 2;
    static V    load(const T* address)      { return svld1_u64(svptrue_b64(), address); }
    static void store(T* address, V vector) { svst1_u64(svptrue_b64(), address, vector); }
    static V    reverse(V vector)           { return svrev_u64(vector); }
    template <bool Ascending>
    static V bitonicMerge(V vector) {
        const svbool_t allLanes      = svptrue_b64();
        const V        partnerVector = svext_u64(vector, vector, 1);
        const svbool_t takesMinimum  = svdupq_n_b64(true, false);
        const V        minimums      = svmin_u64_x(allLanes, vector, partnerVector);
        const V        maximums      = svmax_u64_x(allLanes, vector, partnerVector);
        return Ascending ? svsel_u64(takesMinimum, minimums, maximums) : svsel_u64(takesMinimum, maximums, minimums);
    }
    static void network(V& block, V& carry) {
        const svbool_t allLanes = svptrue_b64();
        const V        mins     = svmin_u64_x(allLanes, block, carry);
        const V        maxs     = svmax_u64_x(allLanes, block, carry);
        block = bitonicMerge<true>(mins);
        carry = bitonicMerge<false>(maxs);
    }
};
#endif

#ifdef PVSM_BENCH_HAVE_INTR
// ---- AVX-512 intrinsics ---------------------------------------------------------------------------------------------
template <class T, std::size_t LaneCount>
struct PartnerIndices {                           // lane i holds i ^ stride: the compare-exchange partner of lane i
    alignas(64) T lanes[LaneCount];
    explicit constexpr PartnerIndices(std::size_t stride) : lanes{} { for (std::size_t lane = 0; lane < LaneCount; ++lane) lanes[lane] = T(lane ^ stride); }
};
constexpr std::uint32_t takeMinimumMask(std::size_t stride, std::size_t laneCount, bool ascending) {   // bit i set: lane i keeps the minimum
    std::uint32_t mask = 0;
    for (std::size_t lane = 0; lane < laneCount; ++lane) if (((lane & stride) == 0) == ascending) mask |= std::uint32_t(1) << lane;
    return mask;
}

template <bool Expert>
struct Avx512Operations32 {
    using T = std::uint32_t;
    using V = __m512i;
    static constexpr std::size_t laneCount = 16;
    static V    load(const T* address)      { return _mm512_loadu_si512(address); }
    static void store(T* address, V vector) { _mm512_storeu_si512(address, vector); }
    static V    reverse(V vector) {
        alignas(64) static constexpr PartnerIndices<T, 16> reverseIndices(15);   // i ^ 15 = 15 - i
        return _mm512_permutexvar_epi32(_mm512_load_si512(reverseIndices.lanes), vector);
    }
    template <std::size_t Stride>
    static V partnerOf(V vector) {
        if constexpr (Expert) {
            if constexpr (Stride == 1) return _mm512_shuffle_epi32(vector, _MM_PERM_CDAB);
            else if constexpr (Stride == 2) return _mm512_shuffle_epi32(vector, _MM_PERM_BADC);
            else if constexpr (Stride == 4) return _mm512_shuffle_i32x4(vector, vector, 0xB1);
            else return _mm512_shuffle_i32x4(vector, vector, 0x4E);
        } else {
            alignas(64) static constexpr PartnerIndices<T, 16> partnerIndices(Stride);
            return _mm512_permutexvar_epi32(_mm512_load_si512(partnerIndices.lanes), vector);
        }
    }
    template <std::size_t Stride, bool Ascending>
    static V halfCleaner(V vector) {
        const V partnerVector = partnerOf<Stride>(vector);
        constexpr __mmask16 takesMinimum = __mmask16(takeMinimumMask(Stride, 16, Ascending));
        return _mm512_mask_min_epu32(_mm512_max_epu32(vector, partnerVector), takesMinimum, vector, partnerVector);
    }
    template <bool Ascending>
    static V bitonicMerge(V vector) { return halfCleaner<1, Ascending>(halfCleaner<2, Ascending>(halfCleaner<4, Ascending>(halfCleaner<8, Ascending>(vector)))); }
    static void network(V& block, V& carry) {
        const V mins = _mm512_min_epu32(block, carry);
        const V maxs = _mm512_max_epu32(block, carry);
        block = bitonicMerge<true>(mins);
        carry = bitonicMerge<false>(maxs);
    }
};

template <bool Expert>
struct Avx512Operations64 {
    using T = std::uint64_t;
    using V = __m512i;
    static constexpr std::size_t laneCount = 8;
    static V    load(const T* address)      { return _mm512_loadu_si512(address); }
    static void store(T* address, V vector) { _mm512_storeu_si512(address, vector); }
    static V    reverse(V vector) {
        alignas(64) static constexpr PartnerIndices<T, 8> reverseIndices(7);
        return _mm512_permutexvar_epi64(_mm512_load_si512(reverseIndices.lanes), vector);
    }
    template <std::size_t Stride>
    static V partnerOf(V vector) {
        if constexpr (Expert) {
            if constexpr (Stride == 1) return _mm512_shuffle_epi32(vector, _MM_PERM_BADC);
            else if constexpr (Stride == 2) return _mm512_shuffle_i64x2(vector, vector, 0xB1);
            else return _mm512_shuffle_i64x2(vector, vector, 0x4E);
        } else {
            alignas(64) static constexpr PartnerIndices<T, 8> partnerIndices(Stride);
            return _mm512_permutexvar_epi64(_mm512_load_si512(partnerIndices.lanes), vector);
        }
    }
    template <std::size_t Stride, bool Ascending>
    static V halfCleaner(V vector) {
        const V partnerVector = partnerOf<Stride>(vector);
        constexpr __mmask8 takesMinimum = __mmask8(takeMinimumMask(Stride, 8, Ascending));
        return _mm512_mask_min_epu64(_mm512_max_epu64(vector, partnerVector), takesMinimum, vector, partnerVector);
    }
    template <bool Ascending>
    static V bitonicMerge(V vector) { return halfCleaner<1, Ascending>(halfCleaner<2, Ascending>(halfCleaner<4, Ascending>(vector))); }
    static void network(V& block, V& carry) {
        const V mins = _mm512_min_epu64(block, carry);
        const V maxs = _mm512_max_epu64(block, carry);
        block = bitonicMerge<true>(mins);
        carry = bitonicMerge<false>(maxs);
    }
};
#endif

template <class T>
using MergeFn = void (*)(MergeInput<T>&, T*);

template <class T>
void runVmm(MergeInput<T>& input, T* output) { VMM::merge(input.runs, output); }

template <class T>
MergeFn<T> find(const std::string& algorithm) {
    if (algorithm == "vmm") return runVmm<T>;
    if (algorithm == "bin_hwy") return mergeSimple<T, HighwayOperations<T>>;
    if (algorithm == "bin_hwy_shuf") return mergeSimple<T, HighwayShuffleOperations<T>>;
#ifdef PVSM_BENCH_HAVE_NEON
    if constexpr (sizeof(T) == 4) {
        if (algorithm == "bin_neon")  return mergeSimple<T, Neon32Operations>;
        if (algorithm == "bin_neon2") return mergeSimple<T, Neon32PermuteOperations>;
    } else {
        if (algorithm == "bin_neon") return mergeSimple<T, Neon64Operations>;
    }
#endif
#ifdef PVSM_BENCH_HAVE_SVE128
    if constexpr (sizeof(T) == 4) { if (algorithm == "bin_sve") return mergeSimple<T, Sve32Operations>; }
    else { if (algorithm == "bin_sve") return mergeSimple<T, Sve64Operations>; }
#endif
#ifdef PVSM_BENCH_HAVE_INTR
    if constexpr (sizeof(T) == 4) {
        if (algorithm == "bin_intr")     return mergeSimple<T, Avx512Operations32<false>>;
        if (algorithm == "bin_intr_opt") return mergeSimple<T, Avx512Operations32<true>>;
    } else {
        if (algorithm == "bin_intr")     return mergeSimple<T, Avx512Operations64<false>>;
        if (algorithm == "bin_intr_opt") return mergeSimple<T, Avx512Operations64<true>>;
    }
#endif
    return nullptr;
}

template <class T>
int run(const std::map<std::string, std::string>& options) {
    const std::string algo = options.at("--algo"), type = options.at("--type"), dist = options.at("--dist");
    const std::uint64_t n = std::stoull(options.at("--n")), seed = options.count("--seed") ? std::stoull(options.at("--seed")) : 0;
    const int reps = std::stoi(options.at("--reps")), warmup = std::stoi(options.at("--warmup"));
    const MergeFn<T> mergeFunction = find<T>(algo);
    if (!mergeFunction) { std::fprintf(stderr, "unknown algorithm %s\n", algo.c_str()); return 3; }
    constexpr std::size_t laneCount = HighwayOperations<T>::laneCount;
    if (n % (2 * laneCount) != 0 || n < 4 * laneCount) { std::fprintf(stderr, "n must be a multiple of 2W=%zu\n", 2 * laneCount); return 2; }

    MergeInput<T> input; input.firstRunSize = input.secondRunSize = n / 2;
    const T maxValue = std::numeric_limits<T>::max();
    std::vector<T> all(n);
    for (std::size_t i = 0; i < n; ++i) {
        const std::uint64_t h = hash64(i + (seed + 1) * 0xD1B54A32D192ED03ull);
        std::memcpy(&all[i], &h, sizeof(T));
        if (all[i] == maxValue) all[i] = maxValue - 1;   // keep the sentinel strictly larger than every key
    }
    input.firstRun.assign(all.begin(), all.begin() + input.firstRunSize); input.secondRun.assign(all.begin() + input.firstRunSize, all.end());
    hwy::VQSort(input.firstRun.data(), input.firstRunSize, hwy::SortAscending());
    hwy::VQSort(input.secondRun.data(), input.secondRunSize, hwy::SortAscending());
    input.firstRun.resize(input.firstRunSize + laneCount, maxValue); input.secondRun.resize(input.secondRunSize + laneCount, maxValue);          // sentinel block after each run (resize keeps the data)
    input.runs.push_back(std::span<T>(input.firstRun.data(), input.firstRunSize)); input.runs.push_back(std::span<T>(input.secondRun.data(), input.secondRunSize));
    const Fingerprint expected = fingerprint(all.data(), n, 1);
    GuardedBuffer<T> out(n);

    struct Rep { std::int64_t ns; long nivcsw, minflt; bool ok, full; Digest d; long long energy_uj; };
    const RaplPackage rapl;
    bool haveReference = false; Digest referenceDigest{};
    auto runOneRepetition = [&]() -> Rep {
        const long cs0 = involuntary_switches(), pf0 = minor_faults();
        const long long e0 = rapl.read();
        const auto t0 = Clock::now();
        mergeFunction(input, out.data());
        const auto t1 = Clock::now();
        const long long e1 = rapl.read();
        const long cs1 = involuntary_switches(), pf1 = minor_faults();
        bool ok = out.guard_intact();
        const bool full = !haveReference;
        if (full) ok = ok && is_sorted_ascending(out.data(), n, 1) && fingerprint(out.data(), n, 1) == expected;
        const Digest d = output_digest(out.data(), n, 1);
        if (full) { referenceDigest = d; haveReference = ok; } else ok = ok && d == referenceDigest;
        return {elapsed_ns(t0, t1), cs1 - cs0, pf1 - pf0, ok, full, d, rapl.delta(e0, e1)};
    };
    std::vector<Rep> repetitionResults;
    for (int w = 0; w < warmup; ++w) if (!runOneRepetition().ok) { std::fprintf(stderr, "warm-up produced wrong output\n"); return 1; }
    for (int r = 0; r < reps; ++r) repetitionResults.push_back(runOneRepetition());

    const Meta meta = collect_meta();
    CsvWriter csv(options.at("--csv"));
    bool all_ok = true; std::vector<double> timesMs;
    for (int r = 0; r < reps; ++r) {
        csv.write(meta, Row{algo, type, dist, false, false, 2.0, n, seed, 1, warmup, r, 0, repetitionResults[r].ns, repetitionResults[r].nivcsw, repetitionResults[r].ok, repetitionResults[r].full,
                            repetitionResults[r].d.sumHash, repetitionResults[r].d.rotatedXorHash, 0, repetitionResults[r].minflt, peak_rss_kb(), repetitionResults[r].energy_uj, std::string()});
        all_ok = all_ok && repetitionResults[r].ok; timesMs.push_back(double(repetitionResults[r].ns) * 1e-6);
    }
    const Summary s = summarize(timesMs);
    std::fprintf(stderr, "%-14s %-4s %-4s n=%-10llu median %9.3f timesMs  min %.3f  %.3f ns/elem  %s\n", algo.c_str(), type.c_str(), dist.c_str(),
                 (unsigned long long)n, s.median, s.min, s.median * 1e6 / double(n), all_ok ? "ok" : "WRONG OUTPUT");
    return all_ok ? 0 : 1;
}
}  // namespace

int main(int argc, char** argv) {
    std::map<std::string, std::string> options;
    for (int i = 1; i < argc; ++i) {
        const std::string argument = argv[i];
        if (argument == "--version") { std::printf("git=%s src_sha256=%s versions=%s\n", PVSM_BENCH_GIT, PVSM_BENCH_SRC_SHA256, PVSM_BENCH_VERSIONS); return 0; }
        if (argument == "--list") {
            for (const char* t : {"u32", "u64"}) {
                for (const char* a : {"vmm", "bin_hwy", "bin_hwy_shuf"}) std::printf("%-6s %-14s %-12s %s\n", t, a, "out-of-place", "sequential");
#ifdef PVSM_BENCH_HAVE_NEON
                std::printf("%-6s %-14s %-12s %s\n", t, "bin_neon", "out-of-place", "sequential");
                if (std::string(t) == "u32") std::printf("%-6s %-14s %-12s %s\n", t, "bin_neon2", "out-of-place", "sequential");
#endif
#ifdef PVSM_BENCH_HAVE_SVE128
                std::printf("%-6s %-14s %-12s %s\n", t, "bin_sve", "out-of-place", "sequential");
#endif
#ifdef PVSM_BENCH_HAVE_INTR
                for (const char* a : {"bin_intr", "bin_intr_opt"}) std::printf("%-6s %-14s %-12s %s\n", t, a, "out-of-place", "sequential");
#endif
            }
            return 0;
        }
        if (i + 1 >= argc) { std::fprintf(stderr, "missing value for %s\n", argument.c_str()); return 2; }
        if (argument == "--threads") { ++i; continue; }
        options[argument] = argv[++i];
    }
    for (const char* need : {"--algo", "--type", "--dist", "--n", "--reps", "--warmup", "--csv"})
        if (!options.count(need)) { std::fprintf(stderr, "missing %s\n", need); return 2; }
    const std::string& type = options["--type"];
    if (type == "u32") return run<std::uint32_t>(options);
    if (type == "u64") return run<std::uint64_t>(options);
    std::fprintf(stderr, "type must be u32 or u64\n");
    return 2;
}
