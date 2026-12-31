<#
.SYNOPSIS
    Install CineFlow AI Studio v21.0.3 on Windows PowerShell, sync ecosystem skills
    and 54 SIL OFL fonts, optionally install requirements-high-perf.txt (plus optional
    NVIDIA CUDA DLLs only when an NVIDIA GPU is detected), additively register
    cineflow-craft-mcp (61 tools) in global mcp_config.json, inspect ArtCraft
    flags.toml (18 Rust apps) & Blender 5.1+/5.3+ Lab MCP, and run the 6-Station
    Guided Setup Wizard & Upstream Drift Doctor.

.EXAMPLE
    Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
    .\mcp\Install-CineFlowStudio.ps1 -Global -InstallHighPerf
    .\mcp\Install-CineFlowStudio.ps1 -Target .\my-video-project
#>
[CmdletBinding()]
param(
    [switch]$Global,
    [string]$Target = "",
    [switch]$InstallHighPerf,
    [switch]$RegisterGlobalMcp,
    [string]$ServerName = "cineflow-omni-agent",
    [string]$PythonExe = "python"
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillSrc = Split-Path -Parent $ScriptDir
$SkillName = "cineflow-ai-studio"

if ($Global -and $Target) {
    throw "Use either -Global or -Target <path>, not both."
}
if (-not $Global -and -not $Target) {
    throw "Specify -Global or -Target <path>."
}

# Auto-resolve a real Python executable if bare 'python' points to the broken WindowsApps stub
if ($PythonExe -eq "python") {
    $CmdInfo = Get-Command python -ErrorAction SilentlyContinue
    if (-not $CmdInfo -or ($CmdInfo.Source -like "*WindowsApps*")) {
        $Candidates = @()
        $PyRoot = Join-Path $env:LOCALAPPDATA "Programs\Python"
        if (Test-Path $PyRoot) {
            $Candidates += Get-ChildItem -Path $PyRoot -Filter "python.exe" -Recurse -Depth 2 -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName }
        }
        $AgyPyRoot = Join-Path $env:LOCALAPPDATA "antigravity\python"
        if (Test-Path $AgyPyRoot) {
            $Candidates += Get-ChildItem -Path $AgyPyRoot -Filter "python.exe" -Recurse -Depth 2 -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName }
        }
        if ($Candidates.Count -gt 0) {
            $PythonExe = $Candidates[0]
            Write-Host "[INFO] Bypassed Windows Store python alias -> using $PythonExe" -ForegroundColor Cyan
        }
    }
}

if ($Global) {
    $Dest = Join-Path $HOME ".gemini\skills\$SkillName"
} else {
    $ResolvedTarget = (Resolve-Path -LiteralPath $Target).Path
    $Dest = Join-Path $ResolvedTarget ".gemini\skills\$SkillName"
}

Write-Host "=== Installing CineFlow AI Studio v21.0.3 -> $Dest ===" -ForegroundColor Cyan
$Dirs = @(
    "config", "profiles", "adapters", "packs", "gates", "schemas",
    "mcp", "references", "scripts", "templates",
    "resources\arabic-studio", "ecosystem"
)
foreach ($d in $Dirs) {
    New-Item -ItemType Directory -Force -Path (Join-Path $Dest $d) | Out-Null
}

Copy-Item -Force (Join-Path $SkillSrc "SKILL.md") (Join-Path $Dest "SKILL.md")
$ReqHp = Join-Path $SkillSrc "requirements-high-perf.txt"
if (Test-Path $ReqHp) {
    Copy-Item -Force $ReqHp (Join-Path $Dest "requirements-high-perf.txt")
}
Copy-Item -Force (Join-Path $SkillSrc "mcp\server.py") (Join-Path $Dest "mcp\server.py")
Copy-Item -Force (Join-Path $SkillSrc "mcp\craft_stdio_server.py") (Join-Path $Dest "mcp\craft_stdio_server.py")
Copy-Item -Force (Join-Path $SkillSrc "mcp\requirements.txt") (Join-Path $Dest "mcp\requirements.txt")
Copy-Item -Force (Join-Path $SkillSrc "mcp\project-setup.sh") (Join-Path $Dest "mcp\project-setup.sh")
Copy-Item -Force (Join-Path $SkillSrc "mcp\Install-CineFlowStudio.ps1") (Join-Path $Dest "mcp\Install-CineFlowStudio.ps1")
Copy-Item -Force (Join-Path $SkillSrc "scripts\*.py") (Join-Path $Dest "scripts\")
Copy-Item -Force (Join-Path $SkillSrc "templates\*.json") (Join-Path $Dest "templates\")
Copy-Item -Force (Join-Path $SkillSrc "resources\*.json") (Join-Path $Dest "resources\")
Copy-Item -Force (Join-Path $SkillSrc "references\*.md") (Join-Path $Dest "references\")

$RemotionRef = Join-Path $SkillSrc "references\remotion_skills_official"
if (Test-Path $RemotionRef) {
    $RemDst = Join-Path $Dest "references\remotion_skills_official"
    New-Item -ItemType Directory -Force -Path $RemDst | Out-Null
    Copy-Item -Recurse -Force (Join-Path $RemotionRef "*") $RemDst
}
$FontsSrc = Join-Path $SkillSrc "resources\arabic-studio"
if (Test-Path $FontsSrc) {
    Copy-Item -Recurse -Force (Join-Path $FontsSrc "*") (Join-Path $Dest "resources\arabic-studio")
}
$ModularDirs = @("config", "profiles", "adapters", "packs", "gates", "schemas")
foreach ($md in $ModularDirs) {
    $SrcMod = Join-Path $SkillSrc $md
    if (Test-Path $SrcMod) {
        Copy-Item -Recurse -Force (Join-Path $SrcMod "*") (Join-Path $Dest $md)
    }
}
$TplWsSrc = Join-Path $SkillSrc "templates\project_workspace"
if (Test-Path $TplWsSrc) {
    $TplWsDst = Join-Path $Dest "templates\project_workspace"
    New-Item -ItemType Directory -Force -Path $TplWsDst | Out-Null
    Copy-Item -Recurse -Force (Join-Path $TplWsSrc "*") $TplWsDst
}
$EcoSrc = Join-Path $SkillSrc "ecosystem"
if (Test-Path $EcoSrc) {
    Copy-Item -Recurse -Force (Join-Path $EcoSrc "*") (Join-Path $Dest "ecosystem")
}

if ($Global) {
    $ConfigRoot = if ($env:GEMINI_CONFIG_DIR) { $env:GEMINI_CONFIG_DIR } else { Join-Path $HOME ".gemini\config" }
    & $PythonExe (Join-Path $Dest "scripts\sync_ecosystem_skills.py") --target-config $ConfigRoot | Out-Null
    Write-Host "[OK] Synced core runtime, 3 ecosystem skills, and 54 SIL OFL fonts -> $ConfigRoot" -ForegroundColor Green
} else {
    $McpPath = Join-Path $ResolvedTarget ".mcp.json"
    $CraftPath = (Join-Path $Dest "mcp\craft_stdio_server.py") -replace "\\", "/"
    $OmniPath = (Join-Path $Dest "mcp\server.py") -replace "\\", "/"
    $McpData = if (Test-Path $McpPath) { Get-Content -Raw -Encoding UTF8 $McpPath | ConvertFrom-Json } else { [pscustomobject]@{ mcpServers = [pscustomobject]@{} } }
    if (-not $McpData.mcpServers) { $McpData | Add-Member -NotePropertyName mcpServers -NotePropertyValue ([pscustomobject]@{}) }
    $McpData.mcpServers | Add-Member -Force -NotePropertyName "cineflow-craft-mcp" -NotePropertyValue ([pscustomobject]@{
        command = ($PythonExe -replace "\\", "/")
        args = @($CraftPath)
    })
    $McpData.mcpServers | Add-Member -Force -NotePropertyName $ServerName -NotePropertyValue ([pscustomobject]@{
        command = ($PythonExe -replace "\\", "/")
        args = @($OmniPath)
    })
    $McpData | ConvertTo-Json -Depth 6 | Set-Content -Encoding UTF8 $McpPath
    Write-Host "[OK] Registered cineflow-craft-mcp (61 tools) & $ServerName in $McpPath" -ForegroundColor Green
}

if ($InstallHighPerf -and (Test-Path (Join-Path $Dest "requirements-high-perf.txt"))) {
    Write-Host "=== Installing High-Precision Python Pack (opencv-python-headless, faster-whisper, arabic-reshaper, python-bidi, opentimelineio) ===" -ForegroundColor Cyan
    & $PythonExe -m pip install --upgrade pip
    & $PythonExe -m pip install -r (Join-Path $Dest "requirements-high-perf.txt")
    Write-Host "[WARN] Conflict Guard: Do NOT install bare 'opencv-python' alongside 'opencv-python-headless'." -ForegroundColor Yellow

    if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) {
        Write-Host "[GPU] NVIDIA GPU detected -> installing optional CUDA cuBLAS/cuDNN DLLs for <1s faster-whisper..." -ForegroundColor Cyan
        & $PythonExe -m pip install nvidia-cublas-cu12 nvidia-cudnn-cu12
    } else {
        Write-Host "[OK] Universal Hardware Auto-Scaler: No NVIDIA GPU required — auto-selects Intel QSV / AMD AMF / CPU libx264 + CPU int8 Whisper at 100% quality." -ForegroundColor Green
    }
}

Write-Host ""
Write-Host "=== PowerShell, ArtCraft (18 Rust Apps) & Blender 5.1+/5.3+ Readiness Checks ===" -ForegroundColor Cyan
$Policy = Get-ExecutionPolicy -Scope CurrentUser
if ($Policy -in @("Undefined", "Restricted", "AllSigned")) {
    Write-Host "[TIP] Allow npm/npx in PowerShell: Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned" -ForegroundColor Yellow
} else {
    Write-Host "[OK] PowerShell CurrentUser ExecutionPolicy: $Policy" -ForegroundColor Green
}

$FlagsToml = Join-Path $env:LOCALAPPDATA "ArtCraft\flags.toml"
if (Test-Path $FlagsToml) {
    $FlagsText = Get-Content -Raw -Encoding UTF8 $FlagsToml
    if ($FlagsText -match "AI-MCP\s*=\s*true") {
        Write-Host "[OK] ArtCraft AI-MCP flag enabled in $FlagsToml" -ForegroundColor Green
    } else {
        Write-Host "[TIP] Add '[flags]`nAI-MCP = true' to $FlagsToml, restart ArtCraft Launcher, and enable Settings > MCP connections." -ForegroundColor Yellow
    }
} else {
    Write-Host "[TIP] Optional 18-App Rust ArtCraft Suite (3-Tier Fallback active if absent): create $FlagsToml with '[flags]`nAI-MCP = true' then enable Settings > MCP connections." -ForegroundColor Yellow
}
Write-Host "      18 Apps: PhotoCraft, VectorCraft, FilmCraft, LightCraft, PdfCraft, EffectCraft, DesignCraft, WordCraft, SoundCraft, DeckCraft, GridCraft, AniCraft, FigCraft, TextureCraft, MaterialCraft, CADCraft, StencilCraft, Craft Anything"
Write-Host "      After installing new apps, click Refresh / Reload on the 'artcraft' MCP server (4 meta-tools, zero schema bloat)."

$BlenderRoot = Join-Path $env:PROGRAMFILES "Blender Foundation"
if ((Get-Command blender -ErrorAction SilentlyContinue) -or (Test-Path $BlenderRoot)) {
    Write-Host "[OK] Blender installation detected. Verify Blender Lab MCP 1.0.3+ (Allow Online Access + Auto Start)." -ForegroundColor Green
} else {
    Write-Host "[TIP] Optional Blender 5.1+/5.3+ + Official Blender Lab MCP 1.0.3+: https://www.blender.org/download/ (Clean-Room 2.5D Canvas fallback active if absent)." -ForegroundColor Yellow
}
Write-Host "[TIP] Optional Local Cinema Engine (12GB+ VRAM, Fallback #1): ComfyUI Portable + Wan 2.2 A14B GGUF Q4_K_M -> python scripts/comfyui_video_bridge.py probe (see Section 4-د in references/36)." -ForegroundColor Cyan

Write-Host ""
Write-Host "=== Running 6-Station Guided Setup Wizard (Live 61-Tool MCP Handshake) & Upstream Drift Doctor ===" -ForegroundColor Cyan
$WizardArgs = @((Join-Path $Dest "scripts\post_production_engine.py"), "setup-wizard")
if ($Global -or $RegisterGlobalMcp) {
    $WizardArgs += "--register-global-mcp"
}
& $PythonExe @WizardArgs
& $PythonExe (Join-Path $Dest "scripts\post_production_engine.py") upstream-doctor
Write-Host ""
Write-Host "[DONE] CineFlow AI Studio v21.0.3 setup complete." -ForegroundColor Green
