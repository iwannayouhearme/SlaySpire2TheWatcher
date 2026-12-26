#!/usr/bin/env python3
"""
Validate WatcherMod:
- Parses all C# Card/Power/Relic/Potion/Character classes in src/
- Verifies exact model counts (88 cards, 25 powers, 9 relics, 3 potions, 1 character)
- Verifies every model ID has complete zhs & eng localization keys
- Verifies valid JSON syntax & balanced braces in every {Var}
- Verifies every required PNG file exists on disk
- With --check-pck: verifies deployed WatcherMod.pck (Godot 4.5.1 GDPC v3) contains
  all 16 localization JSON files and all compiled .ctex/.import textures.
"""
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
MOD = ROOT / "WatcherMod"
IMG = MOD / "images"
DEPLOY_DIR = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Slay the Spire 2\mods\WatcherMod")

CLASS_RE = re.compile(r"public\s+class\s+(\w+)\s*(?:\([^)]*\))?\s*:\s*([A-Za-z0-9_<> ,]+)")


def slugify(name: str) -> str:
    # Matches STS2 ModelId.SlugifyCategory / upper snake case conversion
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    s = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", s)
    return s.upper()


def collect_models():
    cards, powers, relics, potions, chars = [], [], [], [], []
    for cs in sorted(SRC.rglob("*.cs")):
        text = cs.read_text(encoding="utf-8")
        for m in CLASS_RE.finditer(text):
            cls, bases = m.group(1), m.group(2)
            if "WatcherCard" in bases or "WatcherTokenCard" in bases or "WatcherOptionCard" in bases:
                cards.append(cls)
            elif "WatcherPower" in bases:
                powers.append(cls)
            elif "WatcherRelic" in bases:
                relics.append(cls)
            elif "WatcherPotion" in bases:
                potions.append(cls)
            elif "PlaceholderCharacterModel" in bases:
                chars.append(cls)
    return cards, powers, relics, potions, chars


def check_loc_file(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    errors = []
    for k, v in data.items():
        if not isinstance(v, str):
            errors.append(f"{path.name}: non-string value for {k}")
        if v.count("{") != v.count("}"):
            errors.append(f"{path.name}: unbalanced braces in {k}: {v}")
    return data, errors


def check_pck(pck_path: Path):
    assert pck_path.exists(), f"Missing PCK: {pck_path}"
    with open(pck_path, "rb") as f:
        magic = f.read(4)
        ver, maj, min_, patch = struct.unpack("<4I", f.read(16))
        flags, file_base, dir_base = struct.unpack("<IQQ", f.read(20))
        assert magic == b"GDPC", f"Bad PCK magic: {magic}"
        assert ver == 3, f"Bad PCK version: {ver}"
        assert (maj, min_, patch) == (4, 5, 1), f"Unexpected Godot version: {maj}.{min_}.{patch}"
        f.seek(dir_base)
        count = struct.unpack("<I", f.read(4))[0]
        paths = set()
        for _ in range(count):
            plen = struct.unpack("<I", f.read(4))[0]
            p = f.read(plen).rstrip(b"\x00").decode("utf-8", "replace")
            f.read(36)
            paths.add(p)
    jsons = sorted(p for p in paths if p.endswith(".json"))
    ctex = [p for p in paths if p.endswith(".ctex")]
    imports = [p for p in paths if p.endswith(".import")]
    print(f"PCK OK: {pck_path.stat().st_size:,} bytes | GDPC v{ver} Godot {maj}.{min_}.{patch} | entries={count} | ctex={len(ctex)} | import={len(imports)} | json={len(jsons)}")
    assert len(jsons) == 16, f"Expected 16 localization JSONs in PCK, got {len(jsons)}: {jsons}"
    assert len(ctex) >= 275, f"Expected >=275 .ctex textures in PCK, got {len(ctex)}"


def main():
    cards, powers, relics, potions, chars = collect_models()
    print(f"Models found: cards={len(cards)}, powers={len(powers)}, relics={len(relics)}, potions={len(potions)}, chars={len(chars)}")
    errors = []

    if len(cards) != 88:
        errors.append(f"Expected 88 cards (75+8+5), found {len(cards)}")
    if len(powers) != 25:
        errors.append(f"Expected 25 powers, found {len(powers)}")
    if len(relics) != 9:
        errors.append(f"Expected 9 relics, found {len(relics)}")
    if len(potions) != 3:
        errors.append(f"Expected 3 potions, found {len(potions)}")
    if len(chars) != 1:
        errors.append(f"Expected 1 character, found {len(chars)}")

    for lang in ["zhs", "eng"]:
        base = MOD / "localization" / lang
        for fname in ["characters.json", "cards.json", "powers.json", "relics.json", "potions.json", "static_hover_tips.json", "ancients.json", "events.json"]:
            p = base / fname
            if not p.exists():
                errors.append(f"Missing localization file: {p}")
        cards_loc, e = check_loc_file(base / "cards.json"); errors += e
        powers_loc, e = check_loc_file(base / "powers.json"); errors += e
        relics_loc, e = check_loc_file(base / "relics.json"); errors += e
        potions_loc, e = check_loc_file(base / "potions.json"); errors += e
        chars_loc, e = check_loc_file(base / "characters.json"); errors += e

        for c in cards:
            pid = f"WATCHERMOD-{slugify(c)}"
            for suf in [".title", ".description"]:
                if pid + suf not in cards_loc:
                    errors.append(f"[{lang}] Missing card key: {pid}{suf}")
        for c in ["MEDITATE", "OMNISCIENCE"]:
            if f"WATCHERMOD-{c}.selectionScreenPrompt" not in cards_loc:
                errors.append(f"[{lang}] Missing selectionScreenPrompt for {c}")
        for pw in powers:
            pid = f"WATCHERMOD-{slugify(pw)}"
            for suf in [".title", ".description", ".smartDescription"]:
                if pid + suf not in powers_loc:
                    errors.append(f"[{lang}] Missing power key: {pid}{suf}")
        for r in relics:
            pid = f"WATCHERMOD-{slugify(r)}"
            for suf in [".title", ".description", ".flavor"]:
                if pid + suf not in relics_loc:
                    errors.append(f"[{lang}] Missing relic key: {pid}{suf}")
        for pt in potions:
            pid = f"WATCHERMOD-{slugify(pt)}"
            for suf in [".title", ".description", ".selectionScreenPrompt"]:
                if pid + suf not in potions_loc:
                    errors.append(f"[{lang}] Missing potion key: {pid}{suf}")
        for suf in [".title", ".shortTitle", ".titleObject", ".description", ".unlockText"]:
            if f"WATCHERMOD-WATCHER_CHARACTER{suf}" not in chars_loc:
                errors.append(f"[{lang}] Missing char key: WATCHERMOD-WATCHER_CHARACTER{suf}")

    # Image existence checks
    for c in cards:
        s = slugify(c).lower()
        for p in [IMG / "card_portraits" / f"{s}.png", IMG / "card_portraits" / "big" / f"{s}.png"]:
            if not p.exists():
                errors.append(f"Missing card image: {p}")
    for pw in powers:
        s = slugify(pw).lower()
        for p in [IMG / "powers" / f"{s}.png", IMG / "powers" / "big" / f"{s}.png"]:
            if not p.exists():
                errors.append(f"Missing power image: {p}")
    for r in relics:
        s = slugify(r).lower()
        for p in [IMG / "relics" / f"{s}.png", IMG / "relics" / f"{s}_outline.png", IMG / "relics" / "big" / f"{s}.png"]:
            if not p.exists():
                errors.append(f"Missing relic image: {p}")
    for pt in potions:
        s = slugify(pt).lower()
        for p in [IMG / "potions" / f"{s}.png", IMG / "potions" / "outline" / f"{s}.png"]:
            if not p.exists():
                errors.append(f"Missing potion image: {p}")

    if errors:
        print(f"VALIDATION FAILED ({len(errors)} errors):")
        for e in errors[:50]:
            print("  -", e)
        sys.exit(1)

    print("VALIDATION PASSED: 0 errors across all models, zhs/eng JSONs, and PNG assets!")

    if "--check-pck" in sys.argv:
        for fn in ["WatcherMod.json", "WatcherMod.dll", "WatcherMod.pck", "WatcherMod.pdb"]:
            fp = DEPLOY_DIR / fn
            assert fp.exists() and fp.stat().st_size > 0, f"Missing/empty deployed file: {fp}"
        check_pck(DEPLOY_DIR / "WatcherMod.pck")
        print("DEPLOYMENT VERIFIED:", DEPLOY_DIR)


if __name__ == "__main__":
    main()
