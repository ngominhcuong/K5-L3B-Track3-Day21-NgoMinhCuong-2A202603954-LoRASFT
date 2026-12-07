#!/usr/bin/env python3
"""Download and clean `suneeldk/text-json` (Apache-2.0) into Lab 21 free-track JSONL format.

Usage:
    python tools/prepare_text_json.py
    python steps/1_mask_audit.py --data data/custom/text_json.jsonl --split 0.15 --scorer json
"""
from __future__ import annotations

import hashlib
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = "https://huggingface.co/datasets/suneeldk/text-json/resolve/main/dataset.jsonl"
OUT = ROOT / "data" / "custom" / "text_json.jsonl"

SYSTEM = (
    "Extract information from the input text into a single valid JSON object "
    "strictly following the given schema. Use null for missing fields. "
    "Output JSON only, no explanation."
)
PATTERN = re.compile(r"^### Input:\s*(.*?)\n### Schema:\s*(.*?)\n### Output:\s*(.*)$", re.S)


def main() -> None:
    print(f"Downloading {URL} ...")
    raw = urllib.request.urlopen(URL, timeout=60).read()

    fixed_utf8 = 0
    bad_parse = 0
    bad_json = 0
    dups = 0
    seen: set[tuple[str, str]] = set()
    schemas: set[str] = set()
    rows: list[dict] = []

    for raw_line in raw.splitlines():
        if not raw_line.strip():
            continue
        try:
            line = raw_line.decode("utf-8")
        except UnicodeDecodeError:
            fixed_utf8 += 1
            line = raw_line.decode("cp1252", errors="replace")

        try:
            text = json.loads(line)["text"]
        except Exception:
            bad_parse += 1
            continue

        m = PATTERN.match(text.strip())
        if not m:
            bad_parse += 1
            continue

        inp, sch, out = (g.strip() for g in m.groups())
        try:
            out_obj = json.loads(out)
            sch_obj = json.loads(sch)
        except Exception:
            bad_json += 1
            continue

        sch_canon = json.dumps(sch_obj, ensure_ascii=False, sort_keys=True)
        out_canon = json.dumps(out_obj, ensure_ascii=False)
        key = (inp, sch_canon)
        if key in seen:
            dups += 1
            continue
        seen.add(key)
        schemas.add(sch_canon)

        group = "schema-" + hashlib.sha1(sch_canon.encode("utf-8")).hexdigest()[:8]
        rows.append(
            {
                "id": f"tj-{len(rows) + 1:04d}",
                "group": group,
                "system": SYSTEM,
                "prompt": f"### Input: {inp}\n### Schema: {sch}",
                "completion": out_canon,
            }
        )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(
        f"Wrote {len(rows)} rows → {OUT.relative_to(ROOT)}\n"
        f"  unique_schemas = {len(schemas)}\n"
        f"  fixed_utf8     = {fixed_utf8}\n"
        f"  duplicates     = {dups}\n"
        f"  bad_parse      = {bad_parse}\n"
        f"  bad_json       = {bad_json}"
    )


if __name__ == "__main__":
    main()
