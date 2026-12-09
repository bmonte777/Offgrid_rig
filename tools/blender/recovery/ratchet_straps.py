"""Ratchet straps (generic set: 4 x 25-35 mm + 2 x 50 mm heavy), hero model
(item: data/items/recovery/ratchet-straps.json).

Generic straps, no make: the set is the product, so one of each size is shown: a 50 mm heavy strap
(yellow polyester, about 8 m, zinc-plated ratchet with a black rubber grip, black double J-hooks)
and a 25 mm strap (blue, about 5 m, small ratchet and J-hooks). Each long strap is rolled up as sold,
its hook end lying out; each ratchet lies beside its roll on its short sewn end with its own hook.
Sizes are estimates for common EN 12195-2 straps: 50 mm ratchet about 210 x 80 x 50 mm, 25 mm ratchet
about 140 x 45 x 35 mm.

Built from scripted geometry (no fitting free model): softgoods.webbing_roll (strap rolled on its
edge), softgoods.webbing (short ends, sewn loops), ratchet plates from shapes.profile_bm, gear wheels
and J-hooks from shapes.tube. No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/ratchet_straps.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF
for _m in (MAT, S, studio, SG, SF):
    importlib.reload(_m)

ITEM = "ratchet-straps"


def mats():
    return {
        "yellow": SG.webbing_mat("RS_Yellow", "#d18f00", pitch=0.0016, strength=0.45),
        "blue": SG.webbing_mat("RS_Blue", "#163f86", pitch=0.0012, strength=0.4),
        "zinc": MAT.metal("RS_Zinc", "#b4b7ba", 0.38),
        "steel": MAT.metal("RS_Steel", "#9a9da0", 0.35),
        "hook": MAT.powder_coat("RS_Hook", "#18191b", 0.45),
        "grip": MAT.rubber("RS_Grip", "#1a1b1c", 0.7),
        "thread": MAT.simple("RS_Thread", MAT.srgb("#2a2a2a"), 0.7),
    }


def gear_bm(r, teeth, depth, cy):
    """Ratchet wheel in the XZ plane (saw teeth), extruded along Y at cy, centred at the origin."""
    pts = []
    for i in range(teeth):
        a0 = 2 * math.pi * i / teeth
        a1 = 2 * math.pi * (i + 0.75) / teeth
        pts.append((r * 0.80 * math.cos(a0), r * 0.80 * math.sin(a0)))
        pts.append((r * math.cos(a1), r * math.sin(a1)))
    return S.profile_bm(pts, depth, cy, "XZ")


def ratchet(prefix, s, M, web_mat, web_w):
    """Ratchet buckle at scale s (1 = 50 mm strap), lying with its handle closed, along +X, at the origin.
    Returns parts; the short strap leaves the rear bar at x = -0.10 s."""
    out = []
    hw = web_w / 2 + 0.006 * s           # half width between the side plates
    pt = 0.0025 * s                       # plate thickness
    # base plates: long and low, rising to the spindle boss
    base = [(-0.105, 0.0), (0.035, 0.0), (0.045, 0.010), (0.040, 0.026), (0.022, 0.034), (0.004, 0.032),
            (-0.012, 0.020), (-0.060, 0.011), (-0.105, 0.010)]
    base = S.smooth_outline([(x * s, z * s) for x, z in base], 3)
    for sy in (-1, 1):
        o = S.obj(f"{prefix}_Base{sy}", S.profile_bm(base, pt, sy * (hw + pt / 2), "XZ"), M["zinc"], smooth=False)
        S.soften(o, 0.0006 * s, 2, 30)
        out.append(o)
    # handle plates (closed, lying over the base) out to the grip
    hnd = [(-0.008, 0.026), (0.012, 0.040), (0.030, 0.044), (0.150, 0.036), (0.155, 0.026), (0.140, 0.020),
           (0.040, 0.024), (0.020, 0.018)]
    hnd = S.smooth_outline([(x * s, z * s) for x, z in hnd], 3)
    for sy in (-1, 1):
        o = S.obj(f"{prefix}_Hnd{sy}", S.profile_bm(hnd, pt, sy * (hw + pt * 1.6), "XZ"), M["zinc"], smooth=False)
        S.soften(o, 0.0006 * s, 2, 30)
        out.append(o)
    # spindle, ratchet wheels outside the plates, rear bar, handle cross bar under the grip
    sx, sz = 0.012 * s, 0.020 * s
    sp = S.obj(f"{prefix}_Spindle", S.cyl_bm(0.006 * s, 2 * hw + 6 * pt, (sx, 0, sz), "Y", 24), M["steel"])
    out.append(sp)
    for sy in (-1, 1):
        g = S.obj(f"{prefix}_Gear{sy}", gear_bm(0.020 * s, 12, pt * 1.2, sy * (hw + pt * 2.9)), M["zinc"], smooth=False)
        g.location = (sx, 0, sz)
        S.soften(g, 0.0004 * s, 1, 30)
        out.append(g)
    out.append(S.obj(f"{prefix}_RearBar", S.cyl_bm(0.004 * s, 2 * hw + 2 * pt, (-0.098 * s, 0, 0.006 * s), "Y", 16),
                     M["steel"]))
    # rubber grip over the handle end
    grip = S.obj(f"{prefix}_Grip", S.rbox((0.046 * s, 2 * hw + 5 * pt, 0.014 * s), (0.128 * s, 0, 0.031 * s),
                                          0.0065 * s, 1, 8), M["grip"])
    S.soften(grip, 0.002 * s, 3, 30)
    out.append(grip)
    # floor plate between the base plates (the bridge the short strap's loop wraps behind)
    fp = S.obj(f"{prefix}_Floor", S.rbox((0.075 * s, 2 * hw, 0.002 * s), (-0.055 * s, 0, 0.0035 * s), 0.001, 2, 2),
               M["zinc"])
    out.append(fp)
    # handle cross plate behind the grip
    out.append(S.obj(f"{prefix}_HPlate", S.rbox((0.05 * s, 2 * hw + 2 * pt, 0.002 * s), (0.08 * s, 0, 0.033 * s),
                                                0.001, 2, 2), M["zinc"]))
    # release lever on top of the handle
    out.append(S.obj(f"{prefix}_Release", S.rbox((0.030 * s, 2 * hw * 0.55, 0.004 * s), (0.055 * s, 0, 0.045 * s),
                                                 0.002 * s, 2, 4), M["zinc"]))
    # webbing wound on the spindle (a few turns) and the free end leaving toward +X under the handle
    wound = S.obj(f"{prefix}_Wound", S.cyl_bm(0.013 * s, web_w, (sx, 0, sz), "Y", 32), web_mat)
    out.append(wound)
    return out


def j_hook(prefix, s, M, loc, ang):
    """Double J-hook (bent steel rod, black) lying flat, pointing along local +X; the strap loop goes
    round its bar at the local origin."""
    r = 0.0045 * s
    w = 0.026 * s
    out = []
    for sy in (-1, 1):
        y = sy * w / 2
        pts = [(0, y, r), (0.045 * s, y * 1.15, r), (0.065 * s, y * 1.3, r), (0.075 * s, y * 1.3 + sy * 0.0, r)]
        # the J: out, round and back toward the strap
        jp = [(0.0, y, r), (0.050 * s, y, r), (0.068 * s, y + sy * 0.004 * s, r),
              (0.078 * s, y + sy * 0.016 * s, r), (0.070 * s, y + sy * 0.028 * s, r), (0.055 * s, y + sy * 0.030 * s, r),
              (0.047 * s, y + sy * 0.022 * s, r)]
        out.append(S.tube(f"{prefix}_J{sy}", jp, r, M["hook"], res=16, bevel_res=4))
    out.append(S.tube(f"{prefix}_Bar", [(0, -w / 2, r), (0, w / 2, r)], r, M["hook"], smooth_pts=False, bevel_res=4))
    g = S.group(prefix, out, (loc[0], loc[1], 0), (0, 0, ang))
    return out, g


def strap_set(prefix, M, web, w, t, s, length, roll_c, rat_loc, rat_ang, hook_dir):
    out = []
    rc = Vector((*roll_c, 0))
    # long strap rolled, its hook end lying out from the roll
    hd = Vector((*hook_dir, 0)).normalized()
    tail = [rc + hd * (0.075 * s + 0.03), rc + hd * (0.075 * s + 0.11)]
    roll = SG.webbing_roll(f"{prefix}_Roll", roll_c, 0.012 * s, w, t, length, web, a0=0.0, tail=tail, gap=0.25)
    out.append(roll)
    end = rc + hd * (0.075 * s + 0.11)
    hk, hg = j_hook(f"{prefix}_HookL", s, M, (end.x + hd.x * 0.004, end.y + hd.y * 0.004),
                    math.atan2(hd.y, hd.x))
    out += hk + [hg]
    # sewn loop round the hook bar: short doubled strap end
    out.append(SG.webbing(f"{prefix}_LoopL", [end - hd * 0.05 + Vector((0, 0, t * 1.6)), end + Vector((0, 0, t * 1.6 + 0.004 * s)),
                                             end + hd * 0.006 + Vector((0, 0, 0.0045 * s))], w, t, web, step=0.002))
    # ratchet with its short end and hook
    rp = ratchet(f"{prefix}_Rat", s, M, web, w)
    short = [(-0.098 * s, 0, 0.012 * s), (-0.12 * s, 0, t), (-0.20 * s, 0, t * 0.6), (-0.26 * s, 0, t * 0.6)]
    rp.append(SG.webbing(f"{prefix}_Short", short, w, t, web, side=(0, 1, 0), step=0.002))
    rp.append(SG.webbing(f"{prefix}_ShortTop", [(-0.098 * s, 0, 0.012 * s), (-0.13 * s, 0, t * 2.2),
                                                 (-0.17 * s, 0, t * 1.8)], w, t, web, side=(0, 1, 0), step=0.002))
    hk2, hg2 = j_hook(f"{prefix}_HookS", s, M, (-0.262 * s, 0), math.pi)
    rp += hk2 + [hg2]
    # stitching on the sewn short end
    for k in range(3):
        x = -0.135 * s - k * 0.008 * s
        rp.append(SF.stitch_line(f"{prefix}_St{k}", [(x, -w / 2 + 0.004, t * 2.7 + 0.0003), (x, w / 2 - 0.004, t * 2.7 + 0.0003)],
                                 M["thread"], r=0.0004))
    g = S.group(f"{prefix}_RatG", rp, (rat_loc[0], rat_loc[1], 0), (0, 0, rat_ang))
    out += rp + [g]
    return out


def build_model():
    S.clear_product()
    M = mats()
    a = strap_set("RS50", M, M["yellow"], 0.050, 0.0016, 1.0, 8.0, (-0.04, 0.12), (0.08, -0.02), math.radians(-18),
                  (-0.85, 0.55))
    b = strap_set("RS25", M, M["blue"], 0.025, 0.0012, 0.62, 5.0, (-0.22, -0.06), (-0.04, -0.17), math.radians(-8),
                  (-0.75, -0.65))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.45)
    build_model()
    studio.frame_camera((0.55, 0.45, 0.06), elev_deg=36)
    studio.fit_frame(0.72, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
