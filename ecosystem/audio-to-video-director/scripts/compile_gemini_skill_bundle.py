#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio v23.0.1 — Deterministic Gemini Saved-Skill Bundle Compiler (`compile_gemini_skill_bundle.py`).

Compiles the full modular repository (`180+` files) into a compact `< 85`-file Gemini Saved-Skill bundle
(`< 100` hard platform ceiling) with zero runtime loss and zero broken documentation links:
1. Keeps flagship modern manuals standalone in `references/` (`46`, `47`, `48`, `49`) and compiles
   secondary `references/*.md`, `profiles/*.md`, `adapters/*.md`, `packs/**/*.md`, and `gates/*.md`
   into `references/BUNDLE_STUDIO_CORE_TRINITY_CRAFT_AND_ARSENAL.md`.
2. Compiles `templates/*.json` into `templates/studio_starter_templates_bundle.json`.
3. Compiles secondary `resources/*.json`, `schemas/*.json`, and `packs/**/*.{json,yaml}` into
   `resources/studio_registries_vault.json` (loaded transparently via `studio_config.load_studio_resource_json`).
4. Automatically rewrites consolidated paths inside the bundled `SKILL.md` to their exact vault target
   so `verify_skill_references.py` passes with `0` errors on BOTH the full repo and the compiled bundle.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

STANDALONE_REFERENCES = {
    "46-omni-cinema-3d-2d-hyperreal-vfx-scifi-mythic-and-epic-directing.md",
    "47-smart-multicam-kalman-reframe-and-live-video-nle.md",
    "48-feature-film-continuity-zdepth-planar-vfx-and-blender-matchmove.md",
    "49-v23-multimodal-forensic-vision-cornerpin-and-autopilot.md",
    "BUNDLE_STUDIO_CORE_TRINITY_CRAFT_AND_ARSENAL.md",
}

STANDALONE_RESOURCES = {
    "evals.json",
    "cinema_genres_vfx_and_animation_registry.json",
    "400_tools_and_300_templates_registry.json",
}

BUNDLE_REF_NAME = "BUNDLE_STUDIO_CORE_TRINITY_CRAFT_AND_ARSENAL.md"
MAX_GEMINI_SKILL_FILES = 100
TARGET_BUNDLE_MAX_FILES = 86
MAX_SKILL_MD_BYTES = 38_912


def _rewrite_bundled_skill_md_paths(out_dir: Path) -> None:
    """Map repo-only modular paths in bundled SKILL.md to their compiled vault files."""
    skill_p = out_dir / "SKILL.md"
    if not skill_p.is_file():
        return
    text = skill_p.read_text(encoding="utf-8")

    def _replace_token(match: re.Match[str]) -> str:
        rel = match.group(1)
        clean = rel.rstrip("/")
        if clean and (out_dir / clean).exists():
            return rel
        if (
            clean in ("profiles", "adapters", "gates", "packs")
            or clean.startswith(("references/", "profiles/", "adapters/", "gates/", "assets/"))
            or (clean.startswith("packs/") and clean.endswith(".md"))
        ):
            return f"references/{BUNDLE_REF_NAME}"
        if clean in ("schemas", "resources") or clean.startswith(("schemas/", "resources/", "packs/")):
            return "resources/studio_registries_vault.json"
        if clean == "templates" or clean.startswith("templates/"):
            return "templates/studio_starter_templates_bundle.json"
        if clean == "evals" or clean.startswith("evals/"):
            return "resources/evals.json"
        if clean == "ecosystem" or clean.startswith("ecosystem/"):
            return "scripts/sync_ecosystem_skills.py"
        if clean.startswith("mcp/"):
            return "mcp/craft_stdio_server.py"
        return rel

    pat = re.compile(
        r"(?<![A-Za-z0-9_./:-])((?:references|profiles|adapters|packs|gates|schemas|resources|templates|evals|ecosystem|mcp|assets)/[A-Za-z0-9_./-]*)"
    )
    rewritten = pat.sub(_replace_token, text)
    if f"references/{BUNDLE_REF_NAME}" not in rewritten:
        rewritten += f"\n- Vault Index: `references/{BUNDLE_REF_NAME}`\n"
    # Deduplicate repeated vault targets inside table rows so bundled SKILL.md stays <= MAX_SKILL_MD_BYTES
    if len(rewritten.encode("utf-8")) > MAX_SKILL_MD_BYTES:
        vault_targets = (
            f"references/{BUNDLE_REF_NAME}",
            "resources/studio_registries_vault.json",
            "templates/studio_starter_templates_bundle.json",
        )
        compacted_lines: List[str] = []
        for line in rewritten.splitlines():
            if line.startswith("|"):
                for vt in vault_targets:
                    pat_dup = re.compile(rf"(\[[^\]]+\]\({re.escape(vt)}\))(?:,\s*\[[^\]]+\]\({re.escape(vt)}\))+")
                    line = pat_dup.sub(r"\1", line)
            compacted_lines.append(line)
        rewritten = "\n".join(compacted_lines) + "\n"
    if len(rewritten.encode("utf-8")) > MAX_SKILL_MD_BYTES:
        # Second pass: collapse repeated rows pointing solely to the consolidated vault into one summary row
        lines_out: List[str] = []
        vault_row_kept = False
        for line in rewritten.splitlines():
            if line.startswith("|") and f"({f'references/{BUNDLE_REF_NAME}'})" in line and "scripts/" not in line and "46-omni" not in line and "47-smart" not in line and "48-feature" not in line and "49-v23" not in line:
                if not vault_row_kept:
                    lines_out.append(f"| **Consolidated Core, Craft, Trinity & Legacy Manuals** | `All (01..12)` | [Core Vault](references/{BUNDLE_REF_NAME}), [Registries Vault](resources/studio_registries_vault.json), [Templates Vault](templates/studio_starter_templates_bundle.json) |")
                    vault_row_kept = True
                continue
            lines_out.append(line)
        rewritten = "\n".join(lines_out) + "\n"
    skill_p.write_text(rewritten, encoding="utf-8")


def _write_bundled_readme_md(out_dir: Path) -> None:
    """Write a self-contained bundle README.md whose every path resolves inside the compiled bundle."""
    bundle_readme = "\n".join([
        "# CineFlow AI Studio — Compiled Gemini Saved-Skill Bundle",
        "",
        "الإصدار `23.0.1` — حزمة مهارة مضغوطة (`< 86` ملفاً تحت سقف `100` ملف) مع الحفاظ الكامل على محركات التشغيل والمراجع الحديثة.",
        "",
        "## Core Entrypoints",
        "- Skill Manifest: [SKILL.md](SKILL.md)",
        "- Changelog: [CHANGELOG.md](CHANGELOG.md)",
        "- 5-Layer 12-Profile Router CLI: `scripts/router_cli.py`",
        "- Showrunner Autopilot & Forensic QA: `scripts/autopilot_pipeline.py`",
        "- Unified MCP Server (`61` Frozen Tools): `mcp/craft_stdio_server.py`",
        "",
        "## Standalone Modern Manuals & Consolidated Vaults",
        "- [46 — Omni-Cinema 3D/2D & 12-VFX Director](references/46-omni-cinema-3d-2d-hyperreal-vfx-scifi-mythic-and-epic-directing.md)",
        "- [47 — Smart Multi-Cam, Kalman Reframe & Live NLE](references/47-smart-multicam-kalman-reframe-and-live-video-nle.md)",
        "- [48 — Feature Film Continuity, Z-Depth, Planar VFX & Blender Bridge](references/48-feature-film-continuity-zdepth-planar-vfx-and-blender-matchmove.md)",
        "- [49 — v23 Multimodal Forensic Vision, Corner-Pin & Autopilot](references/49-v23-multimodal-forensic-vision-cornerpin-and-autopilot.md)",
        f"- [Consolidated Core, 12-Profile, Adapters & Gates Vault](references/{BUNDLE_REF_NAME})",
        "- [Consolidated JSON Registries & Schemas Vault](resources/studio_registries_vault.json)",
        "- [Consolidated Starter Templates Vault](templates/studio_starter_templates_bundle.json)",
        "- [MCP Evaluations Suite](resources/evals.json)",
        "",
    ])
    (out_dir / "README.md").write_text(bundle_readme, encoding="utf-8")


def compile_skill_bundle(
    repo_root: Path,
    out_dir: Path,
    *,
    max_files: int = TARGET_BUNDLE_MAX_FILES,
    include_fonts: bool = False,
    include_ecosystem: bool = False,
) -> Dict[str, Any]:
    """Compile a full CineFlow v23.0.1 repository into a compact `< 86`-file Gemini Saved-Skill directory."""
    repo_root = repo_root.resolve()
    out_dir = out_dir.resolve()
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Copy root operational files
    for root_file in ("SKILL.md", "README.md", "CHANGELOG.md", "requirements.txt", "requirements-high-perf.txt"):
        src = repo_root / root_file
        if src.is_file():
            shutil.copy2(src, out_dir / root_file)

    # 2. Copy config/, mcp/ (excluding repo-only Windows .ps1 installer), scripts/ (excluding .ps1/__pycache__)
    copy_folders = ("config", "mcp", "scripts", "ecosystem") if include_ecosystem else ("config", "mcp", "scripts")
    for folder in copy_folders:
        src_folder = repo_root / folder
        if not src_folder.is_dir():
            continue
        for p in sorted(src_folder.rglob("*")):
            if not p.is_file() or "__pycache__" in p.parts or p.name.endswith((".pyc", ".pyo", ".ps1")):
                continue
            if folder == "mcp" and p.name in ("requirements.txt", "token.json", "client_secrets.json"):
                continue
            rel = p.relative_to(repo_root)
            dst = out_dir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dst)

    # 3. Compile references/ + profiles/ + adapters/ + packs/*.md + gates/*.md -> flagship manuals + 1 indexed vault
    out_refs = out_dir / "references"
    out_refs.mkdir(parents=True, exist_ok=True)
    vault_sections: List[str] = [
        "# CineFlow AI Studio (`v23.0.1`) — Unified Core, 12-Profile Router, Adapters, Packs & Reference Vault\n",
        "مرجع موحّد يجمع أدلة التشغيل والمسارات الـ 12 والمحولات والحزم اللغوية للحفاظ على سقف ملفات منصة Gemini (`< 100` ملف) مع الإبقاء على مراجع الأنظمة المتقدمة (`46`, `47`, `48`, `49`) مستقلة.\n",
    ]
    src_refs = repo_root / "references"
    if src_refs.is_dir():
        for md_file in sorted(src_refs.rglob("*.md")):
            rel_ref = md_file.relative_to(src_refs).as_posix()
            if md_file.parent == src_refs and md_file.name in STANDALONE_REFERENCES:
                if md_file.name != BUNDLE_REF_NAME:
                    shutil.copy2(md_file, out_refs / md_file.name)
            else:
                body = md_file.read_text(encoding="utf-8").strip()
                vault_sections.append(f"\n\n## [SECTION: `{rel_ref}`]\n\n{body}\n")

    for mod_folder in ("profiles", "adapters", "packs", "gates"):
        src_mod = repo_root / mod_folder
        if src_mod.is_dir():
            for md_file in sorted(src_mod.rglob("*.md")):
                rel_mod = md_file.relative_to(repo_root).as_posix()
                body = md_file.read_text(encoding="utf-8").strip()
                vault_sections.append(f"\n\n## [SECTION: `{rel_mod}`]\n\n{body}\n")

    (out_refs / BUNDLE_REF_NAME).write_text("".join(vault_sections), encoding="utf-8")

    # 4. Compile templates/*.json -> templates/studio_starter_templates_bundle.json
    out_tpl = out_dir / "templates"
    out_tpl.mkdir(parents=True, exist_ok=True)
    templates_bundle: Dict[str, Any] = {}
    src_tpl = repo_root / "templates"
    if src_tpl.is_dir():
        for tf in sorted(src_tpl.glob("*.json")):
            if tf.name == "studio_starter_templates_bundle.json":
                existing_t = json.loads(tf.read_text(encoding="utf-8"))
                if isinstance(existing_t, dict):
                    templates_bundle.update(existing_t)
            else:
                templates_bundle[tf.name] = json.loads(tf.read_text(encoding="utf-8"))
    (out_tpl / "studio_starter_templates_bundle.json").write_text(
        json.dumps(templates_bundle, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    # 5. Copy standalone resources + compile remaining JSON registries, schemas & YAML packs into studio_registries_vault.json
    out_res = out_dir / "resources"
    out_res.mkdir(parents=True, exist_ok=True)
    registries_vault: Dict[str, Any] = {}
    src_res = repo_root / "resources"
    if src_res.is_dir():
        for rf in sorted(src_res.rglob("*")):
            if not rf.is_file():
                continue
            rel_r = rf.relative_to(src_res)
            if rel_r.parts[0] == "arabic-studio":
                if include_fonts or rf.name in ("font_registry.json", "fonts.css"):
                    dst = out_res / rel_r
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(rf, dst)
            elif rf.name in STANDALONE_RESOURCES:
                dst = out_res / rel_r
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(rf, dst)
            elif rf.name == "studio_registries_vault.json":
                existing_vault = json.loads(rf.read_text(encoding="utf-8"))
                if isinstance(existing_vault, dict):
                    registries_vault.update(existing_vault)
            elif rf.suffix.lower() == ".json":
                registries_vault[rf.name] = json.loads(rf.read_text(encoding="utf-8"))

    src_schemas = repo_root / "schemas"
    if src_schemas.is_dir():
        for sf in sorted(src_schemas.glob("*.json")):
            registries_vault[sf.name] = json.loads(sf.read_text(encoding="utf-8"))

    src_packs = repo_root / "packs"
    if src_packs.is_dir():
        for pf in sorted(src_packs.rglob("*")):
            if pf.is_file() and pf.suffix.lower() == ".json":
                registries_vault[pf.name] = json.loads(pf.read_text(encoding="utf-8"))
            elif pf.is_file() and pf.suffix.lower() in (".yaml", ".yml"):
                registries_vault[pf.name] = {"raw_yaml": pf.read_text(encoding="utf-8")}

    (out_res / "studio_registries_vault.json").write_text(
        json.dumps(registries_vault, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    # 6. Rewrite consolidated paths inside bundled SKILL.md & write self-contained bundle README.md
    _rewrite_bundled_skill_md_paths(out_dir)
    _write_bundled_readme_md(out_dir)

    all_files = sorted(p.relative_to(out_dir).as_posix() for p in out_dir.rglob("*") if p.is_file())
    skill_md_bytes = (out_dir / "SKILL.md").stat().st_size if (out_dir / "SKILL.md").is_file() else 0
    within_cap = (
        len(all_files) <= max_files
        and len(all_files) < MAX_GEMINI_SKILL_FILES
        and skill_md_bytes <= MAX_SKILL_MD_BYTES
    )

    return {
        "valid": within_cap,
        "engine_version": "23.0.1",
        "repo_root": str(repo_root),
        "bundle_dir": str(out_dir),
        "total_files": len(all_files),
        "gemini_hard_limit": MAX_GEMINI_SKILL_FILES,
        "headroom_slots": MAX_GEMINI_SKILL_FILES - len(all_files),
        "skill_md_bytes": skill_md_bytes,
        "skill_md_byte_limit": MAX_SKILL_MD_BYTES,
        "consolidated_registries_count": len(registries_vault),
        "consolidated_templates_count": len(templates_bundle),
        "files": all_files,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Compile CineFlow v23.0.1 into a <86-file Gemini Saved-Skill bundle.")
    parser.add_argument("--repo-root", default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--max-files", type=int, default=TARGET_BUNDLE_MAX_FILES)
    args = parser.parse_args(list(argv) if argv is not None else None)

    report = compile_skill_bundle(Path(args.repo_root), Path(args.out_dir), max_files=args.max_files)
    print(json.dumps({k: v for k, v in report.items() if k != "files"}, indent=2, ensure_ascii=False))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
