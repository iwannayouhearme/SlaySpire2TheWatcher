#!/usr/bin/env python3
"""
Render Slay the Spire 1 Watcher's Spine 3.4.02 setup-pose idle sprite
directly from desktop-1.0.jar into a crisp transparent RGBA PNG.
"""
import io
import json
import math
import zipfile
from pathlib import Path
import numpy as np
from PIL import Image

JAR_PATH = Path(r"C:\Program Files (x86)\Steam\steamapps\common\SlayTheSpire\desktop-1.0.jar")


def parse_atlas(text: str):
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
                ox, oy = [int(p.strip()) for p in meta.get("offset", "0, 0").split(",")]
                ow, oh = [int(p.strip()) for p in meta.get("orig", f"{w}, {h}").split(",")]
                rot = meta.get("rotate", "false").lower() == "true"
                regions[name] = (page, x, y, w, h, ox, oy, ow, oh, rot)
            continue
        i += 1
    return regions


def compute_world_bones(bones_list):
    """Compute Spine 3.4 setup-pose 2D affine transforms (a, b, c, d, wx, wy)."""
    world = {}
    for b in bones_list:
        name = b["name"]
        parent = b.get("parent")
        x = b.get("x", 0.0)
        y = b.get("y", 0.0)
        rot = b.get("rotation", 0.0)
        sx = b.get("scaleX", 1.0)
        sy = b.get("scaleY", 1.0)
        shx = b.get("shearX", 0.0)
        shy = b.get("shearY", 0.0)
        rad_x = math.radians(rot + shx)
        rad_y = math.radians(rot + 90.0 + shy)
        la = math.cos(rad_x) * sx
        lb = math.cos(rad_y) * sy
        lc = math.sin(rad_x) * sx
        ld = math.sin(rad_y) * sy
        if parent is None:
            world[name] = (la, lb, lc, ld, x, y)
        else:
            pa, pb, pc, pd, px, py = world[parent]
            wx = pa * x + pb * y + px
            wy = pc * x + pd * y + py
            a = pa * la + pb * lc
            b_ = pa * lb + pb * ld
            c = pc * la + pd * lc
            d = pc * lb + pd * ld
            world[name] = (a, b_, c, d, wx, wy)
    return world


def apply_bone(bm, x, y):
    a, b, c, d, wx, wy = bm
    return a * x + b * y + wx, c * x + d * y + wy


def rasterize_triangle(canvas, tex, p0, p1, p2, uv0, uv1, uv2):
    """Alpha-composite a single textured triangle (premultiplied or straight RGBA) via barycentric mapping."""
    h, w, _ = canvas.shape
    th, tw, _ = tex.shape

    min_x = max(0, int(math.floor(min(p0[0], p1[0], p2[0]))))
    max_x = min(w - 1, int(math.ceil(max(p0[0], p1[0], p2[0]))))
    min_y = max(0, int(math.floor(min(p0[1], p1[1], p2[1]))))
    max_y = min(h - 1, int(math.ceil(max(p0[1], p1[1], p2[1]))))
    if min_x > max_x or min_y > max_y:
        return

    denom = (p1[1] - p2[1]) * (p0[0] - p2[0]) + (p2[0] - p1[0]) * (p0[1] - p2[1])
    if abs(denom) < 1e-6:
        return

    xs = np.arange(min_x, max_x + 1, dtype=np.float32) + 0.5
    ys = np.arange(min_y, max_y + 1, dtype=np.float32) + 0.5
    gx, gy = np.meshgrid(xs, ys)

    w0 = ((p1[1] - p2[1]) * (gx - p2[0]) + (p2[0] - p1[0]) * (gy - p2[1])) / denom
    w1 = ((p2[1] - p0[1]) * (gx - p2[0]) + (p0[0] - p2[0]) * (gy - p2[1])) / denom
    w2 = 1.0 - w0 - w1

    eps = -1e-4
    mask = (w0 >= eps) & (w1 >= eps) & (w2 >= eps)
    if not np.any(mask):
        return

    u = w0[mask] * uv0[0] + w1[mask] * uv1[0] + w2[mask] * uv2[0]
    v = w0[mask] * uv0[1] + w1[mask] * uv1[1] + w2[mask] * uv2[1]

    # Bilinear sample from texture
    tx = np.clip(u * tw - 0.5, 0.0, tw - 1.001)
    ty = np.clip(v * th - 0.5, 0.0, th - 1.001)
    x0 = tx.astype(np.int32)
    y0 = ty.astype(np.int32)
    fx = (tx - x0)[:, None]
    fy = (ty - y0)[:, None]

    c00 = tex[y0, x0]
    c10 = tex[y0, x0 + 1]
    c01 = tex[y0 + 1, x0]
    c11 = tex[y0 + 1, x0 + 1]
    src = (c00 * (1 - fx) + c10 * fx) * (1 - fy) + (c01 * (1 - fx) + c11 * fx) * fy

    src_a = src[:, 3:4]
    valid = src_a[:, 0] > 1e-4
    if not np.any(valid):
        return

    dst_region = canvas[min_y:max_y + 1, min_x:max_x + 1]
    dst = dst_region[mask]
    dst_a = dst[:, 3:4]

    out_a = src_a + dst_a * (1.0 - src_a)
    safe_a = np.where(out_a > 1e-5, out_a, 1.0)
    out_rgb = (src[:, :3] * src_a + dst[:, :3] * dst_a * (1.0 - src_a)) / safe_a
    out = np.concatenate([out_rgb, out_a], axis=1)

    dst_region[mask] = np.where(valid[:, None], out, dst)


def render_watcher_idle(out_path: Path):
    with zipfile.ZipFile(JAR_PATH) as z:
        skel = json.loads(z.read("images/characters/watcher/idle/skeleton.json").decode("utf-8"))
        atlas = parse_atlas(z.read("images/characters/watcher/idle/skeleton.atlas").decode("utf-8"))
        pages = {}
        for r in atlas.values():
            pn = r[0]
            if pn not in pages:
                pages[pn] = np.asarray(Image.open(io.BytesIO(z.read(f"images/characters/watcher/idle/{pn}"))).convert("RGBA"), dtype=np.float32) / 255.0

    bones_list = skel["bones"]
    world = compute_world_bones(bones_list)
    skin = skel["skins"]["default"]

    # Collect all draw triangles in Spine world coordinates (y-up)
    tris = []
    for slot in skel["slots"]:
        sn = slot["name"]
        att_name = slot.get("attachment")
        if not att_name or sn not in skin or att_name not in skin[sn]:
            continue
        if "shadow" in sn.lower() or "eye_anchor" in sn.lower():
            continue
        data = skin[sn][att_name]
        region_name = data.get("path", att_name)
        if region_name not in atlas:
            continue
        page, rx, ry, rw, rh, ox, oy, ow, oh, rot = atlas[region_name]
        tex = pages[page]
        th, tw, _ = tex.shape

        def region_uv(u, v):
            # Convert region-local UV (0..1, v=0 top) to atlas UV (0..1, v=0 top)
            # Account for trimmed whitespace offset
            if rot:
                # Atlas stores region rotated 90° clockwise
                # Original image x -> atlas -y, original image y -> atlas x
                px = rx + (1.0 - v) * rh
                py = ry + u * rw
            else:
                px = rx + u * rw
                py = ry + v * rh
            return (px / tw, py / th)

        atype = data.get("type", "region")
        bone_name = slot["bone"]

        if atype == "region":
            w = data.get("width", ow)
            h = data.get("height", oh)
            x = data.get("x", 0.0)
            y = data.get("y", 0.0)
            ang = math.radians(data.get("rotation", 0.0))
            sx = data.get("scaleX", 1.0)
            sy = data.get("scaleY", 1.0)
            ca, sa = math.cos(ang), math.sin(ang)
            hw, hh = w * 0.5, h * 0.5
            # Trimmed local corners relative to region center
            # In libGDX atlas, oy is offset from bottom
            lx0 = -hw + (ox / ow) * w
            lx1 = -hw + ((ox + rw) / ow) * w
            ly0 = -hh + (oy / oh) * h
            ly1 = -hh + ((oy + rh) / oh) * h
            local_pts = [(lx0, ly0), (lx1, ly0), (lx1, ly1), (lx0, ly1)]
            uvs = [region_uv(0, 1), region_uv(1, 1), region_uv(1, 0), region_uv(0, 0)]
            wpts = []
            bm = world[bone_name]
            for lx, ly in local_pts:
                tx_ = lx * sx
                ty_ = ly * sy
                rx_ = tx_ * ca - ty_ * sa + x
                ry_ = tx_ * sa + ty_ * ca + y
                wpts.append(apply_bone(bm, rx_, ry_))
            tris.append((tex, wpts[0], wpts[1], wpts[2], uvs[0], uvs[1], uvs[2]))
            tris.append((tex, wpts[0], wpts[2], wpts[3], uvs[0], uvs[2], uvs[3]))

        elif atype == "mesh":
            raw_uvs = data["uvs"]
            n_verts = len(raw_uvs) // 2
            raw_verts = data["vertices"]
            # Map mesh UVs (relative to original untrimmed rect) into trimmed atlas UV
            uvs = []
            for i in range(n_verts):
                u = raw_uvs[i * 2]
                v = raw_uvs[i * 2 + 1]
                # Untrimmed -> region
                if rot:
                    # Wait: in Spine JSON, u,v are in original [0..1] top-left space
                    px = rx + (1.0 - v) * oh - (oh - rh - oy)
                    py = ry + u * ow - ox
                else:
                    px = rx + u * ow - ox
                    py = ry + v * oh - (oh - rh - oy)
                uvs.append((px / tw, py / th))

            wpts = []
            if len(raw_verts) == n_verts * 2:
                bm = world[bone_name]
                for i in range(n_verts):
                    wpts.append(apply_bone(bm, raw_verts[i * 2], raw_verts[i * 2 + 1]))
            else:
                idx = 0
                for i in range(n_verts):
                    count = int(raw_verts[idx]); idx += 1
                    wx = 0.0; wy = 0.0
                    for _ in range(count):
                        bi = int(raw_verts[idx]); idx += 1
                        vx = raw_verts[idx]; vy = raw_verts[idx + 1]; wt = raw_verts[idx + 2]
                        idx += 3
                        bm = world[bones_list[bi]["name"]]
                        px, py = apply_bone(bm, vx, vy)
                        wx += px * wt
                        wy += py * wt
                    wpts.append((wx, wy))

            indices = data["triangles"]
            for i in range(0, len(indices), 3):
                i0, i1, i2 = indices[i], indices[i + 1], indices[i + 2]
                tris.append((tex, wpts[i0], wpts[i1], wpts[i2], uvs[i0], uvs[i1], uvs[i2]))

    # Compute bounding box
    all_x = [p[0] for t in tris for p in t[1:4]]
    all_y = [p[1] for t in tris for p in t[1:4]]
    min_x, max_x = min(all_x), max(all_x)
    min_y, max_y = min(all_y), max(all_y)

    scale = 1.25
    pad = 20
    cw = int(math.ceil((max_x - min_x) * scale)) + pad * 2
    ch = int(math.ceil((max_y - min_y) * scale)) + pad * 2
    canvas = np.zeros((ch, cw, 4), dtype=np.float32)

    for tex, p0, p1, p2, uv0, uv1, uv2 in tris:
        q0 = ((p0[0] - min_x) * scale + pad, (max_y - p0[1]) * scale + pad)
        q1 = ((p1[0] - min_x) * scale + pad, (max_y - p1[1]) * scale + pad)
        q2 = ((p2[0] - min_x) * scale + pad, (max_y - p2[1]) * scale + pad)
        rasterize_triangle(canvas, tex, q0, q1, q2, uv0, uv1, uv2)

    # Render glowing Watcher eye orb at eye_anchor bone position if available
    if "eye_anchor" in world:
        _, _, _, _, ex, ey = world["eye_anchor"]
        cx = int(round((ex - min_x) * scale + pad))
        cy = int(round((max_y - ey) * scale + pad))
        ys, xs = np.ogrid[:ch, :cw]
        dist = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2)
        glow_a = np.clip(1.0 - dist / (22.0 * scale), 0.0, 1.0) ** 2.2 * 0.85
        core_a = np.clip(1.0 - dist / (8.5 * scale), 0.0, 1.0) ** 1.6
        for rgb, alpha in [((0.72, 0.30, 0.95), glow_a), ((1.0, 0.86, 0.45), core_a)]:
            a = alpha[:, :, None]
            out_a = a + canvas[:, :, 3:4] * (1.0 - a)
            safe = np.where(out_a > 1e-5, out_a, 1.0)
            col = np.array(rgb, dtype=np.float32)[None, None, :]
            canvas[:, :, :3] = (col * a + canvas[:, :, :3] * canvas[:, :, 3:4] * (1.0 - a)) / safe
            canvas[:, :, 3:4] = out_a

    img = Image.fromarray(np.clip(canvas * 255.0, 0, 255).astype(np.uint8), "RGBA")
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    print(f"Rendered Watcher idle sprite: {img.size} -> {out_path}")


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "WatcherMod" / "images" / "charui" / "watcher_combat.png"
    render_watcher_idle(out)
