"""The Instagram section: a crane builds a house out of the account's videos. Add a video by adding a row to REELS."""
SITE = "https://www.instagram.com/"
# picture, reel id, label in English and Spanish. In building order: ground floor from the left, then the upper floor from the right.
# The first two are left out on phones.
# The page opens with all of them in place except the last two, which the crane sets before the roof.
REELS = [
    ("mar22", "DWMNmq5xKbq", "Porch, March 22", "Porche, 22 de marzo"),
    ("apr22", "DXcDDpGoJ8D", "Porch, April 22", "Porche, 22 de abril"),
    ("jun16", "DZpjTN6oKGN", "We can, June 16", "We can, 16 de junio"),
    ("jun19", "DZxnPnOtZ02", "Transforming properties, June 19", "Transforming properties, 19 de junio"),
    ("jun22", "DZ5U9dUxMJ2", "Designed for modern living, June 22", "Designed for modern living, 22 de junio"),
    ("jun27", "DaGA6Xax1l1", "Inside the transformation, June 27", "Inside the transformation, 27 de junio"),
    ("aug13", "Db_zB74xUaK", "Now, we work, August 13", "Now, we work, 13 de agosto"),
    ("sep02", "DczS6b6RZ4M", "Progress in motion, September 2", "Progress in motion, 2 de septiembre"),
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
    pics = "".join(
        f'<a class="pc" style="--c:{i if i < 4 else 7 - i};--r:{int(i < 4)};--pc:{i - 2 if i < 5 else 7 - i};--pr:{int(i < 5)}" href="{SITE}reel/{key}/" aria-label="Video: {en}" data-es="Video: {es}">'
        f'<img class="dr" loading="lazy" src="{{{{line-{pic}}}}}" width="240" height="427" alt=""><img class="ph3" loading="lazy" src="{{{{reel-{pic}}}}}" width="330" height="587" alt=""><i></i></a>'
        for i, (pic, key, en, es) in enumerate(REELS))
    return f'''<section class="reels" id="videos"><div class="pin">
  <div class="wrap head"><h2>{{Every video is a piece.|Cada video es una pieza.}}</h2><p>{{The crane finishes the house with the videos from @iqhome.r. Tap one to watch it on Instagram.|La grúa termina la casa con los videos de @iqhome.r. Toca uno para verlo en Instagram.}}</p></div>
  <div class="yard"><div class="lift">{wide}{phone}{pics}
    <a class="pc cap3" href="{SITE}iqhome.r" aria-label="Open @iqhome.r on Instagram" data-es="Abrir @iqhome.r en Instagram"><svg viewBox="0 0 518 124" aria-hidden="true"><path class="bk" d="M398 8h36v64h-36zM0 104 259 0 518 104V124H0Z"/><path class="sg" d="M142 54H376V116H142Z"/><path class="pp" d="M148 60H214V110H148Z"/><image href="{{{{mark}}}}" x="151" y="62" width="60" height="47"/><text x="294" y="94">@iqhome.r</text></svg></a>
  </div></div>
</div></section>'''
