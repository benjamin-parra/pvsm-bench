// main.cpp — PVSM sort benchmark: ONE configuration per process.
//
//   pvsm_bench --algo pvsm --type u64 --dist uniform --n 1000000 --threads 8 \
//              --reps 10 --warmup 1 --seed 0 --csv results/raw.csv
//   pvsm_bench --list          # algorithms compiled into this binary
//
// One process measures one (algorithm, type, distribution, n, threads) cell.
// Repeating the process, interleaving algorithms and randomising their order
// is the job of scripts/run_matrix.py, so that effects from one algorithm
// (caches, page mappings, allocator state, thread pools, frequency) cannot
// leak into another's measurement. See DESIGN.md for the full protocol.
//
// What is timed: exactly one call of the adapter, i.e. the sort itself. Input
// generation, restoring the input, cache flushing and verification happen
// outside the timed region. Every timed repetition is verified and written
// to the CSV as its own row; no estimator is applied here.
//
// Exit status: 0 ok · 1 a repetition produced wrong output · 2 usage error ·
//              3 algorithm not available for this type/size.
// ---- Measurement protocol, as pseudocode (this is what the paper's Methodology describes) ---------------
//
//   Input : algorithm A, key type T, distribution D, size n, threads t, reps R, warm-ups W, seed s
//   Output: one CSV row per timed repetition
//
//   set the OpenMP team to t threads                                  (before any threading runtime starts)
//   master <- generate(D, s, n)           pure function of (D, s, i): same input for every A, t and machine
//   expected <- fingerprint(master)       count, sum and xor of a hash of every key's bits (a multiset check)
//   in, out <- two buffers of n keys + guard zone, allocated and touched here (V-pre)
//   for rep = 1 .. W + R:
//       in <- master                                                   (restore, untimed)
//       A.prepare(out)                    V-res only: give the output's pages back to the OS (untimed)
//       t0 <- clock();  A.sort(in, out, n);  t1 <- clock()             (the ONLY timed region)
//       result <- A's output buffer
//       if no output has been verified yet in this process:            (the first repetition, a warm-up)
//           require result ordered by operator< AND fingerprint(result) == expected AND guards intact
//           reference <- digest(result)
//       else:
//           require digest(result) == reference AND guards intact      (the sorted output is unique)
//       if rep > W: append (t1 - t0, digest, page faults, ...) to the CSV
//   one process = one cell; run_matrix.py repeats it in randomised rounds (see DESIGN.md section 4)
//
#include <array>
#include <cstdint>
#include <format>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

#include "baselines.hpp"
#include "generators.hpp"
#include "report.hpp"
#include "timing.hpp"

namespace {

using namespace bench;

// ---- Command line ---------------------------------------------------------
struct Options {
    std::string        algorithmName;
    std::string        type = "u64";
    std::string        distribution = "uniform";
    std::string        csvPath;
    std::uint64_t      keyCount = 1'000'000;
    std::uint64_t      seed = 0;
    int                threads = 1;
    int                repetitions = 10;
    int                warmup = 1;
    std::size_t        flushMegabytes = 0;  // > 0: evict caches before every repetition (cold runs)
    bool               list = false;
    bool               version = false;
};

[[noreturn]] void usage(const std::string& why) {
    std::fprintf(stderr,
        "error: %s\nusage: pvsm_bench --algo NAME --csv FILE [--type u32|u64|i32|i64|f32|f64]\n"
        "       [--dist NAME[:param]] [--n N] [--threads T] [--reps R] [--warmup W]\n"
        "       [--seed S] [--flush-mb MB]      |   pvsm_bench --list\n", why.c_str());
    std::exit(2);
}

Options parse(int argc, char** argv) {
    std::map<std::string, std::string> valueOf;
    for (int argumentIndex = 1; argumentIndex < argc; ++argumentIndex) {
        const std::string option = argv[argumentIndex];
        if (option == "--list" || option == "--version") { valueOf[option] = "1"; continue; }
        if (option.rfind("--", 0) != 0 || argumentIndex + 1 >= argc) usage("bad argument " + option);
        valueOf[option] = argv[++argumentIndex];
    }
    Options options;
    try {
        for (const auto& [option, value] : valueOf) {
            if      (option == "--list")     options.list = true;
            else if (option == "--version")  options.version = true;
            else if (option == "--algo")     options.algorithmName = value;
            else if (option == "--type")     options.type = value;
            else if (option == "--dist")     options.distribution = value;
            else if (option == "--csv")      options.csvPath = value;
            else if (option == "--n")        options.keyCount = std::stoull(value);
            else if (option == "--seed")     options.seed = std::stoull(value);
            else if (option == "--threads")  options.threads = std::stoi(value);
            else if (option == "--reps")     options.repetitions = std::stoi(value);
            else if (option == "--warmup")   options.warmup = std::stoi(value);
            else if (option == "--flush-mb") options.flushMegabytes = std::stoull(value);
            else usage("unknown option " + option);
        }
    } catch (const std::logic_error&) { usage("bad numeric value"); }
    if (!options.list && !options.version && (options.algorithmName.empty() || options.csvPath.empty())) usage("--algo and --csv are required");
    if (options.threads < 1 || options.repetitions < 1 || options.warmup < 0 || options.keyCount < 1) usage("out-of-range value");
    return options;
}

// The bucket count B that PVSM resolves for (T, keyCount) under the current Profile; the explicit pvsm_b<B>
// variants report their B; other algorithms have none (0).
template <class T>
std::uint64_t buckets_of(const std::string& algorithmName, std::uint64_t keyCount) {
    if (algorithmName == "pvsm" || algorithmName == "pvsm_res" || algorithmName == "pvsm_aa")
        return static_cast<std::uint64_t>(PVSM::init().template bucketsFor<T>(static_cast<std::size_t>(keyCount)));
    if (algorithmName.rfind("pvsm_b", 0) == 0) return std::stoull(algorithmName.substr(6));
    return 0;
}

// ---- One cell -------------------------------------------------------------
template <class T>
int run(const Options& options) {
    // 1. Find the algorithm.
    const std::vector<Algo<T>> algorithms = registry<T>();
    const Algo<T>*             algorithm  = nullptr;
    for (const auto& candidate : algorithms) if (options.algorithmName == candidate.name) algorithm = &candidate;
    if (!algorithm) {
        std::fprintf(stderr, "'%s' is not available for type %s (see --list)\n", options.algorithmName.c_str(), options.type.c_str());
        return 3;
    }
    if (!algorithm->parallel && options.threads != 1) usage(options.algorithmName + " is sequential: use --threads 1");

    // 2. Generate the input once. Every repetition sorts an identical copy of it.
    const DistSpec distribution = parse_dist(options.distribution);
    std::vector<T> masterInput(options.keyCount);
    double         distributionParameter = 0;
    try { distributionParameter = generate(distribution, options.seed, masterInput); }
    catch (const std::invalid_argument& error) { usage(error.what()); }
    const Fingerprint expected = fingerprint(masterInput.data(), options.keyCount, options.threads);

    GuardedBuffer<T> input(options.keyCount), output(options.keyCount);  // allocated and zero-filled (pages touched) here

    // 3. One repetition: restore input, (prepare), (flush), time the call, verify.
    //    The first repetition of the process is verified in full; every later one must produce a
    //    bit-identical output (equal digest), which is a complete check because the sorted output is unique.
    struct Repetition {
        std::int64_t                nanoseconds;
        long                        involuntarySwitches;
        long                        minorFaults;
        bool                        correct;
        bool                        fullCheck;
        Digest                      digest;
        long long                   energyMicrojoules;
        std::array<std::int64_t, 5> phaseNanoseconds;
    };
    const RaplPackage rapl;
    bool   haveReference = false;
    Digest referenceDigest{};
    auto runOneRepetition = [&]() -> Repetition {
        std::memcpy(input.data(), masterInput.data(), options.keyCount * sizeof(T));
        if (algorithm->prepare) algorithm->prepare(input.data(), output.data(), options.keyCount);
        flush_caches(options.flushMegabytes);
        const long switchesBefore = involuntary_switches();
        const long faultsBefore   = minor_faults();
        g_phase_ns = {};
        const long long energyBefore = rapl.read();
        const auto      startTime    = Clock::now();
        algorithm->sort(input.data(), output.data(), options.keyCount);
        const auto      endTime      = Clock::now();
        const long long energyAfter  = rapl.read();
        const long switchesAfter = involuntary_switches();
        const long faultsAfter   = minor_faults();
        const T* result = algorithm->in_place ? input.data() : output.data();
        bool correct = input.guard_intact() && output.guard_intact();
        const bool fullCheck = !haveReference;
        if (!algorithm->verifiable) {   // partial result by design (pvsm_block): only the guard check applies
            const Digest digest = output_digest(result, options.keyCount, options.threads);   // still read, so the harness traffic equals that of every other repetition
            if (fullCheck) haveReference = true;
            return {elapsed_ns(startTime, endTime), switchesAfter - switchesBefore, faultsAfter - faultsBefore, correct, fullCheck, digest, rapl.delta(energyBefore, energyAfter), g_phase_ns};
        }
        if (fullCheck)
            correct = correct && is_sorted_ascending(result, options.keyCount, options.threads)
                              && fingerprint(result, options.keyCount, options.threads) == expected;
        const Digest digest = output_digest(result, options.keyCount, options.threads);
        if (fullCheck) { referenceDigest = digest; haveReference = correct; }
        else correct = correct && digest == referenceDigest;
        return {elapsed_ns(startTime, endTime), switchesAfter - switchesBefore, faultsAfter - faultsBefore, correct, fullCheck, digest, rapl.delta(energyBefore, energyAfter), g_phase_ns};
    };

    // 4. Warm-up (untimed, still verified), then the timed repetitions.
    std::vector<Repetition> repetitions;
    try {
        for (int warmupIndex = 0; warmupIndex < options.warmup; ++warmupIndex)
            if (!runOneRepetition().correct) { std::fprintf(stderr, "warm-up produced wrong output\n"); return 1; }
        for (int repetitionIndex = 0; repetitionIndex < options.repetitions; ++repetitionIndex) repetitions.push_back(runOneRepetition());
    } catch (const std::domain_error& error) {  // an adapter rejects this key count (e.g. Origami)
        std::fprintf(stderr, "%s: %s\n", options.algorithmName.c_str(), error.what());
        return 3;
    }

    // 5. One CSV row per timed repetition.
    const Meta meta = collect_meta();
    CsvWriter  csv(options.csvPath);
    bool                allCorrect = true;
    std::vector<double> timesMilliseconds;
    for (int repetitionIndex = 0; repetitionIndex < options.repetitions; ++repetitionIndex) {
        const Repetition& repetition = repetitions[repetitionIndex];
        const auto& phase = repetition.phaseNanoseconds;
        csv.write(meta, Row{options.algorithmName, options.type, distribution.name, algorithm->in_place, algorithm->parallel, distributionParameter,
                            options.keyCount, options.seed, options.threads, options.warmup, repetitionIndex, options.flushMegabytes,
                            repetition.nanoseconds, repetition.involuntarySwitches, repetition.correct, repetition.fullCheck, repetition.digest.sumHash, repetition.digest.rotatedXorHash,
                            buckets_of<T>(options.algorithmName, options.keyCount), repetition.minorFaults, peak_rss_kb(), repetition.energyMicrojoules,
                            phase[0] == 0 ? std::string() : std::format("{};{};{};{};{}", phase[0], phase[1], phase[2], phase[3], phase[4])});
        allCorrect = allCorrect && repetition.correct;
        timesMilliseconds.push_back(double(repetition.nanoseconds) * 1e-6);
    }

    // 6. Human-readable summary on stderr (the analysis uses the CSV only).
    const Summary summary = summarize(timesMilliseconds);
    std::fprintf(stderr,
        "%-12s %-4s %-14s n=%-11llu T=%-3d median %9.3f ms  IQR [%.3f, %.3f]  min %.3f  "
        "%.3f ns/elem  %s\n",
        options.algorithmName.c_str(), options.type.c_str(), options.distribution.c_str(), (unsigned long long)options.keyCount, options.threads,
        summary.median, summary.q1, summary.q3, summary.min, summary.median * 1e6 / double(options.keyCount), allCorrect ? "ok" : "WRONG OUTPUT");
    return allCorrect ? 0 : 1;
}

template <class T>
void list_algorithms(const char* type) {
    for (const auto& algorithm : registry<T>())
        std::printf("%-6s %-14s %-12s %s\n", type, algorithm.name,
                    algorithm.in_place ? "in-place" : "out-of-place", algorithm.parallel ? "parallel" : "sequential");
}

}  // namespace

int main(int argc, char** argv) {
    const Options options = parse(argc, argv);
    if (options.version) {  // provenance of this binary, read by run_matrix.py before a confirmatory run
        std::printf("git=%s src_sha256=%s versions=%s\n", PVSM_BENCH_GIT, PVSM_BENCH_SRC_SHA256, PVSM_BENCH_VERSIONS);
        return 0;
    }
    if (options.list) {
        list_algorithms<std::uint32_t>("u32"); list_algorithms<std::uint64_t>("u64");
        list_algorithms<std::int32_t>("i32");  list_algorithms<std::int64_t>("i64");
        list_algorithms<float>("f32");         list_algorithms<double>("f64");
        return 0;
    }
    set_threads(options.threads);  // before any threading runtime starts (incl. the generators)

    if (options.type == "u32") return run<std::uint32_t>(options);
    if (options.type == "u64") return run<std::uint64_t>(options);
    if (options.type == "i32") return run<std::int32_t>(options);
    if (options.type == "i64") return run<std::int64_t>(options);
    if (options.type == "f32") return run<float>(options);
    if (options.type == "f64") return run<double>(options);
    usage("unknown type " + options.type);
}
