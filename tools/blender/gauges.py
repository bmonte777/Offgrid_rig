"""Round pressure-gauge dial faces (added in B10 for the multi-tyre hose; the deflator script builds its
own). The dial lies face up at height z, centred on (cx, cy); scales sweep 270 deg from lower left.

    import gauges as G
    parts = G.dial("IN", M, r=0.030, z=0.040, outer=(0, 100, 10, 2, "PSI"), inner=(0, 700, 100, "kPa"))

M needs: face, ink, red. Leave the glass out: at the 45 deg flat-lay view a glass disc mirrors the
bezel and hides the dial.
"""
import math
import shapes as S


def dial(p, M, r, z, outer, inner=None, cx=0.0, cy=0.0, brand=None, needle_at=0.0, a0=225.0, sweep=270.0):
    """outer = (lo, hi, major_step, minor_step, unit) in black; inner = (lo, hi, step, unit) in red.
    needle_at is a value on the outer scale."""
    parts = [S.sharpen(S.obj(f"{p}_DialFace", S.cyl_bm(r, 0.001, (cx, cy, z - 0.0005), "Z", 96), M["face"]))]
    lo, hi, maj, mnr, unit = outer
    v = lo
    k = 0
    while v <= hi + 1e-9:
        a = math.radians(a0 - sweep * (v - lo) / (hi - lo))
        major = abs((v - lo) / maj - round((v - lo) / maj)) < 1e-6
        ln = r * (0.11 if major else 0.06)
        rr = r * 0.96 - ln / 2
        t = S.obj(f"{p}_Tk{k}", S.box_bm((ln, r * (0.022 if major else 0.014), 0.0002), (0, 0, 0)), M["ink"])
        t.location = (cx + rr * math.cos(a), cy + rr * math.sin(a), z + 0.0001)
        t.rotation_euler = (0, 0, a)
        parts.append(t)
        if major:
            rn = r * 0.70
            parts.append(S.text(f"{p}_N{k}", f"{v:g}", "arialbd.ttf", r * 0.085,
                                (cx + rn * math.cos(a), cy + rn * math.sin(a), z + 0.0001), M["ink"], align="CENTER",
                                facing="+Z", valign="CENTER", extrude=0.00003))
        v += mnr
        k += 1
    if inner:
        ilo, ihi, st, iunit = inner
        scale = (ihi - ilo) / (hi - lo)       # inner units per outer unit, sharing the same sweep
        v = ilo
        k = 0
        while v <= ihi + 1e-9:
            a = math.radians(a0 - sweep * ((v - ilo) / scale) / (hi - lo))
            rr = r * 0.55
            t = S.obj(f"{p}_ITk{k}", S.box_bm((r * 0.06, r * 0.016, 0.0002), (0, 0, 0)), M["red"])
            t.location = (cx + rr * math.cos(a), cy + rr * math.sin(a), z + 0.0001)
            t.rotation_euler = (0, 0, a)
            parts.append(t)
            rn = r * 0.42
            parts.append(S.text(f"{p}_IN{k}", f"{v:g}", "arialbd.ttf", r * 0.065,
                                (cx + rn * math.cos(a), cy + rn * math.sin(a), z + 0.0001), M["red"], align="CENTER",
                                facing="+Z", valign="CENTER", extrude=0.00003))
            v += st
            k += 1
        parts.append(S.text(f"{p}_IUnit", iunit, "arialbd.ttf", r * 0.07, (cx, cy - r * 0.40, z + 0.0001), M["red"],
                            align="CENTER", facing="+Z", valign="CENTER", extrude=0.00003))
    parts.append(S.text(f"{p}_Unit", unit, "arialbd.ttf", r * 0.08, (cx, cy - r * 0.26, z + 0.0001), M["ink"],
                        align="CENTER", facing="+Z", valign="CENTER", extrude=0.00003))
    if brand:
        parts.append(S.text(f"{p}_Brand", brand, "arialbd.ttf", r * 0.12, (cx, cy + r * 0.28, z + 0.0001), M["ink"],
                            align="CENTER", facing="+Z", valign="CENTER", extrude=0.00003))
    a = math.radians(a0 - sweep * (needle_at - lo) / (hi - lo))
    nd = S.obj(f"{p}_Needle", S.profile_bm([(-r * 0.15, -r * 0.025), (r * 0.88, -r * 0.008), (r * 0.88, r * 0.008),
                                            (-r * 0.15, r * 0.025)], 0.0004, z + 0.0009, "XY"), M["red"])
    nd.location = (cx, cy, 0)
    nd.rotation_euler = (0, 0, a)
    parts.append(nd)
    parts.append(S.obj(f"{p}_Cap", S.cyl_bm(r * 0.07, 0.0018, (cx, cy, z + 0.0012), "Z", 32), M["red"]))
    return parts
