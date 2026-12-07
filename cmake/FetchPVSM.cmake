# cmake/FetchPVSM.cmake — the PVSM library under test, fetched by tag.
#
#   include(${CMAKE_CURRENT_LIST_DIR}/../cmake/FetchPVSM.cmake)
#
# Defines
#   pvsm_headers          INTERFACE target: PVSM's single_include/ (PVSM.hpp, VMM.hpp)
#   PVSM_HEADER           the amalgamated single_include/PVSM.hpp that is compiled
#   PVSM_HEADER_SHA256    its SHA-256 (the CSV column src_sha256)
#   PVSM_VERSION_STRING   from include/pvsm/Version.hpp
#   PVSM_GIT              commit of the PVSM checkout (12 hex digits, "-dirty" if its
#                         tracked files differ from that commit), or "nogit"
#
# Source (FetchContent):
#   default   GIT_REPOSITORY https://github.com/benjamin-parra/PVSM, GIT_TAG ${PVSM_GIT_TAG}
#   local     -DFETCHCONTENT_SOURCE_DIR_PVSM=/path/to/PVSM   (a checkout; no download)
#
# Only PVSM's headers are used. Its own CMakeLists.txt is NOT run (SOURCE_SUBDIR points
# nowhere): it builds PVSM's tests and a G2 timer also called `pvsm_bench`, and redirects
# CMAKE_RUNTIME_OUTPUT_DIRECTORY. PVSM's dependencies (Highway with contrib/vqsort, OpenMP)
# are found by the including project, which also chooses the compiler flags.
include_guard(GLOBAL)
include(FetchContent)

set(PVSM_GIT_TAG "v0.1.0" CACHE STRING "PVSM tag (or commit) to fetch")

FetchContent_Declare(PVSM
  GIT_REPOSITORY https://github.com/benjamin-parra/PVSM
  GIT_TAG        ${PVSM_GIT_TAG}
  GIT_SHALLOW    TRUE
  SOURCE_SUBDIR  "__no_cmake__")
FetchContent_MakeAvailable(PVSM)

set(PVSM_HEADER ${pvsm_SOURCE_DIR}/single_include/PVSM.hpp)
if(NOT EXISTS ${PVSM_HEADER})
  message(FATAL_ERROR "PVSM: ${PVSM_HEADER} not found (is ${pvsm_SOURCE_DIR} a PVSM checkout?)")
endif()
file(SHA256 ${PVSM_HEADER} PVSM_HEADER_SHA256)

file(STRINGS ${pvsm_SOURCE_DIR}/include/pvsm/Version.hpp _pvsm_version_line
     REGEX "^#define PVSM_VERSION_STRING ")
string(REGEX REPLACE ".*\"([^\"]*)\".*" "\\1" PVSM_VERSION_STRING "${_pvsm_version_line}")

execute_process(COMMAND git -C ${pvsm_SOURCE_DIR} rev-parse --short=12 HEAD
                OUTPUT_VARIABLE PVSM_GIT OUTPUT_STRIP_TRAILING_WHITESPACE ERROR_QUIET)
# A build from a tarball or a container has no .git: -DPVSM_GIT_OVERRIDE=<commit> records the commit by hand.
set(PVSM_GIT_OVERRIDE "" CACHE STRING "commit of the PVSM sources when they are not a git checkout")
if(PVSM_GIT_OVERRIDE)
  set(PVSM_GIT "${PVSM_GIT_OVERRIDE}")
elseif(PVSM_GIT)
  execute_process(COMMAND git -C ${pvsm_SOURCE_DIR} status --porcelain --untracked-files=no
                  OUTPUT_VARIABLE _pvsm_dirty OUTPUT_STRIP_TRAILING_WHITESPACE ERROR_QUIET)
  if(_pvsm_dirty)
    string(APPEND PVSM_GIT "-dirty")
  endif()
else()
  set(PVSM_GIT "nogit")
endif()

if(NOT TARGET pvsm_headers)
  add_library(pvsm_headers INTERFACE)
  target_include_directories(pvsm_headers INTERFACE ${pvsm_SOURCE_DIR}/single_include)
endif()

message(STATUS "PVSM ${PVSM_VERSION_STRING} @ ${PVSM_GIT} from ${pvsm_SOURCE_DIR}")
message(STATUS "PVSM single_include/PVSM.hpp sha256: ${PVSM_HEADER_SHA256}")
