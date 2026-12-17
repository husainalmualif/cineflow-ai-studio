#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Single Source of Truth for Flagship Multi-Domain Arabic 9:16 Reels Studio (v2.1.0).

Provides:
- 9 Domain blueprints (`DOMAINS`) loaded from `templates/domains_catalog.json` (with `design_school` & `cognitive_style_lock`)
- Exact cross-platform `SAFE_ZONE_SPEC` (`1080x1920`, optical center `X=510`)
- Dynamic font vault resolution (`ARABIC_STUDIO_FONTS_DIR`, `~/.gemini/config/fonts/arabic-studio`, or `<repo>/resources/arabic-studio`)
- 29-OFL CI fallback mapping (`resolve_font_asset`) via `open_fallback_slug`
- `GATE 1B` shot-feasibility validator (`<= 2.0 wps`, `5.0s` floor for 6-9 words, `<= 2` props, positive emitter guard)
- `GATE 2` `Omni 1.2 Flash` credit estimator (`360p`/`720p` tiered pricing + `0 cr` upscale <= 10s)
"""

from __future__ import annotations

import json
import os
import re
import struct
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

SKILL_ROOT: Path = Path(__file__).resolve().parent.parent
TEMPLATES_DIR: Path = SKILL_ROOT / "templates"
CATALOG_PATH: Path = TEMPLATES_DIR / "domains_catalog.json"

# Built-in SIL OFL 1.1 fallback specs for local/commercial fonts when absent on CI
OPEN_FALLBACK_SPECS: Dict[str, Dict[str, Any]] = {
    "LyonArabic-DisplayBold.ttf": {
        "open_fallback_slug": "Cairo-Bold.ttf",
        "family": "Cairo",
        "ass_fontname": "Cairo",
        "ass_bold": -1,
    },
    "LyonArabic-DisplayBoldSlanted.ttf": {
        "open_fallback_slug": "Amiri-BoldSlanted.ttf",
        "family": "Amiri",
        "ass_fontname": "Amiri",
        "ass_bold": -1,
    },
    "TSZunburkVF-Black.ttf": {
        "open_fallback_slug": "Marhey-Bold.ttf",
        "family": "Marhey",
        "ass_fontname": "Marhey",
        "ass_bold": -1,
    },
    "Tasees-Regular.ttf": {
        "open_fallback_slug": "ReemKufi-Bold.ttf",
        "family": "Reem Kufi",
        "ass_fontname": "Reem Kufi",
        "ass_bold": -1,
    },
    "KhalidArt-Bold.ttf": {
        "open_fallback_slug": "Tajawal-Bold.ttf",
        "family": "Tajawal",
        "ass_fontname": "Tajawal",
        "ass_bold": -1,
    },
    "ArslanWessam-Regular.ttf": {
        "open_fallback_slug": "Amiri-Bold.ttf",
        "family": "Amiri",
        "ass_fontname": "Amiri",
        "ass_bold": -1,
    },
    "DecoTypeNaskh-Regular.ttf": {
        "open_fallback_slug": "Amiri-Regular.ttf",
        "family": "Amiri",
        "ass_fontname": "Amiri",
        "ass_bold": 0,
    },
    "DecoTypeNaskh-Special.ttf": {
        "open_fallback_slug": "Amiri-Regular.ttf",
        "family": "Amiri",
        "ass_fontname": "Amiri",
        "ass_bold": 0,
    },
    "DecoTypeNaskh-Variants.ttf": {
        "open_fallback_slug": "Amiri-Regular.ttf",
        "family": "Amiri",
        "ass_fontname": "Amiri",
        "ass_bold": 0,
    },
    "DecoTypeNaskh-Extensions.ttf": {
        "open_fallback_slug": "Amiri-Regular.ttf",
        "family": "Amiri",
        "ass_fontname": "Amiri",
        "ass_bold": 0,
    },
    "DecoTypeNaskh-Swashes.ttf": {
        "open_fallback_slug": "Amiri-Slanted.ttf",
        "family": "Amiri",
        "ass_fontname": "Amiri",
        "ass_bold": 0,
    },
    "UrduTypesetting-Regular.ttf": {
        "open_fallback_slug": "Amiri-Regular.ttf",
        "family": "Amiri",
        "ass_fontname": "Amiri",
        "ass_bold": 0,
    },
    "UrduTypesetting-Bold.ttf": {
        "open_fallback_slug": "Amiri-Bold.ttf",
        "family": "Amiri",
        "ass_fontname": "Amiri",
        "ass_bold": -1,
    },
    "Guesswhat-Exceptional.otf": {
        "open_fallback_slug": "Cairo-Bold.ttf",
        "family": "Cairo",
        "ass_fontname": "Cairo",
        "ass_bold": -1,
    },
}

_AR_BASE_RE = re.compile(r"[\u0621-\u064A]")
_HARAKAT_SET = set("\u064B\u064C\u064D\u064E\u064F\u0650\u0651\u0652\u0670")
_LONG_UNMARKED_VOWELS = set("اأإآى")
_NEGATIVE_EMITTER_RE = re.compile(
    r"\b(?:no|without|zero|avoid|never)\s+(?:flames?|fire|smoke|sparks?|embers?|hazards?)\b",
    re.IGNORECASE,
)


def _has_font_assets(candidate: Path) -> bool:
    if not candidate.is_dir():
        return False
    return (candidate / "font_registry.json").is_file() or any(candidate.glob("*.ttf")) or any(candidate.glob("*.otf"))


def resolve_fonts_dir(fonts_dir: Optional[Union[str, Path]] = None) -> Path:
    """
    Resolve the Arabic studio font vault without hardcoding user-specific paths.

    Resolution order:
      1. Explicit `fonts_dir` argument
      2. `ARABIC_STUDIO_FONTS_DIR` environment variable
      3. `~/.gemini/config/fonts/arabic-studio` (when populated)
      4. Bundled `<repo>/resources/arabic-studio` (auto-discovered from `ecosystem/psychological-metaphor-reels`)
      5. Default `~/.gemini/config/fonts/arabic-studio`
    """
    if fonts_dir is not None and str(fonts_dir).strip():
        return Path(fonts_dir).expanduser().resolve()
    env_dir = os.environ.get("ARABIC_STUDIO_FONTS_DIR", "").strip()
    if env_dir:
        return Path(env_dir).expanduser().resolve()
    home_vault = (Path.home() / ".gemini" / "config" / "fonts" / "arabic-studio").resolve()
    if _has_font_assets(home_vault):
        return home_vault
    for ancestor in SKILL_ROOT.parents:
        repo_vault = (ancestor / "resources" / "arabic-studio").resolve()
        if _has_font_assets(repo_vault):
            return repo_vault
    return home_vault


def load_catalog(catalog_path: Optional[Path] = None) -> Dict[str, Any]:
    """Load the canonical 9-domain JSON catalog."""
    path = catalog_path or CATALOG_PATH
    return json.loads(path.read_text(encoding="utf-8"))


_CATALOG_DATA: Dict[str, Any] = load_catalog()
SAFE_ZONE_SPEC: Dict[str, Any] = _CATALOG_DATA["safe_zone_spec"]
DOMAINS: Dict[str, Dict[str, Any]] = {d["id"]: d for d in _CATALOG_DATA["domains"]}
DOMAIN_IDS: Tuple[str, ...] = tuple(DOMAINS.keys())


def get_domain(domain_id: str) -> Dict[str, Any]:
    """Return a deep-copied domain specification by ID."""
    key = str(domain_id or "").strip().lower()
    if key not in DOMAINS:
        raise KeyError(f"Unknown domain {domain_id!r}. Valid domains: {', '.join(DOMAIN_IDS)}")
    return json.loads(json.dumps(DOMAINS[key], ensure_ascii=False))


def parse_sfnt_metadata(font_path: Path) -> Dict[str, Any]:
    """Pure-Python SFNT table parser checking `fvar` absence and extracting `name` IDs."""
    data = font_path.read_bytes()
    if len(data) < 12:
        raise ValueError(f"Invalid font file (too small): {font_path.name}")
    _, num_tables = struct.unpack(">IH", data[:6])
    tables: Dict[str, Tuple[int, int]] = {}
    for idx in range(num_tables):
        off = 12 + idx * 16
        if off + 16 > len(data):
            break
        tag = data[off : off + 4].decode("latin1", errors="replace")
        _, t_off, t_len = struct.unpack(">III", data[off + 4 : off + 16])
        tables[tag] = (t_off, t_len)

    names: Dict[int, str] = {}
    if "name" in tables:
        n_off, _ = tables["name"]
        if n_off + 6 <= len(data):
            _, count, str_off = struct.unpack(">HHH", data[n_off : n_off + 6])
            base = n_off + str_off
            for i in range(count):
                rec = n_off + 6 + i * 12
                if rec + 12 > len(data):
                    break
                pid, _, _, nid, length, offset = struct.unpack(">HHHHHH", data[rec : rec + 12])
                if nid in (1, 2, 4, 6, 16, 17):
                    s_start = base + offset
                    raw = data[s_start : s_start + length]
                    try:
                        val = raw.decode("utf-16-be") if pid in (0, 3) else raw.decode("latin1", errors="replace")
                    except UnicodeDecodeError:
                        val = raw.decode("latin1", errors="replace")
                    if pid == 3 or nid not in names:
                        names[nid] = val.strip("\x00")

    return {
        "file": font_path.name,
        "has_fvar": "fvar" in tables,
        "is_static": "fvar" not in tables,
        "tables": sorted(tables.keys()),
        "family_name_1": names.get(1, ""),
        "subfamily_name_2": names.get(2, ""),
        "full_name_4": names.get(4, ""),
        "postscript_name_6": names.get(6, ""),
        "typographic_family_16": names.get(16, ""),
        "typographic_subfamily_17": names.get(17, ""),
    }


def _sfnt_to_ass_style(sfnt: Dict[str, Any], fallback_family: str = "") -> Tuple[str, str, int]:
    fam1 = sfnt.get("family_name_1") or fallback_family
    full4 = sfnt.get("full_name_4") or fam1
    sub2 = (sfnt.get("subfamily_name_2") or "").strip().lower()
    css_fam = sfnt.get("typographic_family_16") or fam1
    if sub2 in ("bold", "gras", "عريض", "عريض مائل"):
        return css_fam, fam1, -1
    if sub2 in ("regular", "normal", "slanted", "italic", "عادي", "مائل"):
        return css_fam, fam1, 0
    return css_fam, full4, 0


def load_font_registry(fonts_dir: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
    """Load `font_registry.json` (`v3.0.0` / `v2.0.0`) and enrich gracefully with live SFNT disk scans."""
    vdir = resolve_fonts_dir(fonts_dir)
    reg_path = vdir / "font_registry.json"
    registry: Dict[str, Any] = {"version": "unknown", "fonts": []}
    if reg_path.exists():
        registry = json.loads(reg_path.read_text(encoding="utf-8"))

    by_reg_slug = {f.get("slug"): f for f in registry.get("fonts", []) if f.get("slug")}
    disk_fonts: List[Dict[str, Any]] = []
    if vdir.exists():
        for p in sorted(list(vdir.glob("*.ttf")) + list(vdir.glob("*.otf")), key=lambda x: x.name.lower()):
            sfnt = parse_sfnt_metadata(p)
            reg_entry = dict(by_reg_slug.get(p.name, {}))
            reg_entry.setdefault("slug", p.name)
            reg_entry.setdefault("family", sfnt["typographic_family_16"] or sfnt["family_name_1"])
            reg_entry.setdefault("css_family", sfnt["typographic_family_16"] or sfnt["family_name_1"])
            reg_entry["sfnt"] = sfnt
            reg_entry["disk_path"] = str(p)
            disk_fonts.append(reg_entry)

    disk_by_slug = {f["slug"]: f for f in disk_fonts}
    fallback_map: Dict[str, str] = {k: v["open_fallback_slug"] for k, v in OPEN_FALLBACK_SPECS.items()}
    for slug, entry in by_reg_slug.items():
        fb = str(entry.get("open_fallback_slug") or "").strip()
        if fb:
            fallback_map[slug] = fb

    return {
        "fonts_dir": str(vdir),
        "registry_version": registry.get("version", "unknown"),
        "registry_count": len(registry.get("fonts", [])),
        "disk_font_count": len(disk_fonts),
        "fonts": disk_fonts,
        "by_slug": disk_by_slug,
        "registry_by_slug": by_reg_slug,
        "fallback_map": fallback_map,
    }


def resolve_font_asset(
    font_cfg_or_slug: Union[Dict[str, Any], str],
    *,
    registry: Optional[Dict[str, Any]] = None,
    fonts_dir: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """
    Resolve a font slot config or slug to an on-disk static font asset.
    If a local/commercial font binary is missing (e.g. CI with 29 SIL OFL fonts),
    remap `fontfile`, `family`, `ass_fontname`, and `ass_bold` via `open_fallback_slug`.
    """
    reg = registry if registry is not None else load_font_registry(fonts_dir)
    by_slug: Dict[str, Any] = reg.get("by_slug", {})
    reg_by_slug: Dict[str, Any] = reg.get("registry_by_slug", {})
    fallback_map: Dict[str, str] = reg.get("fallback_map", {})

    if isinstance(font_cfg_or_slug, str):
        cfg: Dict[str, Any] = {"fontfile": font_cfg_or_slug}
    else:
        cfg = dict(font_cfg_or_slug)

    orig_slug = str(cfg.get("fontfile") or cfg.get("slug") or "").strip()
    if orig_slug and orig_slug in by_slug:
        disk_entry = by_slug[orig_slug]
        cfg.setdefault("family", disk_entry.get("css_family") or disk_entry.get("family", ""))
        cfg["fontfile"] = orig_slug
        cfg["remapped"] = False
        cfg["original_fontfile"] = orig_slug
        return cfg

    # Determine open fallback slug (from registry JSON first, then built-in table)
    reg_entry = reg_by_slug.get(orig_slug, {})
    fb_slug = str(
        reg_entry.get("open_fallback_slug")
        or fallback_map.get(orig_slug)
        or OPEN_FALLBACK_SPECS.get(orig_slug, {}).get("open_fallback_slug")
        or ""
    ).strip()

    if fb_slug and fb_slug in by_slug:
        fb_disk = by_slug[fb_slug]
        sfnt = fb_disk.get("sfnt", {})
        css_fam, ass_name, bold_flag = _sfnt_to_ass_style(
            sfnt,
            fallback_family=fb_disk.get("css_family") or fb_disk.get("family", ""),
        )
        spec_hint = OPEN_FALLBACK_SPECS.get(orig_slug, {})
        cfg["family"] = css_fam or spec_hint.get("family", cfg.get("family", ""))
        cfg["ass_fontname"] = ass_name or spec_hint.get("ass_fontname", cfg.get("ass_fontname", ""))
        cfg["ass_bold"] = bold_flag if sfnt else spec_hint.get("ass_bold", cfg.get("ass_bold", 0))
        cfg["fontfile"] = fb_slug
        cfg["remapped"] = True
        cfg["original_fontfile"] = orig_slug
        return cfg

    # Even if fonts_dir is empty/unpopulated (pure unit test without disk fonts), honour spec fallback metadata
    if orig_slug in OPEN_FALLBACK_SPECS and not by_slug:
        spec_hint = OPEN_FALLBACK_SPECS[orig_slug]
        cfg["family"] = spec_hint["family"]
        cfg["ass_fontname"] = spec_hint["ass_fontname"]
        cfg["ass_bold"] = spec_hint["ass_bold"]
        cfg["fontfile"] = spec_hint["open_fallback_slug"]
        cfg["remapped"] = True
        cfg["original_fontfile"] = orig_slug
        return cfg

    cfg["remapped"] = False
    cfg["original_fontfile"] = orig_slug
    return cfg


def validate_domain_font_budget(domain_cfg: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Enforce `<= 2` Arabic font families per reel, >=104px burst, >=118px hook, 98-138 BPM."""
    errors: List[str] = []
    fonts = domain_cfg.get("fonts", {})
    arabic_families = list(fonts.get("arabic_families", []))
    used_arabic = {
        fonts.get("hook", {}).get("family"),
        fonts.get("caption", {}).get("family"),
        fonts.get("hud", {}).get("family"),
    } - {None, ""}
    if len(arabic_families) > 2:
        errors.append(f"Domain {domain_cfg.get('id')} declares >2 Arabic families: {arabic_families}")
    if len(used_arabic) > 2:
        errors.append(f"Domain {domain_cfg.get('id')} uses >2 active Arabic families: {sorted(used_arabic)}")
    if used_arabic - set(arabic_families):
        errors.append(f"Active Arabic families {sorted(used_arabic)} mismatch declared {arabic_families}")

    floors = SAFE_ZONE_SPEC["typography_floors"]
    hook_sz = int(fonts.get("hook", {}).get("size_px", 0))
    cap_sz = int(fonts.get("caption", {}).get("size_px", 0))
    hud_sz = int(fonts.get("hud", {}).get("size_px", 0))
    if hook_sz < floors["hook_lead_min_px"]:
        errors.append(f"Hook font size {hook_sz}px < {floors['hook_lead_min_px']}px")
    if cap_sz < floors["burst_context_min_px"]:
        errors.append(f"Caption font size {cap_sz}px < {floors['burst_context_min_px']}px")
    if hud_sz < floors["hud_label_min_px"]:
        errors.append(f"HUD font size {hud_sz}px < {floors['hud_label_min_px']}px")

    bpm = int(domain_cfg.get("music", {}).get("bpm", 0))
    if not 98 <= bpm <= 138:
        errors.append(f"Domain {domain_cfg.get('id')} BPM {bpm} outside energetic 98..138 range")

    return len(errors) == 0, errors


def compute_diacritic_ratio(text: str) -> float:
    """Compute vocalization ratio over Arabic base consonants/letters."""
    chars = list(str(text or ""))
    total = 0
    marked = 0
    for i, ch in enumerate(chars):
        if _AR_BASE_RE.match(ch):
            j = i + 1
            has_h = False
            while j < len(chars) and chars[j] in _HARAKAT_SET:
                has_h = True
                j += 1
            if ch not in _LONG_UNMARKED_VOWELS or has_h:
                total += 1
                if has_h:
                    marked += 1
    return round(marked / max(1, total), 4) if total > 0 else 0.0


def count_arabic_words(text: str) -> int:
    """Count meaningful words in Arabic/bilingual dialogue text."""
    cleaned = re.sub(r"[^\w\s\u0600-\u06FF]", " ", str(text or ""))
    return len([w for w in cleaned.split() if w.strip()])


def check_shot_feasibility(
    spoken_text: str,
    duration_s: float,
    *,
    prop_actions: int = 1,
    visual_prompt: str = "",
    mode: str = "dialogue",
) -> Dict[str, Any]:
    """
    GATE 1B Shot-Feasibility Validator:
    - Dialect/Arabic speech <= 2.0 words/sec
    - >= 5.0s minimum duration floor when 6-9 spoken words are present
    - <= 2 prop/emitter actions per single shot
    - Positive-token emitter guard (flags 'no flames/fire/smoke' negative tokens)
    """
    words = count_arabic_words(spoken_text)
    dur = float(duration_s)
    wps = round(words / dur, 3) if dur > 0 else 999.0
    issues: List[str] = []
    warnings: List[str] = []

    if dur < 3.0 or dur > 15.0:
        issues.append(f"Shot duration {dur:.2f}s must be within Omni 1.2 Flash 3.0s..15.0s range.")
    if mode == "dialogue" and words > 0:
        if wps > 2.0:
            issues.append(f"Speech pace {wps:.2f} words/sec exceeds 2.0 words/sec ceiling ({words} words in {dur:.2f}s).")
        if 6 <= words <= 9 and dur < 5.0:
            issues.append(f"6-9 Arabic words ({words}) require >= 5.0s duration floor (got {dur:.2f}s).")
    if prop_actions > 2:
        issues.append(f"Too many prop/subject actions per shot ({prop_actions} > 2); split into separate beats.")

    if visual_prompt and _NEGATIVE_EMITTER_RE.search(visual_prompt):
        warnings.append(
            "Negative emitter token detected ('no fire/flames/smoke/sparks'). "
            "Use positive tokens only (e.g., 'cool clean empty air, calm matte surface')."
        )

    return {
        "passed": len(issues) == 0,
        "word_count": words,
        "duration_s": dur,
        "words_per_sec": wps,
        "prop_actions": prop_actions,
        "issues": issues,
        "warnings": warnings,
    }


def _omni_shot_credits(duration_s: float, resolution: str = "360p", upscale_720p: bool = False) -> Dict[str, Any]:
    dur = int(round(float(duration_s)))
    if dur < 3 or dur > 15:
        raise ValueError(f"Omni 1.2 Flash duration must be 3..15s, got {duration_s!r}")
    res = str(resolution).lower().strip()
    if res not in ("360p", "720p"):
        raise ValueError(f"Unsupported Omni resolution {resolution!r}; expected '360p' or '720p'.")

    if res == "360p":
        credit_quote = dur if dur <= 10 else 10 + 2 * (dur - 10)
    else:
        credit_quote = dur * 3 if dur <= 10 else 30 + 6 * (dur - 10)

    upscale_credits = 0 if (upscale_720p and dur <= 10) else (2 if upscale_720p else 0)
    return {
        "duration_s": dur,
        "resolution": res,
        "base_credits": credit_quote,
        "upscale_credits": upscale_credits,
        "total_credits": credit_quote + upscale_credits,
        "zero_credit_upscale_eligible": dur <= 10,
    }


def estimate_omni_gate2_credits(
    shots: Sequence[Dict[str, Any]],
    *,
    resolution: str = "360p",
    upscale_720p: bool = False,
) -> Dict[str, Any]:
    """
    GATE 2 Hard Credit Boundary Estimator for Omni 1.2 Flash Track B shots.
    Runs GATE 1B feasibility on each shot and reports exact billable credit total.
    """
    shot_reports: List[Dict[str, Any]] = []
    total_credits = 0
    total_duration_s = 0.0
    all_feasible = True

    for idx, shot in enumerate(shots, start=1):
        dur = float(shot.get("duration_s", 5.0))
        shot_res = str(shot.get("resolution", resolution))
        shot_up = bool(shot.get("upscale_720p", upscale_720p))
        spoken = str(shot.get("spoken_text", ""))
        props = int(shot.get("prop_actions", 1))
        prompt = str(shot.get("visual_prompt", ""))
        mode = str(shot.get("mode", "dialogue"))

        g1b = check_shot_feasibility(
            spoken,
            dur,
            prop_actions=props,
            visual_prompt=prompt,
            mode=mode,
        )
        if not g1b["passed"]:
            all_feasible = False

        cost = _omni_shot_credits(dur, resolution=shot_res, upscale_720p=shot_up)
        total_credits += cost["total_credits"]
        total_duration_s += cost["duration_s"]
        shot_reports.append({
            "shot_index": idx,
            "gate_1b": g1b,
            "credits": cost,
        })

    return {
        "gate": "GATE_2_CREDIT_APPROVAL_REQUIRED",
        "track": "Track_B_Omni_1_2_Flash",
        "requires_explicit_user_approval": True,
        "gate_1b_all_passed": all_feasible,
        "shot_count": len(shot_reports),
        "total_duration_s": round(total_duration_s, 2),
        "total_credits": total_credits,
        "zero_credit_track_a_alternative": (
            "Use Track A (0 credits): procedural motion_layers + local normalized clips + Nano Banana 3 stills."
        ),
        "shots": shot_reports,
    }
