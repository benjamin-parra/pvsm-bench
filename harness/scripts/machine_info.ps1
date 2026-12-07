# machine_info.ps1 — Windows counterpart of machine_info.sh.
# Usage: powershell -File bench\scripts\machine_info.ps1 > results\<host>\machine.txt
"date_utc: " + (Get-Date).ToUniversalTime().ToString("s") + "Z"
"hostname: " + $env:COMPUTERNAME
"== os";        Get-CimInstance Win32_OperatingSystem | Format-List Caption, Version, BuildNumber
"== cpu";       Get-CimInstance Win32_Processor | Format-List Name, NumberOfCores, NumberOfLogicalProcessors, MaxClockSpeed, L2CacheSize, L3CacheSize
"== memory";    Get-CimInstance Win32_PhysicalMemory | Format-Table BankLabel, Capacity, Speed, ConfiguredClockSpeed, PartNumber
"== power";     powercfg /getactivescheme
"== compilers"; foreach ($c in "g++", "clang++", "clang-cl", "cl") { if (Get-Command $c -ErrorAction SilentlyContinue) { & $c --version 2>&1 | Select-Object -First 1 } }
