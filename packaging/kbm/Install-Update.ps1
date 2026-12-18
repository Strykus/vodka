# VODKA 0.7.7-KBM update. Updates a VODKA / VODKA-KBM folder (0.7.3-KBM, 0.7.6-KBM or
# any other with vodka.exe) to 0.7.7-KBM and points the launcher at that folder's
# vodka.exe and bindings.ini. No other launcher or game setting is changed.
# Source: https://github.com/Strykus/vodka (branch vodka-0.7.7-kbm).
# Every replaced file is kept next to the original as *.before-077.
param(
    [string]$Dst,
    [string]$AppData = $env:APPDATA,
    [switch]$Yes
)
$ErrorActionPreference = 'Stop'
$src = Split-Path -Parent $PSCommandPath
$tag = '.before-077'
$utf8 = New-Object System.Text.UTF8Encoding $false

function Get-KbmVersion([string]$dir) {
    foreach ($f in 'README-KBM.txt', 'CHANGELOG.md') {
        $p = Join-Path $dir $f
        if (Test-Path -LiteralPath $p) {
            $m = Select-String -LiteralPath $p -Pattern '(\d+\.\d+\.\d+)' -List
            if ($m) { return $m.Matches[0].Groups[1].Value + $(if ($f -like 'README*') { '-KBM' } else { '' }) }
        }
    }
    'unknown'
}

if (-not $Dst) { $Dst = Read-Host 'Folder to update (drag it here, then Enter)' }
$Dst = $Dst.Trim().Trim('"')
if (-not $Dst) { throw 'No folder given.' }

$fresh = -not (Test-Path -LiteralPath (Join-Path $Dst 'vodka.exe'))
if ($fresh) {
    Write-Host "vodka.exe is not in '$Dst'." -ForegroundColor Yellow
    Write-Host 'A new 0.7.7-KBM folder will be set up there. Runtimes (DLSS, FSR, XeSS, Streamline...)'
    Write-Host 'are not in this update: install them in the launcher (System), or use the full zip.'
    if (-not $Yes -and (Read-Host 'Continue? (y/n)') -notmatch '^[yYдД]') { Write-Host 'Nothing changed.'; return }
    New-Item -ItemType Directory -Path $Dst -Force | Out-Null
}
$Dst = (Resolve-Path -LiteralPath $Dst).Path
$before = if ($fresh) { 'none' } else { Get-KbmVersion $Dst }

$running = Get-Process -Name vodka, vodka-launcher -ErrorAction SilentlyContinue
if ($running) { throw 'Close the game and the VODKA launcher first, then run this again.' }

# 1. Our files, keeping the replaced ones.
$ours = 'vodka.exe', 'vodka-launcher.exe', 'bindings.ini', 'bindings-vodka.ini', 'rs-camera.txt',
        'rs-minigame.txt', 'Start-VD.cmd', 'README-KBM.txt', 'README-KBM-RU.txt', 'Bind-Editor.html',
        'mandy-icons\keyboard.gfx'
# The public release carries no key-cap icon pack: an installed one stays as it is.
$optional = 'mandy-icons\keyboard.gfx'
$missing = $ours | Where-Object { $optional -notcontains $_ -and -not (Test-Path -LiteralPath (Join-Path $src $_)) }
if ($missing) { throw "This package is incomplete, missing: $($missing -join ', ')" }
$kept = @()
$icons = 'not in this package'
foreach ($rel in $ours) {
    if (-not (Test-Path -LiteralPath (Join-Path $src $rel))) { continue }
    if ($optional -contains $rel) { $icons = 'updated' }
    $to = Join-Path $Dst $rel
    New-Item -ItemType Directory -Path (Split-Path -Parent $to) -Force | Out-Null
    if ((Test-Path -LiteralPath $to) -and -not (Test-Path -LiteralPath "$to$tag")) {
        Copy-Item -LiteralPath $to -Destination "$to$tag"
        $kept += "$rel$tag"
    }
    Copy-Item -LiteralPath (Join-Path $src $rel) -Destination $to -Force
}
# 2. Official 0.7.7 files (shader replacements, scripts, licenses, docs).
$base = Join-Path $src 'base-0.7.7'
Get-ChildItem -LiteralPath $base -Recurse -File | ForEach-Object {
    $to = Join-Path $Dst $_.FullName.Substring($base.Length + 1)
    New-Item -ItemType Directory -Path (Split-Path -Parent $to) -Force | Out-Null
    Copy-Item -LiteralPath $_.FullName -Destination $to -Force
}
New-Item -ItemType Directory -Path (Join-Path $Dst 'docs\kbm') -Force | Out-Null
Copy-Item -Path (Join-Path $src 'docs\kbm\*') -Destination (Join-Path $Dst 'docs\kbm') -Recurse -Force
# 3. Reflex 2 Frame Warp runtime, if missing.
$warp = Join-Path $Dst 'dlss\nvngx_latewarp.dll'
$warpNote = 'already there'
$warpSrc = Join-Path $src 'dlss\nvngx_latewarp.dll'
if (-not (Test-Path -LiteralPath $warp)) {
    if (Test-Path -LiteralPath $warpSrc) {
        New-Item -ItemType Directory -Path (Split-Path -Parent $warp) -Force | Out-Null
        Copy-Item -LiteralPath $warpSrc -Destination $warp
        $warpNote = 'added'
    } else {
        $warpNote = 'missing: install "RTX Reflex 2 Frame Warp" in the launcher (System -> Get Runtimes)'
    }
}

# 4. Launcher: only paths.larpExe and paths.bindings.
$cfgDir = Join-Path $AppData 'app.skuza.vodka'
$cfgPath = Join-Path $cfgDir 'launcher-config.json'
$exe = Join-Path $Dst 'vodka.exe'
$bind = Join-Path $Dst 'bindings.ini'
if (Test-Path -LiteralPath $cfgPath) {
    $text = [IO.File]::ReadAllText($cfgPath).TrimStart([char]0xFEFF)
    $cfg = $text | ConvertFrom-Json
    if (-not (Test-Path -LiteralPath "$cfgPath$tag")) { Copy-Item -LiteralPath $cfgPath -Destination "$cfgPath$tag" }
} else {
    New-Item -ItemType Directory -Path $cfgDir -Force | Out-Null
    $cfg = [pscustomobject]@{}
}
if (-not $cfg.paths) { $cfg | Add-Member -Force NoteProperty paths ([pscustomobject]@{}) }
$oldExe = $cfg.paths.larpExe
$oldBind = $cfg.paths.bindings
$cfg.paths | Add-Member -Force NoteProperty larpExe $exe
$cfg.paths | Add-Member -Force NoteProperty bindings $bind
$json = $cfg | ConvertTo-Json -Depth 20
$null = $json | ConvertFrom-Json   # must still parse
[IO.File]::WriteAllText($cfgPath, $json, $utf8)

Write-Host ''
Write-Host "Updated:  $Dst" -ForegroundColor Green
Write-Host "          $before -> 0.7.7-KBM"
Write-Host "          vodka.exe, vodka-launcher.exe, bindings.ini (ours), Bind-Editor.html, Start-VD.cmd, README-KBM,"
Write-Host "          shader-replace and other official 0.7.7 files; Reflex 2 runtime: $warpNote"
Write-Host "          key-cap icon pack: $icons"
if ($kept) { Write-Host "Kept old: $($kept -join ', ')" }
Write-Host "Launcher: $cfgPath"
Write-Host "  core     $(if ($oldExe) { $oldExe } else { '(not set)' })"
Write-Host "        -> $exe"
Write-Host "  bindings $(if ($oldBind) { $oldBind } else { '(not set)' })"
Write-Host "        -> $bind"
Write-Host '  Nothing else in the launcher or game settings was changed.'
if ($fresh) { Write-Host '  Choose the game folder in the launcher (Settings -> Folders) if it is not set.' }
Write-Host "Start the game with Start-VD.cmd in $Dst"
