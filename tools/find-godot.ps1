# Prints the path of Godot 4 .NET. GODOT in the environment wins.
param([switch]$Console)
$pat = $Console ? 'Godot_v4*mono_win64.exe' : 'Godot_v4*mono_win64.exe'
$g = $env:GODOT
if (-not $g) { $g = Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\GodotEngine.GodotEngine.Mono*", "$env:LOCALAPPDATA\Programs\Godot\*" -Recurse -Filter $pat -ErrorAction SilentlyContinue | Sort-Object Name -Descending | Select-Object -First 1 -ExpandProperty FullName }
if (-not $g) { throw 'Godot 4 .NET not found: set GODOT to its .exe' }
$g
