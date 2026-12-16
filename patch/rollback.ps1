#requires -Version 5.1
<#
WorldBox Debug Tools 汉化 - 回滚补丁

用法：
  # 列出备份
  powershell -ExecutionPolicy Bypass -File .\rollback.ps1 -List

  # 回滚最近一次安装（先关闭游戏并确认）
  powershell -ExecutionPolicy Bypass -File .\rollback.ps1 -ConfirmGameClosed

  # 回滚指定备份
  powershell -ExecutionPolicy Bypass -File .\rollback.ps1 -BackupDir "patch\backups\20261217-021500" -ConfirmGameClosed

  # 测试/特殊：把备份恢复到另一个 Data 目录（例如测试副本）
  powershell -ExecutionPolicy Bypass -File .\rollback.ps1 -BackupDir "..." -GameDataDir "..." -ConfirmGameClosed

回滚前会：
  * 确认未检测到 worldbox 进程
  * 校验备份文件 SHA-256 与 backup_manifest.json 一致
  * 校验恢复后的目标文件 SHA-256 等于原始哈希
备份位置：patch\backups\<时间戳>\（由 apply.ps1 安装时创建；staging 模式不创建备份）
#>
[CmdletBinding()]
param(
    [string]$BackupDir = "",
    [string]$GameDataDir = "",
    [string]$BackupRoot = "",
    [switch]$ConfirmGameClosed,
    [switch]$List
)

$ErrorActionPreference = "Stop"

$PatchDir = $PSScriptRoot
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
    try { $procs = @(Get-Process -Name worldbox -ErrorAction SilentlyContinue) } catch { }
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
        throw "temporary copy hash mismatch: $Source -> $Destination"
    }
    if (Test-Path -LiteralPath $Destination) {
        try { [System.IO.File]::Replace($tmp, $Destination, $null) }
        catch {
            Copy-Item -LiteralPath $tmp -Destination $Destination -Force
            Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue
        }
    } else {
        Move-Item -LiteralPath $tmp -Destination $Destination -Force
    }
}

if ($List) {
    if (-not (Test-Path -LiteralPath $BackupRoot)) { Write-Host "no backups: $BackupRoot"; exit 0 }
    $dirs = @(Get-ChildItem -LiteralPath $BackupRoot -Directory | Sort-Object Name -Descending)
    $found = 0
    foreach ($d in $dirs) {
        $mp = Join-Path $d.FullName "backup_manifest.json"
        if (-not (Test-Path -LiteralPath $mp)) { continue }
        $m = Read-JsonFile $mp
        $found++
        Write-Host ("{0} | created {1} | target {2}" -f $d.FullName, $m.created_utc, $m.game_data_dir)
    }
    if ($found -eq 0) { Write-Host "no valid backups under $BackupRoot" }
    exit 0
}

if ([string]::IsNullOrWhiteSpace($BackupDir)) {
    if (-not (Test-Path -LiteralPath $BackupRoot)) { throw "no backups found under $BackupRoot" }
    $latest = $null
    foreach ($d in @(Get-ChildItem -LiteralPath $BackupRoot -Directory | Sort-Object Name -Descending)) {
        if (Test-Path -LiteralPath (Join-Path $d.FullName "backup_manifest.json")) { $latest = $d.FullName; break }
    }
    if (-not $latest) { throw "no valid backups under $BackupRoot" }
    $BackupDir = $latest
}
$BackupDir = [System.IO.Path]::GetFullPath($BackupDir)
$manifestPath = Join-Path $BackupDir "backup_manifest.json"
if (-not (Test-Path -LiteralPath $manifestPath)) { throw "backup manifest missing: $manifestPath" }
$manifest = Read-JsonFile $manifestPath

if ([string]::IsNullOrWhiteSpace($GameDataDir)) { $targetData = $manifest.game_data_dir }
else {
    $targetData = $GameDataDir
    if (-not [System.IO.Path]::IsPathRooted($targetData)) { $targetData = Join-Path (Get-Location).Path $targetData }
    $targetData = [System.IO.Path]::GetFullPath($targetData)
}
if (-not (Test-Path -LiteralPath $targetData)) { throw "target data directory not found: $targetData" }
if (-not $ConfirmGameClosed) { throw "回滚需要 -ConfirmGameClosed，确认 WorldBox 已完全关闭后再执行。" }
$running = @(Get-WorldBoxProcesses)
if ($running.Count -gt 0) { throw "检测到 WorldBox 正在运行（PID: $($running.Id -join ', ')）。请先完全关闭游戏再回滚。" }

# verify backup integrity before touching target
$items = @(
    @{ name = "resources_assets"; rel = $manifest.files.resources_assets.relative_path; sha = $manifest.files.resources_assets.sha256 },
    @{ name = "assembly_csharp_dll"; rel = $manifest.files.assembly_csharp_dll.relative_path; sha = $manifest.files.assembly_csharp_dll.sha256 }
)
foreach ($it in $items) {
    $src = Join-Path $BackupDir $it.rel
    if (-not (Test-Path -LiteralPath $src)) { throw "backup file missing: $src" }
    $srcSha = Get-Sha256 $src
    if ($srcSha -ne $it.sha) { throw "backup file hash mismatch: $src (expected $($it.sha), got $srcSha). Refusing to restore." }
}

# restore
foreach ($it in $items) {
    $src = Join-Path $BackupDir $it.rel
    $dst = Join-Path $targetData $it.rel
    Copy-FileAtomic $src $dst $it.sha
    $dstSha = Get-Sha256 $dst
    if ($dstSha -ne $it.sha) { throw "restore verification failed: $dst (expected $($it.sha), got $dstSha)" }
}

$report = [ordered]@{
    schema_version = 1
    rolled_back_utc = (Get-Date).ToUniversalTime().ToString("o")
    backup_dir = $BackupDir
    target_data_dir = $targetData
    restored = [ordered]@{
        resources_assets_sha256 = (Get-Sha256 (Join-Path $targetData $manifest.files.resources_assets.relative_path))
        assembly_csharp_dll_sha256 = (Get-Sha256 (Join-Path $targetData $manifest.files.assembly_csharp_dll.relative_path))
    }
}
Write-Utf8NoBom (Join-Path $BackupDir "rollback_report.json") ($report | ConvertTo-Json -Depth 6)
Write-Host "[rollback] OK"
Write-Host "  backup : $BackupDir"
Write-Host "  target : $targetData"
Write-Host "  resources.assets sha256 = $($report.restored.resources_assets_sha256)"
Write-Host "  Assembly-CSharp.dll sha256 = $($report.restored.assembly_csharp_dll_sha256)"
