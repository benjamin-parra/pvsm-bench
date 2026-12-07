# Instancia Windows PEQUEÑA: solo comprueba que los .exe cargan, ordenan y verifican (sin la puerta de 64 CPUs).
# Uso: .\smoke-windows.ps1 -Blob C:\data\random_u32_2p28.bin   (cualquier blob; usa n=2^20)
param([Parameter(Mandatory=$true)][string]$Blob, [string]$BlobI64 = $Blob)
$ErrorActionPreference = "Stop"; Set-Location $PSScriptRoot
(Get-CimInstance Win32_Processor | Select-Object -First 1).Name
"CPUs logicas: " + (Get-CimInstance Win32_ComputerSystem).NumberOfLogicalProcessors
& .\pvsm-znver5-u32.exe  $Blob   20 2 0 1
# Origami: el ultimo argumento (n_cores) debe ser T (=2); con 0 se cuelga.
# Origami: el ultimo argumento (n_cores) debe ser T; con 0 se cuelga.
& .\origami-znver5-u32.exe $Blob 26 2 4 1 2 2>&1
& .\pvsm-znver5-i64.exe  $BlobI64 20 2 0 1
