#!/usr/bin/env python3
"""NDN Sky Facet - New York supercar scale toy. Designed by Neural Deep Net.

Scale-toy system rules used here (the start of the NDN scale-toy kit):
  * Shape is drawn once at the master scale (1:24, mm) and scaled by k = 24 / denominator.
  * Anything that must survive scaling is given in real millimetres through a(mm) = mm / k:
    running clearance, press fit, groove width and depth, text depth, glass inset, wheel gap.
  * Floors are clamped: axle 3-6 mm, groove >= 0.8 mm, spoke >= 1.6 mm, text height >= 4 mm.
  * Every part prints flat with no supports: body on its floor, wheels on their inner face,
    axles on a flat. Arches have 45 deg shoulders and a flat bridged top.
"""
import argparse, json, os, math
import numpy as np
import trimesh
import manifold3d as m3
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely.geometry.polygon import orient

M = m3.Manifold
TAU = math.tau


# ---------------------------------------------------------------- helpers
def to_manifold(verts, faces):
    tm = trimesh.Trimesh(verts, faces, process=True)
    tm.merge_vertices()
    trimesh.repair.fix_normals(tm)
    mesh = m3.Mesh(np.ascontiguousarray(tm.vertices, np.float32), np.ascontiguousarray(tm.faces, np.uint32))
    out = M(mesh)
    if out.status() != m3.Error.NoError:
        raise RuntimeError(f"not manifold: {out.status()}")
    return out


def clean(man, min_vol=1.0):
    """Drop zero-volume debris left by near-tangent booleans and collapse sliver edges."""
    comps = [c for c in man.decompose() if abs(c.volume()) >= min_vol]
    out = comps[0]
    for c in comps[1:]:
        out = out + c
    return out.simplify(0.002)


def to_trimesh(man):
    mm = man.to_mesh()
    return trimesh.Trimesh(np.array(mm.vert_properties, np.float64)[:, :3], np.array(mm.tri_verts), process=False)


def loft_x(xs, section):
    """Closed lofted solid along X. section(x) -> (P,2) array of (y,z), CCW, same P for all x."""
    rings = [np.asarray(section(x), float) for x in xs]
    P = len(rings[0])
    V = []
    for x, r in zip(xs, rings):
        V.append(np.column_stack([np.full(P, x), r[:, 0], r[:, 1]]))
    V = np.vstack(V)
    F = []
    n = len(xs)
    for i in range(n - 1):
        a, b = i * P, (i + 1) * P
        for j in range(P):
            j2 = (j + 1) % P
            F.append([a + j, b + j, b + j2]); F.append([a + j, b + j2, a + j2])
    # caps: fan from ring centroid
    c0 = len(V); V = np.vstack([V, [xs[0], *rings[0].mean(0)]])
    c1 = len(V); V = np.vstack([V, [xs[-1], *rings[-1].mean(0)]])
    last = (n - 1) * P
    for j in range(P):
        j2 = (j + 1) % P
        F.append([c0, j2, j]); F.append([c1, last + j, last + j2])
    return to_manifold(V, np.array(F))


def prism_xz(pts, y0, y1):
    """Side-view polygon (x,z) extruded across Y from y0 to y1."""
    cs = m3.CrossSection([np.asarray(pts, float)])
    # extrude along +Z, then rotate so local Y(2D) -> world Z and extrusion -> world Y
    return M.extrude(cs, y1 - y0).rotate((90, 0, 0)).translate((0, y1, 0))


def prism_yz(pts, x0, x1):
    """Front-view polygon (y,z) extruded along X from x0 to x1."""
    cs = m3.CrossSection([np.asarray(pts, float)])
    return M.extrude(cs, x1 - x0).rotate((90, 0, 0)).rotate((0, 0, 90)).translate((x0, 0, 0))


def prism_xy(pts, z0, z1):
    cs = m3.CrossSection([np.asarray(pts, float)])
    return M.extrude(cs, z1 - z0).translate((0, 0, z0))


def box(x0, x1, y0, y1, z0, z1):
    return M.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def cyl_y(cx, cz, r, y0, y1, seg=96):
    return M.cylinder(y1 - y0, r, -1, seg).rotate((-90, 0, 0)).translate((cx, y0, cz))


def mirror_y(m):
    return m.mirror((0, 1, 0))


def both(m):
    return m + mirror_y(m)


def text_section(txt, height, font="DejaVu Sans", weight="bold"):
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    tp = TextPath((0, 0), txt, size=height, prop=FontProperties(family=font, weight=weight))
    geo = None
    for ring in tp.to_polygons():
        if len(ring) < 3:
            continue
        p = Polygon(ring).buffer(0)
        geo = p if geo is None else geo.symmetric_difference(p)
    geo = unary_union(geo).buffer(0.05, join_style=2)   # fuse glyphs that touch at a corner
    polys = getattr(geo, "geoms", [geo])
    contours = []
    for p in polys:
        p = orient(p, 1.0)
        contours.append(np.array(p.exterior.coords[:-1]))
        for h in p.interiors:
            contours.append(np.array(h.coords[:-1]))
    cs = m3.CrossSection(contours)
    (x0, y0), (x1, y1) = np.array(cs.bounds()).reshape(2, 2) if np.array(cs.bounds()).size == 4 else cs.bounds()
    return cs.translate((-(x0 + x1) / 2, -(y0 + y1) / 2))


# ---------------------------------------------------------------- the design (master 1:24, mm)
def smooth_step(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bump(x, c, w):
    return np.exp(-((x - c) / w) ** 2)


L2 = 93.75            # half length (4.5 m car at 1:24)
WX = 56.0             # axle station, front +, rear -
WR = 16.3             # wheel radius: bigger wheels (32.6 mm = 782 mm real, 21 in rims)
RIDE = 4.0            # floor above ground


def half_width(x):
    w = 35.4 + 5.6 * bump(x, WX, 30) + 6.4 * bump(x, -WX, 32) - 1.4 * bump(x, 2, 20)
    # plan-view rounding at both ends
    fr = smooth_step(x, L2 - 22, L2)
    rr = smooth_step(x, -L2 + 10, -L2)
    w = w * (1 - 0.34 * fr ** 1.6) * (1 - 0.22 * rr ** 1.4)
    return w


def shoulder_top(x):
    """Height of the shoulder / fender line above the floor."""
    z = (12.0 + 20.2 * smooth_step(x, L2, L2 - 36)          # nose rising to the front fender
         - 3.0 * bump(x, 16, 18)                             # waist dip at the door
         + 0.6 * bump(x, -WX, 22))                           # rear haunch
    tail = smooth_step(x, -L2 + 20, -L2)
    return z - 3.0 * tail


def center_dip(x):
    """Hood valley at the front, engine deck valley at the rear (subtracted on the centreline)."""
    raw = 8.2 * smooth_step(x, 22, 40) + 3.0 * bump(x, -62, 22)
    return min(raw, 0.55 * (shoulder_top(x) - ZS))


ZS = 5.4   # sill crease / colour-change height


def body_section(x, P=120):
    w = half_width(x); top = shoulder_top(x); dip = center_dip(x)
    n = 5.0
    hz = top - ZS
    pts = []
    # floor corner (tucked in 0.9 mm, sill inset 0.6 mm below the crease)
    bottom = [(w - 1.5, 0.0), (w - 0.6, 0.9), (w - 0.6, ZS - 0.7), (w, ZS)]
    ts = np.linspace(0, math.pi, P)
    for t in ts:
        c, s = math.cos(t), math.sin(t)
        y = w * math.copysign(abs(c) ** (2 / n), c)
        z = ZS + hz * abs(s) ** (2 / n)
        z -= dip * math.exp(-(y / (0.46 * w)) ** 2) * abs(s) ** 3
        pts.append((y, z))
    pts = bottom + pts[1:-1] + [(-y, z) for (y, z) in reversed(bottom)]
    return np.array(pts)


def cabin_top(x):
    """Canopy height along X (side profile): windscreen, roof, fastback."""
    ws0, ws1 = 40.0, 6.0       # windscreen base -> roof front
    r1, fb1 = -18.0, -80.0     # roof end -> fastback end
    roof = 45.2
    if x > ws0:                       # dive under the hood so the windscreen base blends cleanly
        return 22.6 - (x - ws0) * 3.0
    if x >= ws1:
        t = (ws0 - x) / (ws0 - ws1)
        return 22.6 + (roof - 22.6) * math.sin(min(max(t, 0), 1) * math.pi / 2) ** 1.15
    if x >= r1:
        return roof - 0.6 * ((ws1 - x) / (ws1 - r1)) ** 2
    t = (x - r1) / (fb1 - r1)
    return (roof - 0.6) - (roof - 0.6 - 29.5) * t ** 1.15


def cabin_half_width(x):
    t = (x + 80) / 122.0
    return 20.5 + 8.6 * math.sin(min(max(t, 0), 1) * math.pi) ** 0.7 - 2.0 * smooth_step(x, -40, -80)


def cabin_section(x, inset=0.0, P=72):
    w = cabin_half_width(x) - inset
    zt = cabin_top(x) - inset
    zb = 21.0
    n = 2.6
    pts = [(w * 0.92, zb - 3.0)]
    for t in np.linspace(0, math.pi, P):
        c, s = math.cos(t), math.sin(t)
        pts.append((w * math.copysign(abs(c) ** (2 / n), c), zb + (zt - zb) * abs(s) ** (2 / n)))
    pts.append((-w * 0.92, zb - 3.0))
    return np.array(pts)


def build(denom=24, run=0.35, fit=0.08, brand="DESIGNED BY NEURAL DEEP NET", model_name="SKY FACET"):
    k = 24.0 / denom
    a = lambda mm: mm / k                         # absolute mm expressed in master units
    axD = min(6.0, max(3.0, 5.0 * k))             # real axle diameter
    groove = max(0.8, a(0.8)); gdep = a(0.6)

    # ---- body shell
    xs = np.concatenate([np.linspace(-L2, -L2 + 6, 7), np.linspace(-L2 + 7, L2 - 9, 150), np.linspace(L2 - 8, L2, 9)])
    base = loft_x(xs, body_section)
    cxs = np.linspace(-80, 45, 126)
    cabin = loft_x(cxs, cabin_section)
    body = base + cabin

    # ---- glass: one wraparound visor inset into the canopy, B-pillar left in body colour
    cabin_in = loft_x(cxs, lambda x: cabin_section(x, inset=a(0.7))).as_original()
    glass_id = cabin_in.original_id()
    visor_zone = prism_xz([(46, 24.0), (36, 30.0), (8, 50.0), (-20, 50.0), (-52, 37.5), (-62, 32.8), (-30, 31.0), (20, 29.6)], -45, 45)
    # one-piece glass canopy, as in the concept; the glass edge is a clean 0.7 mm step
    glass_cut = ((visor_zone ^ cabin) - cabin_in) - base
    body = body - glass_cut

    # ---- engine-cover louvres behind the glass
    for i, x in enumerate([-64, -69, -74]):
        z = cabin_top(x)
        body = body - box(x - groove / 2, x + groove / 2, -15 + i * 1.5, 15 - i * 1.5, z - a(0.7), z + 5)

    # ---- wheel arches: round lower quarters, 45 deg shoulders, flat bridged top (support-free)
    zc = WR - RIDE
    Ra = WR + max(1.6, a(1.2))
    top = WR + max(1.4, a(1.2))
    def arch_pts(cx):
        p = [(cx + Ra, -1)]
        for d in np.arange(0, 45.01, 3):
            r = math.radians(d); p.append((cx + Ra * math.cos(r), zc + Ra * math.sin(r)))
        fx = math.sqrt(2) * Ra - top
        p += [(cx + fx, zc + top), (cx - fx, zc + top)]
        for d in np.arange(45, -0.01, -3):
            r = math.radians(d); p.append((cx - Ra * math.cos(r), zc + Ra * math.sin(r)))
        p.append((cx - Ra, -1))
        return p
    well_y = 24.6
    boreR = (axD / 2 + run) / k
    for cx in (WX, -WX):
        body = body - both(prism_xz(arch_pts(cx), well_y, 50))
        body = body - cyl_y(cx, zc, boreR, -50, 50, 64)

    # ---- clean surface details
    side = lambda x: half_width(x)
    for xd in (24.0, -14.0):                                   # door shut lines
        body = body - both(box(xd - groove / 2, xd + groove / 2, side(xd) - gdep - 0.3, 50, ZS + 1.0, 25.5))
    scoop = prism_xz([(-16, 10.5), (-33.5, 9.0), (-36.5, 21.5), (-27, 23.0)], side(-25) - a(1.6), 50)
    body = body - both(scoop)                                  # side intake ahead of the rear wheel
    # front: two lower intakes + full-width light blade
    body = body - both(prism_yz([(6, 2.4), (22, 2.4), (21, 6.0), (7, 6.0)], L2 - 7, L2 + 2))
    xsn = np.linspace(L2 - 40, L2, 400); wsn = np.array([half_width(x) for x in xsn])
    ys = np.linspace(-23, 23, 47)
    xf = np.array([xsn[wsn >= abs(y)].max() for y in ys])
    ring = [(x + 3, y) for x, y in zip(xf, ys)] + [(x - a(1.0), y) for x, y in zip(xf[::-1], ys[::-1])]
    body = body - prism_xy(ring, 8.6, 8.6 + max(1.0, a(0.8)))
    # rear: full-width tail light, diffuser channels, twin exhausts
    tz = shoulder_top(-L2 + 2) - 3.6
    body = body - box(-L2 - 2, -L2 + 1.4, -30, 30, tz - max(1.2, a(0.9)), tz)
    for y in (8, 15, 22):
        body = body - both(box(-L2 - 2, -L2 + 9, y - 1.3, y + 1.3, -1, 6.0))
    for y in (3.6,):
        body = body - both(M.cylinder(6, 2.1, -1, 48).rotate((0, 90, 0)).translate((-L2 - 2, y, 8.8)))

    # ---- mirrors: pods with 45 deg undersides (no supports)
    mir = prism_yz([(27.0, 26.6), (31.0, 27.2), (35.0, 31.2), (35.0, 31.9), (34.3, 32.6), (27.0, 32.6)], 22.5, 28.5)
    mir_plan = prism_xy([(22.5, 26), (26.0, 26), (28.5, 28.5), (28.5, 33.5), (27.0, 35.0), (24.0, 35.0), (22.5, 33)], 20, 40)
    mir_side = prism_xz([(22.5, 24), (28.5, 24), (28.5, 31.6), (27.5, 32.6), (23.8, 32.6), (22.5, 31.4)], 20, 40)
    body = body + both(mir ^ mir_plan ^ mir_side)

    # ---- branding: NDN on the roof spine, full credit under the floor (mirrored to read from below)
    try:
        xd = -85.0
        deckz = float(body_section(xd)[len(body_section(xd)) // 2][1])
        t = M.extrude(text_section("NDN", 6.5), 4.0).rotate((0, 0, -90)).translate((xd, 0, deckz - max(0.8, a(0.7))))
        body = body - t
    except Exception as e:
        print("roof text skipped:", e)
    try:
        h = max(4.0, a(4.0))
        line1 = M.extrude(text_section(brand, h), a(0.6) + 1).mirror((0, 1, 0)).translate((-4, 7.0, -1))
        line2 = M.extrude(text_section(f"NDN {model_name}  1:{denom}", h * 0.8), a(0.6) + 1).mirror((0, 1, 0)).translate((-4, -7.0, -1))
        body = body - line1 - line2
    except Exception as e:
        print("floor text skipped:", e)

    body = clean(body).scale((k, k, k))

    # ---- wheel: tyre + turbine face, prints inner face down
    WW = 14.0
    hole_depth = WW - max(3.0, a(2.4))
    wheel = M.cylinder(WW, WR, -1, 160)
    wheel = wheel - (M.cylinder(1.0, WR + 1, -1, 160) - M.cylinder(1.0, WR, WR - 1.0, 160)).translate((0, 0, WW - 1.0))   # outer shoulder chamfer
    wheel = wheel - (M.cylinder(0.6, WR + 1, -1, 160) - M.cylinder(0.6, WR - 0.6, WR, 160))  # bed-side chamfer (narrow at the bed)
    for zg in (3.6, 7.0, 10.4):                                 # circumferential tread grooves
        wheel = wheel - (M.cylinder(groove, WR + 1, -1, 160) - M.cylinder(groove, WR - max(0.6, a(0.5)), -1, 160)).translate((0, 0, zg))
    dish = max(2.0, a(1.4))
    rim_r = WR - 3.4
    wheel = wheel - M.cylinder(dish + 1, rim_r, -1, 128).translate((0, 0, WW - dish))
    wheel = wheel + M.cylinder(dish, 4.4, -1, 64).translate((0, 0, WW - dish))
    spokeW = max(1.6, a(1.2))
    blades = []
    for i in range(12):                                         # curved turbine blades
        r_in, r_out = 3.6, rim_r + 0.6
        rs = np.linspace(r_in, r_out, 14)
        th = math.radians(i * 30) + np.radians(38) * ((rs - r_in) / (r_out - r_in)) ** 1.3
        half = (spokeW / 2) / rs * (1 + 0.5 * (rs - r_in) / (r_out - r_in))
        left = [(r * math.cos(t + h), r * math.sin(t + h)) for r, t, h in zip(rs, th, half)]
        right = [(r * math.cos(t - h), r * math.sin(t - h)) for r, t, h in zip(rs[::-1], th[::-1], half[::-1])]
        bl = np.array(left + right)
        if 0.5 * np.sum(bl[:, 0] * np.roll(bl[:, 1], -1) - np.roll(bl[:, 0], -1) * bl[:, 1]) < 0:
            bl = bl[::-1]
        blades.append(bl)
    wheel = wheel + M.extrude(m3.CrossSection(blades), dish).translate((0, 0, WW - dish))
    wheel = wheel - M.cylinder(0.4 + 1, 2.4, -1, 32).translate((0, 0, WW - 0.4))      # centre-cap dimple
    # double-D press-fit hole from the inner (bed) face
    rr = (axD / 2 + fit) / k
    flat = (axD * 0.8 / 2 + fit) / k
    dd = M.cylinder(hole_depth + 0.5, rr, -1, 64).translate((0, 0, -0.5)) ^ box(-rr - 1, rr + 1, -flat, flat, -1, hole_depth)
    wheel = clean(wheel - dd).scale((k, k, k))

    # ---- axle: double-D, prints on a flat
    gap = max(1.0, a(1.0))
    wheel_in = well_y + gap
    AL = 2 * (wheel_in + hole_depth) - a(0.8)
    ar = axD / 2 / k; fl = axD * 0.8 / 2 / k
    axle = (M.cylinder(AL, ar, -1, 64).rotate((0, 90, 0)).translate((-AL / 2, 0, 0)) ^ box(-AL, AL, -ar - 1, ar + 1, -fl, fl))
    axle = axle.translate((0, 0, fl)).scale((k, k, k))

    info = dict(scale=f"1:{denom}", k=k, axle_d=axD, axle_len=AL * k, bore_d=2 * boreR * k, glass_id=int(glass_id), wheel_d=2 * WR * k,
                wheel_w=WW * k, hole_depth=hole_depth * k, run_clearance=run, press_fit=fit, wheel_gap=gap * k,
                wheel_in_y=wheel_in * k, axle_z=(zc) * k, ride=RIDE * k, colour_change_z=ZS * k)
    return dict(body=body, wheel=wheel, axle=axle), info


def assembled(parts, info):
    k = info["k"]
    lift = info["ride"]; zc = info["axle_z"] + lift
    out = [("body", parts["body"].translate((0, 0, lift)))]
    yin = info["wheel_in_y"]
    for i, cx in enumerate((WX * k, -WX * k)):
        out.append((f"wheel_L{i}", parts["wheel"].rotate((-90, 0, 0)).translate((cx, yin, zc))))
        out.append((f"wheel_R{i}", parts["wheel"].rotate((90, 0, 0)).translate((cx, -yin, zc))))
        ax = parts["axle"].translate((0, 0, -info["axle_d"] * 0.4)).rotate((0, 0, 90)).translate((cx, 0, zc))
        out.append((f"axle_{i}", ax))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", type=int, default=24)
    ap.add_argument("--run", type=float, default=0.35)
    ap.add_argument("--fit", type=float, default=0.08)
    ap.add_argument("--out", default="out")
    o = ap.parse_args()
    os.makedirs(o.out, exist_ok=True)
    parts, info = build(o.scale, o.run, o.fit)
    for name, man in parts.items():
        to_trimesh(man).export(os.path.join(o.out, f"skyfacet_{name}_1-{o.scale}.stl"))
    sc = trimesh.Scene()
    for name, man in assembled(parts, info):
        sc.add_geometry(to_trimesh(man), node_name=name)
    sc.export(os.path.join(o.out, f"skyfacet_assembled_1-{o.scale}.glb"))
    print(json.dumps(info, indent=1))
    for name, man in parts.items():
        bb = man.bounding_box()
        print(name, "size", np.round(np.array(bb[3:]) - np.array(bb[:3]), 2), "vol cm3", round(man.volume() / 1000, 2))
