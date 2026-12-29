# Before anything heavy. With -Gpu it waits at most 90 seconds for another Godot that draws.
param([switch]$Gpu)
$until = (Get-Date).AddSeconds(90)
while ($Gpu -and (Get-Date) -lt $until) {
    $g = Get-CimInstance Win32_Process -Filter "Name LIKE '%godot%'"
    if (-not ($g | Where-Object { $_.CommandLine -match '--path|res://' -and $_.CommandLine -notmatch '--headless' })) { break }
    Start-Sleep 5
}
