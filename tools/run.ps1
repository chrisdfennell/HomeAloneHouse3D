# Builds the project and runs the game's own test, off screen and silent.
#   pwsh tools/run.ps1              the whole evening, walked by a script
#   pwsh tools/run.ps1 shots        pictures of every room     (-Only hall,living)
#   ... shots -Flicker              also looks for flicker while the camera creeps; -Wide: speed at 5120x1440
#   pwsh tools/run.ps1 import       only build and import
param([string]$What = 'test', [string]$Only, [int]$Minutes = 40, [switch]$Why, [switch]$Flicker, [switch]$Wide, [switch]$Fill)
$ErrorActionPreference = 'Stop'
$env:MSBUILDDISABLENODEREUSE = '1'
$root = Split-Path $PSScriptRoot
& "$PSScriptRoot\wait.ps1"
$godot = & "$PSScriptRoot\find-godot.ps1" -Console
dotnet build "$root\ChristmasHouse.csproj" -c Debug -v q -nologo 2>&1 | Where-Object { $_ -match 'error|warn' } | Select-Object -Unique -First 15
if ($LASTEXITCODE) { exit 1 }
function Run([string[]]$a, [string]$log) {
    $p = Start-Process $godot -WindowStyle Hidden -PassThru -RedirectStandardOutput $log -RedirectStandardError "$log.err" -ArgumentList $a
    $null = $p.Handle
    try { $p.PriorityClass = 'BelowNormal' } catch {}
    $ok = $p.WaitForExit($Minutes * 60000)
    if (-not $ok) { $p.Kill($true); Write-Host 'STUCK: stopped' }
    $ok ? $p.ExitCode : 99
}
New-Item -ItemType Directory -Force "$root\shots" | Out-Null
if (-not (Test-Path "$root\shots\.gdignore")) { '' | Set-Content "$root\shots\.gdignore" }
$c = Run @('--headless', '--path', "`"$root`"", '--import') "$root\shots\import.log"
Get-Content "$root\shots\import.log.err" | Where-Object { $_ -match 'ERROR' } | Select-Object -Unique -First 10
if ($What -eq 'import') { exit $c }
& "$PSScriptRoot\wait.ps1" -Gpu
$user = @("--$What"); if ($Only) { $user += "--only=$Only" }; if ($Why) { $user += "--why" }; if ($Flicker) { $user += "--flicker" }; if ($Wide) { $user += "--wide" }; if ($Fill) { $user += "--fill" }
$c = Run (@('--position', '9000,4000', '--audio-driver', 'Dummy', '--resolution', ($Wide ? '5120x1440' : '1600x900'), '--path', "`"$root`"", '--') + $user) "$root\shots\$What.log"
Get-Content "$root\shots\$What.log" | Where-Object { $_ -match '^FAIL|^  |SELFTEST|draws|baked' }
Get-Content "$root\shots\$What.log.err" | Where-Object { $_ -match 'ERROR|Exception|at ' } | Select-Object -Unique -First 20
exit $c
