"""Rab Ascent -12C/10F, Regular, hero model (item: data/items/sleep/adult-sleeping-bag.json).

Size from one WebSearch (retailer spec tables): 215 cm long, 80 cm shoulder width (Regular); packed
220 x 300 mm dia from the item; 1.44 kg. Colour Tempest Blue shell with a Maya Blue lining (the main
colourway listed). Shown partly unrolled as asked for soft goods: the head end lies open with the hood
and its lined opening, horizontal baffles across the top and the 3/4 side zip on the near side, the
foot half rolled up loosely; the stuffed stuff sack stands in front so the packed size reads.
Loft (about 14 cm lying loose) and flattened widths are estimates. No logo.

Built from scripted geometry (no fitting free model): sleepbag.Bag (flattened-tube bag with baffle
dents, a lined hood opening and a spiral-rolled foot) and sleepbag.stuff_sack, softgoods.ripstop_mat.
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - terlenka    https://polyhaven.com/a/terlenka     fine weave under the ripstop grid (shell)
  - bi_stretch  https://polyhaven.com/a/bi_stretch   brushed lining and cord

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/sleep/adult_sleeping_bag.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF, sleepbag as SB
for _m in (MAT, S, studio, SG, SF, SB):
    importlib.reload(_m)

ITEM = "adult-sleeping-bag"
L = 2.15


def mats():
    return {
        "shell": SB.lined(SG.ripstop_mat("AB_Shell", "#17223e", cell=0.005, rough=0.66, coat=0.03, sheen=0.18,
                                         spec=0.26), "#2d79bd"),
        "sack": SG.ripstop_mat("AB_SackFab", "#17223e", cell=0.005, rough=0.66, coat=0.03, sheen=0.18, spec=0.26),
        "lining": SG.ph_fabric("AB_Lining", "#2d79bd", "bi_stretch", tile=0.06, rough=(0.55, 0.8), nor=0.4,
                               sheen=0.4, tint_var=0.1),
        "zip": MAT.plastic("AB_ZipTeeth", "#14161a", 0.45, 3000, 0.1),
        "tape": SG.webbing_mat("AB_ZipTape", "#1a2238", pitch=0.0008, strength=0.2),
        "metal": MAT.metal("AB_Slider", "#2b2d30", 0.35),
        "pull": MAT.rubber("AB_Pull", "#1b1c1e", 0.6),
        "cord": SG.ph_fabric("AB_Cord", "#2d79bd", "bi_stretch", tile=0.01, rough=(0.6, 0.8), nor=0.8),
        "lock": MAT.plastic("AB_Lock", "#1a1b1d", 0.5, 2000, 0.1),
    }


def bag():
    return SB.Bag(L, width=[(0, 0.58), (0.25, 0.68), (0.55, 0.78), (1.1, 0.70), (1.7, 0.56), (L, 0.48)],
                  height=[(0, 0.13), (0.3, 0.15), (0.6, 0.16), (1.5, 0.13), (L, 0.11)],
                  end_r=(0.16, 0.12), baffles=(0.42, 2.0, 0.145, 0.42), hood=(0.20, 0.13, 0.165, 0.05),
                  roll_at=1.0, roll_h=0.058, sway=0.025, p_side=2.3, p_top=1.7, p_bot=5.0,
                  bottom_baffles=0.85, lip=0.012, squash=0.9)


def build_model():
    S.clear_product()
    M = mats()
    B = bag()
    parts = [B.build("AB_Bag", M["shell"], nv=128)]
    SB.puckers(parts[0], 0.0045, 0.028)
    # 3/4 side zip on the near (-Y) side, from below the hood down the bag (into the roll)
    zp = B.path(0.32, 1.62, math.pi, off=0.0015)
    coil = S.tube("AB_ZipCoil", zp, 0.0022, M["zip"], smooth_pts=False, res=2, bevel_res=4)
    tape = S.tube("AB_ZipTape", B.path(0.32, 1.62, math.pi, off=0.0006), 1.0, M["tape"], smooth_pts=False, res=2,
                  bevel_res=0)
    tape.data.bevel_depth = 0.0
    tape.data.extrude = 0.006
    tape.data.use_fill_caps = False
    tape.rotation_euler = (0, 0, 0)
    parts += [coil, tape]
    p = B.pos(0.33, math.pi, 0.004)
    parts.append(SF.zip_pull("AB_Pull", tuple(p), M, rot_z=0.0, hang=-1, length=0.03))
    # hood drawcord: two cord ends with a cord lock coming out of the lip on the near side
    a = B.pos(0.25, math.pi * 0.62, 0.004)
    c1 = [tuple(a), tuple(a + Vector((0.02, -0.05, -0.01))), tuple(a + Vector((0.045, -0.09, -0.04)))]
    parts.append(S.tube("AB_HoodCord", c1, 0.0016, M["cord"]))
    parts += SB.cord_lock("AB_HoodLock", tuple(a + Vector((0.05, -0.10, -0.05))), M["lock"], M["lock"],
                          rot=(math.radians(70), 0, math.radians(30)), size=0.02)
    # stuff sack standing in front of the flat head half, drawcord and lock lying on its domed top
    D, H, rz, sl = 0.22, 0.27, 0.4, Vector((0.62, -0.66, 0.0))
    parts.append(SB.stuff_sack("AB_Sack", D, H, M["sack"], tuple(sl), rot_z=rz, seed=5, collar=0.03))
    th = math.radians(-78)

    def sp(dth, z, off=0.0025):
        q = SB.sack_pt(D, H, th + dth, z, off)
        return sl + Vector((q.x * math.cos(rz) - q.y * math.sin(rz), q.x * math.sin(rz) + q.y * math.cos(rz), q.z))
    cord = [Vector((sl.x, sl.y, H + 0.012)), sp(0.0, H + 0.004), sp(0.03, H - 0.02), sp(0.06, H - 0.045)]
    parts.append(S.tube("AB_SackCord", [tuple(c) for c in cord], 0.0018, M["cord"]))
    lk = sp(0.07, H - 0.058, 0.009)
    parts += SB.cord_lock("AB_SackLock", tuple(lk), M["lock"], M["lock"],
                          rot=(math.radians(62), 0, rz + th + math.pi / 2), size=0.022)
    tail = [sp(0.08, H - 0.075), sp(0.11, H - 0.09), sp(0.16, H - 0.105)]
    parts.append(S.tube("AB_SackTail", [tuple(c) for c in tail], 0.0018, M["cord"]))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.3)
    build_model()
    S.center_layout()
    studio.frame_camera((1.3, 1.0, 0.35), elev_deg=20)
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
