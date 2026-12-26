<#
.SYNOPSIS
    Install CineFlow AI Studio v18.8.1 on Windows PowerShell, sync ecosystem skills
    and 54 SIL OFL fonts, optionally install requirements-high-perf.txt, inspect
    ArtCraft flags.toml (13 Rust apps), and run the 5-Tier Workstation Doctor probe.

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

if ($Global) {
    $Dest = Join-Path $HOME ".gemini\skills\$SkillName"
} else {
    $ResolvedTarget = (Resolve-Path -LiteralPath $Target).Path
    $Dest = Join-Path $ResolvedTarget ".gemini\skills\$SkillName"
}

Write-Host "=== Installing CineFlow AI Studio v18.8.1 -> $Dest ===" -ForegroundColor Cyan
$Dirs = @(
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
        command = $PythonExe
        args = @($CraftPath)
    })
    $McpData.mcpServers | Add-Member -Force -NotePropertyName $ServerName -NotePropertyValue ([pscustomobject]@{
        command = $PythonExe
        args = @($OmniPath)
    })
    $McpData | ConvertTo-Json -Depth 6 | Set-Content -Encoding UTF8 $McpPath
    Write-Host "[OK] Registered cineflow-craft-mcp (53 tools) & $ServerName in $McpPath" -ForegroundColor Green
}

if ($InstallHighPerf -and (Test-Path (Join-Path $Dest "requirements-high-perf.txt"))) {
    Write-Host "=== Installing High-Precision Python Pack (opencv-python-headless, faster-whisper, arabic-reshaper, python-bidi, opentimelineio) ===" -ForegroundColor Cyan
    & $PythonExe -m pip install --upgrade pip
    & $PythonExe -m pip install -r (Join-Path $Dest "requirements-high-perf.txt")
    Write-Host "[WARN] Conflict Guard: Do NOT install 'opencv-python' alongside 'opencv-python-headless'." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=== PowerShell & ArtCraft (13 Rust Apps) Readiness Checks ===" -ForegroundColor Cyan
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
    Write-Host "[TIP] Optional 13-App Rust ArtCraft Suite: create $FlagsToml with '[flags]`nAI-MCP = true' then enable Settings > MCP connections." -ForegroundColor Yellow
}
Write-Host "      Apps: PhotoCraft, VectorCraft, FilmCraft, LightCraft, PdfCraft, EffectCraft, DesignCraft, WordCraft, SoundCraft, DeckCraft, GridCraft, AniCraft, FigCraft"
Write-Host "      After installing new apps (e.g. AniCraft / FigCraft), click Refresh / Reload on the 'artcraft' MCP server."

Write-Host ""
Write-Host "=== Running 5-Tier Workstation Doctor Probe ===" -ForegroundColor Cyan
& $PythonExe (Join-Path $Dest "scripts\post_production_engine.py") probe
Write-Host ""
Write-Host "[DONE] CineFlow AI Studio v18.8.1 setup complete." -ForegroundColor Green
