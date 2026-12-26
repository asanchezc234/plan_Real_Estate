"""The five houses, each drawn open with its photos inside the rooms. Units are the drawing's own (1264 wide)."""
import pathlib
from PIL import Image

INK, WOOD, FINE = "#24292b", "#b98a5a", "#96958d"
img = pathlib.Path(__file__).parent / "img"

def block(*rects):
    """Walls and floors cut by the section: solid."""
    return f'<path fill="{INK}" d="' + "".join(f"M{x} {y}h{w}v{h}h{-w}z" for x, y, w, h in rects) + '"/>'

def fill(d, color=INK): return f'<path fill="{color}" d="{d}"/>'
def line(d, color=INK, w=1.3): return f'<path fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" d="{d}"/>'
def ground(g, h, x1, x2):
    """Ground on both sides of the house, and the earth under it."""
    return line(f"M-900 {g}H{x1}M{x2} {g}H2164", INK, 2)

# Room: x, y, width, height, name, finished photo, its caption, photo during the work, its caption.
# purpose and time stay empty until the owner gives them; an empty value shows nothing.
HOUSES = {
"a": dict(h=950, ground=854, title="The raised addition|La ampliación elevada", purpose="", time="",
    text="A new room on its own posts, beside a black brick house, with a bathroom and a screened porch facing the yard.|Un cuarto nuevo sobre sus propios postes, junto a una casa de ladrillo negro, con baño y un porche en malla hacia el patio.",
    rooms=[(440, 184, 370, 284, "The new room|El cuarto nuevo", "a-frame", "During: the inside, framed|Durante: el interior en estructura", None, None),
           (822, 184, 200, 284, "Bathroom|Baño", "a-bath", "After: bathroom|Después: baño", None, None),
           (1034, 184, 200, 284, "Shower|Ducha", "a-shower", "After: shower|Después: ducha", None, None)],
    lower=[(440, 542, 256, 300, "Outside, going up|Por fuera, en obra", "stage-wrap", "During: the outside, wrapped|Durante: el exterior con la membrana"),
           (708, 542, 258, 300, "Black siding|Fachada negra", "a-ext", "After: black siding and porch|Después: fachada negra y porche"),
           (978, 542, 256, 300, "From the yard|Desde el patio", "stage-done", "After: the path to the new room|Después: el camino al cuarto nuevo")],
    draw=lambda tree: ground(854, 950, 428, 1246) + line(tree(52, 854, 46, 9), FINE, 1.1)
        + fill("M90 372 118 330H424V372Z") + fill("M108 372H428V854H108Z", "#3a4042")
        + line("".join(f"M108 {y}H428" for y in range(388, 854, 16)) + "".join(f"M{x + (y % 32 == 20) * 14} {y - 16}v16" for y in range(404, 860, 16) for x in range(122, 404, 28)), "#96958d", .8)
        + '<path fill="#e6e4df" d="M170 420h62v70h-62zM290 420h62v70h-62zM170 640h62v84h-62zM290 640h62v84h-62z"/>' + line("M201 420v70M170 455h62M321 420v70M290 455h62M201 640v84M170 682h62M321 640v84M290 682h62")
        + "".join(f'<path fill="{WOOD}" stroke="{INK}" stroke-width=".8" d="M{x} 480h12v362h-12z"/>' + fill(f"M{x - 9} 854h30v14h-30z", FINE) for x in (428, 1234))
        + block((428, 172, 12, 308), (810, 184, 12, 296), (1022, 184, 12, 296), (1234, 172, 12, 308), (428, 468, 818, 12), (428, 842, 818, 12), (696, 542, 12, 300), (966, 542, 12, 300))
        + line("M440 172H1234M536 134V172M640 94V172M744 54V172M837 20V172M930 54V172M1034 94V172M1138 134V172", FINE)
        + fill("M402 186 837 18 1272 186V170L837 0 402 170Z"),
    phone=("gable", "posts")),
"b": dict(h=1036, ground=511, title="The green kitchen|La cocina verde", purpose="", time="",
    text="New cabinets and counters in the kitchen. Downstairs, a built-in bench with hooks and shelves: the lower level now works as an entrance, with a place for everything.|Gabinetes y mesones nuevos en la cocina. Abajo, una banca a la medida con ganchos y repisas: el nivel inferior ahora funciona como entrada, con un lugar para cada cosa.",
    rooms=[(550, 158, 693, 353, "The front|La fachada", "b-front", "After: the front|Después: la fachada", None, None),
           (176, 249, 362, 250, "The kitchen|La cocina", "b-kitchen", "After: the same kitchen|Después: la misma cocina", "b-install", "During: cabinets going in|Durante: instalando gabinetes"),
           (562, 392, 400, 268, "The entrance, downstairs|La entrada, abajo", "b-mud", "After: mudroom|Después: la entrada", "b-mud-before", "During: bench and shelf, unpainted|Durante: banca y repisa sin pintar")],
    lower=[(176, 573, 374, 361, "The range wall|La pared de la estufa", "b-range", "After: the range wall|Después: la pared de la estufa"),
           (562, 734, 194, 200, "The living room|La sala", "b-living", "After: living room|Después: sala"),
           (768, 734, 194, 200, "Bathroom|Baño", "b-bath", "After: bathroom|Después: baño"),
           (974, 573, 269, 361, "The stairs|La escalera", "b-stairs", "After: stairs with wood treads|Después: escalera con peldaños de madera")],
    draw=lambda tree: ground(511, 1012, 164, 1255) + line(tree(76, 511, 40, 5), FINE, 1.1)
        + line("M250 236V249M330 227V249M410 218V249M490 209V249", FINE)
        + block((164, 240, 12, 271), (164, 499, 398, 12), (538, 200, 12, 311), (550, 380, 12, 292), (962, 380, 12, 292), (550, 380, 424, 12), (550, 660, 424, 12), (970, 380, 26, 131), (1243, 380, 12, 566), (164, 511, 12, 435), (164, 934, 1091, 12), (550, 672, 12, 262), (962, 672, 12, 262), (756, 734, 12, 200))
        + fill("M144 254 550 208V192L144 238Z") + fill("M974 338H1200L1268 382V390H974Z"),
    over=lambda: fill("M550 251 757 176 994 254V238L757 158 550 235Z"),
    phone=("front", "")),
"c": dict(h=1010, ground=921, title="One open room|Una sala abierta", purpose="", time="",
    text="Opened down to the studs, then closed again around the same fireplace. Living room, kitchen and deck doors now share one space.|Se abrió hasta la estructura y se cerró alrededor de la misma chimenea. La sala, la cocina y las puertas a la terraza ahora comparten un solo espacio.",
    rooms=[(232, 255, 548, 290, "The living room|La sala", "c-open", "After: the same room|Después: la misma sala", "c-gut", "During: opened to the studs|Durante: abierta hasta la estructura"),
           (792, 255, 390, 290, "Fireplace and deck doors|Chimenea y terraza", "c-fire", "After: fireplace and deck doors|Después: chimenea y puertas a la terraza", None, None)],
    lower=[(232, 619, 326, 290, "Bedroom|Cuarto", "c-bed", "After: bedroom|Después: cuarto"),
           (570, 619, 220, 290, "The kitchen|La cocina", "c-kitchen", "After: kitchen|Después: cocina"),
           (802, 619, 180, 290, "Hallway|Pasillo", "c-hall", "After: hallway|Después: pasillo"),
           (994, 619, 188, 290, "Bathroom|Baño", "c-bath", "After: bathroom|Después: baño")],
    draw=lambda tree: ground(921, 1010, 220, 1194) + line(tree(120, 921, 50, 14), FINE, 1.1)
        + fill("M1010 92H1064V230H1010Z") + fill("M1003 86H1071V94H1003Z")
        + line("M232 243H1182M330 214V243M430 188V243M530 162V243M630 136V243M707 118V243M784 136V243M884 162V243M984 188V243M1084 214V243", FINE)
        + block((220, 243, 12, 314), (780, 243, 12, 314), (1182, 243, 12, 314), (220, 545, 974, 12), (220, 557, 12, 364), (1182, 557, 12, 364), (220, 909, 974, 12), (558, 619, 12, 290), (790, 619, 12, 290), (982, 619, 12, 290))
        + fill("M190 256 707 122 1224 256V240L707 104 190 240Z")
        + fill("M1194 533H1330V542H1194ZM1318 542H1326V921H1318Z", WOOD) + line("M1194 478H1330M1194 486H1330M1328 478V533" + "".join(f"M{x} 486V533" for x in range(1206, 1328, 12)), INK, 1),
    phone=("gable", "")),
"d": dict(h=1010, ground=921, title="The white kitchen|La cocina blanca", purpose="", time="",
    text="White cabinets, black fixtures and plank floors from end to end. The kitchen, the table and the sofa share one long room.|Gabinetes blancos, grifería negra y piso de tablones de lado a lado. La cocina, la mesa y el sofá comparten un solo espacio largo.",
    rooms=[(152, 262, 388, 283, "The living room|La sala", "d-living", "Finished: living room|Terminada: sala", None, None),
           (552, 215, 310, 330, "The kitchen|La cocina", "d-kitchen", "Finished: kitchen|Terminada: cocina", None, None),
           (874, 262, 370, 283, "The bedroom|El cuarto", "d-bed", "Finished: bedroom|Terminada: cuarto", None, None)],
    lower=[(152, 619, 320, 290, "Living and dining|Sala y comedor", "d-open", "Finished: living and dining|Terminada: sala y comedor"),
           (484, 619, 182, 290, "Bedroom two|Segundo cuarto", "d-bed2", "Finished: second bedroom|Terminada: segundo cuarto"),
           (678, 619, 182, 290, "Bunk room|Literas", "d-bunk", "Finished: bunk room|Terminada: cuarto de literas"),
           (872, 619, 180, 290, "Bathroom|Baño", "d-vanity", "Finished: double sink|Terminada: lavamanos doble"),
           (1064, 619, 180, 290, "Shower|Ducha", "d-shower", "Finished: shower|Terminada: ducha")],
    draw=lambda tree: ground(921, 1010, 140, 1256) + line(tree(66, 921, 44, 21), FINE, 1.1)
        + line("M230 244V262M310 236V262M390 228V262M470 220V262M944 220V262M1024 228V262M1104 236V262M1184 244V262", FINE)
        + line("M552 203H862M600 104V203M654 80V203M707 54V203M760 80V203M814 104V203", FINE)
        + block((140, 250, 12, 307), (540, 200, 12, 357), (862, 200, 12, 357), (1244, 250, 12, 307), (140, 545, 1116, 12), (140, 557, 12, 364), (1244, 557, 12, 364), (140, 909, 1116, 12), (472, 619, 12, 290), (666, 619, 12, 290), (860, 619, 12, 290), (1052, 619, 12, 290))
        + fill("M116 266 540 222V206L116 250ZM1280 266 874 222V206L1280 250Z")
        + fill("M516 224 572 108 707 56 842 108 898 224H882L832 118 707 72 582 118 532 224Z"),
    phone=("gambrel", "")),
"e": dict(h=1010, ground=921, title="The furnished house|La casa amoblada", purpose="", time="",
    text="Finished and furnished, from the sofa to the bedside lamps, with one grey plank floor from the living room to the bedroom.|Terminada y amoblada, del sofá a las lámparas del cuarto, con un mismo piso gris de tablones de la sala al cuarto.",
    rooms=[(152, 292, 370, 253, "The bedroom|El cuarto", "e-bed", "Finished: bedroom|Terminada: cuarto", None, None),
           (534, 246, 390, 299, "The living room|La sala", "e-living", "Finished: living room|Terminada: sala", None, None),
           (936, 190, 300, 355, "The kitchen|La cocina", "e-kitchen", "Finished: kitchen|Terminada: cocina", None, None)],
    lower=[(152, 619, 364, 290, "Bedroom two|Segundo cuarto", "e-bed2", "Finished: second bedroom|Terminada: segundo cuarto"),
           (528, 619, 224, 290, "Bathroom|Baño", "e-bath", "Finished: bathroom|Terminada: baño"),
           (764, 619, 224, 290, "TV corner|Rincón de TV", "e-tv", "Finished: the other side of the living room|Terminada: el otro lado de la sala"),
           (1000, 619, 236, 290, "Dining|Comedor", "e-dining", "Finished: kitchen and dining|Terminada: cocina y comedor")],
    draw=lambda tree: ground(921, 1010, 140, 1248) + line(tree(66, 921, 44, 14), FINE, 1.1)
        + line("M152 292H522M534 246H924M936 190H1236M240 272V292M330 260V292M420 248V292M630 220V246M730 206V246M830 193V246M1010 169V190M1090 158V190M1170 147V190", FINE)
        + block((140, 276, 12, 281), (522, 230, 12, 327), (924, 176, 12, 381), (1236, 136, 12, 421), (140, 545, 1108, 12), (140, 557, 12, 364), (1236, 557, 12, 364), (140, 909, 1108, 12), (516, 619, 12, 290), (752, 619, 12, 290), (988, 619, 12, 290))
        + fill("M112 292 1276 136V120L112 276Z"),
    phone=("shed", "")),
}

ROOFS = {  # phone: the same roof, one room wide
    "gable": ("0 0 350 84", "M-10 92 175 14 360 92V78L175 0-10 78Z", "M90 52V84M175 14V84M260 52V84"),
    "front": ("0 0 350 34", "", ""),
    "gambrel": ("0 0 350 104", "M-8 112 52 40 175 0 298 40 358 112H340L290 52 175 15 60 52 10 112Z", "M60 52V104M118 34V104M175 15V104M232 34V104M290 52V104"),
    "shed": ("0 0 350 62", "M-10 66 360 14V0L-10 52Z", "M90 52V62M175 40V62M260 28V62"),
}
FEET = f'<svg class="mb" viewBox="0 0 350 54" aria-hidden="true">' + "".join(f'<path fill="{WOOD}" stroke="{INK}" stroke-width=".8" d="M{x} 0h11v46h-11z"/>' + fill(f"M{x - 7} 46h25v8h-25z", FINE) for x in (10, 169, 329)) + "</svg>"

def photo(name, width, caption, during=False):
    full = "b-ext" if name == "b-front" else name
    w, h = Image.open(img / f"{name}.webp").size
    fw, fh = Image.open(img / f"{full}.webp").size
    srcs = []
    for tag in ("-s", "-m"):
        p = img / f"{name}{tag}.webp"
        if p.exists(): srcs.append(f"{{{{{name}{tag}}}}} {Image.open(p).width}w")
    srcs.append(f"{{{{{name}}}}} {w}w")
    phone = "46vw" if width < 260 else "150vw" if name == "b-front" else "92vw"
    return (f'<button type="button" data-pic class="{"du" if during else "af"}"{" tabindex=-1" if during else ""}><img loading="lazy" src="{{{{{name}}}}}" srcset="{", ".join(srcs)}" '
            f'sizes="(min-width:760px) {width / 1264 * 100:.0f}vw, {phone}" data-full="{{{{{full}}}}}" data-size="{fw} {fh}" width="{w}" height="{h}" alt="">'
            f'<span class="vh">{{Enlarge: |Ampliar: }}<span class="cp">{{{caption}}}</span></span></button>')

def panel(key, tree):
    o = HOUSES[key]
    rooms = ""
    for x, y, w, h, name, after, cap, before, cap2 in o["rooms"] + [(*r, None, None) for r in o.get("lower", [])]:
        flip = ""
        if before:
            flip = '<span class="tg"><button type="button" data-t="du" aria-pressed="false">{During|Durante}</button><button type="button" data-t="af" aria-pressed="true">{After|Después}</button></span>'
        elif cap.startswith("During"):
            flip = '<span class="tg one">{During|Durante}</span>'
        rooms += (f'<figure class="rm{" fr" if after == "b-front" else ""}{" lo" if o.get("lower") and y > 540 else ""}" style="--x:{x};--y:{y};--rw:{w};--rh:{h}"><div class="ph2">'
                  + (photo(before, w, cap2, True) if before else "") + photo(after, w, cap)
                  + (f'<svg class="mb" viewBox="0 0 626 328" aria-hidden="true">{fill("M-28 138 306 15 654 127V101L306-13-28 112Z")}</svg>' if after == "b-front" else "") + f'</div><figcaption><b>{{{name}}}</b>{flip}</figcaption></figure>')
        if after == "b-front": rooms += f'<svg class="dk ov" viewBox="0 0 1264 {o["h"]}" aria-hidden="true">{o["over"]()}</svg>'
    facts = "".join(f"<div><dt>{{{label}}}</dt><dd>{{{o[k]}}}</dd></div>" for k, label in (("purpose", "Planned for|Pensada para"), ("time", "Time on site|Duración de la obra")) if o[k])
    box, roof, rafters = ROOFS[o["phone"][0]]
    top = f'<svg class="mb" viewBox="{box}" aria-hidden="true">{line(rafters, FINE)}{fill(roof)}</svg>'
    if o["phone"][0] == "front": top = ""  # the real roofline, over the photo of the front
    return (f'<div class="tx"><h3>{{{o["title"]}}}</h3><p>{{{o["text"]}}}</p>' + (f"<dl>{facts}</dl>" if facts else "") + "</div>"
            + f'<div class="sec pics" style="--vh:{o["h"]}"><svg class="dk" viewBox="0 0 1264 {o["h"]}" aria-hidden="true">{o["draw"](tree)}</svg>{top}<div class="fl">{rooms}</div>{FEET if o["phone"][1] else ""}</div>'
            + '<p class="nt">{The photos are real. The drawing of the house is an illustration.|Las fotos son reales. El dibujo de la casa es una ilustración.}</p>')
