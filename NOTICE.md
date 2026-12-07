# Third-party components

Nothing here is bundled except two small headers in `harness/adapters/`. The other baselines are downloaded at build time from the pinned URLs and SHA-256 hashes in `harness/CMakeLists.txt`.

| Component | How it is obtained | License (to confirm against each upstream before release) |
|---|---|---|
| PVSM | `cmake/FetchPVSM.cmake`, tag `PVSM_GIT_TAG` | MIT |
| Turbo-Histogram (Powturbo), form of the 1-byte counting pass inside PVSM | not bundled here, credited in PVSM's `THIRD_PARTY_NOTICES.md` | BSD 2-Clause |
| `ska_sort.hpp` (Malte Skarupke) | bundled, `harness/adapters/` | Boost Software License 1.0, stated in the file |
| `gfx/timsort.hpp` (Fuji Goro) | bundled, `harness/adapters/gfx/`, license in `LICENSE` there | MIT |
| IPS4o, IPS2Ra | downloaded, pinned commit | BSD 2-Clause |
| x86-simd-sort v7.0 | downloaded, pinned tag | BSD 3-Clause |
| ParlayLib | downloaded, pinned commit | MIT |
| DovetailSort | downloaded, pinned commit | see its repository |
| oneTBB, Highway, Boost, OpenMP | system packages (`find_package`) | Apache 2.0, Apache 2.0, Boost 1.0, compiler runtime |
| Origami (Arman and Loguinov) | not bundled, optional (`PVSM_BENCH_ORIGAMI`) | GPLv3. The Windows driver and the patch that fixes it live in a separate repository under GPLv3 |
