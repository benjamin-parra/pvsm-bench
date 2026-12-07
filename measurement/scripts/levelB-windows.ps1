# Nivel B Windows (m8a.16xlarge): puerta de 64 CPUs logicas + humo PVSM vs Origami hasta T=32 en n=2^26 u32.
# Uso: .\levelB-windows.ps1 -Blob rand_u32_2p26.bin   (desde C:\b, con los .exe y libomp.dll al lado)
param([Parameter(Mandatory=$true)][string]$Blob, [int]$Reps = 3)
$ErrorActionPreference = "Stop"; Set-Location $PSScriptRoot
$logical = (Get-CimInstance Win32_ComputerSystem).NumberOfLogicalProcessors
"CPU: " + (Get-CimInstance Win32_Processor | Select-Object -First 1).Name
"CPUs logicas: $logical"
if ($logical -lt 64) { Write-Error "Hacen falta 64 CPUs logicas; hay $logical"; exit 1 }
function Run($exe, $argline) {
  $p = Start-Process -FilePath $exe -ArgumentList $argline -NoNewWindow -PassThru -RedirectStandardOutput o.txt -RedirectStandardError e.txt
  if (-not $p.WaitForExit(180000)) { "TIMEOUT $exe $argline"; $p.Kill(); return }
  Get-Content o.txt
}
$env:BENCH_HEADER = "1"; Run ".\pvsm-znver5-u32.exe" "$Blob 20 1 0 1" | Select-Object -First 1; Remove-Item Env:\BENCH_HEADER
foreach ($T in @(1, 8, 32)) {
  foreach ($k in @(8)) { Run ".\origami-znver5-u32.exe" "$Blob 26 $T $k $Reps $T" }
  Run ".\pvsm-znver5-u32.exe" "$Blob 26 $T 0 $Reps"
}
"DONE"
