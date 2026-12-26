#!/usr/bin/env python3
"""
Extract authentic Slay the Spire 1 Watcher assets from desktop-1.0.jar
into WatcherMod/images/... for Godot 4.5.1 PCK packing.
"""
import io
import json
import os
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

JAR_PATH = Path(r"C:\Program Files (x86)\Steam\steamapps\common\SlayTheSpire\desktop-1.0.jar")
ROOT = Path(__file__).resolve().parent.parent
MOD_DIR = ROOT / "WatcherMod"
IMG = MOD_DIR / "images"

DIRS = [
    IMG / "charui",
    IMG / "card_portraits" / "big",
    IMG / "powers" / "big",
    IMG / "relics" / "big",
    IMG / "potions" / "outline",
]
for d in DIRS:
    d.mkdir(parents=True, exist_ok=True)


def parse_atlas(text: str):
    """Parse libGDX atlas file into dict[name] -> (page, x, y, w, h, rotate)."""
    regions = {}
    lines = [l.rstrip("\r\n") for l in text.splitlines()]
    i = 0
    page = None
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.endswith(".png") and not line.startswith(" "):
            page = line.strip()
            i += 1
            # skip page headers
            while i < len(lines) and ":" in lines[i] and not lines[i].startswith(" "):
                i += 1
            continue
        if not line.startswith(" ") and ":" not in line:
            name = line.strip()
            i += 1
            meta = {}
            while i < len(lines) and lines[i].startswith(" "):
                k, v = lines[i].strip().split(":", 1)
                meta[k.strip()] = v.strip()
                i += 1
            if "xy" in meta and "size" in meta and page:
                x, y = [int(p.strip()) for p in meta["xy"].split(",")]
                w, h = [int(p.strip()) for p in meta["size"].split(",")]
                rot = meta.get("rotate", "false").lower() == "true"
                regions[name] = (page, x, y, w, h, rot)
            continue
        i += 1
    return regions


def crop_atlas_region(page_img: Image.Image, info):
    _, x, y, w, h, rot = info
    if rot:
        crop = page_img.crop((x, y, x + h, y + w)).rotate(-90, expand=True)
    else:
        crop = page_img.crop((x, y, x + w, y + h))
    return crop


def fit_cover(im: Image.Image, tw: int, th: int) -> Image.Image:
    im = im.convert("RGBA")
    iw, ih = im.size
    scale = max(tw / iw, th / ih)
    nw, nh = int(round(iw * scale)), int(round(ih * scale))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - tw) // 2
    top = (nh - th) // 2
    return im.crop((left, top, left + tw, top + th))


def fit_contain(im: Image.Image, tw: int, th: int, pad: int = 0) -> Image.Image:
    im = im.convert("RGBA")
    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    aw, ah = max(1, tw - pad * 2), max(1, th - pad * 2)
    iw, ih = im.size
    scale = min(aw / iw, ah / ih)
    nw, nh = max(1, int(round(iw * scale))), max(1, int(round(ih * scale)))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(im, ((tw - nw) // 2, (th - nh) // 2), im)
    return canvas


def tint_image(im: Image.Image, rgb) -> Image.Image:
    im = im.convert("RGBA")
    r, g, b, a = im.split()
    lum = im.convert("L")
    tr = lum.point(lambda v: min(255, int(v * rgb[0] / 255)))
    tg = lum.point(lambda v: min(255, int(v * rgb[1] / 255)))
    tb = lum.point(lambda v: min(255, int(v * rgb[2] / 255)))
    return Image.merge("RGBA", (tr, tg, tb, a))


def make_emblem(base_im: Image.Image, border_rgb, glow_rgb, size: int) -> Image.Image:
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    # Circular crop of portrait
    inner = fit_cover(base_im, size - 16, size - 16)
    mask = Image.new("L", (size - 16, size - 16), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((0, 0, size - 17, size - 17), fill=255)
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((2, 2, size - 3, size - 3), fill=(*glow_rgb, 140))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=max(2, size // 32)))
    out.alpha_composite(glow)
    out.paste(inner, (8, 8), mask)
    d = ImageDraw.Draw(out)
    bw = max(3, size // 28)
    d.ellipse((6, 6, size - 7, size - 7), outline=(*border_rgb, 255), width=bw)
    d.ellipse((9, 9, size - 10, size - 10), outline=(255, 245, 210, 180), width=max(1, bw // 2))
    return out


def make_potion(z: zipfile.ZipFile, shape: str, liquid_rgb, hybrid_rgb, spots_rgb=None):
    base = f"images/potion/{shape}"
    body = Image.open(io.BytesIO(z.read(f"{base}/body.png"))).convert("RGBA")
    liquid = Image.open(io.BytesIO(z.read(f"{base}/liquid.png"))).convert("RGBA")
    hybrid = Image.open(io.BytesIO(z.read(f"{base}/hybrid.png"))).convert("RGBA")
    outline = Image.open(io.BytesIO(z.read(f"{base}/outline.png"))).convert("RGBA")
    comp = Image.new("RGBA", body.size, (0, 0, 0, 0))
    comp.alpha_composite(tint_image(liquid, liquid_rgb))
    comp.alpha_composite(tint_image(hybrid, hybrid_rgb))
    if spots_rgb is not None and f"{base}/spots.png" in z.namelist():
        spots = Image.open(io.BytesIO(z.read(f"{base}/spots.png"))).convert("RGBA")
        comp.alpha_composite(tint_image(spots, spots_rgb))
    comp.alpha_composite(body)
    return fit_contain(comp, 128, 128, pad=4), fit_contain(outline, 128, 128, pad=4)


# Map: mod_entry_lowercase (matches ModelId.Entry.RemovePrefix().ToLowerInvariant()) -> jar portrait path
CARD_PORTRAITS = {
    # Basic (4)
    "strike_watcher": "images/1024Portraits/purple/attack/strike.png",
    "defend_watcher": "images/1024Portraits/purple/skill/defend.png",
    "eruption": "images/1024Portraits/purple/attack/eruption.png",
    "vigilance": "images/1024Portraits/purple/skill/vigilance.png",
    # Common (19)
    "bowling_bash": "images/1024Portraits/purple/attack/bowling_bash.png",
    "consecrate": "images/1024Portraits/purple/attack/consecrate.png",
    "crescendo": "images/1024Portraits/purple/skill/crescendo.png",
    "crush_joints": "images/1024Portraits/purple/attack/crush_joints.png",
    "cut_through_fate": "images/1024Portraits/purple/attack/cut_through_fate.png",
    "empty_body": "images/1024Portraits/purple/skill/empty_body.png",
    "empty_fist": "images/1024Portraits/purple/attack/empty_fist.png",
    "evaluate": "images/1024Portraits/purple/skill/evaluate.png",
    "flurry_of_blows": "images/1024Portraits/purple/attack/flurry_of_blows.png",
    "flying_sleeves": "images/1024Portraits/purple/attack/flying_sleeves.png",
    "follow_up": "images/1024Portraits/purple/attack/follow_up.png",
    "halt": "images/1024Portraits/purple/skill/halt.png",
    "just_lucky": "images/1024Portraits/purple/attack/just_lucky.png",
    "pressure_points": "images/1024Portraits/purple/skill/pressure_points.png",
    "prostrate": "images/1024Portraits/purple/skill/prostrate.png",
    "protect": "images/1024Portraits/purple/skill/protect.png",
    "sash_whip": "images/1024Portraits/purple/attack/sash_whip.png",
    "third_eye": "images/1024Portraits/purple/skill/third_eye.png",
    "tranquility": "images/1024Portraits/purple/skill/tranquility.png",
    # Uncommon (35)
    "battle_hymn": "images/1024Portraits/purple/power/battle_hymn.png",
    "carve_reality": "images/1024Portraits/purple/attack/carve_reality.png",
    "collect": "images/1024Portraits/purple/skill/collect.png",
    "conclude": "images/1024Portraits/purple/attack/conclude.png",
    "deceive_reality": "images/1024Portraits/purple/skill/deceive_reality.png",
    "empty_mind": "images/1024Portraits/purple/skill/empty_mind.png",
    "fasting": "images/1024Portraits/purple/power/fasting.png",
    "fear_no_evil": "images/1024Portraits/purple/attack/fear_no_evil.png",
    "foreign_influence": "images/1024Portraits/purple/skill/foreign_influence.png",
    "foresight": "images/1024Portraits/purple/power/foresight.png",
    "indignation": "images/1024Portraits/purple/skill/indignation.png",
    "inner_peace": "images/1024Portraits/purple/skill/inner_peace.png",
    "like_water": "images/1024Portraits/purple/power/like_water.png",
    "meditate": "images/1024Portraits/purple/skill/meditate.png",
    "mental_fortress": "images/1024Portraits/purple/power/mental_fortress.png",
    "nirvana": "images/1024Portraits/purple/power/nirvana.png",
    "perseverance": "images/1024Portraits/purple/skill/perseverance.png",
    "pray": "images/1024Portraits/purple/skill/pray.png",
    "reach_heaven": "images/1024Portraits/purple/attack/reach_heaven.png",
    "rushdown": "images/1024Portraits/purple/power/rushdown.png",
    "sanctity": "images/1024Portraits/purple/skill/sanctity.png",
    "sands_of_time": "images/1024Portraits/purple/attack/sands_of_time.png",
    "signature_move": "images/1024Portraits/purple/attack/signature_move.png",
    "simmering_fury": "images/1024Portraits/purple/skill/simmering_fury.png",
    "study": "images/1024Portraits/purple/power/study.png",
    "swivel": "images/1024Portraits/purple/skill/swivel.png",
    "talk_to_the_hand": "images/1024Portraits/purple/attack/talk_to_the_hand.png",
    "tantrum": "images/1024Portraits/purple/attack/tantrum.png",
    "wallop": "images/1024Portraits/purple/attack/wallop.png",
    "wave_of_the_hand": "images/1024Portraits/purple/skill/wave_of_the_hand.png",
    "weave": "images/1024Portraits/purple/attack/weave.png",
    "wheel_kick": "images/1024Portraits/purple/attack/wheel_kick.png",
    "windmill_strike": "images/1024Portraits/purple/attack/windmill_strike.png",
    "worship": "images/1024Portraits/purple/skill/worship.png",
    "wreath_of_flame": "images/1024Portraits/purple/skill/wreathe_of_flame.png",
    # Rare (17)
    "alpha": "images/1024Portraits/purple/skill/alpha.png",
    "blasphemy": "images/1024Portraits/purple/skill/blasphemy.png",
    "brilliance": "images/1024Portraits/purple/attack/brilliance.png",
    "conjure_blade": "images/1024Portraits/purple/skill/conjure_blade.png",
    "deus_ex_machina": "images/1024Portraits/purple/skill/deus_ex_machina.png",
    "deva_form": "images/1024Portraits/purple/power/deva_form.png",
    "devotion": "images/1024Portraits/purple/power/devotion.png",
    "establishment": "images/1024Portraits/purple/power/establishment.png",
    "judgment": "images/1024Portraits/purple/skill/judgment.png",
    "lesson_learned": "images/1024Portraits/purple/attack/lessons_learned.png",
    "master_reality": "images/1024Portraits/purple/power/master_reality.png",
    "omniscience": "images/1024Portraits/purple/skill/omniscience.png",
    "ragnarok": "images/1024Portraits/purple/attack/ragnarok.png",
    "scrawl": "images/1024Portraits/purple/skill/scrawl.png",
    "spirit_shield": "images/1024Portraits/purple/skill/spirit_shield.png",
    "vault": "images/1024Portraits/purple/skill/vault.png",
    "wish": "images/1024Portraits/purple/skill/wish.png",
    # Tokens (8)
    "miracle": "images/1024Portraits/colorless/skill/miracle.png",
    "smite": "images/1024Portraits/colorless/attack/smite.png",
    "safety": "images/1024Portraits/colorless/skill/safety.png",
    "insight": "images/1024Portraits/colorless/skill/insight.png",
    "through_violence": "images/1024Portraits/colorless/attack/through_violence.png",
    "expunger": "images/1024Portraits/colorless/attack/expunger.png",
    "beta": "images/1024Portraits/colorless/skill/beta.png",
    "omega": "images/1024Portraits/colorless/power/omega.png",
    # Wish & Stance Choice Options (5)
    "become_almighty_option": "images/1024Portraits/colorless/power/become_almighty.png",
    "fame_and_fortune_option": "images/1024Portraits/colorless/skill/fame_and_fortune.png",
    "live_forever_option": "images/1024Portraits/colorless/power/live_forever.png",
    "choose_calm_option": "images/1024Portraits/purple/skill/calm.png",
    "choose_wrath_option": "images/1024Portraits/purple/skill/indignation.png",
}

RELIC_FILES = {
    "pure_water": "clean_water.png",
    "holy_water": "holy_water.png",
    "damaru": "damaru.png",
    "duality": "yang.png",
    "teardrop_locket": "tear_drop_locket.png",
    "cloak_clasp": "clasp.png",
    "golden_eye": "golden_eye.png",
    "violet_lotus": "violet_lotus.png",
    "melange": "melange.png",
}

POWER_ATLAS = {
    "mantra_power": "mantra",
    "mark_power": "pressure_points",
    "mental_fortress_power": "mental_fortress",
    "rushdown_power": "rushdown",
    "like_water_power": "like_water",
    "foresight_power": "wireheading",
    "nirvana_power": "nirvana",
    "battle_hymn_power": "hymn",
    "study_power": "book",
    "devotion_power": "devotion",
    "deva_form_power": "deva2",
    "establishment_power": "establishment",
    "master_reality_power": "master_reality",
    "omega_power": "omega",
    "fasting_energy_down_power": "fasting",
    "collect_miracle_power": "master_smite",
    "simmering_fury_power": "mastery",
    "swivel_free_attack_power": "swivel",
    "talk_to_the_hand_power": "talk_to_hand",
    "wave_of_the_hand_power": "wave_of_the_hand",
    "blasphemer_power": "end_turn_death",
}


def main():
    with zipfile.ZipFile(JAR_PATH) as z:
        # 1. Cards
        for cid, jpath in CARD_PORTRAITS.items():
            im = Image.open(io.BytesIO(z.read(jpath)))
            big = fit_cover(im, 500, 380)
            small = fit_cover(im, 250, 190)
            big.save(IMG / "card_portraits" / "big" / f"{cid}.png")
            small.save(IMG / "card_portraits" / f"{cid}.png")
        # Fallback card.png
        fit_cover(Image.open(io.BytesIO(z.read("images/1024Portraits/colorless/skill/miracle.png"))), 500, 380).save(IMG / "card_portraits" / "big" / "card.png")
        fit_cover(Image.open(io.BytesIO(z.read("images/1024Portraits/colorless/skill/miracle.png"))), 250, 190).save(IMG / "card_portraits" / "card.png")
        print(f"Extracted {len(CARD_PORTRAITS)} card portraits (+ fallbacks)")

        # 2. Relics
        for rid, fname in RELIC_FILES.items():
            small = Image.open(io.BytesIO(z.read(f"images/relics/{fname}")))
            outline = Image.open(io.BytesIO(z.read(f"images/relics/outline/{fname}")))
            big = Image.open(io.BytesIO(z.read(f"images/largeRelics/{fname}")))
            fit_contain(small, 128, 128, pad=4).save(IMG / "relics" / f"{rid}.png")
            fit_contain(outline, 128, 128, pad=4).save(IMG / "relics" / f"{rid}_outline.png")
            fit_contain(big, 256, 256, pad=8).save(IMG / "relics" / "big" / f"{rid}.png")
        # Fallbacks
        fit_contain(Image.open(io.BytesIO(z.read("images/relics/clean_water.png"))), 128, 128, pad=4).save(IMG / "relics" / "relic.png")
        fit_contain(Image.open(io.BytesIO(z.read("images/relics/outline/clean_water.png"))), 128, 128, pad=4).save(IMG / "relics" / "relic_outline.png")
        fit_contain(Image.open(io.BytesIO(z.read("images/largeRelics/clean_water.png"))), 256, 256, pad=8).save(IMG / "relics" / "big" / "relic.png")
        print(f"Extracted {len(RELIC_FILES)} relics (+ outlines & big)")

        # 3. Powers from powers.atlas
        atlas_text = z.read("powers/powers.atlas").decode("utf-8", "replace")
        regions = parse_atlas(atlas_text)
        pages = {}
        for page_name in set(r[0] for r in regions.values()):
            pages[page_name] = Image.open(io.BytesIO(z.read(f"powers/{page_name}"))).convert("RGBA")

        for pid, rname in POWER_ATLAS.items():
            key128 = f"128/{rname}"
            key48 = f"48/{rname}"
            if key128 in regions:
                big_crop = crop_atlas_region(pages[regions[key128][0]], regions[key128])
                fit_contain(big_crop, 256, 256, pad=8).save(IMG / "powers" / "big" / f"{pid}.png")
                if key48 in regions:
                    sm_crop = crop_atlas_region(pages[regions[key48][0]], regions[key48])
                    fit_contain(sm_crop, 64, 64, pad=2).save(IMG / "powers" / f"{pid}.png")
                else:
                    fit_contain(big_crop, 64, 64, pad=2).save(IMG / "powers" / f"{pid}.png")
            else:
                raise RuntimeError(f"Missing atlas region: {key128}")

        # Stance & Vault emblem powers derived from authentic StS1 portraits
        calm_src = Image.open(io.BytesIO(z.read("images/1024Portraits/purple/skill/calm.png")))
        wrath_src = Image.open(io.BytesIO(z.read("images/1024Portraits/purple/attack/eruption.png")))
        div_src = Image.open(io.BytesIO(z.read("images/1024Portraits/purple/power/devotion.png")))
        vault_src = Image.open(io.BytesIO(z.read("images/1024Portraits/purple/skill/vault.png")))
        for pid, src, border, glow in [
            ("calm_stance_power", calm_src, (90, 200, 255), (60, 150, 255)),
            ("wrath_stance_power", wrath_src, (255, 95, 95), (255, 50, 60)),
            ("divinity_stance_power", div_src, (255, 215, 90), (220, 140, 255)),
            ("vault_extra_turn_power", vault_src, (215, 165, 255), (155, 85, 255)),
        ]:
            make_emblem(src, border, glow, 256).save(IMG / "powers" / "big" / f"{pid}.png")
            make_emblem(src, border, glow, 64).save(IMG / "powers" / f"{pid}.png")

        # Power fallback
        mantra_big = crop_atlas_region(pages[regions["128/mantra"][0]], regions["128/mantra"])
        fit_contain(mantra_big, 256, 256, pad=8).save(IMG / "powers" / "big" / "power.png")
        fit_contain(mantra_big, 64, 64, pad=2).save(IMG / "powers" / "power.png")
        print(f"Extracted {len(POWER_ATLAS) + 4} power icons (+ fallbacks)")

        # 4. Potions (composited from authentic StS1 potion layers)
        potion_specs = {
            "bottled_miracle": ("jar", (255, 230, 120), (255, 250, 200), (255, 255, 255)),
            "stance_potion": ("sphere", (165, 95, 240), (90, 210, 255), (255, 100, 120)),
            "ambrosia": ("fairy", (255, 210, 70), (220, 110, 255), (255, 250, 190)),
        }
        for pid, (shape, liq, hyb, sp) in potion_specs.items():
            img, out = make_potion(z, shape, liq, hyb, sp)
            img.save(IMG / "potions" / f"{pid}.png")
            out.save(IMG / "potions" / "outline" / f"{pid}.png")
        # Fallback
        pimg, pout = make_potion(z, "bottle", (175, 90, 235), (240, 200, 255), None)
        pimg.save(IMG / "potions" / "potion.png")
        pout.save(IMG / "potions" / "outline" / "potion.png")
        print(f"Composited {len(potion_specs)} potion sprites (+ fallbacks)")

        # 5. Character UI & Energy icons (use authentic watcherPortrait.jpg — NOT legacy stick-figure watcherButton.png)
        portrait = Image.open(io.BytesIO(z.read("images/ui/charSelect/watcherPortrait.jpg"))).convert("RGBA")
        # Full-screen character select background (1920x1080)
        fit_cover(portrait, 1920, 1080).save(IMG / "charui" / "char_select_bg_watcher.png")
        # Centered face/hair/blindfold square crop (560x560) matching Ironclad/Silent button framing
        face_crop = portrait.crop((720, 160, 1280, 720))
        face_crop.resize((256, 256), Image.Resampling.LANCZOS).save(IMG / "charui" / "char_select_watcher.png")
        locked = ImageEnhance.Color(face_crop).enhance(0.12)
        locked = ImageEnhance.Brightness(locked).enhance(0.45)
        locked.resize((256, 256), Image.Resampling.LANCZOS).save(IMG / "charui" / "char_select_watcher_locked.png")
        face_crop.resize((64, 64), Image.Resampling.LANCZOS).save(IMG / "charui" / "character_icon_watcher.png")
        face_crop.resize((64, 64), Image.Resampling.LANCZOS).save(IMG / "charui" / "map_marker_watcher.png")
        face_crop.resize((256, 256), Image.Resampling.LANCZOS).save(MOD_DIR / "mod_image.png")

        # Render authentic StS1 Spine 3.4.02 idle combat sprite
        from render_watcher_spine import render_watcher_idle
        render_watcher_idle(IMG / "charui" / "watcher_combat.png")

        # Purple energy orb composited from StS1 topPanel/purple layers + 5 individual rotating layers
        orb = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        layer_map = [
            ("l4.png", "energy_layer_1.png"),
            ("l3.png", "energy_layer_2.png"),
            ("l2.png", "energy_layer_3.png"),
            ("l1.png", "energy_layer_4.png"),
            ("border.png", "energy_layer_5.png"),
        ]
        for jar_name, out_name in layer_map:
            li = Image.open(io.BytesIO(z.read(f"images/ui/topPanel/purple/{jar_name}"))).convert("RGBA")
            fitted = fit_contain(li, 128, 128, pad=0)
            fitted.save(IMG / "charui" / out_name)
            orb.alpha_composite(fitted)
        orb.save(IMG / "charui" / "big_energy.png")
        fit_contain(orb, 32, 32, pad=0).save(IMG / "charui" / "text_energy.png")

        # Cross-platform white-alpha VFX sprites for Calm / Wrath / Divinity stance animations
        import numpy as np
        # 1. stance_aura_glow.png (256x256 soft radial glow + sacred ring)
        gy, gx = np.ogrid[:256, :256]
        r = np.sqrt((gx - 127.5) ** 2 + (gy - 127.5) ** 2) / 127.5
        glow = np.clip(1.0 - r, 0.0, 1.0) ** 2.1 * 0.80
        ring = np.exp(-((r - 0.72) / 0.055) ** 2) * 0.65
        alpha = np.clip(glow + ring, 0.0, 1.0)
        aura = np.ones((256, 256, 4), dtype=np.uint8) * 255
        aura[:, :, 3] = (alpha * 255).astype(np.uint8)
        Image.fromarray(aura, "RGBA").save(IMG / "charui" / "stance_aura_glow.png")

        # 2. stance_particle_soft.png (32x32 soft glowing mote)
        sy, sx = np.ogrid[:32, :32]
        sr = np.sqrt((sx - 15.5) ** 2 + (sy - 15.5) ** 2) / 15.5
        sa = np.clip(1.0 - sr, 0.0, 1.0) ** 1.8
        soft = np.ones((32, 32, 4), dtype=np.uint8) * 255
        soft[:, :, 3] = (sa * 255).astype(np.uint8)
        Image.fromarray(soft, "RGBA").save(IMG / "charui" / "stance_particle_soft.png")

        # 3. stance_particle_flame.png (32x48 tapered rising flame wisp)
        fy, fx = np.ogrid[:48, :32]
        nx = (fx - 15.5) / 12.0
        ny = (fy - 30.0) / 22.0
        taper = np.where(ny < 0, 1.0 + ny * 0.62, 1.0)
        fr = np.sqrt((nx / np.maximum(0.18, taper)) ** 2 + (ny * 0.92) ** 2)
        fa = np.clip(1.0 - fr, 0.0, 1.0) ** 1.65
        flame = np.ones((48, 32, 4), dtype=np.uint8) * 255
        flame[:, :, 3] = (fa * 255).astype(np.uint8)
        Image.fromarray(flame, "RGBA").save(IMG / "charui" / "stance_particle_flame.png")
        print("Extracted charui, 5-layer energy orb, stance VFX sprites, and mod_image.png")


if __name__ == "__main__":
    main()
