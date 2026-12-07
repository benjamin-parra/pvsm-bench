// generators.hpp — deterministic input generators for the sort benchmark.
//
// Every generator is a pure function of (distribution, parameter, seed, n, i):
// element i is computed from a counter-based hash of i, never from a stateful
// RNG. Consequences: the input does not depend on the number of threads or on
// the order in which elements are generated, and it is bit-identical on every
// platform (only integer arithmetic and IEEE-754 double operations are used;
// zipf uses std::log/std::exp — see the note there).
//
// The hash is PBBS' `hash64` (parlaylib/include/parlay/utilities.h) and
// `ith_rand(i) = hash64(i + state)` is PBBS' `parlay::random::ith_rand`. With
// seed 0 the stream is PBBS' default stream (`parlay::random r(0)`), so
// `uniform`, `almost_sorted` and `exponential` reproduce PBBS'
// testData/sequenceData generators for integer keys.
//
// Patterns and their origin (the names in quotes are the source's names):
//   uniform          PBBS "randIntRange" / sort-research-rs "random"
//   few_unique:k     sort-research-rs "random_d20" (k = 20 distinct values);
//                    PBBS "randIntRange" with m = k
//   sorted           sort-research-rs "ascending"
//   reverse          sort-research-rs "descending"
//   almost_sorted:s  PBBS "almostSorted": 0..n-1, then s random swaps
//                    (default s = floor(sqrt(n)), PBBS' almostSortedSeq default)
//   exponential      PBBS "expDist"
//   zipf:e           sort-research-rs "random_z1": Zipf with exponent e = 1
//                    over {1..n} (there: `zipf` crate 7.0,
//                    ZipfDistribution::new(len, 1.0)); sampled here by
//                    rejection-inversion (Hörmann & Derflinger 1996)
//   all_equal        PBBS "same" / sort-research-rs "all_equal"
//   normal           Gaussian keys (added 2026-11-09, not a PBBS pattern): Box-Muller on
//                    two counter-based uniforms. Floating point: N(0, 1). Integers:
//                    mean at the middle of the type's range, sigma = range / 8, clamped
//                    to the range. Uses std::log/sqrt/cos (same libm caveat as zipf).
#pragma once

#include <cmath>
#include <cstdint>
#include <cstring>
#include <limits>
#include <stdexcept>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

namespace bench {

// PBBS hash64, verbatim constants.
constexpr std::uint64_t hash64(std::uint64_t value) {
    std::uint64_t mixed = value * 3935559000370003845ull + 2691343689449507681ull;
    mixed ^= mixed >> 21;
    mixed ^= mixed << 37;
    mixed ^= mixed >> 4;
    mixed *= 4768777513237032717ull;
    mixed ^= mixed << 20;
    mixed ^= mixed >> 41;
    mixed ^= mixed << 5;
    return mixed;
}

// PBBS parlay::random with a given state. Seed 0 keeps PBBS' stream; other
// seeds are hashed so that seeds k and k+1 are not the same stream shifted by
// one element (which is what `state = seed` would give).
struct Rng {
    std::uint64_t state;
    explicit Rng(std::uint64_t seed) : state(seed == 0 ? 0 : hash64(seed)) {}
    std::uint64_t ith(std::uint64_t index) const { return hash64(index + state); }
    // Uniform double in [0, 1) from the top 53 bits.
    double ith_unit(std::uint64_t index) const { return double(ith(index) >> 11) * 0x1.0p-53; }
};

// Map a non-negative integer "rank" to T preserving order. f32 represents
// ranks exactly only up to 2^24 (so `sorted` f32 above that has duplicates).
template <class T> T from_rank(std::uint64_t rank) { return static_cast<T>(rank); }

// Map 64 random bits to T: integers use the low bits (signed types get both
// signs); floating point is uniform in [-1, 1) so negative keys are exercised.
template <class T> T from_bits(std::uint64_t bits) {
    if constexpr (std::is_floating_point_v<T>)
        return static_cast<T>(double(bits >> 11) * 0x1.0p-52 - 1.0);
    else
        return static_cast<T>(bits);
}

// Map a standard normal deviate to T (see "normal" in the header comment).
template <class T> T from_normal(double deviate) {
    if constexpr (std::is_floating_point_v<T>) {
        return static_cast<T>(deviate);
    } else {
        const double rangeMinimum = static_cast<double>(std::numeric_limits<T>::min());
        const double rangeMaximum = static_cast<double>(std::numeric_limits<T>::max());
        const double scaled       = 0.5 * (rangeMinimum + rangeMaximum) + deviate * (rangeMaximum - rangeMinimum) * 0.125;
        if (!(scaled > rangeMinimum)) return std::numeric_limits<T>::min();
        if (!(scaled < rangeMaximum)) return std::numeric_limits<T>::max();
        return static_cast<T>(scaled);
    }
}

// Zipf(exponent) over {1..rankCount}: rejection-inversion (Hörmann & Derflinger, "Rejection-
// inversion to generate variates from monotone discrete distributions", ACM
// TOMACS 6(3), 1996), following Apache Commons RNG's RejectionInversionZipfSampler.
// h, H and Hinv are the paper's h, H and H^-1; hx1, hn and sdiv are its precomputed constants.
// Draw j of element i uses the random number rng.ith(i * 64 + j): the expected
// number of draws is < 1.1, 64 is a safe per-element budget (after that the
// last candidate is returned; this never happened in our tests).
// Uses std::log/exp/log1p/expm1, whose last-bit results may differ between
// libms; the resulting integer ranks agree except with negligible probability.
struct Zipf {
    double        exponent, hx1, hn, sdiv;
    std::uint64_t rankCount;
    Zipf(std::uint64_t count, double exponentValue) : exponent(exponentValue), rankCount(count) {
        hx1  = H(1.5) - 1.0;
        hn   = H(double(rankCount) + 0.5);
        sdiv = 2.0 - Hinv(H(2.5) - h(2.0));
    }
    static double helper1(double argument) { return std::abs(argument) > 1e-8 ? std::log1p(argument) / argument : 1.0 - argument * (0.5 - argument / 3.0); }
    static double helper2(double argument) { return std::abs(argument) > 1e-8 ? std::expm1(argument) / argument : 1.0 + argument * 0.5 * (1.0 + argument / 3.0); }
    double h(double argument) const { return std::exp(-exponent * std::log(argument)); }
    double H(double argument) const { const double logArgument = std::log(argument); return helper2((1.0 - exponent) * logArgument) * logArgument; }
    double Hinv(double argument) const {
        double scaledArgument = argument * (1.0 - exponent);
        if (scaledArgument < -1.0) scaledArgument = -1.0;  // numerical guard, as in Apache Commons RNG
        return std::exp(helper1(scaledArgument) * argument);
    }
    std::uint64_t sample(const Rng& rng, std::uint64_t index) const {
        std::uint64_t rank = 1;
        for (std::uint64_t draw = 0; draw < 64; ++draw) {
            const double uniform   = hn + rng.ith_unit(index * 64 + draw) * (hx1 - hn);
            const double candidate = Hinv(uniform);
            double roundedCandidate = std::floor(candidate + 0.5);
            if (roundedCandidate < 1.0) roundedCandidate = 1.0;
            if (roundedCandidate > double(rankCount)) roundedCandidate = double(rankCount);
            rank = static_cast<std::uint64_t>(roundedCandidate);
            if (roundedCandidate - candidate <= sdiv || uniform >= H(roundedCandidate + 0.5) - h(roundedCandidate)) break;
        }
        return rank;
    }
};

// A distribution spec on the command line: "name" or "name:param".
struct DistSpec {
    std::string name;
    double      parameter = -1;  // -1 = default; the value used goes to the CSV (-1 there = no parameter)
};

inline DistSpec parse_dist(const std::string& text) {
    const auto colon = text.find(':');
    if (colon == std::string::npos) return {text, -1};
    return {text.substr(0, colon), std::stod(text.substr(colon + 1))};
}

inline const std::vector<std::string>& dist_names() {
    static const std::vector<std::string> names = {
        "uniform", "few_unique", "sorted", "reverse", "almost_sorted",
        "exponential", "zipf", "all_equal", "normal"};
    return names;
}

// Fills `keys` and returns the parameter value actually used.
template <class T>
double generate(const DistSpec& distribution, std::uint64_t seed, std::vector<T>& keys) {
    const std::uint64_t keyCount       = keys.size();
    const auto          signedKeyCount = static_cast<std::int64_t>(keyCount);
    const Rng           random(seed);
    double              parameter = distribution.parameter;

    if (distribution.name == "uniform") {
        #pragma omp parallel for
        for (std::int64_t index = 0; index < signedKeyCount; ++index) keys[index] = from_bits<T>(random.ith(index));
    } else if (distribution.name == "few_unique") {
        if (parameter < 0) parameter = 20;
        const auto distinctValues = static_cast<std::uint64_t>(parameter);
        #pragma omp parallel for
        for (std::int64_t index = 0; index < signedKeyCount; ++index) keys[index] = from_rank<T>(random.ith(index) % distinctValues);
    } else if (distribution.name == "sorted") {
        #pragma omp parallel for
        for (std::int64_t index = 0; index < signedKeyCount; ++index) keys[index] = from_rank<T>(index);
    } else if (distribution.name == "reverse") {
        #pragma omp parallel for
        for (std::int64_t index = 0; index < signedKeyCount; ++index) keys[index] = from_rank<T>(keyCount - 1 - index);
    } else if (distribution.name == "almost_sorted") {
        if (parameter < 0) parameter = std::floor(std::sqrt(float(keyCount)));  // float, exactly as PBBS
        const auto swapCount = static_cast<std::uint64_t>(parameter);
        for (std::uint64_t index = 0; index < keyCount; ++index) keys[index] = from_rank<T>(index);
        for (std::uint64_t swapIndex = 0; swapIndex < swapCount; ++swapIndex)  // sequential: swap order matters
            std::swap(keys[random.ith(2 * swapIndex) % keyCount], keys[random.ith(2 * swapIndex + 1) % keyCount]);
    } else if (distribution.name == "exponential") {
        std::uint64_t logRange = 1;  // PBBS: lg = log2_up(n) + 1
        while ((std::uint64_t{1} << (logRange - 1)) < keyCount) ++logRange;
        #pragma omp parallel for
        for (std::int64_t index = 0; index < signedKeyCount; ++index) {
            const std::uint64_t range = std::uint64_t{1} << (random.ith(2 * index) % logRange);
            keys[index] = from_rank<T>(random.ith(range + random.ith(2 * index + 1) % range) % keyCount);
        }
    } else if (distribution.name == "zipf") {
        if (parameter < 0) parameter = 1.0;
        const Zipf zipf(keyCount, parameter);
        #pragma omp parallel for
        for (std::int64_t index = 0; index < signedKeyCount; ++index) keys[index] = from_rank<T>(zipf.sample(random, index));
    } else if (distribution.name == "normal") {
        #pragma omp parallel for
        for (std::int64_t index = 0; index < signedKeyCount; ++index) {
            const double firstUniform  = 1.0 - random.ith_unit(2 * index);  // (0, 1], so log(firstUniform) is finite
            const double secondUniform = random.ith_unit(2 * index + 1);
            const double deviate       = std::sqrt(-2.0 * std::log(firstUniform)) * std::cos(6.283185307179586 * secondUniform);
            keys[index] = from_normal<T>(deviate);
        }
    } else if (distribution.name == "all_equal") {
        for (auto& key : keys) key = from_rank<T>(42);
    } else {
        throw std::invalid_argument("unknown distribution: " + distribution.name);
    }
    return parameter;
}

}  // namespace bench
