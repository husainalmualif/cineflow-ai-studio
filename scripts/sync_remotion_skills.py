#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sync & Attribution Utility for Official Remotion Skills (`references/remotion_skills_official/`).

Copies rule files from a local checkout of `remotion-dev/remotion` (`packages/skills/skills`)
or a local `~/.agents/skills` folder containing `remotion-*` skill directories into
`references/remotion_skills_official/`, removes stale symlink stubs, rewrites cross-skill links
and frontmatter `name:` fields (zero `SKILL.md` collisions), and writes `UPSTREAM_ATTRIBUTION.md`.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path
from typing import List

ROOT_DIR = Path(__file__).resolve().parent.parent
DEST_DIR = ROOT_DIR / "references" / "remotion_skills_official"
UPSTREAM_REPO_URL = "https://github.com/remotion-dev/remotion"
UPSTREAM_SUBPATH = "packages/skills/skills"
DEFAULT_VERSION = "v4.0.551"

_CROSS_REF_RE = re.compile(r"\(\./remotion-([a-z0-9-]+)/REFERENCE\.md(#[^)\s]*)?\)")
_CROSS_SUB_RE = re.compile(r"\(\./remotion-([a-z0-9-]+)/([^)\s]+)\)")


def _rewrite_cross_skill_links(text: str) -> str:
    """Rewrite `./remotion-<subskill>/REFERENCE.md` links and sanitize placeholder user-dir URIs."""
    updated = _CROSS_REF_RE.sub(lambda m: f"(../remotion-{m.group(1)}/SKILL.md{m.group(2) or ''})", text)
    updated = _CROSS_SUB_RE.sub(lambda m: f"(../remotion-{m.group(1)}/{m.group(2)})", updated)
    updated = re.sub(r"file:///Users/[^/\s\"')]+/", "file:///path/to/", updated)
    return updated


def _rewrite_frontmatter(text: str, subskill: str, version: str) -> str:
    """Rewrite SKILL.md frontmatter to non-colliding `cineflow-ref-<subskill>` metadata."""
    clean_ver = version.lstrip("v")
    safe_desc = (
        f'description: "[CineFlow Ref] Upstream Remotion v{clean_ver} '
        f'`{subskill}` reference doc (not a standalone skill)."'
    )
    updated = re.sub(
        r"(?m)^name:\s*.+$",
        f"name: cineflow-ref-{subskill}",
        text,
        count=1,
    )
    if re.search(r"(?m)^description:\s*.+$", updated):
        updated = re.sub(
            r"(?m)^description:\s*.+$",
            safe_desc,
            updated,
            count=1,
        )
    else:
        updated = re.sub(
            r"(?m)^(name:\s*.+)$",
            rf"\1\n{safe_desc}",
            updated,
            count=1,
        )
    return updated


def write_attribution_file(dest: Path, version: str) -> None:
    """Writes UPSTREAM_ATTRIBUTION.md documenting source, version, and license."""
    clean_tag = version if version.startswith("v") else f"v{version}"
    content = (
        "# Upstream Attribution — Official Remotion Agent Skills\n\n"
        f"- **Source Repository**: {UPSTREAM_REPO_URL}/tree/{clean_tag}/{UPSTREAM_SUBPATH}\n"
        f"- **Upstream Path**: `{UPSTREAM_SUBPATH}` (`14` official skills)\n"
        f"- **Pinned Version**: `{clean_tag}`\n"
        "- **License**: Remotion License / MIT (for documentation & agent skill templates; "
        "see https://github.com/remotion-dev/remotion/blob/main/LICENSE.md)\n"
        "- **Refresh Command**:\n"
        "  ```bash\n"
        f"  python scripts/sync_remotion_skills.py --source /path/to/remotion/{UPSTREAM_SUBPATH} --version {clean_tag}\n"
        "  ```\n"
    )
    (dest / "UPSTREAM_ATTRIBUTION.md").write_text(content, encoding="utf-8")


def sync_from_local_checkout(source_dir: Path, dest_dir: Path, version: str) -> int:
    """Copies top-level `remotion-*` skill dirs (or a single skill checkout) into `dest_dir`."""
    if not source_dir.is_dir():
        print(f"ERROR: Source directory does not exist: {source_dir}", file=sys.stderr)
        return 1

    skill_dirs: List[Path] = sorted(
        d for d in source_dir.iterdir()
        if d.is_dir() and d.name.startswith("remotion-")
    )

    if dest_dir.exists():
        shutil.rmtree(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)

    count = 0
    if skill_dirs:
        for skill_dir in skill_dirs:
            sub_name = skill_dir.name
            for item in sorted(skill_dir.rglob("*")):
                if not item.is_file():
                    continue
                rel = item.relative_to(skill_dir)
                # Skip nested symlink/copy directories like remotion-best-practices/remotion-* or remotion-markup/remotion-maps
                if any(part.startswith("remotion-") for part in rel.parts[:-1]):
                    continue
                # Skip stray symlink stub files pointing to sibling skills (e.g. remotion-markup/remotion-maps)
                if item.name.startswith("remotion-") and item.suffix == "":
                    continue
                target = dest_dir / sub_name / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(item, target)
                if target.suffix.lower() == ".md":
                    txt = target.read_text(encoding="utf-8", errors="replace")
                    txt = _rewrite_cross_skill_links(txt)
                    if rel.as_posix() == "SKILL.md":
                        txt = _rewrite_frontmatter(txt, sub_name, version)
                    target.write_text(txt, encoding="utf-8")
                count += 1
    else:
        for item in sorted(source_dir.rglob("*")):
            if not item.is_file():
                continue
            rel = item.relative_to(source_dir)
            target = dest_dir / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)
            if target.suffix.lower() == ".md":
                txt = target.read_text(encoding="utf-8", errors="replace")
                txt = _rewrite_cross_skill_links(txt)
                if target.name == "SKILL.md":
                    txt = _rewrite_frontmatter(txt, target.parent.name, version)
                target.write_text(txt, encoding="utf-8")
            count += 1

    write_attribution_file(dest_dir, version)
    print(f"OK: Synced {count} files ({len(skill_dirs) or 1} skill dirs) from {source_dir} to {dest_dir} (version {version}).")
    return 0


def main() -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Sync official Remotion skill rules into references/remotion_skills_official/."
    )
    parser.add_argument(
        "--source",
        type=str,
        default="",
        help="Path to local checkout of remotion/packages/skills/skills (or ~/.agents/skills).",
    )
    parser.add_argument(
        "--version",
        type=str,
        default=DEFAULT_VERSION,
        help="Upstream Remotion release tag (default: v4.0.551).",
    )
    parser.add_argument(
        "--attribution-only",
        action="store_true",
        help="Only regenerate UPSTREAM_ATTRIBUTION.md without copying files.",
    )
    args = parser.parse_args()

    if args.attribution_only or not args.source:
        DEST_DIR.mkdir(parents=True, exist_ok=True)
        write_attribution_file(DEST_DIR, args.version)
        print(f"OK: Updated {DEST_DIR / 'UPSTREAM_ATTRIBUTION.md'} for {args.version}.")
        return 0

    return sync_from_local_checkout(Path(args.source), DEST_DIR, args.version)


if __name__ == "__main__":
    sys.exit(main())
