"""Sea to Summit Detour Stainless Steel Cutlery Set, 6 piece, hero flat-lay (item: data/items/food/cutlery.json).

The set is the product (knife, fork and spoon for two, with two magnetic silicone keepers; the item carries
two sets), shown as an overhead-angle flat-lay (catalogue/DESIGN.md, "Kits and assemblies"): one person's
three pieces laid out loose, the other three bundled side by side in their silicone keeper. Sizes: packed
188 x 43 x 38 mm, 270 g (item); one WebSearch (REI, Out North, Sea to Summit): two knives, forks and spoons
and two magnetised silicone holders, stainless, colour silver. Piece length (about 185 mm), the outlines,
the keeper's shape and its Laurel Wreath green colour are estimates from maker photos. No logo.

Built from scripted geometry (cookware.utensil_bm, added in B15). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/cutlery.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, cookware as CW, soft as SF
for _m in (MAT, S, studio, CW, SF):
    importlib.reload(_m)

ITEM = "cutlery"
R = math.radians
T = 0.0024


def mats():
    return {
        "ss": MAT.metal("CU_Steel", "#b3b5b7", 0.18),
        "sil": CW.silicone("CU_Keeper", "#3a4532", 0.45),
    }


# shared handle: rounded end at x=0, widest ~21 mm, waisting into the neck; z rises a touch toward the end
HANDLE = CW.round_end(0.011, 0.011, False, 7, 0.021, T, T / 2 + 0.0026) + [
    (0.011, 0.021, T, T / 2 + 0.0026, 0, 0), (0.040, 0.0195, T, T / 2 + 0.0012, 0, 0),
    (0.075, 0.0135, T * 1.05, T / 2 + 0.0005, 0, 0), (0.100, 0.0095, T * 1.12, T / 2 + 0.0004, 0, 0)]


def spoon(name, M):
    st = HANDLE + [(0.116, 0.0100, T * 1.15, 0.0042, 0.0, 0), (0.128, 0.026, T, 0.0080, 0.0045, 0),
                   (0.142, 0.037, T * 0.95, 0.0098, 0.0080, 0), (0.156, 0.0405, T * 0.95, 0.0102, 0.0090, 0)]
    st += CW.round_end(0.156, 0.030, True, 10, 0.0405, T * 0.95, 0.0102, 0.0090)
    return S.obj(name, CW.utensil_bm(st, 220), M["ss"])


def fork(name, M):
    st = HANDLE + [(0.114, 0.0100, T * 1.15, T / 2 + 0.0008, 0, 0), (0.132, 0.020, T, T / 2 + 0.0018, 0.0008, 0),
                   (0.150, 0.0262, T, T / 2 + 0.0030, 0.0016, 0), (0.170, 0.0265, T * 0.95, T / 2 + 0.0045, 0.0016, 0),
                   (0.183, 0.0262, T * 0.9, T / 2 + 0.0056, 0.0016, 0), (0.186, 0.025, T * 0.8, T / 2 + 0.0058, 0.0016, 0)]
    ob = S.obj(name, CW.utensil_bm(st, 220), M["ss"])
    for k, y in enumerate((-0.0066, 0.0, 0.0066)):       # three slots -> four tines
        c = S.rbox((0.040, 0.0026, 0.03), (0.172, y, 0.0), 0.0012, 2, 4)
        S.cut(ob, c, f"{name}_Slot{k}")
    return ob


def knife(name, M):
    wb = 0.019
    st = HANDLE + [(0.108, 0.0105, T * 1.1, T / 2 + 0.0002, 0, 0), (0.120, wb, T * 0.75, T / 2, 0, 0),
                   (0.150, wb * 0.98, T * 0.7, T / 2, 0, 0.0002), (0.170, wb * 0.86, T * 0.66, T / 2, 0, wb * 0.07),
                   (0.182, wb * 0.62, T * 0.62, T / 2, 0, wb * 0.19)]
    st += CW.round_end(0.182, 0.008, True, 6, wb * 0.62, T * 0.62, T / 2, 0.0, wb * 0.19)
    return S.obj(name, CW.utensil_bm(st, 220), M["ss"])


def keeper(M, pitch):
    """Silicone keeper band round the three bundled handles: a rounded-rectangle section (seen along the
    bundle) extruded 22 mm and hollowed; built in XZ, turned so the section lies across the bundle."""
    hw = pitch * 1.5 + 0.0120
    outer = [(p[0], p[1] + 0.0045) for p in SF.rrect_pts(hw, 0.0080, 0.0050, 0.0)]
    inner = [(p[0], p[1] + 0.0042) for p in SF.rrect_pts(hw - 0.0025, 0.0052, 0.0028, 0.0)]
    ob = S.obj("CU_Keeper", S.profile_bm(outer[:-1] if outer[0] == outer[-1] else outer, 0.022, 0.0, "XZ"),
               M["sil"], smooth=False)
    S.cut(ob, S.profile_bm(inner[:-1] if inner[0] == inner[-1] else inner, 0.030, 0.0, "XZ"), "CU_KeeperHole")
    S.soften(ob, 0.0015, 3, 30)
    ob.rotation_euler = (0, 0, R(90))
    return ob


def build_model():
    S.clear_product()
    M = mats()
    # loose set, fanned slightly, back row
    S.group("CU_Kn1", [knife("CU_Knife1", M)], (-0.095, 0.070, 0), (0, 0, R(84)))
    S.group("CU_Fk1", [fork("CU_Fork1", M)], (-0.040, 0.062, 0), (0, 0, R(90)))
    S.group("CU_Sp1", [spoon("CU_Spoon1", M)], (0.020, 0.058, 0), (0, 0, R(96)))
    # bundled set in its keeper, lying across the front
    pitch = 0.0225
    b = [knife("CU_Knife2", M), fork("CU_Fork2", M), spoon("CU_Spoon2", M)]
    for o, y in zip(b, (-pitch, 0, pitch)):
        o.location = (0, y, 0)
    k = keeper(M, pitch)
    k.location = (0.055, 0, 0.0040)
    S.group("CU_Bundle", b + [k], (0.050, -0.032, 0), (0, 0, R(68)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.45)
    build_model()
    CW.reflector(45, 22, 1.2, 0.8, 5)
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.72, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
