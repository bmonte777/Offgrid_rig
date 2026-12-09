"""Sleeping bags, sacks and rolled soft goods for hero renders (added in Task 12 batch B13).

Builds on softgoods.py (B12). Import like the other helpers:

    import sleepbag as SB; importlib.reload(SB)
    bag = SB.Bag(L=2.15, width=[(0, .62), ...], height=[...], roll_at=0.95, roll_h=0.055)
    ob = bag.build("Bag", shell_mat, lining_mat)
    SB.stuff_sack("Sack", 0.22, 0.30, shell_mat, (0.6, -0.4, 0))

What is here:
- `Roll`: an Archimedean spiral for rolling up the far end of a flat item (bag, mat) from its end
  toward the start; `Roll.map(u, y, z)` sends flat coords (u along the item, z height within the ply)
  to world coords, so the roll sits on its own flat ply as a real rolled bag or mat does.
- `Bag`: a sleeping bag or bivvy lying flat as a flattened tube (superellipse section, flat bottom,
  lofted top) with width and loft profiles along its length, horizontal baffle dents, an optional
  hood opening (a lined cavity with a drawcord lip) and an optional rolled foot. `Bag.pos(u, t, off)`
  gives surface points for zips, stitching and labels. UVs in metres for softgoods materials.
- `stuff_sack`: a stuffed cylindrical sack with a gathered, pleated drawcord neck, cord and cord lock.
- `rolled_sheet`: a flat sheet (ground mat) lying out and rolled up at its far end.

Units are metres; objects go in the "Product" collection through shapes.obj.
"""
import bpy, bmesh, math, random
from mathutils import Vector
import shapes as S
import soft as SF


def _ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def interp(prof, u):
    """Smoothstep interpolation through [(u, value), ...] (sorted by u)."""
    if u <= prof[0][0]:
        return prof[0][1]
    for (u0, a), (u1, b) in zip(prof, prof[1:]):
        if u <= u1:
            return a + (b - a) * _ss(u0, u1, u)
    return prof[-1][1]


class Roll:
    """Roll up the part of a flat item beyond u_r (its end at u = L goes in the middle). The ply is
    `ply` thick in the roll; `r0` is the radius the end is rolled round. The roll's outer ply leaves
    along the floor at u_r, heading back toward u = 0; the windings rest on the flat ply."""

    def __init__(self, u_r, L, ply, r0=0.03, gap=1.06, squash=1.0):
        self.u_r, self.L, self.ply, self.r0, self.squash = u_r, L, ply, r0, squash
        self.b = ply * gap / (2 * math.pi)
        self.phimax = self.phi(L - u_r)
        self.rcmax = r0 + self.b * self.phimax
        self.cz = self.rcmax + ply / 2

    def phi(self, s):
        return (-self.r0 + math.sqrt(self.r0 ** 2 + 2 * self.b * max(s, 0.0))) / self.b

    @property
    def radius(self):
        return self.rcmax + self.ply / 2

    def map(self, u, y, z):
        if u <= self.u_r:
            return Vector((u, y, z))
        ph = self.phi(self.L - u)
        psi = -math.pi / 2 + (self.phimax - ph)
        rho = self.r0 + self.b * ph + self.ply / 2 - z
        # a soft roll settles under its own weight: squash toward the floor after the first quarter turn
        sq = 1 - (1 - self.squash) * _ss(0.0, 1.4, self.phimax - ph)
        return Vector((self.u_r + rho * math.cos(psi), y, sq * (self.cz + rho * math.sin(psi))))


class Bag:
    """A bag lying flat along +X from u = 0 (head) to u = L (foot).
    width, height: [(u, metres), ...] profiles (flattened width, loft). The ends close over `end_r`.
    baffles: (first_u, last_u, pitch, depth fraction) for horizontal dents across the top.
    hood: (u_centre, half_len, half_width, floor_z) lined opening in the top, or None.
    roll_at/roll_h: roll the foot from roll_at with ply thickness roll_h, or None.
    sway: lateral bend amplitude of the flat part (a bag never lies dead straight)."""

    def __init__(self, L, width, height, end_r=(0.10, 0.10), baffles=None, hood=None, roll_at=None,
                 roll_h=0.05, p_side=3.0, p_top=2.2, p_bot=7.0, sway=0.02, r0=0.035, lip=0.010, lip_pleats=12,
                 bottom_baffles=0.0, hood_fine=0.004, squash=1.0, lumpy=0.06, creases=None):
        self.L, self.width, self.height = L, width, height
        self.end_r, self.baffles, self.hood = end_r, baffles, hood
        self.p_side, self.p_top, self.p_bot, self.sway = p_side, p_top, p_bot, sway
        self.roll = Roll(roll_at, L, roll_h, r0=r0, squash=squash) if roll_at else None
        self.roll_h = roll_h
        self.lip, self.lip_pleats, self.bottom_baffles = lip, lip_pleats, bottom_baffles
        self.hood_fine, self.lumpy, self.creases = hood_fine, lumpy, creases

    # flattened section height/width at u, with ends closing round end_r
    def wh(self, u):
        w, h = interp(self.width, u), interp(self.height, u)
        h *= 1 + self.lumpy * math.sin(u * 9.1 + 1.0) * math.sin(u * 3.3 + 0.4)
        if self.roll:
            ur = self.roll.u_r
            h = h + (self.roll_h - h) * _ss(ur - 0.20, ur, u)
        e0, e1 = self.end_r
        k = 1.0
        if u < e0:
            k = math.sqrt(max(0.0, 1 - (1 - u / e0) ** 2))
        elif u > self.L - e1:
            k = math.sqrt(max(0.0, 1 - (1 - (self.L - u) / e1) ** 2))
        return w * (0.15 + 0.85 * k), h * (0.25 + 0.75 * k), k

    def _flat(self, u, t):
        w, h, k = self.wh(u)
        c, s = math.cos(t), math.sin(t)
        y = (w / 2) * math.copysign(abs(c) ** (2 / self.p_side), c)
        if s >= 0:
            zt = abs(s) ** (2 / self.p_top)
            # baffle dents: horizontal seams across the top
            if self.baffles:
                b0, b1, pitch, dep = self.baffles
                if b0 - pitch * 0.5 < u < b1 + pitch * 0.5:
                    d = min(abs(u - (b0 + round((u - b0) / pitch) * pitch)), 1.0)
                    if b0 - 0.01 <= u <= b1 + 0.01:
                        zt *= 1 - dep * math.exp(-(d / 0.016) ** 2) * s ** 2
            z = h / 2 + (h / 2) * zt
            if self.creases:
                # packing-fold creases left in a thin sack: sharp ridges/valleys in a grid
                pu, py, dep = self.creases
                du_ = ((u + pu * 0.37) % pu) - pu / 2
                dy_ = ((y + py * 0.21) % py) - py / 2
                sg = 1 if int((u + pu * 0.37) // pu) % 2 else -1
                z += dep * s * (sg * math.exp(-(du_ / 0.006) ** 2) - 0.7 * math.exp(-(dy_ / 0.006) ** 2))
            if self.hood:
                uc, a, bw, fz = self.hood
                rho = math.sqrt(((u - uc) / a) ** 2 + (y / bw) ** 2)
                if rho < 1.3:
                    inner = 1 - _ss(0.80, 1.0, rho)
                    z = z + (fz - z) * inner * s ** 0.5
                    # drawcord lip, gathered into small pleats round the opening
                    ang = math.atan2(y / bw, (u - uc) / a)
                    lip = self.lip * (1 + 0.3 * math.sin(self.lip_pleats * ang))
                    z += lip * math.exp(-((rho - 1.06) / 0.14) ** 2) * s
        else:
            zb = abs(s) ** (2 / self.p_bot)
            if self.baffles and self.bottom_baffles:
                b0, b1, pitch, dep = self.baffles
                if b0 - 0.01 <= u <= b1 + 0.01:
                    d = abs(u - (b0 + round((u - b0) / pitch) * pitch))
                    zb *= 1 - self.bottom_baffles * math.exp(-(d / 0.014) ** 2) * s ** 2
            z = h / 2 - (h / 2) * zb
        return y, z

    def lining_w(self, u, t):
        """0..1 weight of the lining colour (inside the hood opening), soft at the lip. Bottom-side
        points under the opening count too (they can show through where the opening dips low)."""
        if not self.hood:
            return 0.0
        uc, a, bw, fz = self.hood
        y, _ = self._flat(u, t)
        rho = math.sqrt(((u - uc) / a) ** 2 + (y / bw) ** 2)
        return 1 - _ss(0.84, 0.93, rho)

    def in_hood(self, u, t):
        if not self.hood or math.sin(t) < 0:
            return False
        uc, a, bw, fz = self.hood
        y, _ = self._flat(u, t)
        return ((u - uc) / a) ** 2 + (y / bw) ** 2 < 0.90 ** 2

    def _sway(self, u):
        if not self.sway:
            return 0.0
        end = self.roll.u_r if self.roll else self.L
        return self.sway * math.sin(math.pi * min(u, end) / end)

    def pos(self, u, t, off=0.0):
        """World point on the surface at (u, t), pushed `off` outward (zips, stitches)."""
        y, z = self._flat(u, t)
        if off:
            dt = 0.002
            y1, z1 = self._flat(u, t + dt)
            y0, z0 = self._flat(u, t - dt)
            ty, tz = y1 - y0, z1 - z0
            n = math.hypot(ty, tz) or 1.0
            y, z = y + tz / n * off, z - ty / n * off
        y += self._sway(u)
        if self.roll:
            return self.roll.map(u, y, z)
        return Vector((u, y, z))

    def build(self, name, mat, lining=None, du=0.008, nv=72):
        bm = bmesh.new()
        uvl = bm.loops.layers.uv.new("UVMap")
        # finer rows over the hood so the lining edge stays clean
        us, u = [0.0], 0.0
        fine_end = (self.hood[0] + self.hood[1] * 1.4) if self.hood else -1
        while u < self.L - 1e-9:
            u = min(self.L, u + (self.hood_fine if u < fine_end else du))
            us.append(u)
        nu = len(us) - 1
        ts = [2 * math.pi * j / nv for j in range(nv)]
        lw = bm.verts.layers.float.new("Lining")
        grid = [[bm.verts.new(self.pos(u, t)) for t in ts] for u in us]
        for u, row in zip(us, grid):
            for t, v in zip(ts, row):
                v[lw] = self.lining_w(u, t)
        # v (around) in metres from the mid-length ring perimeter
        w, h, _ = self.wh(self.L * 0.4)
        per = math.pi * (w + h) / 2 * 1.05
        for i in range(nu):
            for j in range(nv):
                j2 = (j + 1) % nv
                f = bm.faces.new((grid[i][j], grid[i][j2], grid[i + 1][j2], grid[i + 1][j]))
                for lp, (ii, jj, wrap) in zip(f.loops, ((i, j, 0), (i, j2, j2 == 0), (i + 1, j2, j2 == 0),
                                                         (i + 1, j, 0))):
                    lp[uvl].uv = (us[ii], (jj + (nv if wrap else 0)) / nv * per)
        # close the two ends with fans
        for row, rev in ((grid[0], True), (grid[-1], False)):
            c = sum((v.co for v in row), Vector()) / len(row)
            cv = bm.verts.new(c)
            cv[lw] = sum(v[lw] for v in row) / len(row)
            for j in range(nv):
                a, b = row[j], row[(j + 1) % nv]
                bm.faces.new((a, b, cv) if not rev else (b, a, cv))
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        ob = S.obj(name, bm, mat)
        return ob

    def path(self, u0, u1, t, off=0.002, step=0.006):
        n = max(2, int(abs(u1 - u0) / step))
        return [tuple(self.pos(u0 + (u1 - u0) * i / n, t, off)) for i in range(n + 1)]


def lined(mat, lining_hex, attr="Lining", metallic=0.0, rough=None):
    """Blend a second colour into a softgoods fabric material (ph_fabric / ripstop_mat) by a point
    attribute: the hood lining of a bag shell, so the edge is soft instead of following mesh faces."""
    import materials as MAT
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sc = next(x for x in n if x.bl_idname == "ShaderNodeVectorMath" and x.operation == "SCALE"
              and not x.inputs[0].is_linked)
    at = n.new("ShaderNodeAttribute")
    at.attribute_name = attr
    mx = n.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = (*sc.inputs[0].default_value[:3], 1)
    mx.inputs[7].default_value = (*MAT._col(lining_hex)[:3], 1)
    l.new(at.outputs["Fac"], mx.inputs[0])
    l.new(mx.outputs[2], sc.inputs[0])
    b = n["Principled BSDF"]
    if metallic:
        # metallised lining (bivvy): blend metallic in, and pull roughness down
        mm = n.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = metallic
        l.new(at.outputs["Fac"], mm.inputs[0]); l.new(mm.outputs[0], b.inputs["Metallic"])
    if rough is not None:
        src = b.inputs["Roughness"].links[0].from_socket if b.inputs["Roughness"].is_linked else None
        mr = n.new("ShaderNodeMix"); mr.data_type = "FLOAT"
        if src:
            l.new(src, mr.inputs[2])
        else:
            mr.inputs[2].default_value = b.inputs["Roughness"].default_value
        mr.inputs[3].default_value = rough
        l.new(at.outputs["Fac"], mr.inputs[0]); l.new(mr.outputs[0], b.inputs["Roughness"])
    return mat


def sack_pt(D, H, theta, z, off=0.002, neck_r=0.018, collar=0.03):
    """Point on (just outside) a stuff_sack surface at angle theta and height z, local coords."""
    pr = sack_profile(D, H, neck_r, top_round=min(0.07, D * 0.32), bot_round=min(0.03, D * 0.15), collar=collar)
    r = pr[-1][0]
    for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
        if min(z0, z1) <= z <= max(z0, z1) and r1 > 0 and r0 > 0:
            r = r0 + (r1 - r0) * ((z - z0) / (z1 - z0) if z1 != z0 else 0)
    g = _ss(H - min(0.07, D * 0.32) - 0.02, H, z)
    r = r * (1 + g * 0.22) + off
    return Vector((r * math.cos(theta), r * math.sin(theta), z))


def puckers(ob, strength=0.003, scale=0.035, seed=1):
    """Soft fabric puckering along the normals (down fill pushing the shell)."""
    tex = bpy.data.textures.new(f"{ob.name}_Pk{seed}", "CLOUDS")
    tex.noise_scale = scale
    tex.noise_depth = 2
    m = ob.modifiers.new("Puckers", "DISPLACE")
    m.texture = tex
    m.strength = strength
    m.mid_level = 0.5
    m.texture_coords = "LOCAL"
    return m


def sack_profile(D, H, neck_r=0.018, top_round=0.07, bot_round=0.03, bulge=0.025, collar=0.03):
    """(r, z) points of a stuffed sack, bottom centre to the gathered top."""
    R = D / 2
    pr = [(0.0, 0.0)]
    for i in range(1, 9):
        a = math.pi / 2 * i / 8
        pr.append((R - bot_round + bot_round * math.sin(a), bot_round - bot_round * math.cos(a)))
    hb = H - top_round
    for i in range(1, 12):
        z = bot_round + (hb - bot_round) * i / 11
        pr.append((R * (1 + bulge * math.sin(math.pi * i / 11)), z))
    for i in range(1, 14):
        a = math.pi / 2 * i / 13
        pr.append((neck_r + (R - neck_r) * max(0.0, math.cos(a)) ** 1.4, hb + top_round * math.sin(a)))
    # gathered collar standing up out of the cord channel, flaring a little
    for i in range(1, 7):
        f = i / 6
        pr.append((neck_r * (1 + 0.9 * f * f), H + collar * f))
    pr.append((neck_r * 0.9, H + collar * 0.92))
    pr.append((0.0, H + collar * 0.75))
    return pr


def stuff_sack(name, D, H, mat, loc, rot_z=0.0, pleats=13, seed=2, neck_r=0.018, collar=0.03, segs=96,
               wr=0.004, lie=False, pleat_amp=0.22):
    """Stuffed cylindrical drawcord sack (diameter D, body height H) standing on its bottom at loc.
    The top gathers into radial pleats round the cord channel. Returns the sack object; the neck top
    centre is in ob['neck'] (local)."""
    rnd = random.Random(seed)
    tr = min(0.07, D * 0.32)
    pr = sack_profile(D, H, neck_r, top_round=tr, bot_round=min(0.03, D * 0.15), collar=collar)
    hb = H - tr
    ph = [rnd.uniform(0, 2 * math.pi) for _ in range(3)]
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    rings = []
    for r, z in pr:
        if r <= 1e-6:
            rings.append([bm.verts.new((0, 0, z))])
            continue
        g = _ss(hb - 0.02, H, z)          # pleat amplitude grows toward the neck
        ring = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            pl = math.sin(pleats * a + ph[0] + 1.3 * math.sin(2 * a + ph[1]))
            rr = r * (1 + g * pleat_amp * pl + 0.012 * math.sin(3 * a + ph[2]) * (1 - g))
            zz = z + g * 0.004 * pl
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), zz)))
        rings.append(ring)
    vacc = [0.0]
    for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
        vacc.append(vacc[-1] + math.hypot(r1 - r0, z1 - z0))
    per = math.pi * D
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(segs):
            j = (i + 1) % segs
            uv = [(i / segs * per, vacc[k]), ((i + 1) / segs * per, vacc[k]),
                  ((i + 1) / segs * per, vacc[k + 1]), (i / segs * per, vacc[k + 1])]
            if len(a) == 1:
                f = bm.faces.new((a[0], b[j], b[i]))
                uv = [uv[0], uv[2], uv[3]]
            elif len(b) == 1:
                f = bm.faces.new((a[i], a[j], b[0]))
                uv = uv[:3]
            else:
                f = bm.faces.new((a[i], a[j], b[j], b[i]))
            for lp, q in zip(f.loops, uv):
                lp[uvl].uv = q
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    ob = S.obj(name, bm, mat)
    if wr:
        SF.wrinkle(ob, wr, 0.05)
    if lie:
        ob.rotation_euler = (0, math.pi / 2, rot_z)
        ob.location = (loc[0], loc[1], loc[2] + D / 2 * 0.96)
    else:
        ob.rotation_euler = (0, 0, rot_z)
        ob.location = loc
    ob["neck"] = (0.0, 0.0, H + collar * 0.6)
    return ob


def cord_lock(name, loc, M_body, M_btn, rot=(0, 0, 0), size=0.022):
    """Spring cord lock: a rounded barrel with a domed button on top."""
    r = size * 0.42
    body = S.obj(f"{name}_Body", S.cyl_bm(r, size, (0, 0, 0), "Z", 24), M_body)
    S.soften(body, r * 0.35, 3, 30)
    btn = S.obj(f"{name}_Btn", S.cyl_bm(r * 0.7, size * 0.3, (0, 0, size * 0.55), "Z", 20), M_btn)
    S.soften(btn, r * 0.25, 2, 30)
    S.group(name, [body, btn], loc, rot)
    return [body, btn]


def rolled_sheet(name, L, W, thick, roll_at, mat, r0=0.03, du=0.006, dv=0.02, uv_scale=1.0, wave=0.0, seed=4):
    """A flat sheet (u along 0..L, v across -W/2..W/2) lying on the floor, its far end rolled up from
    roll_at. Returns (object, Roll). `wave` adds a gentle lift so the flat part is not glass-flat."""
    rl = Roll(roll_at, L, thick, r0=r0, gap=1.25)
    rnd = random.Random(seed)
    ph = rnd.uniform(0, 6)
    nu, nv = int(L / du), max(2, int(W / dv))
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    grid = []
    for i in range(nu + 1):
        u = L * i / nu
        row = []
        for j in range(nv + 1):
            v = -W / 2 + W * j / nv
            lift = 0.0
            if wave and u < roll_at:
                lift = wave * max(0.0, math.sin(u * 7 + ph) * math.sin(v * 3 + ph)) * (u / roll_at)
            row.append(bm.verts.new(rl.map(u, v, thick / 2 + lift)))
        grid.append(row)
    for i in range(nu):
        for j in range(nv):
            f = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
            for lp, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                lp[uvl].uv = (L * ii / nu * uv_scale, W * jj / nv * uv_scale)
    ob = S.obj(name, bm, mat)
    so = ob.modifiers.new("Thick", "SOLIDIFY")
    so.thickness = thick
    so.offset = 0.0
    so.use_even_offset = True
    return ob, rl


def fleece(name, hexcol, grid=None, rough=0.95, sheen=0.45, fuzz=0.25, tile=0.03):
    """Brushed polyester fleece (liners, blankets, microfibre): soft velvet sheen, fine fuzzy bump from
    the bi_stretch scan at a small tile, and an optional grid-fleece channel pattern every `grid` m
    (needs UVs in metres). Dark fleece stays dark: specular kept low."""
    import softgoods as SG
    m = SG.ph_fabric(name, hexcol, "bi_stretch", tile=tile, rough=(rough - 0.08, rough), nor=0.35, sheen=sheen,
                     tint_var=0.07, spec=0.18)
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    import materials as MAT
    try:
        b.inputs["Sheen Roughness"].default_value = 0.5
        # sheen tinted toward the fleece colour, or dark fleece turns pale grey
        c = MAT._col(hexcol)
        b.inputs["Sheen Tint"].default_value = (min(1, c[0] * 2.2 + 0.08), min(1, c[1] * 2.2 + 0.08),
                                                min(1, c[2] * 2.2 + 0.08), 1)
    except KeyError:
        pass
    nm = b.inputs["Normal"].links[0].from_node
    tc = n.new("ShaderNodeTexCoord")
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 900.0
    nz.inputs["Detail"].default_value = 4.0
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    h = nz.outputs["Fac"]
    if grid:
        g = SG._grid_lines(n, l, tc.outputs["UV"], grid, width_pow=6.0)
        ad = n.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"
        ad.inputs[1].default_value = -0.8
        l.new(g, ad.inputs[0]); l.new(nz.outputs["Fac"], ad.inputs[2])
        h = ad.outputs[0]
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = fuzz
    bump.inputs["Distance"].default_value = 0.0004
    l.new(h, bump.inputs["Height"])
    l.new(nm.outputs["Normal"], bump.inputs["Normal"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m
