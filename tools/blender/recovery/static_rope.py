"""MAXTRAX Static Rope 5 m, hero model (item: data/items/recovery/static-rope.json).

From the item and one WebSearch: 5 m, 1.8 kg, UHMWPE core with a polyester cover (BCF listing);
diameter, colour and eye length not published in the sources found. Estimated 22 mm (1.8 kg over 5 m
fits a covered 20-22 mm braid), charcoal cover with an orange tracer, black sleeves over both spliced
eyes (about 250 mm). No printed logo.
Shown as sold: a neat flat coil of about 4 turns held by an orange hook-and-loop strap, both eyes
lying out to the front side by side (unlike the kinetic rope's loose hank).

Built from scripted geometry (no fitting free model): softgoods.braid_rope / eye_rope, the strap
with softgoods.webbing.
Outside assets (textures, files in assets/polyhaven/, not tracked; all CC0, Poly Haven):
  - bi_stretch  https://polyhaven.com/a/bi_stretch   fibre normal on the rope yarns
  - rough_linen https://polyhaven.com/a/rough_linen  coarse weave on the sleeves

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/static_rope.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG
for _m in (MAT, S, studio, SG):
    importlib.reload(_m)

ITEM = "static-rope"
R = 0.011          # 22 mm rope (estimate)
RC = 0.15          # mean coil radius


def mats():
    return {
        "rope": SG.rope_mat("SR_Rope", "#2e3033", tracer="#d4470f", rough=0.55, sheen=0.35, crevice=0.5),
        "sleeve": SG.ph_fabric("SR_Sleeve", "#141516", "rough_linen", tile=0.09, rough=(0.6, 0.85), nor=1.0),
        "whip": SG.ph_fabric("SR_Whip", "#d9531a", "rough_linen", tile=0.06, rough=(0.55, 0.8), nor=0.9),
        "strap": SG.webbing_mat("SR_Strap", "#d4470f", pitch=0.0012),
        "hook": SG.ph_fabric("SR_Hook", "#1a1b1c", "rough_linen", tile=0.03, rough=(0.7, 0.9), nor=1.2),
    }


def strap(P, M, ang):
    """Hook-and-loop strap wrapped round the coil bundle at angle `ang` (around the coil centre)."""
    c = Vector((0.0, 0.03, 0))
    dirv = Vector((math.cos(ang), math.sin(ang), 0))
    near = [p for p in P if abs(math.atan2(*(Vector((p.x, p.y, 0)) - c).yx) - ang) < 0.12 or
            abs(abs(math.atan2(*(Vector((p.x, p.y, 0)) - c).yx) - ang) - 2 * math.pi) < 0.12]
    rads = [(Vector((p.x, p.y, 0)) - c).dot(dirv) for p in near]
    r0, r1 = min(rads) - R * 1.05, max(rads) + R * 1.05
    top = max(p.z for p in near) + R * 1.0
    w = r1 - r0
    loop = []
    for i in range(33):
        t = 2 * math.pi * i / 32
        x = (r0 + r1) / 2 + (w / 2 + 0.002) * math.cos(t) * 1.0
        z = max(0.0012, top / 2 + (top / 2 + 0.001) * math.sin(t))
        # flatten to a rounded rectangle round the bundle
        sx = math.copysign(min(1.0, abs(math.cos(t)) * 1.7), math.cos(t))
        sz = math.copysign(min(1.0, abs(math.sin(t)) * 1.7), math.sin(t))
        x = (r0 + r1) / 2 + (w / 2 + 0.002) * sx
        z = max(0.0012, top / 2 + (top / 2 + 0.0015) * sz)
        loop.append(c + dirv * x + Vector((0, 0, z)))
    tang = Vector((-dirv.y, dirv.x, 0))
    st = SG.webbing("SR_Strap", loop, 0.038, 0.0022, M["strap"], side=tang, step=0.002, closed=True)
    # tail of the strap (hook side) lying over the top
    tail = [c + dirv * ((r0 + r1) / 2 + w * 0.15) + Vector((0, 0, top + 0.0035)),
            c + dirv * (r1 + 0.004) + Vector((0, 0, top + 0.0032)),
            c + dirv * (r1 + 0.018) + Vector((0, 0, top * 0.55)),
            c + dirv * (r1 + 0.030) + Vector((0, 0, 0.0015))]
    tl = SG.webbing("SR_StrapTail", tail, 0.038, 0.0024, M["hook"], side=tang, step=0.002)
    return [st, tl]


def build_model():
    S.clear_product()
    M = mats()
    coil = SG.hank(4.0, RC - 0.035, (0.0, 0.03), drift=(0.008, 0.005), wobble=0.06, a0=math.radians(250), seed=11,
                   r_jitter=0.03, grow=0.024)
    start = [Vector((-0.10, -0.33, 0)), Vector((-0.08, -0.25, 0)), Vector((-0.06, -0.18, 0))]
    end = [Vector((0.06, -0.16, 0)), Vector((0.05, -0.24, 0)), Vector((0.06, -0.32, 0))]
    pts = start + coil[1:] + end
    parts, P = SG.eye_rope("SR", pts, R, M, [
        {"len": 0.25, "width": 0.10, "turn": -12},
        {"len": 0.25, "width": 0.10, "turn": 14},
    ], lay=0.13, tracer_every=6)
    parts += strap(P, M, math.radians(25))
    S.group("SR", parts, (0, 0, 0), (0, 0, math.radians(-25)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    studio.frame_camera((0.45, 0.55, 0.08), elev_deg=34)
    studio.fit_frame(0.62, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
