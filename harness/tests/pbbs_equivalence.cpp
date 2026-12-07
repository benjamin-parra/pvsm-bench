// tests/pbbs_equivalence.cpp — checks that generators.hpp reproduces PBBS'
// sequenceData generators bit for bit (seed 0). The two PBBS functions below
// are verbatim from pbbsbench testData/sequenceData/sequenceData.h
// (MIT licence, Copyright (c) 2010 Guy Blelloch and the PBBS team).
// Build: see CMakeLists.txt target pbbs_equivalence. Exit 0 = identical.
#include <cstdio>
#include <parlay/primitives.h>
#include <parlay/random.h>
#include "../generators.hpp"

namespace dataGen {
  template <class T>
  parlay::sequence<T> almostSorted(size_t s, size_t e, size_t swaps) {
    size_t n = e - s;
    parlay::random r(0);
    auto A = parlay::tabulate(n, [&] (long i) -> T {return i;});
    for (size_t i = s; i < s+swaps; i++)
      std::swap(A[r.ith_rand(2*i)%n],A[r.ith_rand(2*i+1)%n]);
    return A;
  }
  template <class T>
  parlay::sequence<T> expDist(size_t s, size_t e) {
    size_t n = e - s;
    size_t lg = parlay::log2_up(n)+1;
    parlay::random r(0);
    auto A = parlay::tabulate(n, [&] (long i) -> T {
      size_t range = (1 << (r.ith_rand(2*(i+s))%lg));
      return r.ith_rand((size_t)(range + r.ith_rand(2*(i+s)+1)%range))%n;
      });
    return A;
  }
}

template <class T>
bool same(const char* what, const parlay::sequence<T>& ref, const std::vector<T>& ours) {
    const bool eq = ref.size() == ours.size() && std::equal(ref.begin(), ref.end(), ours.begin());
    std::printf("%-14s n=%-9zu %s\n", what, ours.size(), eq ? "identical" : "DIFFERENT");
    return eq;
}

int main() {
    bool ok = true;
    for (std::size_t n : {1000ul, 1000003ul, 10000000ul}) {
        std::vector<double> a(n), e(n);
        const auto swaps = static_cast<std::size_t>(std::floor(std::sqrt((float)n)));  // PBBS default
        bench::generate<double>({"almost_sorted", -1}, 0, a);
        bench::generate<double>({"exponential", -1}, 0, e);
        ok &= same("almost_sorted", dataGen::almostSorted<double>(0, n, swaps), a);
        ok &= same("exponential", dataGen::expDist<double>(0, n), e);
    }
    return ok ? 0 : 1;
}
