"""Unihedron SQM-L sky-quality meter (with lens), hero model (item: data/items/astro/sky-quality-meter.json).

95 x 60 x 40 mm overall (pick.dimensions_mm), lens included. Built from the Unihedron product
photos: black ABS hand-held enclosure in two halves with a parting line and rounded edges, the
narrow-field lens in a short black barrel on the front end, a white top label with the LCD
window (reading in mag/arcsec2) and the round push button; screw bosses on the base.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/sky_quality_meter.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "sky-quality-meter"
W, L, H = 0.060, 0.095, 0.040     # overall; the box is L - LENS long
LENS = 0.007


def build_model():
    S.clear_product()
    abs_ = MAT.plastic("SQ_Abs", "#121315", 0.66, 3000, 0.08)
    seam = MAT.simple("SQ_Seam", (0.005, 0.005, 0.005, 1), 0.7)
    label = MAT.plastic("SQ_Label", "#eceae4", 0.55, 1500, 0.02)
    ink = MAT.simple("SQ_Ink", "#1b1c1e", 0.5)
    blue = MAT.simple("SQ_InkBlue", "#1e4f9a", 0.5)
    lcd_bg = MAT.simple("SQ_Lcd", "#a7ae9c", 0.25, coat=0.6)
    lcd_ink = MAT.simple("SQ_LcdInk", "#1d211c", 0.4)
    glass = MAT.simple("SQ_LensGlass", "#0b1420", 0.04, coat=1.0)
    red = MAT.plastic("SQ_Btn", "#b3201c", 0.38, 2400, 0.03)
    steel = MAT.metal("SQ_Screw", "#9a9da0", 0.35)

    bl = L - LENS
    yc = LENS / 2              # box centre (lens sits at the -Y end)
    hh = H / 2
    for k, z0 in enumerate((0.0, hh)):
        bm = S.rbox((W, bl, hh - 0.0003), (0, yc, z0 + hh / 2), 0.008, 2, 10)
        top = (k == 1)
        zz = z0 + hh - 0.0003 if top else z0
        S.round_edges(bm, 0, 0.005, 5, pick=lambda e, zz=zz: abs(e.verts[0].co.z - zz) < 1e-4)
        S.round_edges(bm, 1, 0.005, 5, pick=lambda e, zz=zz: abs(e.verts[0].co.z - zz) < 1e-4)
        S.soften(S.obj(f"SQ_Half_{k}", bm, abs_), 0.0006, 2, 30)
    S.obj("SQ_Seam", S.rbox((W - 0.001, bl - 0.001, 0.0008), (0, yc, hh - 0.00015), 0.0075, 2, 10), seam)
    # lens barrel on the front end
    fy = yc - bl / 2
    zl = hh
    S.soften(S.obj("SQ_LensBoss", S.cyl_bm(0.0140, 0.003, (0, fy - 0.0012, zl), "Y", 48), abs_), 0.0006, 2, 35)
    barrel = S.obj("SQ_Barrel", S.cyl_bm(0.0115, LENS, (0, fy - LENS / 2, zl), "Y", 48), abs_)
    S.cut(barrel, S.cyl_bm(0.0085, 0.006, (0, fy - LENS, zl), "Y", 48), "SQ_Barrel_cut")
    S.soften(barrel, 0.0006, 2, 35)
    S.obj("SQ_Glass", S.cyl_bm(0.0085, 0.001, (0, fy - LENS + 0.0035, zl), "Y", 48), glass)
    # top label, LCD and button
    zt = H - 0.0003
    S.plate("SQ_LabelPlate", W - 0.014, bl - 0.016, (0, yc, zt), label, facing="+Z", thick=0.00025, r=0.003)
    zp = zt + 0.00026
    S.plate("SQ_LcdWin", 0.034, 0.014, (0, yc + 0.018, zp), ink, facing="+Z", thick=0.0002, r=0.001)
    S.plate("SQ_LcdBg", 0.031, 0.011, (0, yc + 0.018, zp + 0.0002), lcd_bg, facing="+Z", thick=0.0001)
    S.text("SQ_Reading", "21.38", "consola.ttf", 0.0085, (0.001, yc + 0.0145, zp + 0.0003), lcd_ink, align="CENTER",
           facing="+Z", extrude=0.00005)
    S.text("SQ_Name", "SKY QUALITY METER", "segoeuib.ttf", 0.0036, (0, yc + 0.0065, zp), ink, align="CENTER",
           facing="+Z", spacing=1.1, extrude=0.00005)
    S.text("SQ_Model", "SQM-L", "segoeuib.ttf", 0.0062, (0, yc - 0.0025, zp), blue, align="CENTER", facing="+Z",
           extrude=0.00005)
    S.text("SQ_Maker", "Unihedron", "segoeuii.ttf", 0.0032, (-0.0195, yc - 0.0335, zp), ink, align="LEFT", facing="+Z",
           extrude=0.00005)
    S.text("SQ_Push", "PUSH", "segoeuib.ttf", 0.0026, (0.0085, yc - 0.0232, zp), ink, align="LEFT",
           facing="+Z", extrude=0.00005)
    S.soften(S.obj("SQ_Button", S.cyl_bm(0.0050, 0.0022, (0, yc - 0.022, zt + 0.0011), "Z", 40), red), 0.0007, 2, 35)
    S.obj("SQ_BtnRing", S.cyl_bm(0.0060, 0.0004, (0, yc - 0.022, zt + 0.0003), "Z", 40), ink)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.2)
    build_model()
    studio.frame_camera((W, L, H))
    studio.fit_frame(0.70, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
