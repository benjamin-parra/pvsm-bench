# run_normal.ps1 -- Origami (con el arreglo de duplicados, origami_fix2_512, registros AVX-512) contra PVSM con claves u32 NORMALES (copia de run_exp.ps1 del 2026-12-07,
#   misma instancia m8a.16xlarge, mismos binarios salvo el generador, que ahora incluye 'normal' como en la campana Linux del 2026-11-09). Solo claves normales, sin anclas. CSV Wnormal.csv, semilla de bloques 20261209.
#   - u32, normal (PBBS hash64 + Box-Muller; el MISMO generador y las mismas semillas que Linux: el proceso p usa seed=p)
#   - Origami: n_M = 2^26 (3 procesos x 5 reps; subdesborda por debajo de 2^26), n_L = 2^30 (2 procesos x 3 reps), T = 1,2,4,8,16,32. PVSM solo de ancla: 2^26 con T = 1,8,32 (3 x 5) y 2^30 con T = 8,32 (1 x 3). Warm-up de 1 pasada dentro del bench
#   - T = 1,2,4,8,16,32 (Origami: potencias de 2, T <= 32 y T <= cores/2); Origami con k = 4 y 16, PVSM con B automatico (param 0)
#   - un proceso por celda, rondas de bloques aleatorizados (Random(20261102 + ronda)), timeout por lanzamiento
#   - verificacion en cada repeticion: orden + huella de multiconjunto + digest posicional (igual al de Linux)
# Marcas en <Out>: STAGE, CURRENT, DONE / FAIL, run.log.  -Smoke: ensayo barato (n=2^22, T=1,2, 1 proceso, sin puerta de 64 CPUs).
param([string]$Out = "C:\b\campaign", [switch]$Smoke, [int]$TimeoutS = 900)
$ErrorActionPreference = "Continue"; Set-Location $PSScriptRoot
New-Item -ItemType Directory -Force -Path $Out | Out-Null
function Stage($s) { $l = "[stage] $s $(Get-Date -Format HH:mm:ss)"; $l; Add-Content -Path "$Out\run.log" -Value $l -Encoding ascii; Set-Content "$Out\STAGE" $s }
function Fail($m) { "[FAIL] $m" | ForEach-Object { $_; Add-Content -Path "$Out\run.log" -Value $_ -Encoding ascii }; New-Item "$Out\FAIL" -ItemType File -Force | Out-Null; exit 1 }
Stage "setup"
$logical = (Get-CimInstance Win32_ComputerSystem).NumberOfLogicalProcessors
$cpu = (Get-CimInstance Win32_Processor | Select-Object -First 1).Name
"cpu=$cpu logical=$logical" | Out-File "$Out\machine.txt"; Get-ComputerInfo | Select-Object OsName,OsVersion | Out-File "$Out\machine.txt" -Append
if (-not $Smoke -and $logical -lt 64) { Fail "hacen falta 64 CPUs logicas para T=32 en una oleada; hay $logical" }
if (-not (Test-Path ".\libomp.dll")) { Fail "falta libomp.dll" }
if (-not (Test-Path ".\origami_fix2_512-znver5-u32.exe")) { Fail "falta origami_fix2_512-znver5-u32.exe" }
# Puerta AVX-512: el Origami con el arreglo debe dar una salida ordenada (permutacion) en un caso minusculo antes de empezar la campana
$g = Start-Process -FilePath ".\origami_fix2_512-znver5-u32.exe" -ArgumentList "gen:normal:0 22 2 4 1 2" -NoNewWindow -PassThru -RedirectStandardOutput "$Out\gate.txt" -RedirectStandardError "$Out\gate_e.txt"
if (-not $g.WaitForExit(120000)) { $g.Kill(); Fail "origami_fix2_512 no termino el ensayo de puerta" }
$gl = @(Get-Content "$Out\gate.txt" | Where-Object { $_ -match "," })
if ($gl.Count -lt 1) { Fail "origami_fix2_512 sin salida en el ensayo de puerta rc=$($g.ExitCode)" }
$gf = $gl[$gl.Count - 1].Split(",")
if ($gf[13] -ne "1" -or $gf[15] -ne "1") { Fail "origami_fix2_512 dio salida incorrecta en el ensayo de puerta" }
"[gate] origami_fix2_512 ok" | ForEach-Object { $_; Add-Content -Path "$Out\run.log" -Value $_ -Encoding ascii }
$env:OMP_PROC_BIND = "spread"; $env:OMP_PLACES = "cores"; $env:OMP_WAIT_POLICY = "active"
if ($Smoke) { $plans = @(@{dist="normal"; np=22; reps=2; procs=1; Ts=@(1,2); algos=@("pvsm","origami_fix2_512"); ks=@(16)}) }
else {
  $all = @(1,2,4,8,16,32)
  # Origami completo (es lo que falta); PVSM solo como ancla: pocas celdas, para comprobar que sus tiempos con claves normales coinciden con la curva ya graficada
  $plans = @(
    @{dist="normal"; np=26; reps=5; procs=3; Ts=$all; algos=@("origami_fix2_512"); ks=@(16)},
    @{dist="normal"; np=26; reps=5; procs=3; Ts=@(1,8,32); algos=@("pvsm"); ks=@(16)},
    @{dist="uniform"; np=26; reps=5; procs=1; Ts=@(32); algos=@("pvsm","origami_fix2_512"); ks=@(16)},   # control: los binarios reconstruidos (generador con 'normal') deben caer sobre las curvas uniformes ya medidas
    @{dist="normal"; np=30; reps=3; procs=2; Ts=$all; algos=@("origami_fix2_512"); ks=@(16)},
    @{dist="normal"; np=30; reps=3; procs=1; Ts=@(8,32); algos=@("pvsm"); ks=@(16)}
  )
}
$csv = "$Out\Wnormal.csv"; $first = $true; $launch = 0; $bad = 0
foreach ($pl in $plans) {
  Stage ("plan " + $pl.dist + " 2^" + $pl.np)
  for ($round = 0; $round -lt $pl.procs; $round++) {
    $cells = @()
    foreach ($T in $pl.Ts) {
      foreach ($al in $pl.algos) {
        if ($al -like "origami*") { foreach ($k in $pl.ks) { $cells += ,@($al, $T, $k) } }
        else { $cells += ,@($al, $T, 0) }
      }
    }
    $rng = New-Object System.Random (20261209 + $round + 100*$pl.np)
    $cells = $cells | Sort-Object { $rng.Next() }
    foreach ($c in $cells) {
      $impl = $c[0]; $T = $c[1]; $k = $c[2]; $launch++
      Set-Content "$Out\CURRENT" "$($pl.dist) 2^$($pl.np) r$round $impl T=$T k=$k"
      $exe = ".\$impl-znver5-u32.exe"
      $argl = "gen:$($pl.dist):$round $($pl.np) $T $k $($pl.reps)"
      if ($impl -like "origami*") { $argl += " $T" }          # n_cores = T (con 0 se cuelga)
      if ($first) { $env:BENCH_HEADER = "1" } else { Remove-Item Env:\BENCH_HEADER -ErrorAction SilentlyContinue }
      $p = Start-Process -FilePath $exe -ArgumentList $argl -NoNewWindow -PassThru -RedirectStandardOutput "$Out\o.txt" -RedirectStandardError "$Out\e.txt"
      if (-not $p.WaitForExit($TimeoutS * 1000)) { $p.Kill(); "TIMEOUT $impl $argl" | ForEach-Object { $_; Add-Content -Path "$Out\run.log" -Value $_ -Encoding ascii }; $bad++; continue }
      $rows = Get-Content "$Out\o.txt"
      if (-not $rows) { "SIN SALIDA rc=$($p.ExitCode) $impl $argl" | ForEach-Object { $_; Add-Content -Path "$Out\run.log" -Value $_ -Encoding ascii }; $bad++; continue }
      $rows | Add-Content $csv; $first = $false
    }
  }
}
$n = (Get-Content $csv | Measure-Object -Line).Lines - 1
"[done] lanzamientos=$launch fallidos=$bad filas=$n" | ForEach-Object { $_; Add-Content -Path "$Out\run.log" -Value $_ -Encoding ascii }
Stage "done"; New-Item "$Out\DONE" -ItemType File -Force | Out-Null
