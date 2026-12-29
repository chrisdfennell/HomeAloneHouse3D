# Runs one Blender script in the background, below normal priority. pwsh tools/blender.ps1 build_house
param([Parameter(Mandatory)][string]$Script, [string[]]$More)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$blender = $env:BLENDER
if (-not $blender) { $blender = Get-ChildItem 'C:\Program Files\Blender Foundation\*\blender.exe' -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName }
if (-not $blender) { throw 'Blender not found: set BLENDER to blender.exe' }
& "$PSScriptRoot\wait.ps1" -Gpu:($Script -match 'render' -or ($Script -match 'bake' -and $More.Count -and ($More[0] -split ',' | Where-Object { $_ -ne 'none' -and $_ -notmatch '=$' })))
New-Item -ItemType Directory -Force "$root\blender\out" | Out-Null
$log = "$root\blender\out\$Script.log"
$p = Start-Process $blender -WindowStyle Hidden -PassThru -RedirectStandardOutput $log -RedirectStandardError "$log.err" -ArgumentList (@('--background', '--factory-startup', '--python-exit-code', '1', '--python', "`"$root\blender\$Script.py`"", '--', "`"$root`"") + $More)
$null = $p.Handle
$p.PriorityClass = 'BelowNormal'
$p.WaitForExit()
Get-Content $log, "$log.err" | Where-Object { $_ -match 'Error|Traceback|line \d+|HOUSE|PROPS|RENDER|BAKE|STATIC|UNWRAP' } | Select-Object -Last 25
exit $p.ExitCode
