"""Line drawings for /fitness. Simple stick figures and props, drawn in currentColor.

Each drawing is a list of shapes on a 120 x 100 canvas (ground at y = 94).
"""

G = 94  # ground line


def _pl(pts, cls=""):
    d = " ".join(f"{x},{y}" for x, y in pts)
    c = f' class="{cls}"' if cls else ""
    return f'<polyline points="{d}"{c}/>'


def _head(x, y, r=6):
    return f'<circle cx="{x}" cy="{y}" r="{r}"/>'


def _band(pts):
    return _pl(pts, "band")


def _kb(x, y):
    # kettlebell: body + handle
    return (f'<circle cx="{x}" cy="{y + 3}" r="5" class="fill"/>'
            f'<path d="M{x - 3.5},{y - 1} q3.5,-7 7,0"/>')


def _rect(x, y, w, h, cls="prop"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.5" class="{cls}"/>'


def _ground(x1=6, x2=114):
    return f'<line x1="{x1}" y1="{G}" x2="{x2}" y2="{G}" class="ground"/>'


def _door(x, y=10):
    return _rect(x, y, 12, G - y) + f'<circle cx="{x + 3}" cy="{(y + G) // 2}" r="1.2" class="fill"/>'


ART = {
    # ---- Pair 1
    "rdl": [_ground(), f'<line x1="104" y1="18" x2="104" y2="{G}" class="prop"/>',
            _pl([(52, G), (54, 74), (58, 56)]), _pl([(58, 56), (80, 54), (102, 52)]),
            _pl([(58, 56), (34, 44)]), _head(26, 40), _pl([(36, 45), (38, 66)]), _kb(38, 68)],
    "chest": [_ground(), _door(100), _pl([(60, 56), (50, 74), (46, G)]), _pl([(60, 56), (66, 75), (72, G)]),
              _pl([(60, 56), (58, 30)]), _head(57, 21), _pl([(58, 32), (68, 38), (52, 38)]),
              _band([(52, 38), (100, 36)])],
    # ---- Pair 2
    "goblet": [_ground(), '<polygon points="26,86 26,94 74,94" class="prop"/>',
               _pl([(36, 88), (52, 91)]), _pl([(38, 88), (60, 72), (38, 70)]),
               _pl([(38, 70), (44, 42)]), _head(46, 33), _pl([(44, 44), (50, 58), (54, 50)]), _kb(56, 47)],
    "row": [_ground(), _pl([(60, G), (58, 76), (64, 60)]), _pl([(64, 60), (38, 48)]), _head(30, 45),
            _pl([(42, 50), (56, 42), (50, 58)]), _band([(58, G), (50, 58)])],
    # ---- Pair 3
    "bridge": [_ground(), _head(12, 87), _pl([(20, 89), (54, 74)]), _pl([(54, 74), (80, 81), (106, G)]),
               _pl([(22, 90), (44, 93)])],
    "triceps": [_ground(), _pl([(60, 60), (52, 78), (44, G)]), _pl([(60, 60), (68, 78), (76, G)]),
                _pl([(60, 60), (60, 34)]), _head(62, 25), _pl([(59, 36), (60, 9), (47, 19)]),
                _band([(44, G), (47, 19)])],
    # ---- Pair 4
    "split": [_ground(), _rect(84, 68, 24, 6), f'<line x1="87" y1="74" x2="87" y2="{G}" class="prop"/>',
              f'<line x1="105" y1="74" x2="105" y2="{G}" class="prop"/>',
              _pl([(54, 62), (66, 88), (90, 68)]), _pl([(54, 62), (36, 70), (36, G)]),
              _pl([(54, 62), (54, 36)]), _head(54, 27), _pl([(54, 40), (46, 54), (44, 64)])],
    "pulldown": [_ground(), _door(4, 6), _pl([(74, 90), (28, 91)]), _pl([(74, 90), (72, 62)]), _head(72, 53),
                 _pl([(72, 64), (64, 78), (60, 64)]), _band([(60, 64), (16, 12)])],
    # ---- Extras
    "spanish": [_ground(), _rect(100, 36, 8, 58), _pl([(70, G), (70, 72), (48, 70)]), _pl([(48, 70), (56, 44)]),
                _head(58, 35), _pl([(55, 47), (76, 54)]), _band([(70, 72), (100, 70)])],
    "stepdown": [_ground(), _rect(42, 76, 40, 18), f'<line x1="94" y1="28" x2="94" y2="{G}" class="prop"/>',
                 _pl([(64, 76), (68, 62), (58, 46)]), _pl([(58, 46), (48, 64), (42, 90)]),
                 _pl([(58, 46), (58, 22)]), _head(58, 13), _pl([(58, 26), (76, 34), (94, 34)])],
    "calf": [_ground(), _rect(40, 80, 44, 14), _pl([(60, 44), (60, 62), (59, 76), (63, 80)]),
             _pl([(60, 44), (60, 20)]), _head(60, 11), _pl([(60, 24), (54, 46)]), _pl([(60, 24), (66, 46)])],
    "kickback": [_ground(), _door(100), _pl([(54, 56), (52, 75), (50, G)]), _pl([(54, 56), (72, 66), (88, 74)]),
                 _pl([(54, 56), (46, 30)]), _head(43, 21), _pl([(47, 32), (40, 52)]),
                 _band([(88, 74), (100, 90)])],
    "carry": [_ground(), _pl([(60, 58), (56, 76), (52, G)]), _pl([(60, 58), (64, 76), (68, G)]),
              _pl([(60, 58), (60, 32)]), _head(60, 23), _pl([(60, 34), (70, 46), (72, 60)]), _kb(72, 62),
              _pl([(60, 34), (52, 56)])],
    "pallof": [_ground(), f'<line x1="110" y1="10" x2="110" y2="{G}" class="prop"/>',
               _pl([(50, 58), (46, 76), (42, G)]), _pl([(50, 58), (54, 76), (58, G)]),
               _pl([(50, 58), (50, 32)]), _head(50, 23), _pl([(50, 36), (82, 38)]), _band([(82, 38), (110, 40)])],
    "hipflexor": [_ground(), _pl([(62, 66), (40, 70), (38, G)]), _pl([(62, 66), (74, 92), (98, G)]),
                  _pl([(62, 66), (60, 38)]), _head(60, 29), _pl([(60, 42), (58, 62)])],
    # ---- Cardio snacks
    "swing": [_ground(), _pl([(60, 60), (54, 78), (50, G)]), _pl([(60, 60), (66, 78), (70, G)]),
              _pl([(60, 60), (58, 34)]), _head(57, 25), _pl([(58, 36), (82, 40)]), _kb(86, 38),
              '<path d="M70,82 Q96,70 90,44" class="band"/>'],
    "squat": [_ground(), _pl([(40, G), (60, 72), (40, 70)]), _pl([(40, 70), (48, 42)]), _head(50, 33),
              _pl([(48, 44), (56, 56), (60, 48)]), _kb(62, 45)],
    "box": [_ground(), _pl([(60, 58), (56, 76), (52, G)]), _pl([(60, 58), (64, 76), (68, G)]),
            _pl([(60, 58), (60, 32)]), _head(60, 23), _rect(46, 38, 30, 20), _pl([(60, 34), (48, 44)]),
            _pl([(60, 34), (74, 44)])],
    "dance": [_ground(), _pl([(56, 58), (46, 74), (44, G)]), _pl([(56, 58), (70, 72), (64, 84)]),
              _pl([(56, 58), (58, 32)]), _head(59, 23), _pl([(58, 34), (44, 22), (40, 10)]),
              _pl([(58, 34), (76, 26), (84, 12)]),
              '<path d="M92,40 v-14 l8,-3 v14" class="thin"/><circle cx="90" cy="41" r="2.5" class="fill"/>'
              '<circle cx="98" cy="38" r="2.5" class="fill"/>'],
}

ALT = {
    "rdl": "Line drawing: a person balances on one leg, hinged forward, the other foot pressed against a wall behind, a kettlebell hanging from one hand.",
    "chest": "Line drawing: a person faces away from a door in a staggered stance, hands at the chest, a band pulling back from the door.",
    "goblet": "Line drawing: a person holds a low squat with heels raised on a slant board and a kettlebell at the chest.",
    "row": "Line drawing: a person hinged forward, standing on a band and pulling the handles to the ribs.",
    "bridge": "Line drawing: a person lying on the floor with legs nearly straight, hips lifted off the ground.",
    "triceps": "Line drawing: a person standing with one elbow pointing up and the hand dropped behind the head, holding a band anchored under the back foot.",
    "split": "Line drawing: a person in a deep split squat with the back foot resting on a stool.",
    "pulldown": "Line drawing: a person sitting on the floor facing a door, pulling a band down from the top of the door, elbows at the sides.",
    "spanish": "Line drawing: a person sitting back into a squat with a strap behind the knees tied to a post.",
    "stepdown": "Line drawing: a person standing on a low step holding a rail, slowly lowering the other heel toward the floor.",
    "calf": "Line drawing: a person standing tall on the balls of the feet on a step.",
    "kickback": "Line drawing: a person pressing one leg straight back against a band anchored low on a door.",
    "carry": "Line drawing: a person standing tall with a kettlebell in one hand.",
    "pallof": "Line drawing: a person standing sideways to a band anchor, arms pressed straight out.",
    "hipflexor": "Line drawing: a person in a half-kneeling stretch, one knee on the floor.",
    "swing": "Line drawing: a person swinging a kettlebell up to chest height.",
    "squat": "Line drawing: a person in a squat holding a kettlebell at the chest.",
    "box": "Line drawing: a person carrying a box in both arms.",
    "dance": "Line drawing: a person dancing with arms up and a music note nearby.",
}


def figure(key, cls="fig", alt=True):
    body = "".join(ART[key])
    label = f'role="img" aria-label="{ALT[key]}"' if alt else 'aria-hidden="true"'
    return f'<svg class="{cls}" viewBox="0 0 120 100" {label}>{body}</svg>'


# ---- Small icons (24 x 24), stroke-based
ICON = {
    "booster": '<path d="M6 13l6-6 6 6M6 19l6-6 6 6"/>',
    "onpace": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "pairit": '<path d="M12 5v14M5 12h14"/>',
    "enjoy": '<path d="M12 20s-7-4.4-7-9.6A3.9 3.9 0 0 1 12 8a3.9 3.9 0 0 1 7 2.4C19 15.6 12 20 12 20z"/>',
    "omega": '<path d="M3 12c3.5-4.5 9-5.5 13.5 0-4.5 5.5-10 4.5-13.5 0z"/><path d="M16.5 12l4.5-3.5v7z"/><circle cx="7.2" cy="11" r=".9" class="fill"/>',
    "copy": '<rect x="8" y="8" width="11" height="12" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h8"/>',
    "print": '<path d="M7 9V4h10v5M7 17H5a2 2 0 0 1-2-2v-4a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v4a2 2 0 0 1-2 2h-2"/><rect x="7" y="14" width="10" height="6" rx="1"/>',
    "download": '<path d="M12 4v11M7 10.5l5 5 5-5M5 20h14"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
}


def icon(key, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{ICON[key]}</svg>'


# ---- Food and rule icons (48 x 48)
FOOD = {
    "fish": '<path d="M5 24c7-9 21-11 30 0-9 11-23 9-30 0z"/><path d="M35 24l9-7v14z"/><circle cx="13" cy="22" r="1.6" class="fill"/><path d="M20 19c2 3 2 7 0 10"/>',
    "wrap": '<rect x="6" y="15" width="36" height="18" rx="9" transform="rotate(-18 24 24)"/><path d="M14 27c-3-2-3-6 0-7 3-1 5 2 3 4"/><path d="M24 20l12-4M25 27l12-4"/>',
    "yogurt": '<path d="M10 18h28l-4 24H14z"/><path d="M8 18h32"/><circle cx="19" cy="12" r="3"/><circle cx="26" cy="10" r="3"/><circle cx="31" cy="14" r="3"/>',
    "shaker": '<path d="M15 14h18l-2 28H17z"/><rect x="17" y="6" width="14" height="8" rx="2"/><path d="M16 24h16"/>',
    "bowl": '<path d="M6 22h36c0 10-8 18-18 18S6 32 6 22z"/><path d="M14 30c3 2 7 3 10 3"/><path d="M33 20l8-14"/><circle cx="16" cy="18" r="2"/><circle cx="23" cy="16" r="2"/><circle cx="29" cy="18" r="2"/>',
    "egg": '<path d="M24 6c8 0 14 13 14 22a14 14 0 0 1-28 0C10 19 16 6 24 6z"/><path d="M18 29a6 6 0 0 0 6 6"/>',
    "kettlebell": '<circle cx="24" cy="30" r="12"/><path d="M15 22c-2-9 3-14 9-14s11 5 9 14"/><path d="M19 30h10"/>',
    "plate": '<circle cx="26" cy="25" r="15"/><circle cx="26" cy="25" r="9"/><path d="M6 8v12M4 8v6a2 2 0 0 0 4 0V8M6 20v20"/>',
    "moon": '<path d="M30 7a17 17 0 1 0 11 27A14 14 0 0 1 30 7z"/><path d="M36 10l1.5 3 3 1.5-3 1.5L36 19l-1.5-3-3-1.5 3-1.5z"/>',
}


def food(key, cls="food"):
    return f'<svg class="{cls}" viewBox="0 0 48 48" aria-hidden="true">{FOOD[key]}</svg>'
