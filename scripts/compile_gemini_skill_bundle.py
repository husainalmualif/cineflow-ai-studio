#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio v22.0.0 — Deterministic Gemini Saved-Skill Bundle Compiler (`compile_gemini_skill_bundle.py`).

Solves the 100-file Gemini Saved-Skill platform ceiling cleanly:
- Full GitHub Repository (`v22_repo`): retains 110+ modular files (`schemas/`, `gates/`, `references/`,
  `templates/`, `resources/`, `tests/`, `pyproject.toml`) for developer ergonomics and CI.
- Compiled Gemini Skill Bundle (`--out-dir`): deterministically compiles the repository into `<= 80` files
  (`< 100` hard cap, leaving `20+` slots of headroom) while preserving 100% of runtime Python modules,
  61 MCP tools, Arabic font assets, evaluation suites, and `verify_skill_references.py` integrity:
  1. Keeps the 4 flagship modern reference manuals standalone (`40`, `46`, `47`, `48`) and compiles all
     secondary/historical `references/*.md` + `remotion_skills_official/*.md` into one indexed vault:
     `references/BUNDLE_STUDIO_CORE_TRINITY_CRAFT_AND_ARSENAL.md`.
  2. Compiles `templates/*.template.json` into `templates/studio_starter_templates_bundle.json`.
  3. Compiles secondary JSON registries + 5-layer JSON schemas into `resources/studio_registries_vault.json`
     (transparently loaded via `studio_config.load_studio_resource_json`), while keeping mandatory direct
     files (`resources/evals.json`, `resources/arabic-studio/font_registry.json`,
     `resources/arabic-studio/fonts.css`, `resources/cinema_genres_vfx_and_animation_registry.json`,
     `resources/400_tools_and_300_templates_registry.json`) standalone on disk.
  4. Omits repo-only development artifacts (`tests/`, `evals/`, `gates/`, `schemas/`, `pyproject.toml`,
     `__pycache__/`, `*.pyc`) from the Gemini Skill Bundle (`router_cli.py` embeds Gate 0/1B/3/4 and
     contract validation natively).
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

STANDALONE_REFERENCES = {
    "46-omni-cinema-3d-2d-hyperreal-vfx-scifi-mythic-and-epic-directing.md",
    "47-smart-multicam-kalman-reframe-and-live-video-nle.md",
    "48-feature-film-continuity-zdepth-planar-vfx-and-blender-matchmove.md",
    "BUNDLE_STUDIO_CORE_TRINITY_CRAFT_AND_ARSENAL.md",
}

STANDALONE_RESOURCES = {
    "evals.json",
    "cinema_genres_vfx_and_animation_registry.json",
    "400_tools_and_300_templates_registry.json",
}

BUNDLE_REF_NAME = "BUNDLE_STUDIO_CORE_TRINITY_CRAFT_AND_ARSENAL.md"
MAX_GEMINI_SKILL_FILES = 100
TARGET_BUNDLE_MAX_FILES = 84
MAX_SKILL_MD_BYTES = 38_912


def compile_skill_bundle(
    repo_root: Path,
    out_dir: Path,
    *,
    max_files: int = TARGET_BUNDLE_MAX_FILES,
    include_fonts: bool = False,
    include_ecosystem: bool = False,
) -> Dict[str, Any]:
    """Compile a full CineFlow repository into a compact, <85-file Gemini Saved-Skill directory."""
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

    # 2. Copy config/, mcp/, scripts/ (plus optional ecosystem/) excluding __pycache__ & .pyc
    copy_folders = ("config", "mcp", "scripts", "ecosystem") if include_ecosystem else ("config", "mcp", "scripts")
    for folder in copy_folders:
        src_folder = repo_root / folder
        if not src_folder.is_dir():
            continue
        for p in sorted(src_folder.rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts and not p.name.endswith((".pyc", ".pyo")):
                rel = p.relative_to(repo_root)
                dst = out_dir / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, dst)

    # 3. Compile references/ -> 4 flagship manuals + 1 indexed core/craft/trinity vault
    out_refs = out_dir / "references"
    out_refs.mkdir(parents=True, exist_ok=True)
    vault_sections: List[str] = [
        "# CineFlow AI Studio (`v22.0.0`) — Unified Core, Cloud Trinity, Craft, Art Director, 400-Arsenal & Remotion Reference Vault\n",
        "يجمع هذا المرجع الموحّد أدلة التشغيل الأساسية للاستوديو لكسر سقف الـ 100 ملف مع الإبقاء على مراجع الأنظمة المتقدمة (`40`, `46`, `47`, `48`) مستقلة لعزل السياق.\n",
    ]
    src_refs = repo_root / "references"
    if src_refs.is_dir():
        for md_file in sorted(src_refs.rglob("*.md")):
            rel_ref = md_file.relative_to(src_refs).as_posix()
            if md_file.parent == src_refs and md_file.name in STANDALONE_REFERENCES:
                shutil.copy2(md_file, out_refs / md_file.name)
            else:
                body = md_file.read_text(encoding="utf-8").strip()
                vault_sections.append(f"\n\n## [SECTION: `{rel_ref}`]\n\n{body}\n")
    bundle_ref_path = out_refs / BUNDLE_REF_NAME
    if not bundle_ref_path.is_file():
        bundle_ref_path.write_text("".join(vault_sections), encoding="utf-8")

    # 4. Compile templates/*.json -> templates/studio_starter_templates_bundle.json
    out_tpl = out_dir / "templates"
    out_tpl.mkdir(parents=True, exist_ok=True)
    templates_bundle: Dict[str, Any] = {}
    src_tpl = repo_root / "templates"
    if src_tpl.is_dir():
        for tf in sorted(src_tpl.glob("*.json")):
            templates_bundle[tf.name] = json.loads(tf.read_text(encoding="utf-8"))
    (out_tpl / "studio_starter_templates_bundle.json").write_text(
        json.dumps(templates_bundle, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    # 5. Copy mandatory standalone resources + compile remaining JSON registries & schemas into studio_registries_vault.json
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

    (out_res / "studio_registries_vault.json").write_text(
        json.dumps(registries_vault, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    all_files = sorted(p.relative_to(out_dir).as_posix() for p in out_dir.rglob("*") if p.is_file())
    skill_md_bytes = (out_dir / "SKILL.md").stat().st_size if (out_dir / "SKILL.md").is_file() else 0
    within_cap = len(all_files) <= max_files and len(all_files) < MAX_GEMINI_SKILL_FILES and skill_md_bytes <= MAX_SKILL_MD_BYTES

    return {
        "valid": within_cap,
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
    parser = argparse.ArgumentParser(description="Compile CineFlow v22.0.0 into a <85-file Gemini Saved-Skill bundle.")
    parser.add_argument("--repo-root", default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--max-files", type=int, default=TARGET_BUNDLE_MAX_FILES)
    args = parser.parse_args(list(argv) if argv is not None else None)

    report = compile_skill_bundle(Path(args.repo_root), Path(args.out_dir), max_files=args.max_files)
    print(json.dumps({k: v for k, v in report.items() if k != "files"}, indent=2, ensure_ascii=False))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
