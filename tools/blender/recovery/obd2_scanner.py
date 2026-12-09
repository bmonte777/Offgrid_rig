"""Carista EVO Bluetooth OBD2 adapter, hero model (item: data/items/recovery/obd2-scanner.json).

pick.dimensions_mm is null. One WebSearch found only 99 x 70 x 37 mm, which matches the retail box,
not the adapter, so the size is an estimate from the product photos and the standard SAE J1962
plug (shroud about 39 x 18 mm): body about 50 x 44 x 24 mm, plug standing 16 mm proud.
Lying on its back with the plug face turned toward the camera so the 16 contacts read.
Built from the Carista photos: compact dark-grey body with soft edges and a satin top, the CARISTA
wordmark and the teal mark on the top, the status LED, and the trapezoid J1962 plug with two rows
of eight contacts.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/obd2_scanner.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
import bmesh
from mathutils import Vector
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "obd2-scanner"
BW, BD, BH = 0.050, 0.044, 0.024
PLUG = 0.016


def trapezoid_bm(w_top, w_bot, h, depth, center):
    """D-shaped (trapezoid) prism along Y: top edge w_top, bottom edge w_bot, height h (Z)."""
    bm = bmesh.new()
    cx, cy, cz = center
    pts = [(-w_bot / 2, -h / 2), (w_bot / 2, -h / 2), (w_top / 2, h / 2), (-w_top / 2, h / 2)]
    front = [bm.verts.new((cx + x, cy - depth / 2, cz + z)) for x, z in pts]
    back = [bm.verts.new((cx + x, cy + depth / 2, cz + z)) for x, z in pts]
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((front[j], front[i], back[i], back[j]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm


def build_model():
    S.clear_product()
    M = {
        "body": MAT.plastic("CA_Body", "#26282b", 0.55, 2600, 0.06),
        "top": MAT.plastic("CA_Top", "#1c1e20", 0.42, 2600, 0.04),
        "plug": MAT.plastic("CA_Plug", "#141517", 0.5, 2600, 0.05),
        "hole": MAT.simple("CA_Hole", (0.004, 0.004, 0.004, 1), 0.7),
        "gold": MAT.metal("CA_Gold", "#d9b45a", 0.22),
        "print": MAT.simple("CA_Print", "#e6e8ea", 0.5),
        "teal": MAT.simple("CA_Teal", "#11a3a0", 0.45),
        "led": MAT.emissive("CA_Led", "#27d3c8", 3.0),
    }
    parts = []
    body = S.obj("CA_Body", S.rbox((BW, BD, BH), (0, 0, BH / 2), 0.010, 2, 12), M["body"])
    S.soften(body, 0.004, 4, 30)
    parts.append(body)
    top = S.obj("CA_Top", S.rbox((BW - 0.008, BD - 0.008, 0.0016), (0, 0.002, BH + 0.0002), 0.007, 2, 10), M["top"])
    S.soften(top, 0.0006, 2, 30)
    parts.append(top)
    tz = BH + 0.0012
    parts.append(S.text("CA_Word", "CARISTA", "bahnschrift.ttf", 0.0056, (0, -0.004, tz), M["print"],
                        align="CENTER", facing="+Z", spacing=1.25))
    parts.append(S.text("CA_Evo", "EVO", "bahnschrift.ttf", 0.0034, (0, -0.010, tz), M["teal"],
                        align="CENTER", facing="+Z", spacing=1.3))
    mark = S.obj("CA_Mark", S.cyl_bm(0.0045, 0.0004, (0, 0.010, tz - 0.0001), "Z", 48), M["teal"])
    S.cut(mark, S.cyl_bm(0.0028, 0.01, (0, 0.010, tz), "Z", 48), "CA_Mark_cut")
    parts.append(mark)
    parts.append(S.obj("CA_Led", S.cyl_bm(0.0011, 0.0005, (0.017, 0.015, tz - 0.0002), "Z", 16), M["led"]))
    # J1962 plug on the -Y face: trapezoid shroud with two rows of eight contacts
    pc = (0, -BD / 2 - PLUG / 2 + 0.002, BH / 2)
    shroud = S.obj("CA_Shroud", trapezoid_bm(0.039, 0.033, 0.018, PLUG, pc), M["plug"], smooth=False)
    S.soften(shroud, 0.0012, 2, 30)
    S.cut(shroud, trapezoid_bm(0.034, 0.028, 0.0135, 0.022, (0, pc[1] - 0.008, pc[2])), "CA_Shroud_cut")
    parts.append(shroud)
    blk = S.obj("CA_Block", trapezoid_bm(0.031, 0.025, 0.0105, PLUG - 0.004, (0, pc[1] + 0.001, pc[2])), M["plug"],
                smooth=False)
    S.soften(blk, 0.0005, 2, 30)
    parts.append(blk)
    fy = pc[1] - (PLUG - 0.004) / 2 + 0.001
    for r, z in enumerate((pc[2] + 0.0026, pc[2] - 0.0026)):
        for i in range(8):
            x = (i - 3.5) * 0.0031 * (1.0 if r == 0 else 0.92)
            parts.append(S.obj(f"CA_Slot{r}{i}", S.box_bm((0.0016, 0.0006, 0.0030), (x, fy - 0.0002, z)), M["hole"],
                               smooth=False))
            parts.append(S.obj(f"CA_Pin{r}{i}", S.box_bm((0.0010, 0.0004, 0.0022), (x, fy - 0.0005, z)), M["gold"],
                               smooth=False))
    # latch ramp on top of the shroud
    parts.append(S.obj("CA_Latch", S.rbox((0.010, 0.006, 0.0018), (0, pc[1] + 0.002, pc[2] + 0.0098), 0.0008, 1, 4),
                       M["plug"]))
    S.group("CA_All", parts, rot=(0, 0, math.radians(12)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.3)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.60, 0.70)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
