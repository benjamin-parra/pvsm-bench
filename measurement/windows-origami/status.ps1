$d = "C:\b\campaign"
$s = (Get-Content "$d\STAGE" -ErrorAction SilentlyContinue)
$f = @(); foreach ($n in @("DONE","FAIL")) { if (Test-Path "$d\$n") { $f += $n } }
$c = (Get-Content "$d\CURRENT" -ErrorAction SilentlyContinue)
$r = 0; if (Test-Path "$d\Wnormal.csv") { $r = (Get-Content "$d\Wnormal.csv" | Measure-Object -Line).Lines }
"$s|$($f -join ' ')|$c rows=$r"
