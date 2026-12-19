#!/usr/bin/env python3
"""Static validation for the Pokémon Native Hub multi-engine manifest.

This checks metadata consistency only. It does not build or package native engines.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

MANIFEST = Path(__file__).with_name("hub_engines.json")
REQUIRED_FAMILIES = {"galar", "arceus", "paldea", "lumiose"}
TITLE_ID = re.compile(r"^[0-9A-Fa-f]{16}$")


def fail(message: str) -> None:
    print(f"[RED] {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> int:
    try:
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"cannot read manifest: {exc}")

    if data.get("schema_version") != 1:
        fail("unsupported or missing schema_version")
    if data.get("architecture") != "one-apk-multiple-native-engines":
        fail("unexpected architecture identifier")
    if data.get("process_isolation") is not True:
        fail("process_isolation must be true")

    engines = data.get("engines")
    if not isinstance(engines, list):
        fail("engines must be a list")

    ids = [e.get("id") for e in engines if isinstance(e, dict)]
    if set(ids) != REQUIRED_FAMILIES or len(ids) != len(REQUIRED_FAMILIES):
        fail(f"expected exactly these four engine families: {sorted(REQUIRED_FAMILIES)}")

    for field in ("repository", "ref", "library", "activity", "process", "title_ids"):
        for engine in engines:
            if not engine.get(field):
                fail(f"{engine.get('id', '<unknown>')}: missing {field}")

    for field in ("library", "activity", "process"):
        values = [e[field] for e in engines]
        if len(values) != len(set(values)):
            fail(f"duplicate {field} values")

    all_titles: list[str] = []
    for engine in engines:
        if not re.fullmatch(r"lib[a-z0-9_]+\\.so", engine["library"]):
            fail(f"{engine['id']}: invalid library filename")
        if not engine["process"].startswith(":"):
            fail(f"{engine['id']}: process must be private (start with ':')")
        titles = engine["title_ids"]
        if not isinstance(titles, list) or not titles:
            fail(f"{engine['id']}: title_ids must be a non-empty list")
        for title in titles:
            if not isinstance(title, str) or not TITLE_ID.fullmatch(title):
                fail(f"{engine['id']}: invalid Title ID {title!r}")
            all_titles.append(title.upper())

    if len(all_titles) != len(set(all_titles)):
        fail("a Title ID is assigned to more than one engine")

    print(f"[GREEN] manifest valid: {len(engines)} engines, {len(all_titles)} Title IDs")
    print("[NOTE] static metadata check only; no source builds or APK packaging performed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
