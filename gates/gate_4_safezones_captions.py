#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gate 4: Platform Safe-Zones & Arabic Typography / Caption Audit (CineFlow v21.0.1).
Validates:
1. Zero Arabic text baked into diffusion prompts (must route to Remotion/Manim/NLE).
2. Tightened safe-zone coordinate boundaries protecting TikTok/Reels right-rail UI:
   - 9:16 (1080x1920): X[90..930], Y[240..1500]
   - 16:9 (1920x1080): X[160..1760], Y[90..940]
3. AR_LIBASS_DOUBLE_RESHAPE_GUARD: rejects pre-reshaped Arabic Presentation Forms
   (`\\uFB50-\\uFDFF`, `\\uFE70-\\uFEFF`) inside programmatic captions/overlays so HarfBuzz/libass
   never double-shapes or disconnects Arabic words.
4. Readability pacing (words per second / max words per overlay card).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ARABIC_CHAR_RE = re.compile(r"[\u0600-\u06FF]")
AR_PRESENTATION_FORMS_RE = re.compile(r"[\uFB50-\uFDFF\uFE70-\uFEFF]")
FORBIDDEN_PROMPT_TEXT_RE = re.compile(
    r"\b(with text saying|arabic title|subtitle|caption reading|written on screen)\b",
    re.IGNORECASE,
)

SAFE_ZONES: Dict[str, Dict[str, int]] = {
    "9:16": {"width": 1080, "height": 1920, "x_min": 90, "x_max": 930, "y_min": 240, "y_max": 1500},
    "16:9": {"width": 1920, "height": 1080, "x_min": 160, "x_max": 1760, "y_min": 90, "y_max": 940},
}

MAX_WORDS_PER_CARD = 10
MAX_WORDS_PER_SEC = 3.8


def run_gate_4(edl_path: Path, enforce_safe_zones: bool = True) -> Dict[str, Any]:
    """Audits every shot in a v21.0.1 EDL for zero baked text, safe zones, and clean Arabic Unicode."""
    edl = json.loads(edl_path.read_text(encoding="utf-8"))
    meta = edl.get("project_meta", {})
    aspect_ratio = str(meta.get("aspect_ratio", "9:16"))
    shots = edl.get("shots", [])

    errors: List[str] = []
    warnings: List[str] = []

    zone = SAFE_ZONES.get(aspect_ratio)

    for shot in shots:
        shot_id = str(shot.get("shot_id", "UNKNOWN"))
        duration = float(shot.get("duration_sec", 2.0))
        clean_prompt = str(shot.get("keyframe_clean_prompt", ""))

        if ARABIC_CHAR_RE.search(clean_prompt) or FORBIDDEN_PROMPT_TEXT_RE.search(clean_prompt):
            errors.append(
                f"[{shot_id}] حقل keyframe_clean_prompt يحتوي على حروف عربية أو أمر كتابة نص داخل الصورة المولدة؛ "
                "انقل النص إلى programmatic_overlay."
            )

        overlay = shot.get("programmatic_overlay") or {}
        ar_text = overlay.get("arabic_text")

        if isinstance(ar_text, str) and ar_text.strip():
            if AR_PRESENTATION_FORMS_RE.search(ar_text):
                errors.append(
                    f"[{shot_id}] AR_LIBASS_DOUBLE_RESHAPE_GUARD: النص العربي يحتوي على أشكال عرض مسبقة "
                    "(Arabic Presentation Forms U+FB50..U+FEFF)؛ استخدم نصاً عربياً منطقياً خاماً لمنع تكسر الحروف في HarfBuzz/libass."
                )

            words = [w for w in ar_text.strip().split() if w]
            word_count = len(words)

            if word_count > MAX_WORDS_PER_CARD:
                warnings.append(
                    f"[{shot_id}] النص العربي يحتوي على {word_count} كلمة في بطاقة واحدة "
                    f"(الموصى به أقل من أو يساوي {MAX_WORDS_PER_CARD} كلمات لسهولة القراءة الفورية)."
                )

            wps = word_count / max(duration, 0.5)
            if wps > MAX_WORDS_PER_SEC:
                warnings.append(
                    f"[{shot_id}] سرعة ظهور النص ({wps:.1f} كلمة/ثانية) سريعة مقارنة بمدة اللقطة ({duration}s)."
                )

            if enforce_safe_zones and not overlay.get("safe_zone_verified", False):
                errors.append(
                    f"[{shot_id}] يحتوي على نص عربي دون تأكيد التزام هوامش الأمان (safe_zone_verified=false)."
                )

            bbox = overlay.get("bbox")
            if enforce_safe_zones and zone is not None and isinstance(bbox, dict):
                x1 = int(bbox.get("x1", zone["x_min"]))
                y1 = int(bbox.get("y1", zone["y_min"]))
                x2 = int(bbox.get("x2", zone["x_max"]))
                y2 = int(bbox.get("y2", zone["y_max"]))
                if (
                    x1 < zone["x_min"]
                    or x2 > zone["x_max"]
                    or y1 < zone["y_min"]
                    or y2 > zone["y_max"]
                ):
                    errors.append(
                        f"[{shot_id}] إحداثيات النص ({x1},{y1})-({x2},{y2}) تتجاوز هامش الأمان لمنصة "
                        f"{aspect_ratio}: X[{zone['x_min']}..{zone['x_max']}], "
                        f"Y[{zone['y_min']}..{zone['y_max']}]."
                    )

    return {
        "gate": "gate_4_safezones_captions",
        "aspect_ratio": aspect_ratio,
        "enforce_safe_zones": enforce_safe_zones,
        "safe_zone_bounds": zone,
        "passed": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
    }


def main() -> None:
    """CLI entry point for Gate 4 safe-zone and Arabic typography compliance."""
    parser = argparse.ArgumentParser(description="Gate 4: Safe-Zones & Arabic Typography Audit")
    parser.add_argument("--edl", required=True, type=Path, help="Path to 02_shotlist_edl.json")
    parser.add_argument("--no-safe-zones", action="store_true", help="Disable strict safe-zone flag check")
    parser.add_argument("--report", type=Path, help="Optional JSON report path")
    args = parser.parse_args()

    result = run_gate_4(args.edl, enforce_safe_zones=not args.no_safe_zones)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
