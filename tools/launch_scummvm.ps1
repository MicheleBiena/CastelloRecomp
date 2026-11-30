param(
    [string]$ScummVM = (Join-Path $PSScriptRoot '..\third_party\scummvm\scummvm-2026.4.0-win32-x86_64\scummvm.exe'),
    [string]$GameCopy = (Join-Path $PSScriptRoot '..\work\scummvm\game'),
    [string]$Work = (Join-Path $PSScriptRoot '..\work\scummvm\interactive'),
    [ValidatePattern('^director:[a-z0-9][a-z0-9_-]*$')]
    [string]$GameId = 'director:director',
    [switch]$AudioDiagnostics,
    [ValidateSet('opengl', 'surfacesdl')]
    [string]$GraphicsMode = 'opengl'
)
$ErrorActionPreference = 'Stop'
$workspace = (Resolve-Path (Join-Path $PSScriptRoot '..\work')).Path
$gamePath = (Resolve-Path -LiteralPath $GameCopy).Path
if (-not $gamePath.StartsWith($workspace + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'GameCopy must be a disposable copy inside the project work directory.'
}
$workPath = [IO.Path]::GetFullPath($Work)
if (-not $workPath.StartsWith($workspace + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Work must be inside the project work directory.'
}
if ($workPath -eq $gamePath -or $workPath.StartsWith($gamePath + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase) -or $gamePath.StartsWith($workPath + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'GameCopy and Work must be separate directories.'
}
$exe = (Resolve-Path -LiteralPath $ScummVM).Path
New-Item -ItemType Directory -Force -Path $workPath, (Join-Path $workPath 'saves'), (Join-Path $workPath 'screenshots') | Out-Null
$configPath = Join-Path $workPath 'scummvm.ini'
$savePath = Join-Path $workPath 'saves'
$screenshotPath = Join-Path $workPath 'screenshots'
# Keep each run separate so a later test cannot overwrite previous evidence.
$sessionId = (Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + [guid]::NewGuid().ToString('N').Substring(0, 8)
$sessionPath = Join-Path (Join-Path $workPath 'sessions') $sessionId
New-Item -ItemType Directory -Force -Path $sessionPath | Out-Null
$stdoutPath = Join-Path $sessionPath 'stdout.log'
$stderrPath = Join-Path $sessionPath 'stderr.log'
$nativeLogPath = Join-Path $sessionPath 'scummvm.log'
Write-Output "Session logs: $sessionPath"
$arguments = @("--config=$configPath", "--path=$gamePath", "--savepath=$savePath", "--screenshotpath=$screenshotPath", "--logfile=$nativeLogPath", "--gfx-mode=$GraphicsMode", '--no-fullscreen')
if ($AudioDiagnostics) {
    $arguments += @('--debuglevel=5', '--debugflags=paths,lingoexec,sound')
} else {
    $arguments += '--debuglevel=3'
}
$arguments += $GameId
Push-Location -LiteralPath $workPath
try {
    # Windows PowerShell 5.1 turns native stderr into error records. A warning
    # must not interrupt ScummVM; the exit code still reports real failure.
    $ErrorActionPreference = 'Continue'
    & $exe @arguments 1> $stdoutPath 2> $stderrPath
    $exitCode = $LASTEXITCODE
    $ErrorActionPreference = 'Stop'
    if ($exitCode -ne 0) {
        throw "ScummVM exited with code $exitCode. See $stderrPath and $stdoutPath."
    }
    Write-Output "ScummVM closed. Logs: $stdoutPath and $stderrPath"
} finally {
    Pop-Location
}
