// timing.hpp — clock, output verification, cache flush and summary statistics.
#pragma once

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>
#include <cstdio>
#include <cstdlib>
#if defined(__linux__)
#include <fcntl.h>
#include <unistd.h>
#endif

#if defined(_OPENMP)
#include <omp.h>
#endif

#if defined(__unix__) || defined(__APPLE__)
#include <sys/resource.h>
#endif

#include "generators.hpp"  // hash64

namespace bench {

using Clock = std::chrono::steady_clock;
static_assert(Clock::is_steady, "the timer must be monotonic");

inline std::int64_t elapsed_ns(Clock::time_point start, Clock::time_point end) {
    return std::chrono::duration_cast<std::chrono::nanoseconds>(end - start).count();
}

// Involuntary context switches of this process so far (all threads); -1 where
// the OS does not expose it (Windows). A jump during a rep flags interference.
inline long involuntary_switches() {
#if defined(__unix__) || defined(__APPLE__)
    rusage usage{};
    getrusage(RUSAGE_SELF, &usage);
    return usage.ru_nivcsw;
#else
    return -1;
#endif
}

// Minor page faults of this process so far, and its peak resident set in KiB (-1 where unavailable).
inline long minor_faults() {
#if defined(__unix__) || defined(__APPLE__)
    rusage usage{};
    getrusage(RUSAGE_SELF, &usage);
    return usage.ru_minflt;
#else
    return -1;
#endif
}
inline long peak_rss_kb() {
#if defined(__linux__)
    rusage usage{};
    getrusage(RUSAGE_SELF, &usage);
    return usage.ru_maxrss;
#else
    return -1;
#endif
}

// ---- CPU package energy (RAPL, Linux) --------------------------------------------------------------------
// energy_uj of package-0 is a wrapping counter in microjoules. It is readable by root only on some
// kernels (the campaign scripts chmod it). Only the package domain is read: the "core" domain is a
// subset of it and must not be added. read() returns -1 if the counter is unavailable.
class RaplPackage {
public:
    RaplPackage() {
#if defined(__linux__)
        fd_ = ::open("/sys/class/powercap/intel-rapl:0/energy_uj", O_RDONLY);
        if (fd_ >= 0) {
            if (std::FILE* rangeFile = std::fopen("/sys/class/powercap/intel-rapl:0/max_energy_range_uj", "r")) {
                unsigned long long rangeValue = 0;
                if (std::fscanf(rangeFile, "%llu", &rangeValue) == 1) range_ = rangeValue;
                std::fclose(rangeFile);
            }
        }
#endif
    }
    ~RaplPackage() {
#if defined(__linux__)
        if (fd_ >= 0) ::close(fd_);
#endif
    }
    long long read() const {
#if defined(__linux__)
        if (fd_ < 0) return -1;
        char text[40] = {};
        const ssize_t bytesRead = ::pread(fd_, text, sizeof text - 1, 0);
        return bytesRead > 0 ? std::strtoll(text, nullptr, 10) : -1;
#else
        return -1;
#endif
    }
    // Microjoules between two reads, handling one wrap of the counter; -1 if either read failed.
    long long delta(long long before, long long after) const {
        if (before < 0 || after < 0) return -1;
        return after >= before ? after - before : static_cast<long long>(range_) - before + after;
    }
private:
    int fd_ = -1;
    unsigned long long range_ = 0;
};

// ---- Verification ---------------------------------------------------------
// The output must be (1) ordered by T's operator< and (2) a permutation of the
// input. (2) is checked with an order-independent fingerprint of the multiset
// of bit patterns: count, sum and xor of hash64(bits). A lost or duplicated key
// changes sum and xor except with probability ~2^-64.

struct Fingerprint {
    std::uint64_t count = 0;
    std::uint64_t sum = 0;
    std::uint64_t xorValue = 0;
    bool operator==(const Fingerprint&) const = default;
};

// Verification runs OUTSIDE the timed region, on `threads` OpenMP threads (the same team size as
// the algorithm under test, so a T=1 cell never wakes extra threads). Sums and xors are
// commutative, so the result does not depend on how the range is split.
template <class T>
Fingerprint fingerprint(const T* keys, std::size_t keyCount, int threads = 1) {
    std::uint64_t sum      = 0;
    std::uint64_t xorValue = 0;
    const long long length = static_cast<long long>(keyCount);
    #pragma omp parallel for num_threads(threads) schedule(static) reduction(+ : sum) reduction(^ : xorValue)
    for (long long index = 0; index < length; ++index) {
        std::uint64_t bits = 0;
        std::memcpy(&bits, &keys[index], sizeof(T));
        const std::uint64_t keyHash = hash64(bits);
        sum      += keyHash;
        xorValue ^= keyHash;
    }
    return {keyCount, sum, xorValue};
}

template <class T>
bool is_sorted_ascending(const T* keys, std::size_t keyCount, int threads = 1) {
    bool isSorted = true;
    const long long length = static_cast<long long>(keyCount);
    // uses T's operator<; the inputs contain no NaN
    #pragma omp parallel for num_threads(threads) schedule(static) reduction(&& : isSorted)
    for (long long index = 1; index < length; ++index) isSorted = isSorted && !(keys[index] < keys[index - 1]);
    return isSorted;
}

// Position-sensitive digest of an array: sum and xor of hash64(bits ^ i*golden). Two sorted
// outputs of the same input are bit-identical, so equal digests mean equal arrays (collision
// chance ~2^-128). Used to check reps 1.. against the output of the fully verified first rep.
struct Digest {
    std::uint64_t sumHash = 0;
    std::uint64_t rotatedXorHash = 0;
    bool operator==(const Digest&) const = default;
};

template <class T>
Digest output_digest(const T* keys, std::size_t keyCount, int threads = 1) {
    std::uint64_t sumHash         = 0;
    std::uint64_t rotatedXorHash  = 0;
    const long long length = static_cast<long long>(keyCount);
    #pragma omp parallel for num_threads(threads) schedule(static) reduction(+ : sumHash) reduction(^ : rotatedXorHash)
    for (long long index = 0; index < length; ++index) {
        std::uint64_t bits = 0;
        std::memcpy(&bits, &keys[index], sizeof(T));
        const std::uint64_t positionHash = hash64(bits ^ (std::uint64_t(index) * 0x9E3779B97F4A7C15ull));
        sumHash += positionHash;
        const unsigned rotation = unsigned(index & 31);
        rotatedXorHash ^= (positionHash << rotation) | (positionHash >> ((64 - rotation) & 63));
    }
    return {sumHash, rotatedXorHash};
}

// A buffer of n elements followed by kGuard guard elements with a fixed byte
// pattern. An algorithm that writes past a[n-1] corrupts the guard.
template <class T>
class GuardedBuffer {
public:
    static constexpr std::size_t kGuard = 64;
    explicit GuardedBuffer(std::size_t keyCount) : keyCount_(keyCount), values_(keyCount + kGuard) {
        std::memset(values_.data() + keyCount_, 0xA5, kGuard * sizeof(T));
    }
    T* data() { return values_.data(); }
    bool guard_intact() const {
        const auto* guardBytes = reinterpret_cast<const unsigned char*>(values_.data() + keyCount_);
        return std::all_of(guardBytes, guardBytes + kGuard * sizeof(T), [](unsigned char byte) { return byte == 0xA5; });
    }
private:
    std::size_t    keyCount_;
    std::vector<T> values_;  // value-initialised: every page is touched here, outside the timer
};

// ---- Cold runs ------------------------------------------------------------
// Evict the data caches by streaming through a buffer much larger than the LLC
// (the size is a command-line choice, recorded in the CSV). 0 = hot runs.
inline void flush_caches(std::size_t megabytes) {
    if (megabytes == 0) return;
    static std::vector<unsigned char> junk;
    junk.resize(megabytes << 20);
    for (std::size_t offset = 0; offset < junk.size(); offset += 64) junk[offset] = static_cast<unsigned char>(junk[offset] + 1);
}

// ---- Summary statistics (printed for the human; the CSV keeps every rep) ---
struct Summary {
    double min, q1, median, q3, max;
};

// Quantile with linear interpolation between order statistics (R's type 7).
inline double quantile(const std::vector<double>& sortedValues, double fraction) {
    const double position   = fraction * double(sortedValues.size() - 1);
    const auto   lowerIndex = static_cast<std::size_t>(std::floor(position));
    const auto   upperIndex = std::min(lowerIndex + 1, sortedValues.size() - 1);
    return sortedValues[lowerIndex] + (position - double(lowerIndex)) * (sortedValues[upperIndex] - sortedValues[lowerIndex]);
}

inline Summary summarize(std::vector<double> values) {
    std::sort(values.begin(), values.end());
    return {values.front(), quantile(values, 0.25), quantile(values, 0.5), quantile(values, 0.75), values.back()};
}

}  // namespace bench
