"""Sea to Summit Trash Dry Bag 10 L, hero model (item: data/items/water/trash-dry-bag.json).

Size from the item: 285 x 130 x 280 mm closed; 70D PU-coated nylon with welded seams, takes a
standard bin liner. Shown standing as it hangs by the camper door: an oval-based bag, the top rolled
three times and the roll ends buckled together into a carry handle over the top, two webbing lash
straps with side-release buckles down the back for strapping it to a bar or wheel, and a grab loop at
the base. A black welded base panel. The colour (dark grey body, black trim) and strap
layout are estimates. No logo.

Built from scripted geometry (soft.pillow_bm body as in the B13 laundry bag, shapes for the roll and
buckles, softgoods.webbing straps). No fitting free model.
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - terlenka    https://polyhaven.com/a/terlenka     coated nylon weave (box-projected)

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/trash_dry_bag.py").read())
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

ITEM = "trash-dry-bag"
BW, BD, BH = 0.285, 0.13, 0.235   # body below the roll (total height with roll and handle ~280)
GREY = "#45494d"
RR = 0.021


def _ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def body_bm():
    bm = SF.pillow_bm((BW, BD, BH), (0, 0, BH / 2), 0.04, bulge=0.003, bulge_sides=0.007, cuts=100)
    lw = bm.verts.layers.float.new("Lining")
    for v in bm.verts:
        v[lw] = _ss(0.034, 0.028, v.co.z)       # black welded base panel
        x, y, z = v.co
        # oval base: round the plan toward an ellipse low down, pinch flat at the roll on top
        k = _ss(BH - 0.07, BH, z)
        v.co.y *= 1 - 0.78 * k
        v.co.x *= 1 + 0.02 * k
        # a slight sag of the soft wall under the liner's weight
        v.co.y *= 1 + 0.03 * math.sin(math.pi * min(1.0, z / (BH - 0.02)))
        # soft vertical creases in the wall, fading toward the base
        # V creases gathered into the roll, fading down the wall
        cr = 0.0026 * math.sin(x * 2 * math.pi / 0.083 + 0.8) + 0.0017 * math.sin(x * 2 * math.pi / 0.037 + 2.1 + 9 * z)
        v.co.y += cr * (0.6 + 0.4 * math.sin(x * 13 + 1)) * _ss(BH - 0.12 + 0.03 * math.sin(x * 21), BH - 0.02, z) *             (1 if y < 0 else -1)
    return bm


def buckle(name, M, female=True, w=0.025):
    if female:
        b = S.obj(f"{name}_F", S.rbox((w + 0.007, 0.008, 0.030), (0, 0, 0.015), 0.004, 1, 4), M["buckle"])
    else:
        b = S.obj(f"{name}_M", S.rbox((w + 0.005, 0.006, 0.026), (0, 0, -0.013), 0.006, 1, 5), M["buckle"])
    S.soften(b, 0.0012, 2, 30)
    return b


def build_model():
    S.clear_product()
    M = {
        "shell": SG.ph_fabric("TD_Shell", GREY, "terlenka", tile=0.07, coord="Object", rough=(0.5, 0.68), nor=0.35,
                              sheen=0.05, tint_var=0.08, coat=0.12, spec=0.28),
        "web": SG.webbing_mat("TD_Web", "#141516", pitch=0.0011, strength=0.35, sheen=0.05),
        "buckle": MAT.plastic("TD_Buckle", "#18191b", 0.45, 2500, 0.1),
        "trim": MAT.simple("TD_Trim", MAT.srgb("#16171a"), 0.7),
    }
    body = S.obj("TD_Body", body_bm(), SB.lined(M["shell"], "#151618", rough=0.6))
    SF.wrinkle(body, 0.003, 0.08, 3)
    parts = [body]
    # welded side seams (a thin raised tape up each end)
    for sx in (-1, 1):
        sp = [(sx * (BW / 2 + 0.006), 0.0, z) for z in (0.03, 0.08, 0.14, BH - 0.05)]
        parts.append(SG.webbing(f"TD_Seam{sx}", sp, 0.009, 0.0012, M["trim"], side=(0, 1, 0)))
    # rolled top
    roll = S.obj("TD_Roll", S.cyl_bm(RR, BW - 0.01, (0, 0, 0), "X", 48), M["shell"])
    roll.scale = (1, 0.9, 1)
    S.soften(roll, 0.006, 3, 30)
    roll.location = (0, 0.0, BH + RR * 0.5)
    SF.wrinkle(roll, 0.0015, 0.03, 4)
    parts.append(roll)
    # stiffener strip ends and the roll's spiral ends
    for sx in (-1, 1):
        for k in range(1, 3):
            rr = RR * (0.35 + 0.3 * k)
            ring = [(sx * (BW / 2 - 0.0035), rr * math.cos(2 * math.pi * i / 40) * 0.9,
                     BH + RR * 0.5 + rr * math.sin(2 * math.pi * i / 40)) for i in range(41)]
            parts.append(SG.plain_tube(f"TD_Spiral{sx}{k}", ring, 0.0007, M["trim"], ring=6, smooth=False))
    # roll ends -> straps rising to a buckle over the top centre (carry handle)
    hz = BH + RR * 0.5
    for sx in (-1, 1):
        x0 = sx * (BW / 2 - 0.002)
        pts = [(x0, 0, hz - 0.02), (x0 + sx * 0.006, 0, hz + 0.01), (sx * 0.11, 0, hz + 0.045),
               (sx * 0.05, 0, hz + 0.058), (sx * 0.025, 0, hz + 0.06)]
        parts.append(SG.webbing(f"TD_Handle{sx}", pts, 0.025, 0.0018, M["web"], side=(0, 1, 0)))
    bm_ = buckle("TD_TopM", M, False)
    bf_ = buckle("TD_TopF", M, True)
    parts.append(S.group("TD_TopBuckleM", [bm_], (0.025, 0, hz + 0.06), (0, math.pi / 2, 0)))
    parts.append(S.group("TD_TopBuckleF", [bf_], (0.024, 0, hz + 0.06), (0, -math.pi / 2, 0)))
    # two lash straps down the back with buckles part way
    for sx in (-1, 1):
        xs = sx * 0.075
        yb = BD / 2 * 1.04 + 0.002
        up = [(xs, yb - 0.004, BH - 0.035), (xs, yb, BH - 0.07), (xs, yb + 0.002, BH - 0.12)]
        parts.append(SG.webbing(f"TD_LashU{sx}", up, 0.025, 0.0018, M["web"], side=(1, 0, 0)))
        bm2 = buckle(f"TD_LashM{sx}", M, False)
        bf2 = buckle(f"TD_LashF{sx}", M, True)
        parts.append(S.group(f"TD_LashBM{sx}", [bm2], (xs, yb + 0.004, BH - 0.122), (0, 0, 0)))
        parts.append(S.group(f"TD_LashBF{sx}", [bf2], (xs, yb + 0.004, BH - 0.165), (0, 0, 0)))
        lo = [(xs, yb + 0.003, BH - 0.168), (xs, yb + 0.004, 0.09), (xs, yb, 0.03), (xs, yb - 0.01, 0.006)]
        parts.append(SG.webbing(f"TD_LashL{sx}", lo, 0.025, 0.0018, M["web"], side=(1, 0, 0)))
    # grab loop at the base of the front
    gl = []
    for i in range(17):
        a = math.pi * i / 16
        gl.append((0.025 * math.cos(a), -BD / 2 * 1.04 - 0.002 - 0.012 * math.sin(a), 0.03 + 0.004 * math.sin(a)))
    parts.append(SG.webbing("TD_Grab", gl, 0.02, 0.0018, M["web"], side=(0, 0, 1)))
    S.group("TD", parts, (0, 0, 0), (0, 0, math.radians(12)))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.45)
    build_model()
    studio.frame_camera((0.3, 0.16, 0.32), elev_deg=20)
    studio.fit_frame(0.55, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
