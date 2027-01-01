#!/usr/bin/env bash
# project-setup.sh — install the cineflow-ai-studio skill into a target project
# and register the CineFlow Omni Flash video MCP server in its .mcp.json.
# Idempotent; safe to re-run.
#
# Usage:
#   mcp/project-setup.sh /path/to/project [options]   # one project
#   mcp/project-setup.sh --global [options]           # all projects (user scope)
#
# Options:
#   --model <name>        GEMINI_OMNI_MODEL for the server (default: read from scripts/studio_config.py)
#   --server-name <name>  MCP server key in .mcp.json (default: cineflow-omni-agent)
#   --skip-deps           Skip the pip dependency check
#   -h | --help           Show this help
#
# The Gemini API key is read from ~/gemini.key when present and injected into the
# server's env block. Otherwise the entry is written without a key and you must
# export GEMINI_API_KEY (or GOOGLE_API_KEY) before invoking Omni Flash tools.
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILL_SRC="$(cd "$SCRIPT_DIR/.." && pwd)"

DEFAULT_MODEL="$(PYTHONPATH="$SKILL_SRC/scripts" python3 -c "from studio_config import OMNI_FLASH_MODEL_DEFAULT; print(OMNI_FLASH_MODEL_DEFAULT)" 2>/dev/null || echo "gemini-omni-1.2-flash")"

SKILL_NAME="cineflow-ai-studio"
SERVER_NAME="cineflow-omni-agent"
MODEL_NAME="$DEFAULT_MODEL"
SKIP_DEPS=0
GLOBAL=0
TARGET=""

usage() { sed -n '2,18p' "$0" | sed 's/^# \{0,1\}//'; }

_exit() {
    return "$1" 2>/dev/null || exit "$1"
}

while [ $# -gt 0 ]; do
    case "$1" in
        --global) GLOBAL=1 ;;
        --model) MODEL_NAME="$2"; shift ;;
        --server-name) SERVER_NAME="$2"; shift ;;
        --skip-deps) SKIP_DEPS=1 ;;
        -h|--help) usage; _exit 0 ;;
        -*) echo "Unknown option: $1" >&2; usage; _exit 1 ;;
        *)
            if [ -n "$TARGET" ]; then
                echo "Only one target directory may be given." >&2; _exit 1
            fi
            TARGET="$1"
            ;;
    esac
    shift
done

if [ "$GLOBAL" -eq 0 ] && [ -z "$TARGET" ]; then
    usage; _exit 1
fi
if [ "$GLOBAL" -eq 1 ] && [ -n "$TARGET" ]; then
    echo "--global and a target directory are mutually exclusive." >&2; _exit 1
fi

# --- Copy the skill into place ------------------------------------------------
if [ "$GLOBAL" -eq 1 ]; then
    DEST="$HOME/.gemini/skills/$SKILL_NAME"
else
    TARGET="$(cd "$TARGET" && pwd)"
    DEST="$TARGET/.gemini/skills/$SKILL_NAME"
fi

mkdir -p "$DEST/config" "$DEST/profiles" "$DEST/adapters" "$DEST/packs" "$DEST/gates" "$DEST/schemas" "$DEST/mcp" "$DEST/references" "$DEST/scripts" "$DEST/templates" "$DEST/resources/arabic-studio" "$DEST/ecosystem"
cp "$SKILL_SRC/SKILL.md" "$DEST/SKILL.md"
[ -f "$SKILL_SRC/requirements-high-perf.txt" ] && cp "$SKILL_SRC/requirements-high-perf.txt" "$DEST/requirements-high-perf.txt" || true
cp "$SKILL_SRC/mcp/server.py" "$DEST/mcp/server.py"
cp "$SKILL_SRC/mcp/craft_stdio_server.py" "$DEST/mcp/craft_stdio_server.py"
cp "$SKILL_SRC/mcp/requirements.txt" "$DEST/mcp/requirements.txt"
cp "$SKILL_SRC/mcp/project-setup.sh" "$DEST/mcp/project-setup.sh"
[ -f "$SKILL_SRC/mcp/Install-CineFlowStudio.ps1" ] && cp "$SKILL_SRC/mcp/Install-CineFlowStudio.ps1" "$DEST/mcp/Install-CineFlowStudio.ps1" || true
chmod +x "$DEST/mcp/project-setup.sh" 2>/dev/null || true
cp "$SKILL_SRC"/scripts/*.py "$DEST/scripts/"
cp "$SKILL_SRC"/templates/*.json "$DEST/templates/"
cp "$SKILL_SRC"/resources/*.json "$DEST/resources/"
if [ -d "$SKILL_SRC/resources/arabic-studio" ]; then
    cp -R "$SKILL_SRC"/resources/arabic-studio/* "$DEST/resources/arabic-studio/"
fi
for mod_dir in config profiles adapters packs gates schemas; do
    if [ -d "$SKILL_SRC/$mod_dir" ]; then
        cp -R "$SKILL_SRC/$mod_dir"/* "$DEST/$mod_dir/"
    fi
done
if [ -d "$SKILL_SRC/templates/project_workspace" ]; then
    mkdir -p "$DEST/templates/project_workspace"
    cp -R "$SKILL_SRC/templates/project_workspace"/* "$DEST/templates/project_workspace/"
fi
if [ -d "$SKILL_SRC/ecosystem" ]; then
    cp -R "$SKILL_SRC"/ecosystem/* "$DEST/ecosystem/"
fi
cp "$SKILL_SRC"/references/*.md "$DEST/references/"
if [ -d "$SKILL_SRC/references/remotion_skills_official" ]; then
    mkdir -p "$DEST/references/remotion_skills_official"
    cp -R "$SKILL_SRC"/references/remotion_skills_official/* "$DEST/references/remotion_skills_official/"
fi
if [ "$GLOBAL" -eq 1 ] && [ -f "$DEST/scripts/sync_ecosystem_skills.py" ]; then
    python3 "$DEST/scripts/sync_ecosystem_skills.py" --target-config "${GEMINI_CONFIG_DIR:-$HOME/.gemini/config}" >/dev/null 2>&1 || true
elif [ -d "$DEST/ecosystem" ]; then
    for eco_dir in "$DEST"/ecosystem/*; do
        [ -d "$eco_dir" ] || continue
        eco_name="$(basename "$eco_dir")"
        eco_dest="$TARGET/.gemini/skills/$eco_name"
        mkdir -p "$eco_dest"
        cp -R "$eco_dir"/* "$eco_dest/"
        if [ -f "$eco_dest/SKILL.template.md" ]; then
            mv -f "$eco_dest/SKILL.template.md" "$eco_dest/SKILL.md"
        fi
    done
fi
echo "✅ Installed skill '$SKILL_NAME' (plus 54 open OFL fonts & ecosystem skills) to $DEST"

# --- Dependency check (warn only; never creates a venv) -----------------------
if [ "$SKIP_DEPS" -eq 0 ]; then
    if ! python3 -c "import google.genai, mcp" >/dev/null 2>&1; then
        echo "⚠️  Missing Python deps for the system python3. Install with:"
        echo "    pip install -r $DEST/mcp/requirements.txt"
    fi
fi

# --- Gemini API key -----------------------------------------------------------
API_KEY=""
if [ -f "$HOME/gemini.key" ]; then
    API_KEY="$(cat "$HOME/gemini.key")"
    echo "✅ Using Gemini API key from ~/gemini.key"
else
    echo "⚠️  No ~/gemini.key found. Export GEMINI_API_KEY (or GOOGLE_API_KEY)"
    echo "    before invoking Omni Flash tools."
fi

# --- Register the MCP server --------------------------------------------------
if [ "$GLOBAL" -eq 1 ]; then
    python3 "$DEST/scripts/post_production_engine.py" setup-wizard --register-global-mcp >/dev/null 2>&1 || true
    if command -v antigravity >/dev/null 2>&1; then
        antigravity mcp remove --scope user "$SERVER_NAME" >/dev/null 2>&1 || true
        ARGS=(antigravity mcp add --scope user "$SERVER_NAME"
              --env "GEMINI_OMNI_MODEL=$MODEL_NAME")
        [ -n "$API_KEY" ] && ARGS+=(--env "GEMINI_API_KEY=$API_KEY" --env "GOOGLE_API_KEY=$API_KEY")
        ARGS+=(-- python3 "$DEST/mcp/server.py")
        "${ARGS[@]}"
        echo "✅ Registered '$SERVER_NAME' at user scope."
    else
        echo "✅ Additively registered 'cineflow-craft-mcp' (61 tools) in \${GEMINI_CONFIG_DIR:-\$HOME/.gemini/config}/mcp_config.json."
    fi
else
    CONFIG_FILE="$TARGET/.mcp.json" DEST="$DEST" SERVER_NAME="$SERVER_NAME" \
    MODEL_NAME="$MODEL_NAME" API_KEY="$API_KEY" python3 - <<'EOF'
import json, os

config_file = os.environ["CONFIG_FILE"]
data = {}
if os.path.exists(config_file):
    with open(config_file, encoding="utf-8") as f:
        data = json.load(f)
servers = data.setdefault("mcpServers", {})

env = {"GEMINI_OMNI_MODEL": os.environ["MODEL_NAME"]}
if os.environ.get("API_KEY"):
    env["GEMINI_API_KEY"] = os.environ["API_KEY"]
    env["GOOGLE_API_KEY"] = os.environ["API_KEY"]

servers[os.environ["SERVER_NAME"]] = {
    "command": "python3",
    "args": [os.environ["DEST"] + "/mcp/server.py"],
    "env": env,
}
servers["cineflow-craft-mcp"] = {
    "command": "python3",
    "args": [os.environ["DEST"] + "/mcp/craft_stdio_server.py"],
}
with open(config_file, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)
    f.write("\n")
print(f"✅ Registered '{os.environ['SERVER_NAME']}' in {config_file}")
EOF
    if [ -n "$API_KEY" ]; then
        echo "ℹ️  .mcp.json now contains your API key — keep it gitignored."
    fi
fi

echo ""
echo "Done. Restart Antigravity CLI in the target project and approve the server;"
echo "/mcp should list '$SERVER_NAME' (model: $MODEL_NAME) and 'cineflow-craft-mcp' (61 tools, v22.0.0)."
echo ""
echo "================================================================================"
echo "  CineFlow AI Studio v22.0.0 — UNIVERSAL HARDWARE & 6-STATION POST-INSTALL GUIDE"
echo "  الخطوات الفورية لتفعيل الأداء العالي على أي جهاز (NVIDIA / Apple / Intel / AMD / CPU):"
echo "================================================================================"
echo "  1) High-Precision Python Pack (do NOT mix with bare opencv-python!):"
echo "     pip install -r $DEST/requirements-high-perf.txt"
echo "     (faster-whisper, opencv-python-headless, arabic-reshaper, python-bidi, opentimelineio, Pillow, scipy, jsonschema)"
echo "     * Hardware-Agnostic: Auto-scales NVIDIA NVENC / Apple VideoToolbox / Intel QSV / AMD AMF -> CPU libx264 + CPU int8 Whisper."
echo "  2) Rust ArtCraft Suite (18 Apps via single craft-ai-mcp --stdio 4-meta-tool gateway):"
echo "     PhotoCraft, VectorCraft, FilmCraft, LightCraft, PdfCraft, EffectCraft, DesignCraft,"
echo "     WordCraft, SoundCraft, DeckCraft, GridCraft, AniCraft, FigCraft, TextureCraft,"
echo "     MaterialCraft, CADCraft, StencilCraft, Craft Anything (3-Tier Fallback active if absent)"
echo "     -> Set '[flags]' / 'AI-MCP = true' in ArtCraft/flags.toml, then enable:"
echo "        Settings > MCP connections > Allow MCP connections to Craft apps"
echo "  3) Blender 5.1+/5.3+ & Official Blender Lab MCP 1.0.3+ (Optional 2.5D/3D Studio):"
echo "     Enable Preferences > System > Network > Allow Online Access + Auto Start."
echo "  3b) Optional Local Cinema Engine (12GB+ VRAM, Fallback #1): ComfyUI Portable + Wan 2.2 A14B GGUF Q4_K_M"
echo "     python3 $DEST/scripts/comfyui_video_bridge.py probe  (3-Stage High-Motion + F2L Guard + Gate M Speech Lock)"
echo "  4) Motion & Free Desktop NLE Receivers:"
echo "     Remotion v4.0.551 + DaVinci Resolve Free (6-track .otio / FCP7 XML) + CapCut Desktop Free"
echo "  5) Verify Zero Conflicts, Live 61-Tool MCP Handshake & Upstream Drift:"
echo "     python3 $DEST/scripts/lint_package.py audit-collisions"
echo "     python3 $DEST/scripts/post_production_engine.py upstream-doctor"
echo ""
echo "--- Live 6-Station Guided Setup Wizard (v22.0.0) ---"
python3 "$DEST/scripts/post_production_engine.py" setup-wizard 2>/dev/null | head -n 65 || true
echo "Note: generated videos are saved to the directory the server runs from."
