#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ecosystem Skill & Arabic Studio Open-OFL Font Synchronizer (`cineflow-ai-studio` v11.0.0).

Materializes `ecosystem/<skill>/SKILL.template.md` -> `<target_config>/skills/<skill>/SKILL.md`
(preserving zero-collision repo invariants) and syncs the 29 SIL OFL 1.1 fonts, `font_registry.json`,
`fonts.css`, and license manifests from `resources/arabic-studio/` into `<target_config>/fonts/arabic-studio/`
without overwriting or removing locally licensed commercial font binaries.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple, Union

ROOT_DIR: Path = Path(__file__).resolve().parent.parent
ECOSYSTEM_DIR: Path = ROOT_DIR / "ecosystem"
ARABIC_STUDIO_SRC: Path = ROOT_DIR / "resources" / "arabic-studio"

ECOSYSTEM_SKILL_NAMES: Tuple[str, ...] = (
    "academic-project-videos",
    "psychological-metaphor-reels",
)

_SKIP_PARTS: Set[str] = {"__pycache__", ".pytest_cache", ".git", "node_modules"}
_SKIP_SUFFIXES: Set[str] = {".pyc", ".pyo"}


def _should_skip(path: Path) -> bool:
    if any(part in _SKIP_PARTS for part in path.parts):
        return True
    return path.suffix.lower() in _SKIP_SUFFIXES


def sync_ecosystem(
    target_config: Optional[Union[str, Path]] = None,
    *,
    dry_run: bool = False,
    repo_root: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """Synchronize ecosystem skills (materializing SKILL.template.md -> SKILL.md) and 29 OFL fonts."""
    root = Path(repo_root).resolve() if repo_root else ROOT_DIR
    eco_dir = root / "ecosystem"
    fonts_src = root / "resources" / "arabic-studio"
    cfg_root = Path(target_config).expanduser().resolve() if target_config else (Path.home() / ".gemini" / "config")

    synced_skills: List[Dict[str, Any]] = []
    errors: List[str] = []

    for skill_name in ECOSYSTEM_SKILL_NAMES:
        src_skill = eco_dir / skill_name
        if not src_skill.is_dir():
            errors.append(f"Missing ecosystem skill mirror: {src_skill}")
            continue
        dst_skill = cfg_root / "skills" / skill_name
        copied_files: List[str] = []
        materialized_skill_md = False

        for item in sorted(src_skill.rglob("*")):
            if not item.is_file() or _should_skip(item):
                continue
            rel = item.relative_to(src_skill)
            if rel.as_posix() == "SKILL.template.md":
                target_file = dst_skill / "SKILL.md"
                materialized_skill_md = True
            else:
                target_file = dst_skill / rel
            copied_files.append(target_file.relative_to(cfg_root).as_posix())
            if not dry_run:
                target_file.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(item, target_file)

        if not materialized_skill_md:
            errors.append(f"Missing SKILL.template.md in {src_skill}")

        synced_skills.append(
            {
                "skill": skill_name,
                "source": str(src_skill),
                "target": str(dst_skill),
                "materialized_skill_md": materialized_skill_md,
                "files_count": len(copied_files),
            }
        )

    fonts_dst = cfg_root / "fonts" / "arabic-studio"
    synced_fonts: List[str] = []
    synced_metadata: List[str] = []
    preserved_local_fonts: List[str] = []

    if fonts_src.is_dir():
        bundled_names = {p.name for p in fonts_src.iterdir() if p.is_file()}
        if fonts_dst.is_dir():
            for existing in sorted(fonts_dst.iterdir()):
                if existing.is_file() and existing.suffix.lower() in (".ttf", ".otf") and existing.name not in bundled_names:
                    preserved_local_fonts.append(existing.name)

        for src_item in sorted(fonts_src.iterdir()):
            if not src_item.is_file() or _should_skip(src_item):
                continue
            dst_item = fonts_dst / src_item.name
            if src_item.suffix.lower() in (".ttf", ".otf"):
                synced_fonts.append(src_item.name)
            else:
                synced_metadata.append(src_item.name)
            if not dry_run:
                fonts_dst.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_item, dst_item)
    else:
        errors.append(f"Missing bundled Arabic Studio font resource dir: {fonts_src}")

    return {
        "valid": len(errors) == 0,
        "dry_run": bool(dry_run),
        "target_config": str(cfg_root),
        "synced_skills": synced_skills,
        "synced_open_ofl_fonts_count": len(synced_fonts),
        "synced_open_ofl_fonts": synced_fonts,
        "synced_metadata_files": synced_metadata,
        "preserved_local_commercial_fonts": preserved_local_fonts,
        "errors": errors,
    }


def main(argv: Optional[List[str]] = None) -> int:
    """CLI entry point for synchronizing ecosystem skills and 29 open OFL fonts."""
    parser = argparse.ArgumentParser(
        description="Materialize CineFlow ecosystem SKILL.template.md -> SKILL.md and sync 29 open OFL fonts."
    )
    parser.add_argument(
        "--target-config",
        default=None,
        help="Target config root (defaults to ~/.gemini/config)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Report planned actions without writing files",
    )
    args = parser.parse_args(argv)
    report = sync_ecosystem(args.target_config, dry_run=args.dry_run)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
