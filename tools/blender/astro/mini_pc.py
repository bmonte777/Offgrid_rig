"""MeLE Quieter 4C fanless mini-PC (Intel N100), hero model (item: data/items/astro/mini-pc.json).

131 x 81 x 18.3 mm (pick.dimensions_mm). Built from the MeLE product photos: dark-grey brushed
aluminium top shell with rounded corners and a printed MeLE logo, black plastic base with side
vent slots and rubber feet. The rear I/O end faces the camera: USB-C PD power in, two HDMI,
gigabit RJ45, USB-A and the microSD slot.
Shared parts: shapes port helpers.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/mini_pc.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "mini-pc"
W, L, H = 0.081, 0.131, 0.0183      # x (I/O end width), y (length), z
ZB = 0.0015                          # feet
BASE = 0.0050                        # plastic base height


def hdmi_bm(x, y, z, grow=0.0):
    """HDMI trapezoid outline extruded along Y."""
    import bmesh
    from mathutils import Vector
    w, w2, h = 0.0150 + grow, 0.0106 + grow, 0.0056 + grow
    bm = bmesh.new()
    pts = [(-w / 2, h / 2), (w / 2, h / 2), (w / 2, -h / 2 + 0.0016), (w2 / 2, -h / 2), (-w2 / 2, -h / 2),
           (-w / 2, -h / 2 + 0.0016)]
    vs_f = [bm.verts.new(Vector((x + px, y - 0.003, z + pz))) for px, pz in pts]
    vs_b = [bm.verts.new(Vector((x + px, y + 0.004, z + pz))) for px, pz in pts]
    bm.faces.new(list(reversed(vs_f)))
    bm.faces.new(vs_b)
    n = len(pts)
    for i in range(n):
        bm.faces.new((vs_f[i], vs_f[(i + 1) % n], vs_b[(i + 1) % n], vs_b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def build_model():
    S.clear_product()
    M = S.port_mats("PC")
    top_m = MAT.anodised("PC_Top", "#3b3e43", 0.40, 0.06)
    base_m = MAT.plastic("PC_Base", "#151618", 0.5, 2600, 0.05)
    prt = MAT.simple("PC_Print", "#c9ccd0", 0.4, metallic=0.6)
    prt_w = MAT.simple("PC_PrintW", "#e3e5e8", 0.5)
    rubber = MAT.rubber("PC_Rubber", "#111213", 0.85)
    led = MAT.emissive("PC_Led", "#4fb6ff", 6)

    # plastic base with vent slots on the long sides
    zb0 = ZB
    base = S.obj("PC_BasePart", S.rbox((W - 0.0006, L - 0.0006, BASE), (0, 0, zb0 + BASE / 2), 0.0075, 2, 10), base_m)
    slots = []
    for sx in (-1, 1):
        for k in range(16):
            slots.append(S.box_bm((0.006, 0.0032, 0.0022), (sx * W / 2, -0.040 + k * 0.0055, zb0 + BASE / 2)))
    S.cut(base, S.merge_bm(slots), "PC_Vents_cut")
    S.soften(base, 0.0005, 2, 35)
    # aluminium shell
    zs0 = zb0 + BASE
    hs = H - BASE
    bm = S.rbox((W, L, hs), (0, 0, zs0 + hs / 2), 0.0078, 2, 10)
    S.round_edges(bm, 0, 0.0025, 4, pick=lambda e: e.verts[0].co.z > zs0 + hs - 1e-4)
    S.round_edges(bm, 1, 0.0025, 4, pick=lambda e: e.verts[0].co.z > zs0 + hs - 1e-4)
    shell = S.obj("PC_Shell", bm, top_m)
    S.soften(shell, 0.0005, 2, 35)       # before the I/O cut: bevelling the cut edges fails
    fy = -L / 2
    zp = zs0 + 0.0052      # port centre line (ports straddle base/shell)
    holes = lambda: [hdmi_bm(-0.0135, fy, zp, 0.0004), hdmi_bm(0.0035, fy, zp, 0.0004),
             S.box_bm((0.0164, 0.01, 0.0140), (0.0225, fy, zs0 + 0.0060)),
             S.box_bm((0.0094, 0.01, 0.0038), (-0.0300, fy, zp + 0.0025)),
             S.box_bm((0.0129, 0.01, 0.0054), (-0.0300 + 0.0, fy, zp - 0.0028))]
    S.cut(shell, S.merge_bm(holes()), "PC_IoShell_cut")
    S.cut(base, S.merge_bm(holes()), "PC_IoBase_cut")
    # ports on the -Y end
    for k, x in enumerate((-0.0135, 0.0035)):
        hs_ = S.obj(f"PC_HDMI{k}", hdmi_bm(x, fy + 0.0005, zp, 0.0), M["nickel"])
        S.cut(hs_, hdmi_bm(x, fy - 0.002, zp, -0.0006), f"PC_HDMI{k}_In_cut")
        S.obj(f"PC_HDMI{k}_Back", S.box_bm((0.015, 0.0004, 0.0056), (x, fy + 0.0035, zp)), M["hole"])
        S.obj(f"PC_HDMI{k}_Tongue", S.box_bm((0.0105, 0.003, 0.0012), (x, fy + 0.002, zp + 0.0004)), M["dark"])
    S.rj45("PC_RJ", 0.0225, fy, zs0 + 0.0060, M)
    S.obj("PC_RJ_LedG", S.box_bm((0.0022, 0.0006, 0.0016), (0.0170, fy - 0.0003, zs0 + 0.0115)),
          MAT.emissive("PC_RjG", "#7dff6a", 3))
    S.usb_c("PC_UC", -0.0300, fy, zp + 0.0025, M)
    S.usb_a("PC_UA", -0.0300, fy, zp - 0.0028, M)
    S.text("PC_DcTxt", "DC-IN", "segoeuib.ttf", 0.0018, (-0.0300, fy - 0.0001, zp + 0.0057), prt_w, align="CENTER")
    # top prints
    zt = zs0 + hs + 0.00005
    S.text("PC_Logo", "MeLE", "segoeuib.ttf", 0.0120, (0, 0.006, zt), prt, align="CENTER", spacing=1.05,
           facing="+Z")
    S.obj("PC_PwrLed", S.cyl_bm(0.0008, 0.0002, (0.030, 0.055, zt), "Z", 16), led)
    for sx in (-1, 1):
        for sy in (-1, 1):
            S.obj(f"PC_Foot_{sx}{sy}", S.cyl_bm(0.0045, ZB, (sx * (W / 2 - 0.010), sy * (L / 2 - 0.012), ZB / 2), "Z", 24),
                  rubber)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.2)
    build_model()
    studio.frame_camera((W, L, H))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
