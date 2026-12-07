// report.hpp — machine/build metadata and the raw CSV writer (one row per timed rep).
#pragma once

#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <format>
#include <set>
#include <stdexcept>
#include <string>
#include <thread>
#include <tuple>
#include <utility>

#include <hwy/targets.h>

#if defined(_WIN32)
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#include <process.h>
#include <vector>
#else
#include <sys/utsname.h>
#include <unistd.h>
#include <fstream>
#endif
#if defined(__APPLE__)
#include <sys/sysctl.h>
#endif
#if defined(__x86_64__) || defined(__i386__) || defined(_M_X64) || defined(_M_IX86)
#define PVSM_BENCH_X86 1
#if defined(_MSC_VER) && !defined(__clang__)
#include <intrin.h>
#else
#include <cpuid.h>
#endif
#endif

#include "generators.hpp"  // hash64

// Injected by CMake: exact flags, SHA-256 of the compiled PVSM header (PVSM's
// single_include/PVSM.hpp), commit of this repo, and the version/commit of PVSM and of
// every compiled-in baseline.
#ifndef PVSM_BENCH_FLAGS
#define PVSM_BENCH_FLAGS "unknown"
#endif
#ifndef PVSM_BENCH_SRC_SHA256
#define PVSM_BENCH_SRC_SHA256 "unknown"
#endif
#ifndef PVSM_BENCH_GIT
#define PVSM_BENCH_GIT "unknown"
#endif
#ifndef PVSM_BENCH_VERSIONS
#define PVSM_BENCH_VERSIONS "unknown"
#endif

namespace bench {

inline std::string env_or(const char* name, const char* fallback) {
    const char* value = std::getenv(name);
    return value ? value : fallback;
}

// ---- CPU description, from the OS (no third-party library) -----------------
// cpu: x86 = the CPUID brand string (leaves 0x80000002..4), on every OS; otherwise the
// OS's own name (Linux /proc/cpuinfo, macOS sysctl). "unknown" if none is available.
inline std::string trimmed(std::string text) {
    const auto firstKept = text.find_first_not_of(" \t");
    const auto lastKept  = text.find_last_not_of(" \t\r\n");
    return firstKept == std::string::npos ? std::string() : text.substr(firstKept, lastKept - firstKept + 1);
}

inline std::string cpu_model() {
#if PVSM_BENCH_X86
    unsigned brandWords[12] = {};
#if defined(_MSC_VER) && !defined(__clang__)
    int cpuidRegisters[4];
    __cpuid(cpuidRegisters, 0x80000000);
    if (unsigned(cpuidRegisters[0]) >= 0x80000004u)
        for (unsigned leaf = 0; leaf < 3; ++leaf) {
            __cpuid(cpuidRegisters, int(0x80000002u + leaf));
            std::memcpy(brandWords + 4 * leaf, cpuidRegisters, sizeof cpuidRegisters);
        }
#else
    if (__get_cpuid_max(0x80000000u, nullptr) >= 0x80000004u)
        for (unsigned leaf = 0; leaf < 3; ++leaf)
            __get_cpuid(0x80000002u + leaf, &brandWords[4 * leaf], &brandWords[4 * leaf + 1],
                        &brandWords[4 * leaf + 2], &brandWords[4 * leaf + 3]);
#endif
    char brand[sizeof brandWords + 1] = {};
    std::memcpy(brand, brandWords, sizeof brandWords);
    if (const std::string trimmedBrand = trimmed(brand); !trimmedBrand.empty()) return trimmedBrand;
#endif
#if defined(__APPLE__)
    char name[256] = {};
    std::size_t length = sizeof name - 1;
    if (sysctlbyname("machdep.cpu.brand_string", name, &length, nullptr, 0) == 0 && name[0]) return name;
#elif defined(__linux__)
    std::ifstream cpuInfo("/proc/cpuinfo");  // aarch64 kernels may have no "model name"
    for (std::string line; std::getline(cpuInfo, line);)
        for (const char* key : {"model name", "Hardware", "Processor"})
            if (line.rfind(key, 0) == 0) {
                const auto colon = line.find(':');
                if (colon != std::string::npos) return trimmed(line.substr(colon + 1));
            }
#endif
    return "unknown";
}

// {physical cores, logical CPUs} of the whole machine (not the process's affinity mask).
// Linux: distinct (package, core) pairs in sysfs; Windows: RelationProcessorCore records;
// macOS: hw.physicalcpu. 0 = unknown.
inline std::pair<unsigned, unsigned> cpu_counts() {
    unsigned cores = 0, logical = std::thread::hardware_concurrency();
#if defined(__linux__)
    std::set<std::pair<long, long>> seen;
    for (unsigned cpu = 0; cpu < 65536; ++cpu) {
        const std::string dir = "/sys/devices/system/cpu/cpu" + std::to_string(cpu) + "/topology/";
        std::ifstream packageFile(dir + "physical_package_id"), coreFile(dir + "core_id");
        long packageId = 0, coreId = 0;
        if (!(packageFile >> packageId) || !(coreFile >> coreId)) {
            if (cpu >= logical) break;  // past the last CPU (offline CPUs have no topology/)
            continue;
        }
        seen.insert({packageId, coreId});
    }
    cores = unsigned(seen.size());
#elif defined(__APPLE__)
    int physicalCpuCount = 0;
    std::size_t length = sizeof physicalCpuCount;
    if (sysctlbyname("hw.physicalcpu", &physicalCpuCount, &length, nullptr, 0) == 0) cores = unsigned(physicalCpuCount);
#elif defined(_WIN32)
    DWORD bytes = 0;
    GetLogicalProcessorInformationEx(RelationProcessorCore, nullptr, &bytes);
    std::vector<char> buffer(bytes);
    auto* information = reinterpret_cast<SYSTEM_LOGICAL_PROCESSOR_INFORMATION_EX*>(buffer.data());
    if (bytes && GetLogicalProcessorInformationEx(RelationProcessorCore, information, &bytes))
        for (DWORD offset = 0; offset < bytes; ++cores)
            offset += reinterpret_cast<SYSTEM_LOGICAL_PROCESSOR_INFORMATION_EX*>(buffer.data() + offset)->Size;
    logical = unsigned(GetActiveProcessorCount(ALL_PROCESSOR_GROUPS));
#endif
    return {cores, logical};
}

// Constant for the whole process; repeated on every CSV row so that each row
// is self-describing (rows from different machines can be concatenated).
struct Meta {
    std::string run_id, utc_start, host, cpu, os, compiler, hwy_static, hwy_best;
    std::string omp_wait_policy, launcher, thp, aslr, instance_type;
    unsigned cores = 0, logical_cpus = 0;
};

inline Meta collect_meta() {
    Meta metadata;
    const auto now = std::chrono::system_clock::now();
    metadata.utc_start = std::format("{:%FT%TZ}", std::chrono::floor<std::chrono::seconds>(now));
#if defined(_WIN32)
    const std::uint64_t pid = _getpid();
    metadata.host = env_or("COMPUTERNAME", "unknown");
    metadata.os = "windows";
#else
    const std::uint64_t pid = getpid();
    char hostName[256] = {};
    gethostname(hostName, sizeof hostName - 1);
    metadata.host = hostName;
    utsname systemInfo{};
    uname(&systemInfo);
    metadata.os = std::string(systemInfo.sysname) + " " + systemInfo.release + " " + systemInfo.machine;
#endif
    metadata.run_id = std::format("{:016x}", hash64(pid ^ std::uint64_t(now.time_since_epoch().count())));

    metadata.cpu = cpu_model();
    std::tie(metadata.cores, metadata.logical_cpus) = cpu_counts();

#if defined(__clang__)
    metadata.compiler = "clang " __clang_version__;
#elif defined(__GNUC__)
    metadata.compiler = "gcc " __VERSION__;
#elif defined(_MSC_VER)
    metadata.compiler = std::format("msvc {}", _MSC_FULL_VER);
#endif
    // PVSM is compiled for one static target (-march); vqsort (libhwy_contrib)
    // dispatches at run time to the best target it was built for — at most
    // the best target this CPU supports, which is what hwy_best reports.
    metadata.omp_wait_policy = env_or("OMP_WAIT_POLICY", "");
    metadata.launcher = env_or("PVSM_BENCH_LAUNCHER", "");   // set by run_matrix.py
    metadata.instance_type = env_or("PVSM_BENCH_INSTANCE", "");
#if defined(__linux__)
    auto slurp = [](const char* path) {
        std::string contents;
        if (std::FILE* file = std::fopen(path, "r")) {
            char buffer[128] = {};
            if (std::fgets(buffer, sizeof buffer, file)) contents = buffer;
            std::fclose(file);
        }
        while (!contents.empty() && (contents.back() == '\n' || contents.back() == ' ')) contents.pop_back();
        return contents;
    };
    metadata.thp = slurp("/sys/kernel/mm/transparent_hugepage/enabled");
    metadata.aslr = slurp("/proc/sys/kernel/randomize_va_space");
#endif
    metadata.hwy_static = hwy::TargetName(HWY_TARGET);
    const std::int64_t supported = hwy::SupportedTargets();
    metadata.hwy_best = hwy::TargetName(supported & -supported);  // lowest bit = best target
    return metadata;
}

struct Row {
    std::string algo, type, dist;
    bool in_place, parallel;
    double dist_param;
    std::uint64_t n, seed;
    int threads, warmup, rep;
    std::size_t flush_mb;
    std::int64_t time_ns;
    long nivcsw;
    bool verified;
    bool full_check;           // true: ordered + multiset fingerprint + guards; false: digest equal to the full check's
    std::uint64_t digest_a, digest_b;
    std::uint64_t buckets;     // B PVSM resolves for this (type, n); 0 for other algorithms
    long minflt;               // minor page faults during the timed call
    long maxrss_kb;            // peak resident set of the process so far
    long long pkg_energy_uj;   // RAPL package energy over the timed call, microjoules; -1 if unavailable
    std::string phase_ns;      // pvsm_phases only: "block;pivot;partition;offsets;merge" wall ns, else empty
};

inline std::string quoted(const std::string& text) {
    std::string quotedText = "\"";
    for (char character : text) quotedText += (character == '"') ? std::string("\"\"") : std::string(1, character);
    return quotedText + "\"";
}

constexpr const char* kCsvHeader =
    "schema,run_id,utc_start,host,cpu,cores,logical_cpus,os,compiler,flags,src_sha256,git,"
    "versions,hwy_static,hwy_best,omp_proc_bind,omp_places,"
    "omp_wait_policy,launcher,thp,aslr,instance_type,"
    "algo,in_place,parallel,type,dist,dist_param,n,threads,seed,warmup,flush_mb,"
    "rep,time_ns,ns_per_elem,nivcsw,verified,"
    "verify_mode,out_digest,buckets,minflt,maxrss_kb,pkg_energy_uj,phase_ns";

// Appends to `path`; writes the header only if the file is new or empty.
class CsvWriter {
public:
    explicit CsvWriter(const std::string& path) : file_(std::fopen(path.c_str(), "a")) {
        if (!file_) throw std::runtime_error("cannot open " + path);
        std::fseek(file_, 0, SEEK_END);
        if (std::ftell(file_) == 0) std::fprintf(file_, "%s\n", kCsvHeader);
    }
    ~CsvWriter() { std::fclose(file_); }
    void write(const Meta& metadata, const Row& row) {
        const std::string line = std::format(
            "3,{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},"
            "{},{},{},{},{},"
            "{},{},{},{},{},{},{},{},{},{},{},{},{},{:.6f},{},{},"
            "{},{:016x}{:016x},{},{},{},{},{}\n",
            metadata.run_id, metadata.utc_start, quoted(metadata.host), quoted(metadata.cpu), metadata.cores, metadata.logical_cpus,
            quoted(metadata.os), quoted(metadata.compiler), quoted(PVSM_BENCH_FLAGS), PVSM_BENCH_SRC_SHA256,
            PVSM_BENCH_GIT, quoted(PVSM_BENCH_VERSIONS), metadata.hwy_static, metadata.hwy_best,
            quoted(env_or("OMP_PROC_BIND", "")), quoted(env_or("OMP_PLACES", "")),
            quoted(metadata.omp_wait_policy), quoted(metadata.launcher), quoted(metadata.thp), quoted(metadata.aslr), quoted(metadata.instance_type),
            row.algo, int(row.in_place), int(row.parallel), row.type, row.dist, row.dist_param, row.n,
            row.threads, row.seed, row.warmup, row.flush_mb, row.rep, row.time_ns,
            double(row.time_ns) / double(row.n), row.nivcsw, int(row.verified),
            row.full_check ? "full" : "digest", row.digest_a, row.digest_b, row.buckets, row.minflt, row.maxrss_kb, row.pkg_energy_uj, row.phase_ns);
        std::fputs(line.c_str(), file_);
    }
private:
    std::FILE* file_;
};

}  // namespace bench
