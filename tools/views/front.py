"""Front view. Traced on the left half of the photo and mirrored (truck is symmetric)."""
from linework import P, C, E, HEAVY, MED, LIGHT, FINE

PHOTO = "Toyota-Tundra-Front-Claveys-Corner.jpg"
CROP = (360, 300, 1172, 975)
CX = 766  # centre line


def mx(p):
    return (2 * CX - p[0],) + tuple(p[1:])


def both(shape):
    """The shape plus its mirror image."""
    m = type(shape)(**{**shape.__dict__})
    if isinstance(shape, P):
        m.pts = [mx(p) for p in shape.pts]
    else:
        m.cx = 2 * CX - shape.cx
        if isinstance(shape, E):
            m.rot = -shape.rot
    return [shape, m]


def full(half, w, closed=False):
    """Half path running from the centre line outwards -> whole symmetric path."""
    pts = list(reversed([mx(p) for p in half[1:]])) + list(half)
    return P(pts, w, closed)


def rrect(x0, y0, x1, y1, r, w):
    return P([(x0 + r, y0), (x1 - r, y0, 'c'), (x1 - r * 0.3, y0 + r * 0.3), (x1, y0 + r, 'c'),
              (x1, y1 - r, 'c'), (x1 - r * 0.3, y1 - r * 0.3), (x1 - r, y1, 'c'),
              (x0 + r, y1, 'c'), (x0 + r * 0.3, y1 - r * 0.3), (x0, y1 - r, 'c'),
              (x0, y0 + r, 'c'), (x0 + r * 0.3, y0 + r * 0.3), (x0 + r, y0, 'c')], w)


SHAPES = [
    # ---- silhouette: roof, A-pillars, fenders, flares (one path, mirrored)
    P(list(reversed([mx(p) for p in [
        (766, 328), (600, 328), (566, 331), (553, 344), (520, 400), (484, 458, 'c'),
        (486, 476, 'c'), (450, 490), (437, 512), (433, 548), (428, 588), (408, 604),
        (401, 650), (401, 760), (403, 818, 'c')]][1:])) +
      [(766, 328), (600, 328), (566, 331), (553, 344), (520, 400), (484, 458, 'c'),
       (486, 476, 'c'), (450, 490), (437, 512), (433, 548), (428, 588), (408, 604),
       (401, 650), (401, 760), (403, 818, 'c')], HEAVY),
    # ---- windshield + cowl + hood
    full([(766, 350), (580, 351, 'c'), (566, 356), (500, 462, 'c'), (504, 467, 'c'), (766, 467)], MED),
    full([(766, 479), (494, 479)], LIGHT),                              # cowl / hood rear
    full([(766, 527), (600, 526), (548, 532), (528, 540)], LIGHT),      # hood leading edge
    *both(P([(586, 484), (620, 495), (648, 508)], FINE)),              # hood bulge creases
    *both(P([(497, 482), (520, 510), (540, 531)], FINE)),              # hood / fender split
    rrect(740, 377, 792, 391, 5, FINE),                                 # rear-view mirror
    # ---- mirrors
    *both(rrect(384, 431, 451, 481, 12, MED)),
    *both(P([(389, 470), (447, 470)], FINE)),
    *both(P([(451, 461, 'c'), (484, 467, 'c'), (486, 480, 'c'), (451, 477, 'c')], LIGHT, closed=True)),
    # ---- headlights
    *both(P([(426, 540, 'c'), (470, 537), (522, 545, 'c'), (512, 562), (494, 576, 'c'),
             (440, 578, 'c'), (425, 570)], MED, closed=True)),
    *both(P([(432, 548), (500, 550)], FINE)),
    *both(P([(426, 590, 'c'), (440, 590, 'c'), (440, 636, 'c'), (426, 636, 'c')], LIGHT, closed=True)),  # amber
    *both(P([(440, 592, 'c'), (488, 592, 'c'), (490, 690, 'c'), (440, 690, 'c')], LIGHT, closed=True)),  # side vent
    *both(P([(444, 612), (486, 612)], FINE)), *both(P([(444, 634), (487, 634)], FINE)),
    *both(P([(444, 656), (488, 656)], FINE)),
    # ---- grille
    full([(766, 541), (574, 541, 'c'), (512, 602, 'c'), (510, 690, 'c'), (532, 716, 'c'), (766, 716)],
         MED),
    full([(766, 550), (580, 550, 'c'), (524, 606, 'c'), (522, 684, 'c'), (538, 706, 'c'), (766, 706)],
         FINE),                                                         # grille frame inner lip
    *[full([(766, y), (540 if y < 606 else 529, y)], LIGHT) for y in (598, 627, 657, 686)],
    *[full([(766, y + 6), (529, y + 6)], FINE) for y in (598, 627, 657, 686)],
    E(CX, 578, 36, 23, MED), E(CX, 571, 25, 9, LIGHT), E(CX, 584, 9, 18, LIGHT),   # badge
    # ---- body-colour surround / bumper
    *both(P([(530, 541), (500, 580), (492, 625), (494, 690), (500, 720), (508, 760), (508, 842)], MED)),
    *both(P([(408, 690), (490, 690)], LIGHT)),                          # bumper end cap top
    *both(P([(406, 760), (430, 770), (500, 772)], FINE)),
    full([(766, 845), (520, 845, 'c'), (508, 842)], HEAVY),            # bumper bottom
    *both(P([(548, 733), (548, 840)], LIGHT)),                          # lower valance sides
    *both(rrect(556, 718, 622, 733, 6, MED)),                           # light bars
    full([(766, 748), (652, 748, 'c'), (652, 753, 'c'), (766, 753)], LIGHT),  # lower slot
    rrect(700, 768, 818, 828, 6, MED),                                  # plate
    # ---- tyres (seen head-on) + ground
    *both(rrect(406, 816, 501, 954, 14, HEAVY)),
    *[s for x in (431, 454, 477) for s in both(P([(x, 826), (x, 944)], FINE))],
    *both(P([(418, 818), (418, 952)], FINE)),
    P([(380, 955), (1152, 955)], FINE),
]
