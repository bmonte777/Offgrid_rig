"""Scrubba Wash Bag (standard), hero model (item: data/items/water/laundry-bag.json).

Size from one WebSearch (retailers): 54 x 32 cm laid flat, packs to 16 x 6 x 6 cm; 145-157 g from
the item. Green TPU-coated fabric (the green colourway), a clear window on the front showing the
flexible washboard's nodules inside, a roll-top closure (three rolls) with side-release buckles clipped
down to the side straps, and the air-release valve on the side. Shown standing as in use, closed and
puffed with a little air, so the window and washboard read. Depth when filled and the buckle sizes are
estimates. No logo.

Built from scripted geometry (no fitting free model): soft.pillow_bm body with the nodules displaced
into the window, sleepbag.lined (window colour and gloss blended by a point attribute), shapes for the
rolled top, buckles and valve, softgoods.webbing straps.
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - terlenka    https://polyhaven.com/a/terlenka     coated fabric weave (box-projected)

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/laundry_bag.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF, sleepbag as SB
for _m in (MAT, S, studio, SG, SF, SB):
    importlib.reload(_m)

ITEM = "laundry-bag"
BW, BD, BH = 0.32, 0.13, 0.37     # body after rolling the top three times (54 cm flat -> ~37 + roll)
GREEN = "#2c5f17"
RR = 0.022                        # rolled-top radius
WX, WZ0, WZ1 = 0.115, 0.055, 0.30  # window half-width and height range on the front
PITCH = 0.019                     # washboard nodule pitch


def _ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def body_bm():
    bm = SF.pillow_bm((BW, BD, BH), (0, 0, BH / 2), 0.035, bulge=0.004, bulge_sides=0.022, cuts=90)
    lw = bm.verts.layers.float.new("Lining")
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    for v in bm.verts:
        x, y, z = v.co
        # the top pinches flat into the rolled closure
        k = _ss(BH - 0.06, BH, z)
        v.co.y *= 1 - 0.75 * k
        if y < 0 and abs(x) < WX + 0.01 and WZ0 - 0.01 < z < WZ1 + 0.01:
            w = _ss(WX + 0.004, WX - 0.004, abs(x)) * _ss(WZ0 - 0.004, WZ0 + 0.004, z) * \
                _ss(WZ1 + 0.004, WZ1 - 0.004, z) * _ss(-0.02, -0.05, y)
            v[lw] = w
            # nodules of the washboard pressing through the clear film
            gx = math.cos(2 * math.pi * x / PITCH)
            gz = math.cos(2 * math.pi * (z + (PITCH / 2 if int(x / PITCH + 100) % 2 else 0)) / PITCH)
            bump = max(0.0, gx * gz) ** 1.5
            v.co.y -= 0.0055 * bump * w
    return bm


def buckle(name, M, female=True):
    """Side-release buckle half, lying in the XZ plane (strap along +Z), about 25 mm webbing."""
    if female:
        b = S.obj(f"{name}_F", S.rbox((0.032, 0.008, 0.030), (0, 0, 0.015), 0.004, 1, 4), M["buckle"])
    else:
        b = S.obj(f"{name}_M", S.rbox((0.030, 0.006, 0.026), (0, 0, -0.013), 0.006, 1, 5), M["buckle"])
    S.soften(b, 0.0012, 2, 30)
    return b


def build_model():
    S.clear_product()
    shell = SG.ph_fabric("LB_Shell", GREEN, "terlenka", tile=0.09, coord="Object", rough=(0.42, 0.6), nor=0.25,
                         sheen=0.0, tint_var=0.06, coat=0.15, spec=0.3)
    M = {
        "shell": SB.lined(shell, "#59615e", rough=0.3),
        "roll": SG.ph_fabric("LB_Roll", GREEN, "terlenka", tile=0.09, coord="Object", rough=(0.42, 0.6), nor=0.25,
                             sheen=0.0, tint_var=0.06, coat=0.15, spec=0.3),
        "web": SG.webbing_mat("LB_Web", "#161719", pitch=0.0011, strength=0.35),
        "buckle": MAT.plastic("LB_Buckle", "#1a1b1d", 0.45, 2500, 0.1),
        "valve": MAT.plastic("LB_Valve", "#202224", 0.4, 2500, 0.08),
        "thread": MAT.simple("LB_Thread", MAT.srgb("#2c4d1a"), 0.7),
    }
    body = S.obj("LB_Body", body_bm(), M["shell"])
    SF.wrinkle(body, 0.0035, 0.045)
    parts = [body]
    # rolled top: three turns of fabric as a flattened roll along X with spiral ends
    roll = S.obj("LB_Roll", S.cyl_bm(RR, BW + 0.004, (0, 0, 0), "X", 48), M["roll"])
    roll.scale = (1, 0.92, 1)
    S.soften(roll, 0.006, 3, 30)
    roll.location = (0, 0.004, BH + RR * 0.55)
    SF.wrinkle(roll, 0.0012, 0.03)
    parts.append(roll)
    for sx in (-1, 1):
        for k in range(1, 3):
            rr = RR * (0.35 + 0.3 * k)
            ring = [(sx * (BW / 2 + 0.0025), 0.004 + rr * math.cos(2 * math.pi * i / 40) * 0.92,
                     BH + RR * 0.55 + rr * math.sin(2 * math.pi * i / 40)) for i in range(41)]
            parts.append(SG.plain_tube(f"LB_Spiral{sx}{k}", ring, 0.0007, M["thread"], ring=6, smooth=False))
    # straps from the roll ends down each side to buckles clipped onto short side straps
    for sx in (-1, 1):
        xs = sx * (BW / 2 + 0.01)
        top = [(xs - sx * 0.006, 0.0, BH + RR * 1.2), (xs + sx * 0.004, 0.0, BH + RR * 0.4), (xs + sx * 0.003, 0.0, BH - 0.03),
               (xs + sx * 0.004, 0.0, BH - 0.06)]
        parts.append(SG.webbing(f"LB_StrapT{sx}", top, 0.025, 0.0018, M["web"], side=(0, 1, 0)))
        bm_ = buckle(f"LB_BuckM{sx}", M, female=False)
        bf_ = buckle(f"LB_BuckF{sx}", M, female=True)
        parts.append(S.group(f"LB_BuckleM{sx}", [bm_], (xs + sx * 0.006, 0.0, BH - 0.062), (0, 0, math.pi / 2)))
        parts.append(S.group(f"LB_BuckleF{sx}", [bf_], (xs + sx * 0.006, 0.0, BH - 0.105), (0, 0, math.pi / 2)))
        side = [(xs + sx * 0.004, 0.0, BH - 0.11), (xs + sx * 0.002, 0.0, BH - 0.15), (xs - sx * 0.001, 0.0, BH - 0.19)]
        parts.append(SG.webbing(f"LB_StrapS{sx}", side, 0.025, 0.0018, M["web"], side=(0, 1, 0)))
    # air-release valve high on the right side wall, toward the back
    vx = BW / 2 + 0.019
    v1 = S.obj("LB_ValveBase", S.cyl_bm(0.014, 0.004, (vx - 0.002, 0.02, BH - 0.15), "X", 32), M["valve"])
    v2 = S.obj("LB_ValveCap", S.cyl_bm(0.010, 0.007, (vx + 0.003, 0.02, BH - 0.15), "X", 28), M["valve"])
    for o in (v1, v2):
        S.soften(o, 0.001, 2, 30)
    parts += [v1, v2]
    S.group("LB", parts, (0, 0, 0), (0, 0, math.radians(-12)))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.55)
    build_model()
    studio.frame_camera((0.36, 0.2, 0.42), elev_deg=20)
    studio.fit_frame(0.60, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
