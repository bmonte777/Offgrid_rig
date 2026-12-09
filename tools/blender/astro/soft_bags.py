"""Oklop padded bags for mount, refractor and tracker, hero model (item: data/items/astro/soft-bags.json).

The item is the set of three Oklop padded bags (mount bag, refractor bag, tracker bag); sizes depend on
the owner's gear and none are given, so typical sizes are used: refractor bag about 680 x 220 x 220 mm
(an 80-100 mm refractor), mount bag about 420 x 320 x 300 mm (a mid-size EQ head), tracker bag about
300 x 220 x 160 mm. Each is a padded black Cordura-type case with a wrap-round zip lid, grey edge piping
and webbing carry handles; the long refractor bag also has a shoulder strap on D-rings. Shown as a set:
the long bag behind, the mount and tracker bags in front. Sizes, piping colour and handle layout are
estimates. No logo.

Built from scripted geometry (soft.pillow cases, soft.zip_loop / zip_pull, softgoods.webbing). No
fitting free model.
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - rough_linen https://polyhaven.com/a/rough_linen  Cordura-like weave (box-projected)

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/soft_bags.py").read())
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

ITEM = "soft-bags"


def mats():
    return {
        "body": SG.ph_fabric("SB_Body", "#1e1f21", "rough_linen", tile=0.07, coord="Object", rough=(0.75, 0.92), nor=0.6,
                             sheen=0.15, tint_var=0.1, spec=0.2),
        "pipe": SG.webbing_mat("SB_Pipe", "#55595d", pitch=0.0009, strength=0.3, sheen=0.1),
        "web": SG.webbing_mat("SB_Web", "#131415", pitch=0.0011, strength=0.35, sheen=0.06),
        "zip": MAT.plastic("SB_Zip", "#111213", 0.4, 3000, 0.08),
        "tape": MAT.fabric("SB_Tape", "#141516", rough=0.85),
        "metal": MAT.metal("SB_Metal", "#2a2b2d", 0.35),
        "pull": MAT.rubber("SB_Pull", "#18191a", 0.7),
        "ring": MAT.metal("SB_Ring", "#2c2d2f", 0.3),
        "clip": MAT.plastic("SB_Clip", "#17181a", 0.45, 2500, 0.08),
    }


def case(prefix, W, D, H, M, seed=1, handles="top", strap=False):
    """Padded zip-lid case W (x) x D (y) x H, standing on the floor at the origin. Returns objects."""
    r = min(0.035, H * 0.18)
    objs = []
    body = SF.pillow(f"{prefix}_Body", (W, D, H), (0, 0, H / 2), r, M["body"], bulge=0.008, bulge_sides=0.010,
                     cuts=70, sag=0.006, wr=0.0025, wr_scale=0.06)
    objs.append(body)
    zc = H - 0.045
    objs.append(SF.zip_loop(prefix, W / 2 + 0.006, D / 2 + 0.006, r + 0.004, zc, M, teeth_r=0.0024, tape_w=0.012))
    objs.append(bpy.data.objects[f"{prefix}_ZipTape"])
    # grey piping round the lid and base edges
    for k, z in enumerate((H - 0.012, 0.014)):
        pts = SF.rrect_pts(W / 2 - 0.004, D / 2 - 0.004, r - 0.002, z, 10)
        objs.append(SG.plain_tube(f"{prefix}_Pipe{k}", pts, 0.0035, M["pipe"], ring=10, smooth=False))
    objs.append(SF.zip_pull(f"{prefix}_PullA", (W * 0.12, -D / 2 - 0.0085, zc), M, 0.0, -1, 0.034))
    objs.append(SF.zip_pull(f"{prefix}_PullB", (W * 0.12 + 0.02, -D / 2 - 0.0085, zc), M, 0.0, -1, 0.034))
    for o in list(bpy.data.collections["Product"].objects):
        if o.name.startswith(f"{prefix}_Pull") and o not in objs:
            objs.append(o)
    if handles == "top":
        # one webbing handle across the lid, sewn down at both ends
        L = min(0.22, W * 0.5)
        pts = [(-L / 2 - 0.03, 0, H + 0.004), (-L / 2, 0, H + 0.006), (-L / 4, 0, H + 0.035), (0, 0, H + 0.04),
               (L / 4, 0, H + 0.035), (L / 2, 0, H + 0.006), (L / 2 + 0.03, 0, H + 0.004)]
        objs.append(SG.webbing(f"{prefix}_Handle", pts, 0.03, 0.0025, M["web"], side=(0, 1, 0)))
    elif handles == "pair":
        # two handles from the long sides meeting over the lid, wrapped together by a grip
        for sy in (-1, 1):
            pts = [(-0.11, sy * (D / 2 + 0.003), H - 0.07), (-0.11, sy * (D / 2 + 0.004), H - 0.02),
                   (-0.08, sy * 0.04, H + 0.05), (0.0, sy * 0.012, H + 0.065), (0.08, sy * 0.04, H + 0.05),
                   (0.11, sy * (D / 2 + 0.004), H - 0.02), (0.11, sy * (D / 2 + 0.003), H - 0.07)]
            objs.append(SG.webbing(f"{prefix}_Handle{sy}", pts, 0.03, 0.0025, M["web"],
                                   side=lambda i, p, t: Vector((0, 0, 1)).cross(t).normalized().cross(t)))
        grip = S.obj(f"{prefix}_Grip", S.rbox((0.11, 0.05, 0.03), (0, 0, H + 0.068), 0.012, 0, 6), M["web"])
        S.soften(grip, 0.002, 2, 30)
        objs.append(grip)
    if strap:
        # shoulder strap from D-rings on the ends, lying back over the lid
        for sx in (-1, 1):
            ring = S.obj(f"{prefix}_DRing{sx}", S.cyl_bm(0.016, 0.004, (0, 0, 0), "X", 24), M["ring"])
            ring.location = (sx * (W / 2 + 0.008), 0, H - 0.02)
            objs.append(ring)
        pts = [(-W / 2 - 0.012, 0, H - 0.02), (-W / 2 - 0.006, 0.02, H + 0.004), (-W / 2 + 0.05, 0.06, H + 0.012),
               (-0.1, 0.085, H + 0.013), (0.12, 0.075, H + 0.013), (W / 2 - 0.05, 0.05, H + 0.012),
               (W / 2 + 0.006, 0.02, H + 0.004), (W / 2 + 0.012, 0, H - 0.02)]
        objs.append(SG.webbing(f"{prefix}_Strap", pts, 0.038, 0.0028, M["web"], side=(0, 1, 0)))
        pad = S.obj(f"{prefix}_StrapPad", S.rbox((0.18, 0.06, 0.012), (0, 0, 0), 0.006, 0, 6), M["body"])
        pad.location = (0.01, 0.08, H + 0.02)
        pad.rotation_euler = (0, 0, math.radians(-4))
        S.soften(pad, 0.003, 2, 30)
        objs.append(pad)
    return objs


def build_model():
    S.clear_product()
    M = mats()
    ref = case("SB_Ref", 0.68, 0.22, 0.22, M, seed=1, handles="pair", strap=True)
    S.group("SB_RefG", ref, (0.0, 0.26, 0), (0, 0, math.radians(4)))
    mnt = case("SB_Mount", 0.42, 0.32, 0.30, M, seed=2, handles="top")
    S.group("SB_MountG", mnt, (-0.17, -0.12, 0), (0, 0, math.radians(-10)))
    trk = case("SB_Track", 0.30, 0.22, 0.16, M, seed=3, handles="top")
    S.group("SB_TrackG", trk, (0.27, -0.16, 0), (0, 0, math.radians(18)))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.8)
    build_model()
    studio.frame_camera((0.85, 0.8, 0.32), elev_deg=20)
    studio.fit_frame(0.72, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
