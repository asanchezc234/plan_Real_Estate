"""The crane section: one house shown room by room in short silent clips. Add a room by adding a row to ROOMS."""
SITE = "https://www.instagram.com/"
# clip, name in English and Spanish, whether phones show it. In the order of the visit, which is also the building order:
# ground floor from the left, then the upper floor from the left. All the clips come from the same house.
# The page opens with every room in place except the last two, which the crane sets before the roof.
ROOMS = [
    ("idea", "The idea", "La idea", 1),
    ("front", "Front", "Fachada", 1),
    ("entry", "Stairs", "Escalera", 0),
    ("kitchen", "Kitchen", "Cocina", 1),
    ("cabinets", "Cabinets", "Gabinetes", 0),
    ("bay", "Bay windows", "Ventanales", 1),
    ("bath", "Bathroom", "Baño", 1),
    ("porch", "Porch", "Porche", 1),
]

def crane(cls, w, h, ground, jib, mast, left, right, rise, slots):
    """Tower crane in fine copper lines, with the outline of the house it is about to build."""
    a, b = mast
    web = "".join(f"M{a+2} {y}L{b} {y+30}M{b} {y}L{a+2} {y+30}M{a+2} {y}H{b}" for y in range(jib, ground - 30, 30))
    top = "".join(f"M{x} {jib}l13-{rise} 13 {rise}" for x in range(left + 8, right - 40, 26))
    c = (a + b) // 2 + 1
    empty = "".join(f"M{x} {y}h{sw}v{sh}h-{sw}z" for x, y, sw, sh in slots)
    return (f'<svg class="cr {cls}" viewBox="0 0 {w} {h}" aria-hidden="true"><path class="sl" d="{empty}"/>'
            f'<path class="cu" d="{web}M{left} {jib}H{right}M{left} {jib-rise}H{right-40}L{right} {jib}{top}M{c} {jib-rise}V{jib-rise-40}M{c} {jib-rise-40}L{right-190} {jib-rise}M{c} {jib-rise-40}L{left+10} {jib-rise}"/>'
            f'<path class="cf" d="M{a} {jib}h5V{ground}h-5zM{b-2} {jib}h5V{ground}h-5z"/>'
            f'<path class="bk" d="M{a-28} {ground-10}H{b+30}V{ground}H{a-28}zM{left-4} {jib}h{min(54, a-left-4)}v34h-{min(54, a-left-4)}zM{b+8} {jib+4}h38v38h-38zm6 6v18h26v-18z" fill-rule="evenodd"/>'
            f'<path class="hk" d=""/></svg>')

def slots(x, top, w, h, g, cols):
    return [(x + g + c * (w + g), top + g + r * (h + g), w, h) for r in (0, 1) for c in range(cols)]

def section():
    wide = crane("cw", 1280, 620, 594, 88, (330, 362), 190, 1196, 22, slots(660, 208, 100, 178, 10, 4))
    phone = crane("cp", 390, 560, 540, 106, (18, 42), -20, 384, 14, slots(84, 219, 88, 150, 7, 3))
    pics, small = "", 0
    for i, (clip, en, es, shown) in enumerate(ROOMS):
        spot = f"--c:{i % 4};--r:{int(i < 4)}" + (f";--pc:{small % 3};--pr:{int(small < 3)}" if shown else "")
        small += shown
        drawing = f'<img class="dr" loading="lazy" src="{{{{line-{clip}}}}}" width="240" height="427" alt="">' if i >= len(ROOMS) - 2 else ""
        pics += (f'<button type="button" class="pc{"" if shown else " xs"}" style="{spot}" data-clip="{{{{tour-{clip}.mp4}}}}" data-poster="{{{{tour-{clip}-l}}}}" aria-label="Play: {en}" data-es="Ver: {es}">{drawing}'
                 f'<span class="ph3"><img loading="lazy" src="{{{{tour-{clip}}}}}" width="330" height="587" alt=""><video muted loop playsinline preload="none" tabindex="-1" aria-hidden="true" width="300" height="532" data-src="{{{{tour-{clip}-s.mp4}}}}"></video></span>'
                 f'<b>{{{en}|{es}}}</b></button>')
    return f'''<section class="reels" id="videos"><div class="pin">
  <div class="wrap head"><h2>{{One house, room by room.|Una casa, cuarto por cuarto.}}</h2><div><p>{{It starts as an idea on paper and ends on the porch. Tap a room to walk through the whole house.|Empieza como una idea en el papel y termina en el porche. Toca un cuarto para recorrer toda la casa.}}</p><button type="button" class="still" aria-pressed="false">{{Pause the videos|Pausar los videos}}</button></div></div>
  <div class="yard"><div class="lift">{wide}{phone}{pics}
    <a class="pc cap3" href="{SITE}iqhome.r" aria-label="IQ Home, @iqhome.r on Instagram" data-es="IQ Home, @iqhome.r en Instagram"><svg viewBox="0 0 518 124" aria-hidden="true"><path class="bk" d="M398 8h36v64h-36zM0 104 259 0 518 104V124H0Z"/><image href="{{{{mark-white}}}}" x="208" y="31" width="102" height="80"/><text x="196" y="109" text-anchor="end">IQ Home</text><text x="322" y="109">@iqhome.r</text></svg></a>
  </div></div>
</div>
<dialog id="tour" aria-label="House tour" data-es="Recorrido de la casa"><div class="scr"><video muted playsinline preload="none"></video><video muted playsinline preload="none"></video></div><p aria-live="polite"></p><div class="turn"><button type="button" data-go="-1">{{Previous|Anterior}}</button><button type="button" data-go="1">{{Next|Siguiente}}</button><a href="{SITE}iqhome.r">{{More on Instagram|Más en Instagram}}</a></div><button type="button" class="x">{{Close|Cerrar}}</button></dialog>
</section>'''
