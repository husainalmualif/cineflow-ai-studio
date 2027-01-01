#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ecosystem Skill, Core Runtime & Arabic Studio Open-OFL Font Synchronizer (`cineflow-ai-studio` v13.0.0).

Materializes `ecosystem/<skill>/SKILL.template.md` -> `<target_config>/skills/<skill>/SKILL.md`
(preserving zero-collision repo invariants), mirrors shared `v13.0.0` pure-stdlib engines
(`story_lighting_sound_director.py`, `art_direction_compositor.py`, `footage_montage_director.py`)
into `audio-to-video-director`,
syncs core `cineflow-ai-studio` runtime (`scripts/`, `mcp/`, `references/`, `templates/`, `resources/`)
without creating a colliding `SKILL.md` (preserving `GUIDE.md` and `references/filmmaker-pack/`),
updates `creative-production-studio` sub-mirrors when present (preserving top-level `SKILL.md`),
and additively merges SIL OFL 1.1 fonts, `font_registry.json` (setting `total_font_files = len(fonts)`
and preserving local entries whose binaries exist), `fonts.css` (preserving local `@font-face` blocks),
and license manifests into `<target_config>/fonts/arabic-studio/`.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple, Union

ROOT_DIR: Path = Path(__file__).resolve().parent.parent
ECOSYSTEM_DIR: Path = ROOT_DIR / "ecosystem"
ARABIC_STUDIO_SRC: Path = ROOT_DIR / "resources" / "arabic-studio"

ECOSYSTEM_SKILL_NAMES: Tuple[str, ...] = (
    "academic-project-videos",
    "audio-to-video-director",
    "psychological-metaphor-reels",
)

SHARED_DIRECTOR_SCRIPTS: Tuple[str, ...] = (
    "story_lighting_sound_director.py",
    "art_direction_compositor.py",
    "footage_montage_director.py",
    "arsenal_400_catalog.py",
    "kinetic_typography_director.py",
    "storytelling_and_dialect_energy.py",
    "diegetic_audio_harvester.py",
    "open_source_video_tools_hub.py",
    "audio_caption_sync_engine.py",
    "video_design_sheet_engine.py",
    "reference_style_and_editor_apprentice.py",
    "logo_skeleton_and_art_styles_engine.py",
    "human_storytelling_hookscore_engine.py",
    "motion_grammar_corpus_and_foley_engine.py",
    "algorithmic_montage_and_eyetrace_engine.py",
    "collage_25d_aesthetics_and_12point_qa_engine.py",
    "assets_index_and_creative_vault_engine.py",
    "visual_styles_27_director.py",
    "tactile_collage_and_48moves_engine.py",
    "autonomous_art_director_and_dialect_lock.py",
    "transitions_100_and_pro_craft_engine.py",
    "acoustic_worldizing_foley_engine.py",
    "semantic_vector_motif_engine.py",
    "auteur_dramaturgy_engine.py",
    "transhuman_imagination_and_jury_engine.py",
    "blender_25d_and_3d_studio_engine.py",
    "comfyui_video_bridge.py",
    "omni_cinema_vfx_and_genre_director.py",
    "smart_human_montage_and_live_nle.py",
    "feature_film_3d_compositor_and_blender_bridge.py",
    "compile_gemini_skill_bundle.py",
    "autopilot_pipeline.py",
)

CORE_RUNTIME_DIRS: Tuple[str, ...] = (
    "config",
    "profiles",
    "adapters",
    "packs",
    "gates",
    "schemas",
    "scripts",
    "mcp",
    "references",
    "templates",
    "resources",
)

_SKIP_PARTS: Set[str] = {"__pycache__", ".pytest_cache", ".git", "node_modules"}
_SKIP_SUFFIXES: Set[str] = {".pyc", ".pyo"}
_FONT_FACE_BLOCK_RE = re.compile(r"@font-face\s*\{[^}]*\}", re.IGNORECASE | re.DOTALL)
_FONT_URL_RE = re.compile(r"url\(\s*['\"]?([^)'\"]+)['\"]?\s*\)", re.IGNORECASE)


def _should_skip(path: Path) -> bool:
    if any(part in _SKIP_PARTS for part in path.parts):
        return True
    return path.suffix.lower() in _SKIP_SUFFIXES


def _copy_tree_additive(
    src_dir: Path,
    dst_dir: Path,
    *,
    dry_run: bool,
    skip_rel_names: Optional[Set[str]] = None,
) -> int:
    """Copy files from `src_dir` to `dst_dir` additively without deleting unrelated target files."""
    if not src_dir.is_dir():
        return 0
    skip_set = skip_rel_names or set()
    copied = 0
    for item in sorted(src_dir.rglob("*")):
        if not item.is_file() or _should_skip(item):
            continue
        rel = item.relative_to(src_dir)
        rel_posix = rel.as_posix()
        if rel_posix in skip_set or item.name in skip_set:
            continue
        target_file = dst_dir / rel
        if item.resolve() == target_file.resolve():
            continue
        copied += 1
        if not dry_run:
            target_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target_file)
    return copied


def _merge_font_registry_json(
    src_item: Path,
    dst_item: Path,
    fonts_dst: Path,
) -> Dict[str, Any]:
    """Merge bundled `font_registry.json` with existing local entries and update `total_font_files`."""
    src_reg = json.loads(src_item.read_text(encoding="utf-8"))
    dst_reg = json.loads(dst_item.read_text(encoding="utf-8"))
    src_fonts = src_reg.get("fonts", src_reg) if isinstance(src_reg, dict) else src_reg
    dst_fonts = dst_reg.get("fonts", dst_reg) if isinstance(dst_reg, dict) else dst_reg
    if not (isinstance(src_fonts, list) and isinstance(dst_fonts, list)):
        shutil.copy2(src_item, dst_item)
        return {"merged_count": 0, "preserved_entries": 0}

    merged: List[Dict[str, Any]] = [e for e in src_fonts if isinstance(e, dict)]
    known_slugs: Set[str] = set()
    for e in merged:
        slug_val = str(e.get("slug") or e.get("src") or e.get("file") or e.get("filename") or "").strip().lower()
        if slug_val:
            known_slugs.add(slug_val)

    preserved_entries = 0
    for e in dst_fonts:
        if not isinstance(e, dict):
            continue
        slug_val = str(e.get("slug") or e.get("src") or e.get("file") or e.get("filename") or "").strip().lower()
        if slug_val and slug_val in known_slugs:
            continue
        candidate_vals = [
            str(e.get(k) or "").strip()
            for k in ("slug", "src", "file", "filename", "static_file")
            if str(e.get(k) or "").strip()
        ]
        binary_exists = (not candidate_vals) or any(
            (fonts_dst / Path(v).name).is_file() or Path(v).is_file()
            for v in candidate_vals
        )
        if binary_exists:
            merged.append(e)
            if slug_val:
                known_slugs.add(slug_val)
            preserved_entries += 1

    if isinstance(src_reg, dict) and "fonts" in src_reg:
        out_reg: Any = dict(src_reg)
        out_reg["fonts"] = merged
        out_reg["total_font_files"] = len(merged)
        out_reg["open_ofl_font_files"] = sum(
            1 for f in merged if str(f.get("distribution_tier") or "") == "open_ofl"
        )
        out_reg["local_optional_font_files"] = sum(
            1 for f in merged if str(f.get("distribution_tier") or "") == "local_licensed_optional"
        )
    else:
        out_reg = merged

    dst_item.parent.mkdir(parents=True, exist_ok=True)
    dst_item.write_text(json.dumps(out_reg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"merged_count": len(merged), "preserved_entries": preserved_entries}


def _merge_fonts_css(src_item: Path, dst_item: Path, fonts_dst: Path) -> int:
    """Merge bundled `fonts.css` with locally preserved `@font-face` rules."""
    src_css = src_item.read_text(encoding="utf-8").rstrip()
    if not dst_item.is_file():
        dst_item.parent.mkdir(parents=True, exist_ok=True)
        dst_item.write_text(src_css + "\n", encoding="utf-8")
        return 0

    dst_css = dst_item.read_text(encoding="utf-8")
    src_urls = {m.group(1).strip().lower() for m in _FONT_URL_RE.finditer(src_css)}
    extra_blocks: List[str] = []
    for block_match in _FONT_FACE_BLOCK_RE.finditer(dst_css):
        block = block_match.group(0).strip()
        urls = [m.group(1).strip() for m in _FONT_URL_RE.finditer(block)]
        if not urls:
            continue
        if any(u.lower() in src_urls for u in urls):
            continue
        if any((fonts_dst / Path(u).name).is_file() for u in urls):
            extra_blocks.append(block)

    combined = src_css
    if extra_blocks:
        combined += "\n\n/* Preserved Local Studio @font-face Rules */\n" + "\n\n".join(extra_blocks)
    dst_item.write_text(combined + "\n", encoding="utf-8")
    return len(extra_blocks)


def sync_ecosystem(
    target_config: Optional[Union[str, Path]] = None,
    *,
    dry_run: bool = False,
    repo_root: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """Synchronize shared scripts, ecosystem skills, core runtime, creative-production-studio mirrors, and OFL fonts."""
    root = Path(repo_root).resolve() if repo_root else ROOT_DIR
    eco_dir = root / "ecosystem"
    scripts_dir = root / "scripts"
    fonts_src = root / "resources" / "arabic-studio"
    cfg_root = Path(target_config).expanduser().resolve() if target_config else (Path.home() / ".gemini" / "config")

    synced_skills: List[Dict[str, Any]] = []
    mirrored_shared_scripts: List[str] = []
    errors: List[str] = []

    # 1. Mirror canonical v13.0.0 shared scripts from root scripts/ -> ecosystem/audio-to-video-director/scripts/
    a2v_scripts_dir = eco_dir / "audio-to-video-director" / "scripts"
    if eco_dir.is_dir() and (eco_dir / "audio-to-video-director").is_dir():
        for script_name in SHARED_DIRECTOR_SCRIPTS:
            src_script = scripts_dir / script_name
            if src_script.is_file():
                dst_script = a2v_scripts_dir / script_name
                mirrored_shared_scripts.append(script_name)
                if not dry_run:
                    a2v_scripts_dir.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src_script, dst_script)

    # 2. Sync standalone ecosystem skills -> <target_config>/skills/<skill>/ (materializing SKILL.template.md -> SKILL.md)
    #    When unified `creative-production-studio` exists, skip creating duplicate top-level standalone skills
    #    (Step 4 mirrors all scripts/references/templates/tests/GUIDE.md directly into `creative-production-studio/domains/`).
    unified_studio_present = (cfg_root / "skills" / "creative-production-studio").is_dir()
    for skill_name in ECOSYSTEM_SKILL_NAMES:
        src_skill = eco_dir / skill_name
        if not src_skill.is_dir():
            errors.append(f"Missing ecosystem skill mirror: {src_skill}")
            continue
        dst_skill = cfg_root / "skills" / skill_name
        if unified_studio_present:
            synced_skills.append(
                {
                    "skill": skill_name,
                    "source": str(src_skill),
                    "target": str(dst_skill),
                    "materialized_skill_md": False,
                    "skipped_standalone_for_unified_studio": True,
                    "files_count": 0,
                }
            )
            continue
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

    # 3. Sync core cineflow-ai-studio runtime -> <target_config>/skills/cineflow-ai-studio/
    #    (preserving GUIDE.md & references/filmmaker-pack/, NEVER writing SKILL.md to avoid collision)
    core_dst = cfg_root / "skills" / "cineflow-ai-studio"
    core_files_count = 0
    core_synced_dirs: List[str] = []
    for dirname in CORE_RUNTIME_DIRS:
        src_sub = root / dirname
        if src_sub.is_dir():
            core_synced_dirs.append(dirname)
            core_files_count += _copy_tree_additive(
                src_sub,
                core_dst / dirname,
                dry_run=dry_run,
                skip_rel_names={"SKILL.md"},
            )
    full_manual_src = root / "SKILL.md"
    if full_manual_src.is_file():
        full_manual_dst = core_dst / "references" / "cineflow-full-manual.md"
        core_files_count += 1
        if not dry_run:
            full_manual_dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(full_manual_src, full_manual_dst)

    # 4. Sync creative-production-studio sub-mirrors (gated cleanly when <target_config>/skills/creative-production-studio exists)
    cps_root = cfg_root / "skills" / "creative-production-studio"
    creative_studio_submirrors: List[Dict[str, Any]] = []
    if cps_root.is_dir():
        submirror_specs: List[Tuple[str, Path, Path, Tuple[str, ...], str]] = [
            (
                "domains/audio/audio-beat-sync-director",
                eco_dir / "audio-to-video-director",
                cps_root / "domains" / "audio" / "audio-beat-sync-director",
                ("scripts", "references", "templates"),
                "SKILL.template.md",
            ),
            (
                "domains/video/academic-explainer-studio",
                eco_dir / "academic-project-videos",
                cps_root / "domains" / "video" / "academic-explainer-studio",
                ("scripts", "references", "templates", "tests"),
                "SKILL.template.md",
            ),
            (
                "domains/video/psychological-metaphor-reels",
                eco_dir / "psychological-metaphor-reels",
                cps_root / "domains" / "video" / "psychological-metaphor-reels",
                ("scripts", "references", "templates", "tests"),
                "SKILL.template.md",
            ),
        ]
        for label, s_root, d_root, subdirs, tpl_name in submirror_specs:
            if not s_root.is_dir():
                continue
            count = 0
            for sd in subdirs:
                count += _copy_tree_additive(s_root / sd, d_root / sd, dry_run=dry_run)
            tpl_file = s_root / tpl_name
            if tpl_file.is_file():
                count += 1
                if not dry_run:
                    (d_root / "GUIDE.md").parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(tpl_file, d_root / "GUIDE.md")
            creative_studio_submirrors.append({"target": label, "files_count": count})

        cine_guide_src = root / "SKILL.md"
        cine_domain_root = cps_root / "domains" / "video" / "cineflow-ai-studio"
        cine_guide_dst = cine_domain_root / "GUIDE.md"
        cine_domain_count = 0
        for dirname in ("config", "profiles", "adapters", "packs", "gates", "schemas"):
            src_sub = root / dirname
            if src_sub.is_dir():
                cine_domain_count += _copy_tree_additive(
                    src_sub,
                    cine_domain_root / dirname,
                    dry_run=dry_run,
                    skip_rel_names={"SKILL.md"},
                )
        if cine_guide_src.is_file():
            cine_domain_count += 1
            if not dry_run:
                cine_guide_dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(cine_guide_src, cine_guide_dst)
            creative_studio_submirrors.append(
                {"target": "domains/video/cineflow-ai-studio/GUIDE.md", "files_count": cine_domain_count}
            )

    # 5. Additive Arabic Studio font vault & metadata sync
    fonts_dst = cfg_root / "fonts" / "arabic-studio"
    synced_fonts: List[str] = []
    synced_metadata: List[str] = []
    preserved_local_fonts: List[str] = []
    preserved_css_rules = 0
    merged_registry_count = 0

    if fonts_src.is_dir():
        bundled_names = {p.name for p in fonts_src.iterdir() if p.is_file()}
        if fonts_dst.is_dir():
            for existing in sorted(fonts_dst.iterdir()):
                if existing.is_file() and existing.suffix.lower() in (".ttf", ".otf", ".woff", ".woff2") and existing.name not in bundled_names:
                    preserved_local_fonts.append(existing.name)

        for src_item in sorted(fonts_src.iterdir()):
            if not src_item.is_file() or _should_skip(src_item):
                continue
            dst_item = fonts_dst / src_item.name
            if src_item.suffix.lower() in (".ttf", ".otf"):
                synced_fonts.append(src_item.name)
                if not dry_run:
                    fonts_dst.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src_item, dst_item)
            elif src_item.name == "font_registry.json":
                synced_metadata.append(src_item.name)
                if not dry_run:
                    if dst_item.is_file():
                        try:
                            mres = _merge_font_registry_json(src_item, dst_item, fonts_dst)
                            merged_registry_count = int(mres.get("merged_count", 0))
                        except (OSError, json.JSONDecodeError):
                            fonts_dst.mkdir(parents=True, exist_ok=True)
                            shutil.copy2(src_item, dst_item)
                    else:
                        fonts_dst.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(src_item, dst_item)
            elif src_item.name == "fonts.css":
                synced_metadata.append(src_item.name)
                if not dry_run:
                    try:
                        preserved_css_rules = _merge_fonts_css(src_item, dst_item, fonts_dst)
                    except OSError:
                        fonts_dst.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(src_item, dst_item)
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
        "mirrored_shared_scripts": mirrored_shared_scripts,
        "synced_skills": synced_skills,
        "synced_core_runtime": {
            "target": str(core_dst),
            "dirs": core_synced_dirs,
            "files_count": core_files_count,
            "skill_md_written": False,
        },
        "synced_creative_production_studio": creative_studio_submirrors,
        "synced_open_ofl_fonts_count": len(synced_fonts),
        "synced_open_ofl_fonts": synced_fonts,
        "synced_metadata_files": synced_metadata,
        "merged_registry_total_fonts": merged_registry_count,
        "preserved_local_css_rules": preserved_css_rules,
        "preserved_local_commercial_fonts": preserved_local_fonts,
        "errors": errors,
    }


def main(argv: Optional[List[str]] = None) -> int:
    """CLI entry point for synchronizing ecosystem skills, core runtime, and open OFL fonts."""
    parser = argparse.ArgumentParser(
        description="Materialize CineFlow ecosystem SKILL.template.md -> SKILL.md, sync core runtime, and merge OFL fonts."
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
