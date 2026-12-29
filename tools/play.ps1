# Starts the game; builds and imports first when this copy has never been started.   -Check: do everything but start it
param([switch]$Check)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$godot = & "$PSScriptRoot\find-godot.ps1"
$dll = "$root\.godot\mono\temp\bin\Debug\ChristmasHouse.dll"
$newest = Get-ChildItem "$root\src", "$root\games" -Recurse -Filter *.cs | Sort-Object LastWriteTime | Select-Object -Last 1
if (-not (Test-Path $dll) -or (Get-Item $dll).LastWriteTime -lt $newest.LastWriteTime) {
    'Building the game...'
    dotnet build "$root\ChristmasHouse.csproj" -c Debug -v q -nologo
    if ($LASTEXITCODE) { exit 1 }
}
if (-not (Test-Path "$root\.godot\imported")) {
    'Preparing pictures and models, only this once...'
    $p = Start-Process $godot -WindowStyle Hidden -Wait -PassThru -ArgumentList '--headless', '--path', "`"$root`"", '--import'
    if ($p.ExitCode) { exit 1 }
}
if ($Check) { "ready: $godot"; exit 0 }
Start-Process $godot -ArgumentList '--path', "`"$root`""
