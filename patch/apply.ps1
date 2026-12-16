#requires -Version 5.1
<#
WorldBox Debug Tools 汉化 - 应用补丁（默认只写 staging，不动游戏目录）

用法：
  # 1) 重新构建并只写入 patch\stage\worldbox_Data（安全，默认）
  powershell -ExecutionPolicy Bypass -File .\apply.ps1

  # 2) 真正安装到游戏（必须先关闭游戏，并明确确认）
  powershell -ExecutionPolicy Bypass -File .\apply.ps1 `
      -GameDataDir "D:\steam\steamapps\common\worldbox\worldbox_Data" -ConfirmGameClosed

参数：
  -GameDataDir <dir>   指定安装目标（真实游戏 worldbox_Data 目录，或测试用副本）。不指定 = staging 模式。
  -ConfirmGameClosed   安装/回滚到 -GameDataDir 时必须提供，表示已关闭游戏。
  -NoBuild             不重新运行 build_patch.py，直接使用 patch\out 的现有产物。
  -Rebuild             强制重新构建（默认也会构建；保留此参数便于脚本调用）。
  -BackupRoot <dir>    备份根目录，默认 patch\backups。
  -Python <exe>        Python 路径，默认 bundled python。

安装前检查：
  * 目标是 worldbox_Data 目录且包含 resources.assets 与 Managed\Assembly-CSharp.dll
  * 未检测到 worldbox 进程
  * 目标当前两个文件的 SHA-256 必须等于构建清单里的 base_original（说明游戏版本/原文件匹配）
  * 先把原文件备份到 <BackupRoot>\<时间戳>\ 并校验备份哈希，再替换；替换后再次校验
staging 模式只写 patch\stage，不会修改 D:\steam 下任何文件。
#>
[CmdletBinding()]
param(
    [string]$GameDataDir = "",
    [switch]$ConfirmGameClosed,
    [switch]$NoBuild,
    [switch]$Rebuild,
    [string]$BackupRoot = "",
    [string]$Python = "D:\DSBot\DS Bot\resources\primary-runtime\dependencies\python\python.exe"
)

$ErrorActionPreference = "Stop"

$PatchDir = $PSScriptRoot
$ProjectDir = Split-Path -Parent $PatchDir
$OutDir = Join-Path $PatchDir "out"
$ManifestPath = Join-Path $OutDir "build_manifest.json"
$DefaultGameData = "D:\steam\steamapps\common\worldbox\worldbox_Data"
$Pylibs = Join-Path $ProjectDir "tools\pylibs"
$StageDataDir = Join-Path (Join-Path $PatchDir "stage") "worldbox_Data"
if ([string]::IsNullOrWhiteSpace($BackupRoot)) { $BackupRoot = Join-Path $PatchDir "backups" }

function Get-Sha256([string]$Path) {
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

function Write-Utf8NoBom([string]$Path, [string]$Text) {
    $enc = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllText($Path, $Text, $enc)
}

function Read-JsonFile([string]$Path) {
    return (Get-Content -LiteralPath $Path -Raw -Encoding UTF8 | ConvertFrom-Json)
}

function Get-WorldBoxProcesses {
    $procs = @()
    try {
        $procs = @(Get-Process -Name worldbox -ErrorAction SilentlyContinue)
    } catch { }
    return $procs
}

function Copy-FileAtomic([string]$Source, [string]$Destination, [string]$ExpectedSha256) {
    $destDir = Split-Path -Parent $Destination
    if (-not (Test-Path -LiteralPath $destDir)) { New-Item -ItemType Directory -Path $destDir -Force | Out-Null }
    $tmp = "$Destination.wbgnew"
    Copy-Item -LiteralPath $Source -Destination $tmp -Force
    $tmpSha = Get-Sha256 $tmp
    if ($ExpectedSha256 -and ($tmpSha -ne $ExpectedSha256)) {
        Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue
        throw "temporary copy hash mismatch: $Source -> $Destination (expected $ExpectedSha256, got $tmpSha)"
    }
    if (Test-Path -LiteralPath $Destination) {
        try {
            [System.IO.File]::Replace($tmp, $Destination, $null)
        } catch {
            Copy-Item -LiteralPath $tmp -Destination $Destination -Force
            Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue
        }
    } else {
        Move-Item -LiteralPath $tmp -Destination $Destination -Force
    }
}

Write-Host "== WorldBox Debug Tools 汉化补丁 apply =="
Write-Host "patch dir : $PatchDir"

# 1) Build (default) ---------------------------------------------------------
if (-not $NoBuild) {
    if (-not (Test-Path -LiteralPath $Python)) { throw "Python not found: $Python" }
    $oldPyPath = $env:PYTHONPATH
    $oldPyIo = $env:PYTHONIOENCODING
    try {
        $env:PYTHONPATH = $Pylibs + $(if ($env:PYTHONPATH) { ";" + $env:PYTHONPATH } else { "" })
        $env:PYTHONIOENCODING = "utf-8"
        & $Python (Join-Path $PatchDir "build_patch.py")
        if ($LASTEXITCODE -ne 0) { throw "build_patch.py failed with exit code $LASTEXITCODE" }
    } finally {
        $env:PYTHONPATH = $oldPyPath
        $env:PYTHONIOENCODING = $oldPyIo
    }
} else {
    Write-Host "[apply] -NoBuild: using existing patch\out"
}

if (-not (Test-Path -LiteralPath $ManifestPath)) { throw "build manifest missing: $ManifestPath (run without -NoBuild)" }
$manifest = Read-JsonFile $ManifestPath
$outRes = Join-Path $OutDir "resources.assets"
$outDll = Join-Path $OutDir "Assembly-CSharp.dll"
foreach ($p in @($outRes, $outDll)) {
    if (-not (Test-Path -LiteralPath $p)) { throw "patched output missing: $p (run without -NoBuild)" }
}
$outResSha = Get-Sha256 $outRes
$outDllSha = Get-Sha256 $outDll
if ($outResSha -ne $manifest.outputs.resources_assets.sha256) { throw "patch\out\resources.assets does not match build_manifest.json; rebuild the patch." }
if ($outDllSha -ne $manifest.outputs.assembly_csharp_dll.sha256) { throw "patch\out\Assembly-CSharp.dll does not match build_manifest.json; rebuild the patch." }

# 2) Stage-only mode (default) ----------------------------------------------
if ([string]::IsNullOrWhiteSpace($GameDataDir)) {
    Write-Host "[apply] 默认 staging 模式：只写入 $StageDataDir，不会修改游戏原文件。"
    $stageRes = Join-Path $StageDataDir "resources.assets"
    $stageDll = Join-Path (Join-Path $StageDataDir "Managed") "Assembly-CSharp.dll"
    Copy-FileAtomic $outRes $stageRes $outResSha
    Copy-FileAtomic $outDll $stageDll $outDllSha
    $stageManifest = [ordered]@{
        schema_version = 1
        mode = "stage-only"
        created_utc = (Get-Date).ToUniversalTime().ToString("o")
        source_manifest = $ManifestPath
        stage_data_dir = $StageDataDir
        files = [ordered]@{
            resources_assets = [ordered]@{ path = $stageRes; sha256 = (Get-Sha256 $stageRes); size = (Get-Item -LiteralPath $stageRes).Length }
            assembly_csharp_dll = [ordered]@{ path = $stageDll; sha256 = (Get-Sha256 $stageDll); size = (Get-Item -LiteralPath $stageDll).Length }
        }
    }
    Write-Utf8NoBom (Join-Path $StageDataDir "stage_manifest.json") ($stageManifest | ConvertTo-Json -Depth 8)
    if ((Get-Sha256 $stageRes) -ne $outResSha -or (Get-Sha256 $stageDll) -ne $outDllSha) { throw "stage verification failed" }
    Write-Host "[apply] STAGE OK (未触碰游戏目录)"
    Write-Host "  $stageRes"
    Write-Host "  $stageDll"
    Write-Host "  真正安装：apply.ps1 -GameDataDir `"$DefaultGameData`" -ConfirmGameClosed"
    exit 0
}

# 3) Install mode ------------------------------------------------------------
if (-not $ConfirmGameClosed) {
    throw "安装/回滚到 -GameDataDir 需要 -ConfirmGameClosed，确认 WorldBox 已完全关闭后再执行。"
}
$targetData = $GameDataDir
if (-not [System.IO.Path]::IsPathRooted($targetData)) { $targetData = Join-Path (Get-Location).Path $targetData }
$targetData = [System.IO.Path]::GetFullPath($targetData)
$targetRes = Join-Path $targetData "resources.assets"
$targetDll = Join-Path (Join-Path $targetData "Managed") "Assembly-CSharp.dll"
foreach ($p in @($targetRes, $targetDll)) {
    if (-not (Test-Path -LiteralPath $p)) { throw "target file not found: $p (GameDataDir must be the worldbox_Data folder)" }
}

$running = @(Get-WorldBoxProcesses)
if ($running.Count -gt 0) {
    throw "检测到 WorldBox 正在运行（PID: $($running.Id -join ', ')）。请先完全关闭游戏再执行。"
}

$baseResSha = $manifest.base_original.resources_assets.sha256
$baseDllSha = $manifest.base_original.assembly_csharp_dll.sha256
$curResSha = Get-Sha256 $targetRes
$curDllSha = Get-Sha256 $targetDll
if ($curResSha -ne $baseResSha -or $curDllSha -ne $baseDllSha) {
    throw @"
目标文件与构建补丁时的原始版本不一致，已中止（未修改任何文件）。
  resources.assets 期望 $baseResSha，实际 $curResSha
  Assembly-CSharp.dll 期望 $baseDllSha，实际 $curDllSha
可能是游戏更新过、已装过别的补丁，或之前安装未回滚。请先核对/回滚，再重新构建补丁。
"@
}

# backup first
if (-not (Test-Path -LiteralPath $BackupRoot)) { New-Item -ItemType Directory -Path $BackupRoot -Force | Out-Null }
$stamp = (Get-Date).ToString("yyyyMMdd-HHmmss")
$backupDir = Join-Path $BackupRoot $stamp
$n = 1
while (Test-Path -LiteralPath $backupDir) { $backupDir = Join-Path $BackupRoot ("$stamp-" + $n); $n++ }
New-Item -ItemType Directory -Path (Join-Path $backupDir "Managed") -Force | Out-Null
$backupRes = Join-Path $backupDir "resources.assets"
$backupDll = Join-Path (Join-Path $backupDir "Managed") "Assembly-CSharp.dll"
Copy-Item -LiteralPath $targetRes -Destination $backupRes -Force
Copy-Item -LiteralPath $targetDll -Destination $backupDll -Force
if ((Get-Sha256 $backupRes) -ne $baseResSha -or (Get-Sha256 $backupDll) -ne $baseDllSha) {
    throw "backup hash verification failed; aborted before modifying target. backup dir: $backupDir"
}
$backupManifest = [ordered]@{
    schema_version = 1
    created_utc = (Get-Date).ToUniversalTime().ToString("o")
    game_data_dir = $targetData
    backup_dir = $backupDir
    files = [ordered]@{
        resources_assets = [ordered]@{ relative_path = "resources.assets"; sha256 = $baseResSha; size = (Get-Item -LiteralPath $backupRes).Length }
        assembly_csharp_dll = [ordered]@{ relative_path = "Managed\Assembly-CSharp.dll"; sha256 = $baseDllSha; size = (Get-Item -LiteralPath $backupDll).Length }
    }
    patch_outputs = [ordered]@{
        resources_assets_sha256 = $outResSha
        assembly_csharp_dll_sha256 = $outDllSha
    }
    source_build_manifest = $ManifestPath
}
Write-Utf8NoBom (Join-Path $backupDir "backup_manifest.json") ($backupManifest | ConvertTo-Json -Depth 8)

# replace (backup already verified)
Copy-FileAtomic $outRes $targetRes $outResSha
Copy-FileAtomic $outDll $targetDll $outDllSha
if ((Get-Sha256 $targetRes) -ne $outResSha -or (Get-Sha256 $targetDll) -ne $outDllSha) {
    throw "post-install hash verification failed! Use rollback.ps1 -BackupDir `"$backupDir`" -ConfirmGameClosed to restore."
}

Write-Host "[apply] INSTALL OK"
Write-Host "  target : $targetData"
Write-Host "  backup : $backupDir"
Write-Host "  resources.assets sha256 = $((Get-Sha256 $targetRes))"
Write-Host "  Assembly-CSharp.dll sha256 = $((Get-Sha256 $targetDll))"
Write-Host ('  回滚：powershell -ExecutionPolicy Bypass -File "' + (Join-Path $PatchDir "rollback.ps1") + '" -ConfirmGameClosed')
