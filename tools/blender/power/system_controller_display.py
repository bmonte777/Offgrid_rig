"""Victron Cerbo GX (MK2) + GX Touch 50 hero model (item: data/items/power/system-controller-display.json).

Cerbo GX 154 x 78 x 48 mm (W x H x D) standing upright at the back left; GX Touch 50
128 x 87 x 12.5 mm standing at the front right on a small black foot, tilted back 10 degrees,
screen lit with a simplified overview page (grid, inverter, loads, battery and solar tiles).
Built from the Victron product photos: blue Cerbo case with the label print and LEDs, black
pluggable terminal blocks and network/VE.Direct/USB ports along its top edge; the Touch is a
black glass panel with a thin bezel. The screen picture is drawn into an image in the script.
Shared parts: victron.py.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/power/system_controller_display.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, victron as V
for _m in (MAT, S, studio, V):
    importlib.reload(_m)

import bpy, math
from mathutils import Vector

ITEM = "system-controller-display"
CW, CH, CD = 0.154, 0.078, 0.048          # Cerbo
TW, TH, TD = 0.128, 0.087, 0.0125         # GX Touch 50
CERBO_AT = (-0.084, 0.040)
TOUCH_AT = (0.052, -0.045)
TILT = math.radians(10)


def cerbo(M):
    x0, y0 = CERBO_AT
    bm = S.box_bm((CW, CD, CH), (x0, y0, CH / 2))
    S.round_edges(bm, 1, 0.006, 6)
    S.soften(S.obj("Cerbo_Body", bm, M["blue_pl"]), 0.0012, 2, 30)
    # black connector rail on the top edge: pluggable terminal blocks and ports
    top = CH
    bm = S.box_bm((CW - 0.010, CD - 0.012, 0.004), (x0, y0, top + 0.002))
    S.soften(S.obj("Cerbo_Rail", bm, M["black"]), 0.0006)
    z = top + 0.004
    xx = x0 - CW / 2 + 0.010
    for k, n in enumerate((4, 3, 4)):          # three terminal blocks
        bw = n * 0.0050
        bm = S.box_bm((bw, 0.012, 0.010), (xx + bw / 2, y0 + 0.004, z + 0.005))
        S.soften(S.obj(f"Cerbo_Block_{k}", bm, M["black"]), 0.0005, 2)
        for j in range(n):
            px = xx + 0.0025 + j * 0.005
            V.screw(f"Cerbo_BlockScrew_{k}_{j}", (px, y0 + 0.007, z + 0.010), 0.0014, M["screw"], axis="+Z", slot_mat=M["hole"])
            S.obj(f"Cerbo_WireHole_{k}_{j}", S.box_bm((0.0030, 0.0004, 0.0026), (px, y0 + 0.004 - 0.0062, z + 0.004)), M["hole"], smooth=False)
        xx += bw + 0.004
    # RJ45 x2, VE.Direct x2, USB
    for k, (w, h, d) in enumerate(((0.016, 0.013, 0.012), (0.016, 0.013, 0.012), (0.008, 0.006, 0.010), (0.008, 0.006, 0.010), (0.013, 0.007, 0.010))):
        S.soften(S.obj(f"Cerbo_Port_{k}", S.box_bm((w, d, h), (xx + w / 2, y0 + 0.002, z + h / 2)), M["steel_dark"] if k == 4 else M["black"]), 0.0004, 2)
        S.obj(f"Cerbo_PortHole_{k}", S.box_bm((w * 0.75, 0.0004, h * 0.6), (xx + w / 2, y0 + 0.002 - d / 2 - 0.0002, z + h / 2)), M["hole"], smooth=False)
        xx += w + 0.003
    # label print
    fy = y0 - CD / 2 - 0.0003
    lx = x0 - CW / 2 + 0.010
    V.logo("Cerbo_Logo", lx, fy, CH - 0.012, 0.0072, M["print"])
    S.text("Cerbo_Name", "Cerbo GX", "seguisb.ttf", 0.0135, (lx, fy, CH - 0.040), M["print"])
    S.text("Cerbo_Sub", "system monitoring and control", "segoeuil.ttf", 0.0050, (lx, fy, CH - 0.050), M["print"])
    for k, key in enumerate(("led_g", "led_b", "led_off")):
        V.led(f"Cerbo_Led_{k}", (x0 + CW / 2 - 0.012 - k * 0.008, fy - 0.0001, 0.014), 0.0013, M[key])


def screen_image():
    """Simplified GX overview page drawn into a 640 x 435 image."""
    w, h = 640, 435
    img = bpy.data.images.get("GX_Screen") or bpy.data.images.new("GX_Screen", w, h)
    px = [0.0] * (w * h * 4)
    def rect(x0, y0, x1, y1, c):
        for y in range(max(0, y0), min(h, y1)):
            row = y * w
            for x in range(max(0, x0), min(w, x1)):
                i = (row + x) * 4
                px[i:i + 4] = c
    # the image is tagged sRGB, so write display values (not linear)
    lin = lambda hx: [int(hx[k:k + 2], 16) / 255 for k in (1, 3, 5)] + [1.0]
    rect(0, 0, w, h, lin("#202a36"))                      # background
    rect(0, h - 34, w, h, lin("#16202b"))                 # top bar
    rect(20, 250, 200, 390, lin("#3f6fa8"))               # AC input
    rect(230, 250, 410, 390, lin("#2f5b92"))              # inverter
    rect(440, 250, 620, 390, lin("#3a8c5a"))              # AC loads
    rect(20, 40, 300, 220, lin("#3a8c5a"))                # battery
    rect(340, 40, 620, 220, lin("#c98a2a"))               # PV charger
    rect(200, 316, 230, 322, lin("#9fb6cf")); rect(410, 316, 440, 322, lin("#9fb6cf"))
    rect(158, 220, 164, 250, lin("#9fb6cf")); rect(478, 220, 484, 250, lin("#9fb6cf"))
    rect(40, 70, 40 + int(240 * 0.86), 92, lin("#d9f2e2"))   # battery SOC bar
    img.pixels[:] = px
    img.pack()
    return img


def touch(M):
    x0, y0 = TOUCH_AT
    # foot behind the panel
    S.soften(S.obj("Touch_Foot", S.rbox((0.070, 0.040, 0.008), (x0, y0 + 0.016, 0.004), 0.004, 2, 6), M["black"]), 0.001)
    parts = []
    bm = S.box_bm((TW, TD, TH), (0, 0, TH / 2))
    S.round_edges(bm, 1, 0.004, 6)
    body = S.soften(S.obj("Touch_Body", bm, M["black"]), 0.0008, 2, 30)
    parts.append(body)
    glass = MAT.simple("V_TouchGlass", (0.004, 0.004, 0.005, 1), 0.04, coat=1.0)
    parts.append(S.plate("Touch_Glass", TW - 0.002, TH - 0.002, (0, -TD / 2 - 0.0001, TH / 2), glass, thick=0.0004, r=0.0035))
    # lit screen: image emission under a clear coat
    m, n, l, b = MAT.principled("V_TouchScreen")
    tex = n.new("ShaderNodeTexImage")
    tex.image = screen_image()
    b.inputs["Base Color"].default_value = (0.003, 0.003, 0.004, 1)   # unlit panel is black; the picture is emission only
    l.new(tex.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.2
    b.inputs["Roughness"].default_value = 0.4
    b.inputs["Specular IOR Level"].default_value = 0.0
    b.inputs["Coat Weight"].default_value = 0.12      # a full glass coat reflects the sweep and washes the picture out
    b.inputs["Coat Roughness"].default_value = 0.03
    scr = S.plate("Touch_Screen", 0.1105, 0.0752, (0, -TD / 2 - 0.0006, TH / 2 + 0.0015), m, thick=0.0001)
    scr.data.uv_layers.new(name="UV")
    # box UVs from the plate's local XY
    me = scr.data
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            me.uv_layers[0].data[li].uv = ((v.x - min(xs)) / (max(xs) - min(xs)), (v.y - min(ys)) / (max(ys) - min(ys)))
    parts.append(scr)
    # tile readouts on top of the screen picture
    wtxt = MAT.emissive("V_ScreenText", "#f4f7fa", 2.0)
    sw, sh = 0.1105, 0.0752
    def at(u, v):
        return (-sw / 2 + sw * u, -TD / 2 - 0.0008, TH / 2 + 0.0015 - sh / 2 + sh * v)
    for txt, u, v, size in (("AC input", 0.17, 0.85, 0.0026), ("Inverter", 0.50, 0.85, 0.0026), ("AC loads", 0.83, 0.85, 0.0026),
                            ("0 W", 0.17, 0.68, 0.0050), ("Inverting", 0.50, 0.68, 0.0034), ("412 W", 0.83, 0.68, 0.0050),
                            ("Battery  86 %", 0.25, 0.40, 0.0042), ("13.3 V   +18.4 A", 0.25, 0.29, 0.0030),
                            ("PV charger", 0.75, 0.40, 0.0034), ("486 W", 0.75, 0.25, 0.0060)):
        parts.append(S.text(f"Touch_Txt_{txt}", txt, "segoeuib.ttf", size, at(u, v), wtxt, align="CENTER", extrude=0.00002))
    # tilt the whole panel back about its bottom edge and move it into place
    pivot = bpy.data.objects.new("Touch_Pivot", None)
    S.prod_coll().objects.link(pivot)
    for p in parts:
        p.parent = pivot
    pivot.rotation_euler = (-TILT, 0, 0)
    pivot.location = (x0, y0, 0.004)


def build_model():
    S.clear_product()
    M = V.mats()
    cerbo(M)
    touch(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.35)
    build_model()
    studio.frame_camera((0.30, 0.16, 0.10))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
