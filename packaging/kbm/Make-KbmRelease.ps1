<#
.SYNOPSIS
Packs the VODKA 0.7.7-KBM fork release: a portable zip, an update zip and SHA256SUMS.txt.
.DESCRIPTION
Takes vodka.exe and vodka-launcher.exe built from this checkout and the compiled replacement
shaders (target\shader-replace after a build), and adds the fork's own files from this folder
(bindings.ini with our layout, Bind-Editor.html, Start-VD.cmd, rs-*.txt, README-KBM, Install-Update) and docs\kbm.

The release carries no game files and no third-party runtimes: nvngx_latewarp.dll (Reflex 2
Frame Warp) comes from the launcher's Get Runtimes, and the optional key-cap icon pack
(mandy-icons\keyboard.gfx) is not part of it. Install-Update keeps an installed copy of either.
.PARAMETER Exe
vodka.exe built from this checkout.
.PARAMETER Launcher
vodka-launcher.exe built from this checkout.
.PARAMETER ShaderReplace
Folder with the compiled replacement shaders (target\shader-replace).
.PARAMETER Out
Output folder. Defaults to dist\kbm in the checkout.
.PARAMETER Name
Package name. Defaults to VODKA-0.7.7-KBM.
.EXAMPLE
.\packaging\kbm\Make-KbmRelease.ps1 -Exe target\x86_64-pc-windows-msvc\release\vodka.exe `
    -Launcher target\launcher\release\vodka-launcher.exe -ShaderReplace target\shader-replace
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Exe,
    [Parameter(Mandatory)][string]$Launcher,
    [Parameter(Mandatory)][string]$ShaderReplace,
    [string]$Out,
    [string]$Name = 'VODKA-0.7.7-KBM'
)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $PSCommandPath
$repo = Split-Path -Parent (Split-Path -Parent $here)
if (-not $Out) { $Out = Join-Path $repo 'dist/kbm' }

foreach ($file in $Exe, $Launcher) {
    if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { throw "Missing '$file'." }
}
if (-not (Test-Path -LiteralPath $ShaderReplace -PathType Container)) { throw "Missing folder '$ShaderReplace'." }

# Upstream's release payload (scripts\build-release.ps1), relative path -> source in the checkout.
$base = [ordered]@{
    'LICENSE' = 'LICENSE'
    'README.md' = 'README.md'
    'CHANGELOG.md' = 'CHANGELOG.md'
    'linux/run.sh' = 'linux/run.sh'
    'linux/setup.sh' = 'linux/setup.sh'
    'linux/common.sh' = 'linux/common.sh'
    'linux/README.md' = 'linux/README.md'
    'scripts/get-runtimes.ps1' = 'scripts/get-runtimes.ps1'
    'licenses/D3D12MA-LICENSE.txt' = 'crates/larp-gpu/d3d12ma/LICENSE.txt'
    'licenses/D3D12MA-NOTICES.txt' = 'crates/larp-gpu/d3d12ma/NOTICES.txt'
    'licenses/VI-Ultrawide-CREDITS.txt' = 'crates/larp-ultrawide/CREDITS.txt'
}
$shaderName = '^([0-9a-f]{16}\.(compute|pixel|vertex|mesh))\.(dxil|views|interface|cbvs|srvs|tsrvs|tuavs)$'
# Same RETIRED parsing as scripts\build-release.ps1: retired replacements stay out of the zips.
$retiredRs = Get-Content -Raw -LiteralPath (Join-Path $repo 'crates/larp-gpu/src/retired_shaders.rs')
$retiredBlocks = [regex]::Matches(($retiredRs -replace '(?m)//.*$', ''),
    '(?ms)^[ \t]*const RETIRED:\s*&\[&str\]\s*=\s*&\[(.*?)\];')
if ($retiredBlocks.Count -ne 1) { throw 'Expected one RETIRED shader list in retired_shaders.rs.' }
$retired = foreach ($entry in ($retiredBlocks[0].Groups[1].Value.Trim() -replace ',$', '').Split(',')) {
    if ($entry.Trim() -cnotmatch '^"([0-9a-f]{16}\.(?:compute|pixel|vertex|mesh))"$') {
        throw "Invalid RETIRED shader entry in retired_shaders.rs: '$entry'."
    }
    $Matches[1]
}
$shaders = [ordered]@{}
$skipped = 0
foreach ($file in Get-ChildItem -LiteralPath $ShaderReplace -File -Recurse | Sort-Object FullName) {
    $rel = [IO.Path]::GetRelativePath($ShaderReplace, $file.FullName) -replace '\\', '/'
    if ($file.Name -cnotmatch $shaderName -or ($rel.Contains('/') -and -not $rel.StartsWith('nvidia-od/'))) {
        throw "Unexpected file in the shader folder: '$rel'."
    }
    if ($retired -contains $Matches[1]) { $skipped++; continue }
    $shaders["shader-replace/$rel"] = $file.FullName
}
if (-not ($shaders.Keys | Where-Object { $_ -like '*.dxil' })) { throw "No compiled shaders in '$ShaderReplace'." }

# The fork's own files.
$ours = [ordered]@{
    'vodka.exe' = (Resolve-Path -LiteralPath $Exe).Path
    'vodka-launcher.exe' = (Resolve-Path -LiteralPath $Launcher).Path
}
foreach ($file in 'bindings.ini', 'bindings-vodka.ini', 'rs-camera.txt', 'rs-minigame.txt', 'Start-VD.cmd',
                  'README-KBM.txt', 'README-KBM-RU.txt', 'Bind-Editor.html') {
    $ours[$file] = Join-Path $here $file
}
foreach ($file in Get-ChildItem -LiteralPath (Join-Path $repo 'docs/kbm') -File | Sort-Object Name) {
    $ours["docs/kbm/$($file.Name)"] = $file.FullName
}

$portable = [ordered]@{}
foreach ($k in $ours.Keys) { $portable[$k] = $ours[$k] }
foreach ($k in $base.Keys) { $portable[$k] = Join-Path $repo $base[$k] }
foreach ($k in $shaders.Keys) { $portable[$k] = $shaders[$k] }

$update = [ordered]@{
    'Install-Update.cmd' = Join-Path $here 'Install-Update.cmd'
    'Install-Update.ps1' = Join-Path $here 'Install-Update.ps1'
}
foreach ($k in $ours.Keys) { $update[$k] = $ours[$k] }
foreach ($k in $base.Keys) { $update["base-0.7.7/$k"] = Join-Path $repo $base[$k] }
foreach ($k in $shaders.Keys) { $update["base-0.7.7/$k"] = $shaders[$k] }

Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
function New-Zip([string]$zip, $entries) {
    foreach ($k in $entries.Keys) {
        if (-not (Test-Path -LiteralPath $entries[$k] -PathType Leaf)) { throw "Missing '$($entries[$k])' for '$k'." }
    }
    if (Test-Path -LiteralPath $zip) { Remove-Item -LiteralPath $zip }
    $archive = [IO.Compression.ZipFile]::Open($zip, [IO.Compression.ZipArchiveMode]::Create)
    try {
        foreach ($k in $entries.Keys) {
            [void][IO.Compression.ZipFileExtensions]::CreateEntryFromFile(
                $archive, $entries[$k], $k, [IO.Compression.CompressionLevel]::Optimal)
        }
    } finally { $archive.Dispose() }
    # Check what was zipped: every entry, byte for byte.
    $archive = [IO.Compression.ZipFile]::OpenRead($zip)
    try {
        if ($archive.Entries.Count -ne $entries.Count) { throw "$zip has $($archive.Entries.Count) entries, expected $($entries.Count)." }
        foreach ($entry in $archive.Entries) {
            $memory = New-Object IO.MemoryStream
            $stream = $entry.Open()
            try { $stream.CopyTo($memory) } finally { $stream.Dispose() }
            $want = [IO.File]::ReadAllBytes($entries[$entry.FullName])
            if (-not [Linq.Enumerable]::SequenceEqual([byte[]]$memory.ToArray(), [byte[]]$want)) {
                throw "$zip`: '$($entry.FullName)' differs from its source."
            }
        }
    } finally { $archive.Dispose() }
}

New-Item -ItemType Directory -Path $Out -Force | Out-Null
$zips = "$Name-win64.zip", "$Name-update.zip"
New-Zip (Join-Path $Out $zips[0]) $portable
New-Zip (Join-Path $Out $zips[1]) $update

$sums = foreach ($file in @($zips) + @('vodka.exe', 'vodka-launcher.exe', 'bindings.ini', 'Bind-Editor.html')) {
    $path = if ($ours.Contains($file)) { $ours[$file] } else { Join-Path $Out $file }
    '{0}  {1}' -f (Get-FileHash -Algorithm SHA256 -LiteralPath $path).Hash.ToLowerInvariant(), $file
}
[IO.File]::WriteAllText((Join-Path $Out 'SHA256SUMS.txt'), (($sums -join "`n") + "`n"))
$sums
Write-Host "Packed $($portable.Count) files into $($zips[0]) and $($update.Count) into $($zips[1]) in $Out ($skipped retired shader files left out)"
