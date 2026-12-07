// adapters/x86simdsort.cpp — x86-simd-sort, compiled twice by CMake:
//   * XSS_FN = xss_seq : plain build (single thread);
//   * XSS_FN = xss_omp : with XSS_USE_OPENMP and OpenMP (tasks above 100k
//     elements, at most 16 threads — x86-simd-sort's own cap).
// Every x86-simd-sort function whose body depends on XSS_USE_OPENMP is
// declared `static` (X86_SIMD_SORT_INLINE / _FINLINE), so each object file
// keeps its own copy and the linker cannot merge the two variants.
#include <cstddef>
#include <cstdint>
#include "x86simdsort-static-incl.h"

namespace bench {
#define PVSM_XSS_DEF(T) void XSS_FN(T* a, std::size_t n) { x86simdsortStatic::qsort(a, n, /*hasnan=*/false); }
PVSM_XSS_DEF(std::uint32_t) PVSM_XSS_DEF(std::int32_t) PVSM_XSS_DEF(float)
PVSM_XSS_DEF(std::uint64_t) PVSM_XSS_DEF(std::int64_t) PVSM_XSS_DEF(double)
}  // namespace bench
