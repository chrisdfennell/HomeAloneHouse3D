# Puts pictures on one contact sheet. pwsh tools/sheet.ps1 out.png a.png b.png ...
param([string]$Out, [Parameter(ValueFromRemainingArguments)][string[]]$In)
Add-Type -AssemblyName System.Drawing
$cols = 2; $w = 800; $h = 450
$rows = [int][Math]::Ceiling($In.Count / $cols)
$b = [Drawing.Bitmap]::new($cols * $w, $rows * $h); $g = [Drawing.Graphics]::FromImage($b); $f = [Drawing.Font]::new('Arial', 14)
for ($i = 0; $i -lt $In.Count; $i++) {
    $im = [Drawing.Image]::FromFile($In[$i]); $x = ($i % $cols) * $w; $y = [Math]::Floor($i / $cols) * $h
    $g.DrawImage($im, $x, $y, $w, $h); $g.DrawString([IO.Path]::GetFileNameWithoutExtension($In[$i]), $f, [Drawing.Brushes]::White, $x + 6, $y + 4); $im.Dispose()
}
$b.Save($Out); $g.Dispose(); $b.Dispose()
