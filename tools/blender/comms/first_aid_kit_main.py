"""Lifesystems Mountain Leader Pro first-aid kit, hero model (item: data/items/comms/first-aid-kit-main.json).

Size: 290 x 190 x 110 mm, 1.13 kg (pick.dimensions_mm and weight_kg).
Shown closed, lying on its back (DESIGN.md: branded kits show the closed product): a stuffed
clamshell case in red ripstop nylon with a black binding seam and a two-way coil zip round the
middle, two metal sliders with cord pulls, a black webbing grab handle on the end, and the white
first-aid cross with the Lifesystems wordmark and model name printed on the lid. Wrinkles come
from a displace modifier on the pillowed case; the woven look from the shared fabric material.
No outside assets: the case is scripted (tools/blender/soft.py) with materials.fabric(); nothing
downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/first_aid_kit_main.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF
for _m in (MAT, S, studio, SF):
    importlib.reload(_m)

ITEM = "first-aid-kit-main"
W, D, H = 0.290, 0.190, 0.110
R = 0.022


def mats():
    return {
        "red": MAT.fabric("FA_Red", "#a3140f", 0.9, weave=2600, strength=0.35, sheen=0.25),
        "bind": MAT.fabric("FA_Bind", "#141415", 0.8, weave=3000, strength=0.2, sheen=0.3),
        "tape": MAT.fabric("FA_Tape", "#19191a", 0.8, weave=3000, strength=0.2, sheen=0.3),
        "web": MAT.fabric("FA_Web", "#151516", 0.75, weave=1400, strength=0.35, sheen=0.3),
        "zip": MAT.threaded("FA_Zip", "#1c1c1d", 0.45, 0.0011, "X"),
        "metal": MAT.metal("FA_Metal", "#5b5d60", 0.35),
        "pull": MAT.rubber("FA_Pull", "#1d1d1e", 0.6),
        "white": MAT.simple("FA_White", MAT.srgb("#efeeea"), 0.55),
        "grey": MAT.simple("FA_Grey", MAT.srgb("#bfbfbc"), 0.55),
        "thread": MAT.simple("FA_Thread", MAT.srgb("#2a0806"), 0.7),
    }


def build_model():
    S.clear_product()
    M = mats()
    zc = H * 0.52
    # two stuffed halves meeting at the zip line
    lo = SF.pillow("FA_Base", (W, D, zc + 0.006), (0, 0, (zc + 0.006) / 2), R, M["red"], bulge=0.004,
                   bulge_sides=0.004, cuts=56, wr=0.0018, wr_scale=0.018)
    hi_h = H - zc + 0.006
    lid = SF.pillow("FA_Lid", (W, D, hi_h), (0, 0, zc - 0.006 + hi_h / 2), R, M["red"], bulge=0.010,
                    bulge_sides=0.005, cuts=56, sag=0.003, wr=0.0024, wr_scale=0.017)
    # binding piping each side of the zip
    for k, dz in enumerate((-0.0055, 0.0055)):
        S.tube(f"FA_Pipe{k}", SF.rrect_pts(W / 2 + 0.0035, D / 2 + 0.0035, R, zc + dz, 10), 0.0028, M["bind"],
               smooth_pts=False, res=2, bevel_res=4)
    # piping round the lid's top panel and the base's bottom panel (on the rounded edge, mid-arc)
    k45 = R * (1 - math.cos(math.radians(45)))
    S.tube("FA_PipeTop", SF.rrect_pts(W / 2 - k45 + 0.0012, D / 2 - k45 + 0.0012, R * 0.7, H - k45 + 0.0015, 10),
           0.0024, M["red"], smooth_pts=False, res=2, bevel_res=4)
    SF.zip_loop("FA", W / 2 + 0.004, D / 2 + 0.004, R, zc, M, teeth_r=0.0020, tape_w=0.009)
    # two sliders meeting at the front right corner, pulls hanging down
    SF.zip_pull("FA_PullA", (0.070, -D / 2 - 0.0075, zc), M, 0.0, -1, 0.030)
    SF.zip_pull("FA_PullB", (0.088, -D / 2 - 0.0075, zc), M, 0.0, -1, 0.030)
    # webbing grab handle on the +X end, sewn at both ends, arched out
    hx = W / 2 + 0.006
    pts = [(hx - 0.002, -0.045, H * 0.70), (hx + 0.010, -0.038, H * 0.78), (hx + 0.018, 0.0, H * 0.80),
           (hx + 0.010, 0.038, H * 0.78), (hx - 0.002, 0.045, H * 0.70)]
    SF.ribbon("FA_Handle", pts, 0.020, 0.0018, M["web"], side=(0, 0, 1))
    for k, y in enumerate((-0.052, 0.052)):
        S.obj(f"FA_HTab{k}", S.rbox((0.003, 0.022, 0.026), (hx - 0.001, y, H * 0.70), 0.002, 0, 4), M["web"])
    # print on the lid, projected onto the bulged, wrinkled top
    zt = H + 0.02
    SF.disc_decal("FA_CrossBg", 0.026, (-0.072, 0.010, zt), M["white"], lid, 0.0003)
    SF.cross_decal("FA_Cross", 0.034, 0.011, (-0.072, 0.010, zt), M["red"], lid, 0.0006)
    for nm, body, sz, y, col, sp in (("FA_Brand", "lifesystems", 0.030, 0.018, "white", 1.0),
                                     ("FA_Model", "MOUNTAIN LEADER PRO", 0.0105, -0.010, "white", 1.15),
                                     ("FA_Sub", "FIRST AID KIT", 0.0080, -0.028, "grey", 1.3)):
        SF.stick(SF.ttext(nm, body, sz, (0.038, y, zt), M[col], spacing=sp), lid, 0.0004)

def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.70, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
