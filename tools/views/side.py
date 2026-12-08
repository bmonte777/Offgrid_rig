"""Side profile (driver's... passenger side, truck facing right). Photo coords."""
import math
from linework import P, C, E, HEAVY, MED, LIGHT, FINE

PHOTO = "Toyota-Tundra-Side-Profile-.jpg"
CROP = (225, 535, 1265, 905)


def wheel(cx, cy, tire=68, rim=50):
    s = [C(cx, cy, tire, HEAVY), C(cx, cy, tire - 7, FINE), C(cx, cy, rim, MED),
         C(cx, cy, rim - 5, FINE), C(cx, cy, 9, MED), C(cx, cy, 4, FINE)]
    for k in range(6):  # six split spokes
        for off in (-7, 7):
            a = math.radians(k * 60 + off - 90)
            a2 = math.radians(k * 60 + off * 0.45 - 90)
            s.append(P([(cx + 12 * math.cos(a2), cy + 12 * math.sin(a2)),
                        (cx + (rim - 6) * math.cos(a), cy + (rim - 6) * math.sin(a))], LIGHT))
    return s


def flare(x0, x1, top, bottom, inset=8):
    cx = (x0 + x1) / 2
    hw = (x1 - x0) / 2
    outer = [(x0, bottom, 'c'), (x0 + 2, bottom - 32), (x0 + hw * 0.14, bottom - 62),
             (x0 + hw * 0.4, top + 15), (cx, top), (x1 - hw * 0.4, top + 15),
             (x1 - hw * 0.14, bottom - 62), (x1 - 2, bottom - 32), (x1, bottom, 'c')]
    x0i, x1i, ti = x0 + inset + 2, x1 - inset - 2, top + inset + 3
    hwi = (x1i - x0i) / 2
    inner = [(x0i, bottom), (x0i + 2, bottom - 30), (x0i + hwi * 0.14, bottom - 58),
             (x0i + hwi * 0.4, ti + 14), (cx, ti), (x1i - hwi * 0.4, ti + 14),
             (x1i - hwi * 0.14, bottom - 58), (x1i - 2, bottom - 30), (x1i, bottom)]
    return [P(outer, MED), P(inner, LIGHT)]


SHAPES = [
    # ---- body silhouette: rear bumper -> bed -> cab -> hood -> front bumper
    P([(357, 804, 'c'), (300, 803), (262, 801, 'c'), (257, 780), (258, 756), (263, 748, 'c'),
       (263, 700), (264, 668), (268, 650, 'c'), (420, 647), (565, 649, 'c'),
       (569, 649, 'c'), (570, 615), (574, 586), (584, 572), (600, 567), (750, 566),
       (850, 571, 'c'), (900, 598), (945, 628), (968, 650, 'c'),
       (1012, 654), (1110, 662), (1180, 673), (1207, 684, 'c'),
       (1213, 700), (1218, 728), (1227, 760), (1235, 790, 'c'), (1233, 820, 'c'),
       (1178, 821, 'c'), (1174, 806, 'c')], HEAVY),
    # bed-to-cab gap
    P([(565, 649), (565, 806)], MED),
    # body bottom between the wheels
    P([(543, 806, 'c'), (980, 806, 'c')], MED),
    # rocker / frame shadow line
    P([(573, 806), (575, 821), (590, 827), (948, 827), (961, 820), (963, 806)], LIGHT),
    # ---- wheel flares
    *flare(355, 543, 699, 806),
    *flare(980, 1174, 708, 806),
    # ---- wheels
    *wheel(449, 816),
    *wheel(1074, 812, 69, 51),
    # ---- glass
    P([(624, 580, 'c'), (760, 579, 'c'), (760, 658, 'c'), (680, 657), (634, 651), (616, 639),
       (612, 612), (615, 588)], MED, closed=True),
    P([(888, 659), (781, 659, 'c'), (781, 580, 'c'), (846, 585), (880, 604), (898, 617)], MED),
    P([(590, 573), (700, 571), (846, 576)], FINE),          # roof drip rail
    # ---- doors
    P([(586, 590), (583, 700), (582, 802)], LIGHT),          # rear door, rear edge
    P([(770, 659), (769, 802)], LIGHT),                       # door split
    P([(966, 652), (968, 726), (964, 802)], LIGHT),          # front door, front edge
    P([(582, 802), (964, 802)], LIGHT),                       # door bottoms
    P([(592, 676, 'c'), (637, 676), (640, 681), (637, 686, 'c'), (592, 686, 'c'), (589, 681)],
      LIGHT, closed=True),                                     # rear door handle
    P([(776, 679, 'c'), (820, 679), (823, 684), (820, 689, 'c'), (776, 689, 'c'), (773, 684)],
      LIGHT, closed=True),                                     # front door handle
    # ---- creases
    P([(596, 704), (760, 703), (960, 700)], FINE),            # door shoulder line
    P([(604, 753), (780, 754), (940, 754)], LIGHT),           # lower door trim line
    P([(843, 748, 'c'), (905, 748, 'c'), (905, 757, 'c'), (843, 757, 'c')], FINE, closed=True),  # badge
    P([(300, 700), (340, 678), (400, 668), (470, 667), (515, 672), (540, 690)], FINE),  # bed sculpt
    P([(263, 758), (330, 760)], FINE),                        # rear bumper crease
    P([(975, 678), (1050, 679), (1115, 683)], LIGHT),         # fender trim band
    P([(975, 685), (1050, 686), (1112, 690)], FINE),
    # ---- tail light
    P([(264, 672, 'c'), (292, 672, 'c'), (294, 686, 'c'), (277, 692), (275, 714), (277, 734),
       (292, 738, 'c'), (293, 748, 'c'), (264, 748, 'c')], MED, closed=True),
    P([(276, 805, 'c'), (300, 805, 'c'), (300, 812, 'c'), (276, 812, 'c')], LIGHT, closed=True),  # hitch
    # ---- mirror
    P([(887, 622), (905, 619), (922, 625), (931, 638), (928, 650), (912, 655), (893, 653),
       (884, 640)], MED, closed=True),
    P([(899, 654, 'c'), (898, 663, 'c'), (932, 661, 'c'), (929, 649, 'c')], LIGHT),
    # ---- front end
    P([(1116, 684, 'c'), (1150, 684), (1200, 690, 'c'), (1193, 702), (1186, 715),
       (1184, 731, 'c'), (1177, 722), (1170, 704), (1140, 695), (1118, 690)], MED, closed=True),
    P([(1205, 700), (1206, 755)], FINE), P([(1211, 700), (1213, 755)], FINE),  # grille edge
    P([(1174, 762), (1205, 757), (1229, 766)], LIGHT),        # bumper top
    P([(1180, 804), (1232, 800)], FINE),
    # ground
    P([(320, 885), (1240, 885)], FINE),
]
