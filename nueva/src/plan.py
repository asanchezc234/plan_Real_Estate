"""Draws the before/after floor plan as SVG. Units are arbitrary: the layout is illustrative."""
T, B, L, R, H1, H2 = 5, 415, 5, 895, 178, 230   # shell and hallway

def wall(x1, y1, x2, y2, gaps=(), w=6):
    """Straight wall with openings; gaps are (start, end) along its direction."""
    out, horiz = [], y1 == y2
    pos, end = (x1, x2) if horiz else (y1, y2)
    for a, b in [*gaps, (end, end)]:
        if a > pos:
            out.append(f"M{pos} {y1}H{a}" if horiz else f"M{x1} {pos}V{a}")
        pos = b
    return f'<path class="w" style="stroke-width:{w}" d="{"".join(out)}"/>'

def door(x, y, up, r=34):
    """Leaf plus swing for an opening that starts at x on a horizontal wall."""
    s = -1 if up else 1
    return f'<path class="d" d="M{x} {y}V{y+s*r}A{r} {r} 0 0 {1 if up else 0} {x+r} {y}"/>'

def bed(x, y, flip=False):
    p = y + 46 if flip else y + 5
    q = y + 40 if flip else y + 22
    return (f'<rect class="f" x="{x}" y="{y}" width="34" height="62" rx="2"/>'
            f'<rect class="f" x="{x+5}" y="{p}" width="24" height="11" rx="3"/><path class="f" d="M{x} {q}h34"/>')

def bath(x, y, tub=True):
    s = f'<ellipse class="f" cx="{x+12}" cy="{y+24}" rx="9" ry="12"/><rect class="f" x="{x+2}" y="{y}" width="20" height="10"/>'
    s += f'<rect class="f" x="{x+30}" y="{y}" width="26" height="18"/><circle class="f" cx="{x+43}" cy="{y+9}" r="5"/>'
    if tub:
        s += f'<rect class="f" x="{x}" y="{y+76}" width="60" height="30"/><rect class="f" x="{x+4}" y="{y+80}" width="52" height="22" rx="10"/>'
    return s

def kitchen():
    s = f'<path class="f" d="M8 262H40V380H190V412"/><rect class="f" x="70" y="386" width="36" height="22"/>'
    s += "".join(f'<circle class="f" cx="{x}" cy="{y}" r="6"/>' for x in (16, 31) for y in (300, 317))
    s += '<rect class="f" x="110" y="286" width="92" height="42" rx="3"/>'
    s += "".join(f'<circle class="f" cx="{x}" cy="{y}" r="7"/>' for x in (128, 156, 184) for y in (274, 340))
    return s

def windows(xs, ys=(T, B)):
    return "".join(f'<path class="g" d="M{x} {y}h{w}"/><path class="gl" d="M{x} {y}h{w}"/>' for y in ys for x, w in xs)

def label(x, y, en, es, n=False):
    if n:
        return f'<text class="n" x="{x}" y="{y}">{en}</text>'
    return f'<text class="t en" lang="en" x="{x}" y="{y}">{en}</text><text class="t es" lang="es" x="{x}" y="{y}">{es}</text>'

SHELL = f'<rect class="w" x="{L}" y="{T}" width="{R-L}" height="{B-T}" style="stroke-width:10"/>'

def before():
    s = wall(L, H1, R, H1, [(120, 156), (370, 406), (520, 556), (790, 826)])
    s += wall(345, T, 345, H1) + wall(430, T, 430, H1) + wall(735, T, 735, H1)
    s += door(120, H1, True) + door(370, H1, True) + door(520, H1, True) + door(790, H1, True)
    s += SHELL + windows([(70, 70), (220, 70), (530, 90)], (T,)) + windows([(90, 80), (400, 120), (640, 120)], (B,))
    s += '<rect class="f" x="60" y="26" width="76" height="74" rx="2"/><path class="f" d="M60 54h76"/><rect class="f" x="600" y="26" width="76" height="74" rx="2"/><path class="f" d="M600 54h76"/>'
    s += bath(356, 16) + bath(752, 16) + kitchen()
    s += '<ellipse class="f" cx="400" cy="322" rx="56" ry="30"/>' + "".join(f'<circle class="f" cx="{x}" cy="{y}" r="8"/>' for x in (372, 400, 428) for y in (280, 364))
    s += '<rect class="f" x="620" y="372" width="150" height="34" rx="5"/><path class="f" d="M670 372v34M720 372v34"/><rect class="f" x="655" y="310" width="80" height="34" rx="2"/><rect class="f" x="800" y="290" width="38" height="44" rx="5"/>'
    return s + label(610, 262, "Open living and dining", "Sala y comedor abiertos")

def after():
    s = "".join(f'<rect class="new" x="{a}" y="{H2}" width="{b-a}" height="{B-H2}"/>' for a, b in ((300, 480), (480, 660), (660, 785)))
    top, bot = [(120, 154), (290, 324), (372, 406), (550, 584), (680, 714), (800, 834)], [(200, 280), (320, 354), (500, 534), (676, 710), (806, 840)]
    s += wall(L, H1, R, H1, top) + wall(L, H2, R, H2, bot)
    s += "".join(wall(x, T, x, H1) for x in (175, 345, 430, 605, 735)) + "".join(wall(x, H2, x, B) for x in (300, 480, 660, 785))
    s += "".join(door(a, H1, True) for a, _ in top) + "".join(door(a, H2, False) for a, _ in bot[1:])
    s += SHELL + windows([(55, 70), (225, 70), (480, 70), (645, 50)], (T,)) + windows([(90, 80), (355, 70), (535, 70), (700, 50)], (B,))
    for x in (22, 192, 447):
        s += bed(x, 22) + bed(x + 48, 22)
    s += bed(622, 22)
    for x in (384, 564):
        s += bed(x, 340, True) + bed(x + 48, 340, True)
    s += bed(738, 340, True) + bath(356, 16) + bath(752, 16) + kitchen() + bath(812, 330, False)
    for n, (x, y) in enumerate(((142, 72), (312, 72), (572, 72), (692, 72), (330, 392), (510, 392), (692, 392)), 1):
        s += label(x, y, str(n), "", True)
    return s
