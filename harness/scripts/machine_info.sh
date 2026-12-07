#!/usr/bin/env bash
# machine_info.sh — machine description for the paper's hardware table (Linux).
# Usage: bash bench/scripts/machine_info.sh > results/<host>/machine.txt
# Every section is best-effort: a missing tool prints "NA" instead of failing.
section() { echo; echo "== $1"; shift; "$@" 2>&1 || echo "NA"; }
echo "date_utc: $(date -u +%FT%TZ)"
echo "hostname: $(hostname)"
section "uname"            uname -a
section "os-release"       cat /etc/os-release
section "kernel cmdline"   cat /proc/cmdline
section "lscpu"            lscpu
section "caches"           lscpu -C
section "numa"             numactl -H
section "microcode"        grep -m1 microcode /proc/cpuinfo
section "cpu flags"        grep -m1 -E '^(flags|Features)' /proc/cpuinfo
section "governor"         cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor
section "boost"            cat /sys/devices/system/cpu/cpufreq/boost
section "smt"              cat /sys/devices/system/cpu/smt/control
section "thp"              cat /sys/kernel/mm/transparent_hugepage/enabled
section "aslr"             cat /proc/sys/kernel/randomize_va_space
section "memory"           free -b
section "dimms (root)"     sudo -n dmidecode -t memory
section "compilers"        bash -c 'for c in ${CXX:-} g++ clang++; do command -v $c >/dev/null && $c --version | head -1; done'
section "cmake"            cmake --version
