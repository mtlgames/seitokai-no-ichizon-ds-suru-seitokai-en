# Kill any DeSmuME whose CPU time grows less than 1 s in 180 s (the random 0-CPU hangs under the coverage chain,
# docs/status.md session p). Prints one line per kill, and exits when the -Until file exists.
# Usage: pwsh -File tools/hang_watchdog.ps1 [-Until work/qa/cover/chain7.done] [-Window 180] [-MinCpu 1]
param([string]$Until = "", [int]$Window = 180, [double]$MinCpu = 1.0, [int]$Step = 30)
$hist = @{}   # pid -> list of (time, cpu)
while ($true) {
    if ($Until -and (Test-Path $Until)) { Write-Output "watchdog: $Until exists, exiting"; break }
    $now = Get-Date
    $seen = @{}
    foreach ($p in @(Get-Process -Name DeSmuME -ErrorAction SilentlyContinue)) {
        $seen[$p.Id] = $true
        if (-not $hist.ContainsKey($p.Id)) { $hist[$p.Id] = New-Object System.Collections.ArrayList }
        [void]$hist[$p.Id].Add(@($now, $p.TotalProcessorTime.TotalSeconds))
        $old = $hist[$p.Id] | Where-Object { ($now - $_[0]).TotalSeconds -ge $Window } | Select-Object -Last 1
        if ($old -and ($p.TotalProcessorTime.TotalSeconds - $old[1]) -lt $MinCpu) {
            try { Stop-Process -Id $p.Id -Force -ErrorAction Stop; Write-Output ("watchdog: killed hung DeSmuME pid {0} at {1:HH:mm}" -f $p.Id, $now) } catch {}
            $hist.Remove($p.Id)
        }
    }
    foreach ($k in @($hist.Keys)) { if (-not $seen.ContainsKey($k)) { $hist.Remove($k) } }
    Start-Sleep -Seconds $Step
}
