#!/usr/bin/env python3
"""Render the assembled scale toy (or a single part) to PNG with the tiny C rasterizer."""
import sys, os, math, struct, subprocess
import numpy as np, trimesh
from PIL import Image, ImageFilter, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))


def look(eye, target, up=(0, 0, 1)):
    f = np.array(target, float) - eye; f /= np.linalg.norm(f)
    r = np.cross(f, up); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return r, u, f


def render(parts, eye, target, out, W=1600, H=1000, fov=24, ss=2, ground=True):
    """parts: list of (trimesh, colour_fn(face_centroids, face_normals) -> (rgb (n,3), gloss (n,)))"""
    W2, H2 = W * ss, H * ss
    eye = np.array(eye, float)
    r, u, f = look(eye, target)
    fl = 0.5 * H2 / math.tan(math.radians(fov) / 2)

    def proj(P):
        d = P - eye
        z = d @ f
        return np.column_stack([W2 / 2 + fl * (d @ r) / z, H2 / 2 - fl * (d @ u) / z, z])

    tris, cols, mats = [], [], []
    for mesh, cfn in parts:
        m = mesh.smooth_shaded if hasattr(mesh, "smooth_shaded") else mesh
        sm = trimesh.graph.smooth_shade(mesh, angle=np.radians(32))
        V = sm.vertices; Fc = sm.faces; N = sm.vertex_normals
        S = proj(V)
        cen = V[Fc].mean(1); fn = sm.face_normals
        # smooth_shade reorders faces: colour in the original order, then map by centroid
        from scipy.spatial import cKDTree
        cen0 = mesh.vertices[mesh.faces].mean(1)
        c0, g0 = cfn(cen0, mesh.face_normals)
        idx = cKDTree(cen0).query(cen)[1]
        c, g = c0[idx], g0[idx]
        rec = np.zeros((len(Fc), 3, 9), np.float32)
        rec[:, :, 0:3] = S[Fc]; rec[:, :, 3:6] = N[Fc]; rec[:, :, 6:9] = V[Fc]
        tris.append(rec); cols.append(c.astype(np.float32)); mats.append(g.astype(np.float32))
    tris = np.concatenate(tris); cols = np.concatenate(cols); mats = np.concatenate(mats)
    path = os.path.join("/tmp", "scene.bin")
    with open(path, "wb") as fh:
        fh.write(struct.pack("i", len(tris))); fh.write(eye.astype(np.float32).tobytes())
        fh.write(tris.tobytes()); fh.write(cols.tobytes()); fh.write(mats.tobytes())
    subprocess.run([os.path.join(HERE, "rast"), str(W2), str(H2), path, "/tmp/frame.ppm"], check=True)
    img = Image.open("/tmp/frame.ppm").convert("RGB")
    if ground:
        # soft contact shadow: footprint of all geometry projected to the ground, blurred, multiplied in
        allv = np.vstack([p[0].vertices for p in parts])
        lo = allv[:, 2].min()
        foot = allv[allv[:, 2] < lo + 30].copy(); foot[:, 2] = lo
        hull = trimesh.convex.convex_hull(foot[:, :2] if False else np.column_stack([foot[:, :2], np.zeros(len(foot))]) + [0, 0, 0], qhull_options="QJ") if False else None
        pts2 = proj(np.column_stack([foot[:, 0], foot[:, 1], np.full(len(foot), lo)]))[:, :2]
        from scipy.spatial import ConvexHull
        hv = pts2[ConvexHull(pts2).vertices]
        sh = Image.new("L", (W2 // 4, H2 // 4), 0)
        ImageDraw.Draw(sh).polygon([tuple(p / 4) for p in hv], fill=150)
        sh = sh.filter(ImageFilter.GaussianBlur(10)).resize((W2, H2))
        bg_mask = np.array(Image.open("/tmp/frame.ppm").convert("L")) < 0  # placeholder
        arr = np.asarray(img).astype(np.float32)
        # only darken pixels that are background (z-buffer not available here): detect by background gradient colour
        yy = np.arange(H2)[:, None] / H2
        bg = np.stack([0.93 - 0.10 * yy, 0.95 - 0.09 * yy, 0.98 - 0.07 * yy], -1) * 255
        bg = 255 * (bg / 255) ** (1 / 1.15)
        isbg = (np.abs(arr - bg).sum(-1) < 6)[..., None]
        s = np.asarray(sh).astype(np.float32)[..., None] / 255
        arr = np.where(isbg, arr * (1 - 0.55 * s), arr)
        img = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    img = img.resize((W, H), Image.LANCZOS)
    img.save(out)
    return out


# --------------------------------------------------------------- colour schemes for the Sky Facet
BLUE = np.array([0.20, 0.52, 0.86]); BLACK = np.array([0.035, 0.04, 0.05]); GLASS = np.array([0.05, 0.08, 0.12])
TYRE = np.array([0.07, 0.07, 0.075]); RIM = np.array([0.62, 0.64, 0.68]); STEEL = np.array([0.55, 0.57, 0.6])


def body_colour(info, glass_poly, lift, two_tone=True, glass_mask=None):
    from matplotlib.path import Path
    gp = Path(np.array(glass_poly))
    k = info["k"]

    def fn(c, n):
        col = np.tile(BLUE, (len(c), 1)); gl = np.full(len(c), 0.85)
        if two_tone:
            low = c[:, 2] < lift + info["colour_change_z"] - 0.01
            col[low] = BLACK; gl[low] = 0.75
        g = glass_mask
        col[g] = GLASS; gl[g] = 1.0
        return col, gl
    return fn


def wheel_colour(cx, cz, yin, k, side):
    def fn(c, n):
        rr = np.hypot(c[:, 0] - cx, c[:, 2] - cz)
        outer = (side * c[:, 1]) > yin + 14 * k - 2.6 * k
        rim = (rr < (16.3 - 3.0) * k) & outer
        col = np.tile(TYRE, (len(c), 1)); gl = np.full(len(c), 0.15)
        col[rim] = RIM; gl[rim] = 0.9
        return col, gl
    return fn


def flat(rgb, gloss):
    return lambda c, n: (np.tile(rgb, (len(c), 1)), np.full(len(c), gloss))


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    import skyfacet as sf
    denom = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    outdir = sys.argv[2] if len(sys.argv) > 2 else "out"
    parts, info = sf.build(denom)
    k = info["k"]; lift = info["ride"]
    glass_poly = [(44, 27.4), (34, 32.5), (8, 44.2), (-20, 44.0), (-50, 35.8), (-60, 32.6), (-30, 33.6), (20, 32.2)]
    scene = []
    for name, man in sf.assembled(parts, info):
        tm = sf.to_trimesh(man)
        if name == "body":
            mm = man.to_mesh()
            tri = np.array(mm.tri_verts); ri = np.array(mm.run_index); ro = np.array(mm.run_original_id)
            fid = np.zeros(len(tri), int)
            for j in range(len(ro)):
                fid[ri[j] // 3: ri[j + 1] // 3] = ro[j]
            tm = trimesh.Trimesh(np.array(mm.vert_properties)[:, :3], tri, process=False)
            scene.append((tm, body_colour(info, glass_poly, lift, glass_mask=(fid == info["glass_id"]))))
        elif name.startswith("wheel"):
            cx = sf.WX * k if name.endswith("0") else -sf.WX * k
            side = 1 if "_L" in name else -1
            scene.append((tm, wheel_colour(cx, info["axle_z"] + lift, info["wheel_in_y"], k, side)))
        else:
            scene.append((tm, flat(STEEL, 0.6)))
    s = k
    views = {
        "front34": ((260 * s, -230 * s, 120 * s), (6 * s, 0, 18 * s)),
        "side": ((0, -520 * s, 30 * s), (0, 0, 22 * s)),
        "rear34": ((-260 * s, -210 * s, 115 * s), (-6 * s, 0, 18 * s)),
        "top": ((1, 0, 560 * s), (0, 0, 0)),
    }
    for v, (eye, tgt) in views.items():
        print(render(scene, eye, tgt, os.path.join(outdir, f"preview_{v}.png"), fov=22 if v != "side" else 20))
