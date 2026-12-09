"""Lazer Lamps Utility-25 hero model (item: data/items/vehicle/ditch-lights.json; the same render is used
on the rear-work-light and scene-lights pages, so it shows one clean lamp).

Size: 80 x 56 x 80 mm (W x D x H, pick.dimensions_mm), 0.36 kg.
Built from the maker's product photos: compact rounded-square die-cast aluminium housing in black,
flat clear polycarbonate front lens over a chrome reflector panel with six LED cups (3 x 2), small
white LAZER print on the lens, cooling fins across the back, single stud mount on a black foot under
the lamp and the sealed cable exit at the back. The LED count and reflector pattern are simplified.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/vehicle/ditch_lights.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, lights as L
for _m in (MAT, S, studio, L):
    importlib.reload(_m)

ITEM = "ditch-lights"
W, H = 0.080, 0.074          # housing face (the foot makes up the 80 mm height)
DB = 0.034                   # main body depth; fins take the rest of the 56 mm


def build_model():
    S.clear_product()
    M = L.mats("U25")
    p = []
    # lamp built face-up: front at z = 0, body toward -z, top +y.  Centre of the face at y = 0.
    body = S.obj("U25_Body", S.rbox((W, H, DB), (0, 0, -DB / 2), 0.013, axis=2, segs=10), M["cast"])
    S.cut(body, S.rbox((W - 0.011, H - 0.011, 0.024), (0, 0, -0.0005), 0.008, axis=2), "U25_Recess")
    S.soften(body, 0.0025, 4)
    p.append(body)
    # front bezel lip and recess
    bez = S.obj("U25_Bezel", S.rbox((W - 0.004, H - 0.004, 0.003), (0, 0, 0.0005), 0.011, axis=2), M["house"])
    S.cut(bez, S.rbox((W - 0.011, H - 0.011, 0.02), (0, 0, 0), 0.008, axis=2), "U25_BezelCut")
    S.soften(bez, 0.0008, 2)
    p.append(bez)
    # reflector panel with 3 x 2 cups
    panel = S.obj("U25_Panel", S.rbox((W - 0.011, H - 0.011, 0.001), (0, 0, -0.0105), 0.008, axis=2),
                  M["chrome"])
    p.append(panel)
    for i, x in enumerate((-0.022, 0.0, 0.022)):
        for j, y in enumerate((-0.0105, 0.0125)):
            r = 0.0108
            c = L.cup(f"U25_Cup{i}{j}", r, 0.009, (x, y, -0.0195), M)
            p.append(c)
            p += L.led(f"U25_LED{i}{j}", (x, y, -0.0190), M, 0.0046)
            # thin chrome ring flush with the panel
            ring = S.obj(f"U25_Ring{i}{j}", S.cyl_bm(r + 0.0006, 0.0006, (x, y, -0.0102), "Z", 48), M["chrome"])
            S.cut(ring, S.cyl_bm(r, 0.01, (x, y, -0.0102), "Z", 48), f"U25_RingCut{i}{j}")
            p.append(ring)
    S.cut(panel, S.merge_bm([S.cyl_bm(0.0108, 0.01, (x, y, -0.0105), "Z", 48)
                             for x in (-0.022, 0.0, 0.022) for y in (-0.0105, 0.0125)]), "U25_PanelCut")
    # clear lens
    lens = S.obj("U25_Lens", S.rbox((W - 0.010, H - 0.010, 0.0035), (0, 0, -0.0005), 0.0085, axis=2), M["lens"])
    S.soften(lens, 0.0006, 2)
    p.append(lens)
    # small LAZER print on the lens, bottom centre
    p.append(S.text("U25_Logo", "LAZER", "ariblk.ttf", 0.0052, (0, -0.0300, 0.0013), M["print"],
                    align="CENTER", facing="+Z", spacing=1.15, extrude=0.00005))
    # rear fins (across the back, running top to bottom)
    for k in range(6):
        x = -0.025 + k * 0.010
        f = S.obj(f"U25_Fin{k}", S.rbox((0.0032, H - 0.020, 0.020), (x, 0, -DB - 0.009), 0.0014, axis=1),
                  M["cast"])
        S.soften(f, 0.0008, 2)
        p.append(f)
    p.append(S.obj("U25_FinBase", S.rbox((W - 0.016, H - 0.014, 0.004), (0, 0, -DB - 0.001), 0.009, axis=2),
                   M["cast"]))
    # cable gland and short lead out the back
    p.append(S.obj("U25_Gland", S.cyl_bm(0.0042, 0.006, (0, 0.017, -DB - 0.021), "Z", 32), M["rub"]))
    p.append(S.tube("U25_Cable", [(0, 0.017, -DB - 0.023), (0, 0.016, -DB - 0.040), (0.004, 0.004, -DB - 0.052),
                                  (0.010, -0.012, -DB - 0.055)], 0.0028, M["rub"]))
    # mounting foot under the lamp and stainless stud with nut
    foot = S.obj("U25_Foot", S.rbox((0.026, 0.008, 0.022), (0, -H / 2 - 0.003, -DB / 2 - 0.004), 0.004, axis=1),
                 M["cast"])
    S.soften(foot, 0.0012, 3)
    p.append(foot)
    p.append(S.obj("U25_Stud", S.cyl_bm(0.004, 0.012, (0, -H / 2 - 0.008, -DB / 2 - 0.004), "Y", 24),
                   MAT.threaded("U25_Thread", "#c4c7ca", 0.25, 0.00125, "Y")))
    p.append(S.obj("U25_Washer", S.cyl_bm(0.0085, 0.0012, (0, -H / 2 - 0.0076, -DB / 2 - 0.004), "Y", 40),
                   M["steel"]))
    # lamp: front to -Y, turned a little toward the camera; foot on the floor
    S.group("U25", p, loc=(0, 0, H / 2 + 0.014), rot=(math.radians(90), 0, math.radians(-4)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.3)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.62, 0.78)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
