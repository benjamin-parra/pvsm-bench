# harness/ — the benchmark harness of the PVSM paper. See DESIGN.md.
#
#   cmake -S harness -B build/harness -G Ninja -DCMAKE_BUILD_TYPE=Release [-DCMAKE_PREFIX_PATH=<hwy>]
#         [-DFETCHCONTENT_SOURCE_DIR_PVSM=/path/to/PVSM]   # local checkout instead of the tag
#   cmake --build build/harness
#   ./build/harness/pvsm_bench --list
#
# PVSM itself comes from cmake/FetchPVSM.cmake (FetchContent, tag PVSM_GIT_TAG = v0.1.0).
#
# Every baseline is an option. Header-only baselines are downloaded as pinned
# tarballs with a SHA-256 check (FetchContent); libraries that distributions
# ship (TBB, Boost) are taken from the system (find_package). All targets use
# the SAME compiler flags (METHODOLOGY: same flags for all implementations).
cmake_minimum_required(VERSION 3.24)
project(pvsm_bench CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

# ---- Options --------------------------------------------------------------
option(PVSM_BENCH_IPS4O        "IPS4o (BSD-2; FetchContent)"                        ON)
option(PVSM_BENCH_X86SIMDSORT  "x86-simd-sort, with and without OpenMP (BSD-3; FetchContent; x86 only)" ON)
option(PVSM_BENCH_PARLAY       "ParlayLib sample sort (MIT; FetchContent)"          ON)
option(PVSM_BENCH_TBB          "oneTBB parallel_sort (Apache-2.0; system)"          ON)
option(PVSM_BENCH_IPS2RA        "IPS2Ra (in-place parallel radix sort; integer keys; needs TBB)" ON)
option(PVSM_BENCH_DTS           "DovetailSort (separate binary dts_bench: it ships its own ParlayLib)" ON)
option(PVSM_BENCH_SKA          "ska_sort_copy and pvsm_ska (vendored adapters/ska_sort.hpp)" ON)
option(PVSM_BENCH_GNUPAR       "__gnu_parallel::sort (libstdc++ parallel mode, OpenMP; GCC only)" ON)
option(PVSM_BENCH_PSTL         "std::sort(std::execution::par) (libstdc++ needs TBB)" ON)
option(PVSM_BENCH_BOOST        "Boost.Sort block_indirect_sort (BSL-1.0; system)"   ON)
option(PVSM_BENCH_SVEQS        "SVE-QS (Bramas 2021, MIT): Arm SVE quicksort, int32 and double only; PILOT baseline, sources in PVSM_BENCH_SVEQS_DIR (not fetched)" OFF)
set(PVSM_BENCH_SVEQS_DIR "" CACHE PATH "directory that holds sortSVE.hpp (arm-sve-sort 1de9c9bf5d17 with the one-line scan fix, see cloud/sveqs-scanfix.diff)")
option(PVSM_BENCH_ORIGAMI      "Origami (GPLv3; NOT bundled: put headers in third_party/origami)" OFF)
set(PVSM_BENCH_ARCH "native" CACHE STRING "-march=<value> (GCC, Clang, clang-cl) or /arch:<value> (cl.exe)")

get_filename_component(REPO_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/.." ABSOLUTE)
include(FetchContent)

# ---- Compiler flags (one set for everything) -------------------------------
if(MSVC AND CMAKE_CXX_COMPILER_ID STREQUAL "Clang")  # clang-cl: /O2 from CMAKE_CXX_FLAGS_RELEASE
  # /arch:AVX2 alone lacks BMI2/F16C, and Highway would silently pick SSSE3.
  set(BENCH_COPTS /clang:-march=${PVSM_BENCH_ARCH} /EHsc /Zc:__cplusplus)
elseif(MSVC)                                             # cl.exe: PVSM_BENCH_ARCH = AVX2 | AVX512
  set(BENCH_COPTS /arch:${PVSM_BENCH_ARCH} /EHsc /Zc:__cplusplus /openmp:llvm)  # /openmp = 2.0, no tasks
else()
  set(BENCH_COPTS -march=${PVSM_BENCH_ARCH})  # -O3 comes from CMAKE_CXX_FLAGS_RELEASE
endif()

# ---- Required: PVSM + its dependencies (Highway incl. vqsort, OpenMP) ---------
include(${REPO_ROOT}/cmake/FetchPVSM.cmake)
find_package(hwy CONFIG REQUIRED)
find_package(OpenMP REQUIRED)
find_package(Threads REQUIRED)

add_executable(pvsm_bench main.cpp)
target_link_libraries(pvsm_bench PRIVATE pvsm_headers hwy::hwy hwy::hwy_contrib
                      OpenMP::OpenMP_CXX Threads::Threads)
set(VERSIONS "pvsm=${PVSM_VERSION_STRING}@${PVSM_GIT} hwy=${hwy_VERSION}")
# K-way merge study (VMM::merge against the other merges): its own binary, same CSV schema.
add_executable(merge_bench merge_bench.cpp)
target_link_libraries(merge_bench PRIVATE pvsm_headers hwy::hwy hwy::hwy_contrib OpenMP::OpenMP_CXX Threads::Threads)
target_include_directories(merge_bench PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/adapters)
# Binary-merger kernel study (pair (b) of the portability factor): Highway vs AVX-512 intrinsics, same loop.
add_executable(kernel_bench kernel_bench.cpp)
target_link_libraries(kernel_bench PRIVATE pvsm_headers hwy::hwy hwy::hwy_contrib Threads::Threads)


# ---- Baselines --------------------------------------------------------------
# Helper: pinned tarball + SHA-256; SOURCE_SUBDIR points nowhere so upstream
# CMakeLists (which may change global flags) are never executed.
macro(fetch_pinned name url sha)  # a macro, so <name>_SOURCE_DIR reaches the caller
  FetchContent_Declare(${name} URL ${url} URL_HASH SHA256=${sha}
                       SOURCE_SUBDIR "__no_cmake__" DOWNLOAD_EXTRACT_TIMESTAMP ON)
  FetchContent_MakeAvailable(${name})
endmacro()

if(PVSM_BENCH_IPS4O)
  # IPS4o's parallel code needs TBB (tbb/concurrent_queue.h), as in its own CMakeLists.
  find_package(TBB CONFIG)
  if(NOT TBB_FOUND)
    message(WARNING "IPS4o needs TBB for its parallel code: ips4o disabled")
    set(PVSM_BENCH_IPS4O OFF)
  endif()
endif()
if(PVSM_BENCH_IPS4O)
  set(IPS4O_COMMIT 08a5b926ee65cef19139057c6bde02bb5542c1cb)  # master, 2025-01-15 (no releases)
  fetch_pinned(ips4o https://github.com/ips4o/ips4o/archive/${IPS4O_COMMIT}.tar.gz
               1c1317bf5961e029bf01c003e0997f564f298320d3c7aeae95ec3a28d4521a09)
  target_include_directories(pvsm_bench SYSTEM PRIVATE ${ips4o_SOURCE_DIR}/include)
  target_compile_definitions(pvsm_bench PRIVATE PVSM_BENCH_HAVE_IPS4O=1 _REENTRANT)
  target_link_libraries(pvsm_bench PRIVATE TBB::tbb)
  if(NOT MSVC)
    target_link_libraries(pvsm_bench PRIVATE atomic)  # 16-byte CAS
  endif()
  string(APPEND VERSIONS " ips4o=${IPS4O_COMMIT}")
endif()

if(PVSM_BENCH_SVEQS)
  if(NOT EXISTS "${PVSM_BENCH_SVEQS_DIR}/sortSVE.hpp")
    message(FATAL_ERROR "PVSM_BENCH_SVEQS needs PVSM_BENCH_SVEQS_DIR with sortSVE.hpp")
  endif()
  target_include_directories(pvsm_bench SYSTEM PRIVATE ${PVSM_BENCH_SVEQS_DIR})
  target_compile_definitions(pvsm_bench PRIVATE PVSM_BENCH_HAVE_SVEQS=1)
  string(APPEND VERSIONS " sve-qs=1de9c9bf5d17+scanfix")
endif()

if(PVSM_BENCH_PARLAY)
  set(PARLAY_COMMIT 51017699dcc421f80479cdb238d3092233ad0d26)  # master, 2025-09-17 (no releases)
  fetch_pinned(parlaylib https://github.com/cmuparlay/parlaylib/archive/${PARLAY_COMMIT}.tar.gz
               4f2fc759c1ca474db2f45585ee2300997a128d48fba79bf47aaa579aa8858ee8)
  target_include_directories(pvsm_bench SYSTEM PRIVATE ${parlaylib_SOURCE_DIR}/include)
  target_compile_definitions(pvsm_bench PRIVATE PVSM_BENCH_HAVE_PARLAY=1)
  string(APPEND VERSIONS " parlay=${PARLAY_COMMIT}")
endif()

if(PVSM_BENCH_X86SIMDSORT AND NOT CMAKE_SYSTEM_PROCESSOR MATCHES "x86_64|AMD64|amd64|i.86")
  message(STATUS "x86-simd-sort disabled: ${CMAKE_SYSTEM_PROCESSOR} is not x86")
  set(PVSM_BENCH_X86SIMDSORT OFF)
endif()
if(PVSM_BENCH_X86SIMDSORT)
  fetch_pinned(xss https://github.com/intel/x86-simd-sort/archive/refs/tags/v7.0.tar.gz
               f1658b0562a56255b157b7ffbb81e53e78e2571db1962262e55db6ca01733907)
  # The same adapter source compiled twice (see adapters/x86simdsort.cpp).
  foreach(variant seq omp)
    add_library(xss_${variant} OBJECT adapters/x86simdsort.cpp)
    target_include_directories(xss_${variant} SYSTEM PRIVATE ${xss_SOURCE_DIR}/src)
    target_compile_options(xss_${variant} PRIVATE ${BENCH_COPTS})
    target_compile_definitions(xss_${variant} PRIVATE XSS_FN=xss_${variant})
    target_link_libraries(pvsm_bench PRIVATE xss_${variant})
  endforeach()
  target_compile_definitions(xss_omp PRIVATE XSS_USE_OPENMP)
  target_link_libraries(xss_omp PRIVATE OpenMP::OpenMP_CXX)
  target_compile_definitions(pvsm_bench PRIVATE PVSM_BENCH_HAVE_X86SIMDSORT=1)
  string(APPEND VERSIONS " x86-simd-sort=v7.0")
endif()

if(PVSM_BENCH_TBB OR (PVSM_BENCH_PSTL AND NOT MSVC))
  find_package(TBB CONFIG)
endif()
if(PVSM_BENCH_TBB AND TBB_FOUND)
  target_compile_definitions(pvsm_bench PRIVATE PVSM_BENCH_HAVE_TBB=1)
  target_link_libraries(pvsm_bench PRIVATE TBB::tbb)
  string(APPEND VERSIONS " tbb=${TBB_VERSION}")
elseif(PVSM_BENCH_TBB)
  message(WARNING "TBB not found: tbb disabled")
endif()

if(PVSM_BENCH_PSTL)
  # libstdc++ implements the parallel policies on top of TBB; without it they
  # silently run sequentially, which would make the comparison meaningless.
  if(NOT MSVC AND NOT TBB_FOUND)
    message(WARNING "std::execution::par needs TBB with libstdc++: std_par disabled")
  else()
    target_compile_definitions(pvsm_bench PRIVATE PVSM_BENCH_HAVE_PSTL=1)
    if(NOT MSVC)  # the MSVC STL has its own backend (Windows thread pool)
      target_link_libraries(pvsm_bench PRIVATE TBB::tbb)
    endif()
  endif()
endif()

if(PVSM_BENCH_BOOST)
  find_package(Boost 1.70 CONFIG COMPONENTS headers)
  if(Boost_FOUND)
    target_compile_definitions(pvsm_bench PRIVATE PVSM_BENCH_HAVE_BOOST=1)
    target_link_libraries(pvsm_bench PRIVATE Boost::headers)
    string(APPEND VERSIONS " boost=${Boost_VERSION}")
  else()
    message(WARNING "Boost not found: boost_bis disabled")
  endif()
endif()

if(PVSM_BENCH_IPS2RA)
  find_package(TBB CONFIG)
  if(TBB_FOUND)
    set(IPS2RA_COMMIT 83f6b76ca308b277b2acc3a36426a3baa3c9cb73)  # master, 2026-09-16 (no releases)
    fetch_pinned(ips2ra https://github.com/ips4o/ips2ra/archive/${IPS2RA_COMMIT}.tar.gz
                 a7857cef27a8525efbe1f517a976e324e3b4bdd48fdf9a7824ff80bf24e1ea4b)
    target_include_directories(pvsm_bench SYSTEM PRIVATE ${ips2ra_SOURCE_DIR}/include)
    target_compile_definitions(pvsm_bench PRIVATE PVSM_BENCH_HAVE_IPS2RA=1 _REENTRANT)
    target_link_libraries(pvsm_bench PRIVATE TBB::tbb)
    if(NOT MSVC)
      target_link_libraries(pvsm_bench PRIVATE atomic)
    endif()
    string(APPEND VERSIONS " ips2ra=${IPS2RA_COMMIT}")
  else()
    message(WARNING "IPS2Ra needs TBB: ips2ra disabled")
  endif()
endif()

if(PVSM_BENCH_SKA)
  target_compile_definitions(pvsm_bench PRIVATE PVSM_BENCH_HAVE_SKA=1)
  string(APPEND VERSIONS " ska_sort=vendored")
endif()

if(PVSM_BENCH_GNUPAR AND CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
  target_compile_definitions(pvsm_bench PRIVATE PVSM_BENCH_HAVE_GNUPAR=1)
  string(APPEND VERSIONS " gnu_parallel=libstdc++")
endif()

if(PVSM_BENCH_ORIGAMI)
  # GPLv3: a binary built with this option may only be distributed under GPLv3.
  target_include_directories(pvsm_bench PRIVATE ${REPO_ROOT}/third_party)
  target_compile_definitions(pvsm_bench PRIVATE PVSM_BENCH_HAVE_ORIGAMI=1)
  string(APPEND VERSIONS " origami=third_party")
endif()

# ---- Provenance baked into the binary (and into every CSV row) --------------
# src_sha256 = SHA-256 of the PVSM header that is compiled (FetchPVSM.cmake); git = commit
# of this repo (pvsm-bench), "-dirty" if harness/ or cmake/ differ from it. Both are
# read at configure time: re-run cmake after changing either checkout.
set(PVSM_BENCH_GIT_OVERRIDE "" CACHE STRING "commit of this repo when built from a tarball or container")
execute_process(COMMAND git -C ${REPO_ROOT} rev-parse --short=12 HEAD
                OUTPUT_VARIABLE GIT_COMMIT OUTPUT_STRIP_TRAILING_WHITESPACE ERROR_QUIET)
if(PVSM_BENCH_GIT_OVERRIDE)
  set(GIT_COMMIT "${PVSM_BENCH_GIT_OVERRIDE}")
elseif(GIT_COMMIT)
  execute_process(COMMAND git -C ${REPO_ROOT} status --porcelain -- harness cmake
                  OUTPUT_VARIABLE GIT_DIRTY OUTPUT_STRIP_TRAILING_WHITESPACE ERROR_QUIET)
  if(GIT_DIRTY)
    string(APPEND GIT_COMMIT "-dirty")
  endif()
else()
  set(GIT_COMMIT "nogit")
endif()
string(TOUPPER "${CMAKE_BUILD_TYPE}" BT)
string(JOIN " " FLAGS_STR ${CMAKE_CXX_COMPILER_ID} ${CMAKE_CXX_COMPILER_VERSION}
       ${CMAKE_CXX_FLAGS} ${CMAKE_CXX_FLAGS_${BT}} ${BENCH_COPTS} ${OpenMP_CXX_FLAGS} -std=c++23)

target_compile_options(pvsm_bench PRIVATE ${BENCH_COPTS})
target_compile_definitions(pvsm_bench PRIVATE
  PVSM_BENCH_FLAGS="${FLAGS_STR}"
  PVSM_BENCH_SRC_SHA256="${PVSM_HEADER_SHA256}"
  PVSM_BENCH_GIT="${GIT_COMMIT}"
  PVSM_BENCH_VERSIONS="${VERSIONS}")

target_compile_options(kernel_bench PRIVATE ${BENCH_COPTS})
target_compile_definitions(kernel_bench PRIVATE
  PVSM_BENCH_FLAGS="${FLAGS_STR}"
  PVSM_BENCH_SRC_SHA256="${PVSM_HEADER_SHA256}"
  PVSM_BENCH_GIT="${GIT_COMMIT}"
  PVSM_BENCH_VERSIONS="${VERSIONS}")

target_compile_options(merge_bench PRIVATE ${BENCH_COPTS})
target_compile_definitions(merge_bench PRIVATE
  PVSM_BENCH_FLAGS="${FLAGS_STR}"
  PVSM_BENCH_SRC_SHA256="${PVSM_HEADER_SHA256}"
  PVSM_BENCH_GIT="${GIT_COMMIT}"
  PVSM_BENCH_VERSIONS="${VERSIONS}")

# DovetailSort: its include dir is a modified copy of ParlayLib, so it cannot share a binary with ParlayLib proper.
if(PVSM_BENCH_DTS AND NOT MSVC)
  set(DTS_COMMIT f4630a264679143dfc909cd9612ffa39b27bb76e)  # master, 2025-03-15
  fetch_pinned(dts https://github.com/ucrparlay/DovetailSort/archive/${DTS_COMMIT}.tar.gz 72151f186c1ecaac9fa76a14c9a98865fc3a496e86d7a732888b4477b43c57b1)
  add_executable(dts_bench main.cpp)
  target_link_libraries(dts_bench PRIVATE pvsm_headers hwy::hwy hwy::hwy_contrib OpenMP::OpenMP_CXX Threads::Threads)
  target_include_directories(dts_bench SYSTEM PRIVATE ${dts_SOURCE_DIR}/include)
  target_compile_options(dts_bench PRIVATE ${BENCH_COPTS})
  target_compile_definitions(dts_bench PRIVATE PVSM_BENCH_HAVE_DTS=1
    PVSM_BENCH_FLAGS="${FLAGS_STR}" PVSM_BENCH_SRC_SHA256="${PVSM_HEADER_SHA256}" PVSM_BENCH_GIT="${GIT_COMMIT}"
    PVSM_BENCH_VERSIONS="${VERSIONS} dtsort=${DTS_COMMIT}")
endif()

message(STATUS "pvsm_bench flags:    ${FLAGS_STR}")
message(STATUS "pvsm_bench versions: ${VERSIONS}")
message(STATUS "pvsm_bench git:      ${GIT_COMMIT}")

# ---- Test: generators.hpp == PBBS sequenceData (needs ParlayLib) -------------
if(PVSM_BENCH_PARLAY)
  add_executable(pbbs_equivalence tests/pbbs_equivalence.cpp)
  target_include_directories(pbbs_equivalence SYSTEM PRIVATE ${parlaylib_SOURCE_DIR}/include)
  target_link_libraries(pbbs_equivalence PRIVATE OpenMP::OpenMP_CXX Threads::Threads)
  enable_testing()
  add_test(NAME pbbs_equivalence COMMAND pbbs_equivalence)
endif()
