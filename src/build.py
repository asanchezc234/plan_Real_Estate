"""Builds the website into the folder above this one.

{English|Español} holds both languages; each one gets its own page (/ and /es/).
{{name}} is the address of img/name.webp, and only the images in use are published.
facts.json holds what is not confirmed yet: while a fact is null, the parts of the page
between <!--if fact--> and <!--end--> are left out. A fact is a text or {"en": "...", "es": "..."}."""
import html, json, math, pathlib, random, re, shutil
from PIL import Image
import plan

SITE = "https://asanchezc234.github.io/plan_Real_Estate/"  # change it here when the site moves to its own domain
here = pathlib.Path(__file__).parent
out = here.parent
read = lambda n: (here / n).read_text(encoding="utf-8")
facts = json.loads(read("facts.json"))
projects = json.loads(read("projects.json"))
used = set()


def tree(x, y, size, seed):
    """Fine-line tree, the way it is drawn on an architect's section."""
    rnd, d = random.Random(seed), []
    def branch(x, y, a, n, k):
        if k == 0: return
        x2, y2 = x + math.cos(a) * n, y - math.sin(a) * n
        d.append(f"M{x:.0f} {y:.0f}L{x2:.0f} {y2:.0f}")
        for t in (-1, 1) if k < 6 else (-1, 0, 1):
            branch(x2, y2, a + t * rnd.uniform(.22, .52), n * rnd.uniform(.68, .82), k - 1)
    branch(x, y, math.pi / 2, size, 7)
    return "".join(d)


# Job-site strip: photo, width/height ratio, vertical focus, caption, description
FILM = [
    ("garage-before", .8, 60, "{Garage side, before the paint|Garaje, antes de la pintura}", "{Beige garage doors and siding|Puertas de garaje y revestimiento beige}"),
    ("bath-open", .95, 70, "{Bathroom, floor open to the joists|Baño, con las vigas del piso a la vista}", "{Bare wall studs, open floor and pipes under a skylight|Estructura de paredes, piso abierto y tuberías bajo una claraboya}"),
    ("kitchen-boxes", .72, 60, "{Kitchen, faucet and boxes just in|Cocina, llegan la grifería y las cajas}", "{White cabinets and an island covered with boxes and tools|Gabinetes blancos y una isla llena de cajas y herramientas}"),
    ("stairs-half", .8, 50, "{Stairs, waiting for the runner|Escalera, a la espera del tapete}", "{Dark painted steps, bare down the middle where the runner goes|Escalones oscuros, sin pintar en el centro donde va el tapete}"),
    ("bath-done", .8, 50, "{Bathroom, lamp hung|Baño, con la lámpara puesta}", "{Freestanding tub, wood vanity and globe lamp under a skylight|Tina exenta, mueble de madera y lámpara de globo bajo una claraboya}"),
    ("kitchen-done", .72, 60, "{Kitchen, finished|Cocina, terminada}", "{White kitchen with an island and a wood floor|Cocina blanca con isla y piso de madera}"),
    ("front", 1.05, 50, "{Front, dark siding on|Fachada, con el revestimiento oscuro}", "{Two-story house with dark siding under a blue sky|Casa de dos pisos con revestimiento oscuro y cielo azul}"),
    ("stairs-done", .72, 55, "{Stairs, finished|Escalera, terminada}", "{Dark staircase, arched window and wood floor|Escalera oscura, ventana en arco y piso de madera}"),
    ("garage-dark", .8, 30, "{Garage side, dark siding|Garaje, revestimiento oscuro}", "{Dark garage door and siding with a white balcony rail|Puerta de garaje y revestimiento oscuros con baranda blanca}"),
    ("tile", .7, 70, "{Patterned tile floor|Piso de baldosa con dibujo}", "{Bathroom with a black and white patterned floor|Baño con piso de dibujo blanco y negro}"),
    ("bedroom", .8, 50, "{Bedroom, ready to rent|Cuarto, listo para rentar}", "{Two beds with blue covers beside a window|Dos camas con cobijas azules junto a una ventana}"),
]
# Finishes: sample, photo it was cut from, where it is in that photo (%), label, name inside the message
FINISHES = [
    ("siding", "garage-dark", 60, 24, "{Dark siding|Revestimiento oscuro}", "{dark siding|el revestimiento oscuro}"),
    ("stone", "stone", 28, 58, "{Stacked stone|Piedra apilada}", "{stacked stone|la piedra apilada}"),
    ("floor", "stairs-done", 50, 84, "{Wood floor|Piso de madera}", "{wood floor|el piso de madera}"),
    ("ptile", "tile", 30, 84, "{Patterned tile|Baldosa con dibujo}", "{patterned tile|la baldosa con dibujo}"),
    ("globe", "bath-done", 29, 14, "{Globe lamp|Lámpara de globo}", "{globe lamp|la lámpara de globo}"),
    ("cab", "kitchen-done", 36, 56, "{White cabinets|Gabinetes blancos}", "{white cabinets|los gabinetes blancos}"),
    ("rail", "stairs-done", 84, 24, "{Dark railing|Baranda oscura}", "{dark railing|la baranda oscura}"),
    ("shut", "shutters", 42, 40, "{Shutters|Persianas}", "{shutters|las persianas}"),
]
OPTIONS = {
    "PROP": ("prop", "radio", ["{House|Casa}", "Townhouse", "{Condo|Apartamento}", "{Something else|Otra}"]),
    "PLAN": ("plan", "radio", ["{Sell it|Venderla}", "{Host guests|Recibir huéspedes}", "{Rent it by the room|Rentar por cuarto}", "{Live in it|Vivir en ella}"]),
    "WORK": ("work", "checkbox", ["{Kitchen|Cocina}", "{Bathrooms|Baños}", "{Floors|Pisos}", "{Paint|Pintura}", "{Carpentry|Carpintería}", "{Layout|Distribución}"]),
}
NAV = [("services", "{Services|Servicios}"), ("diary", "{Projects|Proyectos}"), ("process", "{Process|Proceso}"), ("finishes", "{Finishes|Acabados}"), ("questions", "{Questions|Preguntas}"), ("contact", "{Your message|Tu mensaje}")]


def size(name):
    w, h = Image.open(here / "img" / f"{name}.webp").size
    return f'width="{w}" height="{h}"'


def blocks():
    b = {"TREE": tree(728, 520, 64, 11), "BEFORE": plan.before(), "AFTER": plan.after()}
    b["FILM"] = "".join(f'<figure style="--r:{r};--o:{o}%"><img loading="lazy" src="{{{{{k}}}}}" {size(k)} alt="{alt}" draggable="false"><figcaption>{cap}</figcaption></figure>' for k, r, o, cap, alt in FILM)
    b["TICKS"] = "".join(f'<text x="{i * 96 + 6}" y="42">{i}</text>' for i in range(1, 30))
    b["SWATCHES"] = "".join(f'<button type="button" data-r="{r}" data-x="{x}" data-y="{y}" data-name="{name}" aria-pressed="{str(i == 1).lower()}"><img loading="lazy" src="{{{{swatch-{k}}}}}" {size("swatch-" + k)} alt="">{label}</button>' for i, (k, r, x, y, label, name) in enumerate(FINISHES))
    alts = {k: alt for k, _, _, _, alt in FILM} | {"stone": "{Bay window over a stacked stone base|Ventanal sobre una base de piedra apilada}", "shutters": "{Living room with shutters, globe lamps and a wood floor|Sala con persianas, lámparas de globo y piso de madera}"}
    b["ROOMS"] = "".join(f'<img{" class=" + chr(34) + "on" + chr(34) if k == "stone" else ""} data-k="{k}" loading="lazy" src="{{{{{k}}}}}" {size(k)} alt="{alts[k]}">' for k in dict.fromkeys(f[1] for f in FINISHES))
    for key, (name, kind, labels) in OPTIONS.items():
        b[key] = '<div class="opts">' + "".join(f'<label><input type="{kind}" name="{name}" value="{i}"{" checked" if key == "PROP" and i == 0 else ""}>{l}</label>' for i, l in enumerate(labels)) + "</div>"
    b["REVIEWS"] = "".join(f"<blockquote><p>{html.escape(r['text'])}</p><footer>{html.escape(r['name'])}, Google</footer></blockquote>" for r in facts["reviews"])
    return b


def cards(folder, skip=None):
    """Links to the project pages. folder leads from the current page to them."""
    return "".join(f'<li><a class="card" href="{folder}{p["slug"]}.html"><span class="ticks" aria-hidden="true">{"<i></i>" * len(p["photos"])}</span><img loading="lazy" src="{{{{{p["cover"]}}}}}" {size(p["cover"])} alt=""><span class="card-text"><strong>{p["title"]}</strong>{p["state"]}</span></a></li>'
                   for p in projects if p["slug"] != skip)


def project_blocks(p):
    b = {"P_TITLE": p["title"], "P_STATE": p["state"], "P_TEXT": p["text"], "P_PICK": p["pick"], "P_TICKS": "<i></i>" * len(p["photos"])}
    b["P_VIDEO"] = f'<a class="tap" href="{p["video"]}">{{Watch the video on Instagram|Ver el video en Instagram}}</a>' if p.get("video") else ""
    b["P_SLIDES"] = "".join(f'<figure><img src="{{{{{k}}}}}" {size(k)} alt=""{"" if i == 0 else " loading=" + chr(34) + "lazy" + chr(34)}><figcaption>{c}</figcaption></figure>' for i, (k, c) in enumerate(p["photos"]))
    b["P_COMPARE"] = ""
    if p.get("compare"):
        old, new, text = p["compare"]
        b["P_COMPARE"] = f'''<section class="compare"><div class="wrap">
  <div><h2>{text}</h2><p>{{Drag to compare.|Arrastra para comparar.}}</p></div>
  <div class="stage pair" id="stage"><img src="{{{{{old}}}}}" {size(old)} alt="{{Before: steps with a bare strip down the middle|Antes: escalones con una franja sin pintar en el centro}}"><img class="a" src="{{{{{new}}}}}" {size(new)} alt="{{After: the same steps with a striped runner|Después: los mismos escalones con el tapete de rayas}}">
    <input type="range" id="cut" min="2" max="98" value="50" aria-label="{{Compare before and after|Comparar antes y después}}"><div class="knife"></div><span class="tag">{{Before|Antes}}</span><span class="tag end">{{After|Después}}</span></div>
</div></section>'''
    b["P_OTHERS"] = cards("", p["slug"])
    return b


def schema():
    d = {"@context": "https://schema.org", "@type": "GeneralContractor", "@id": SITE + "#business", "name": "IQ Home Renovations", "legalName": "IQ Home Renovations Group LLC",
         "url": SITE, "logo": SITE + "assets/icon-512.png", "image": SITE + "og.jpg", "telephone": "+1-678-373-7491", "email": "iq.home.r@gmail.com",
         "address": {"@type": "PostalAddress", "addressLocality": "Atlanta", "addressRegion": "GA", "addressCountry": "US"}, "areaServed": {"@type": "City", "name": "Atlanta"},
         "knowsAbout": ["Property flips", "Short-term rental renovations", "PadSplit and co-living conversions", "Custom carpentry", "Painting"], "sameAs": ["https://www.instagram.com/iqhome.r"]}
    return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"


def crumbs(lang, title, url):
    items = [("IQ Home Renovations", SITE + ("" if lang == "en" else "es/")), (title.split(" | ")[0], url)]
    d = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": n, "name": t, "item": u} for n, (t, u) in enumerate(items, 1)]}
    return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"


def page(source, path, other, lang, title, description, base, index=True, home=None, project=None):
    """Writes one page. path and other are addresses from the site root; base leads from the page to that root."""
    i = 0 if lang == "en" else 1
    local = "" if lang == "en" else "es/"
    home = home if home is not None else base + local if base + local else "./"
    front = source == "index.html"
    s = read("layout.html").replace("%MAIN%", read(source))
    def part(m):
        return m[2] if facts[m[1]] else ""
    s = re.sub(r"<!--if (\w+)-->(.*?)<!--end-->", part, s, flags=re.S)
    for k, v in facts.items():
        if v and k != "reviews":
            s = s.replace(f"%{k}%", html.escape(v[lang] if isinstance(v, dict) else v))
    root = "" if front else home
    s = s.replace("%NAV%", "".join(f'<li><a class="tap" href="{root}#{k}">{l}</a></li>' for k, l in NAV))
    more = project_blocks(project) if project else {"DIARY": cards("projects/")}
    for k, v in (more | blocks()).items():
        s = s.replace(f"%{k}%", v)
    s = re.sub(r"%size:([\w-]+)%", lambda m: size(m[1]), s)
    # texts may hold links, so the two halves are split at the bar
    s = re.sub(r"(?<!\{)\{([^{}|]+)\|([^{}|]+)\}(?!\})", lambda m: m[1 + i], s)
    url, alt = SITE + path, SITE + other
    en, es = (url, alt) if lang == "en" else (alt, url)
    robots = f'''<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{en}">
<link rel="alternate" hreflang="es" href="{es}">
<link rel="alternate" hreflang="x-default" href="{en}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="IQ Home Renovations">
<meta property="og:locale" content="{"en_US" if lang == "en" else "es_US"}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">''' if index else '<meta name="robots" content="noindex">'
    for k, v in {"LANG": lang, "TITLE": title, "DESCRIPTION": description, "ROBOTS": robots, "CSS": read("style.css"), "SCHEMA": schema() if front else crumbs(lang, title, url) if project else "",
                 "OTHER": base + other or "./", "HOME": home, "PRIVACY": local + "privacy.html", "BASE": base}.items():
        s = s.replace(f"%{k}%", v)
    if not front:
        s = s.replace('href="#contact" id="mine"', f'href="{home}#contact" id="mine"')
    def image(m):
        used.add(m[1])
        return f"{base}assets/{m[1]}.webp"
    s = re.sub(r"\{\{([\w-]+)\}\}", image, s)
    left = re.findall(r"%[A-Za-z]+%|\{[^{}\n]*\|[^{}\n]*\}", s.split("</style>")[1])
    assert not left, left
    target = out / (path + "index.html" if path.endswith("/") or not path else path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(s, encoding="utf-8")
    print(f"{target.relative_to(out)}  {len(s.encode()) // 1024} KB")


assets = out / "assets"
shutil.rmtree(assets, ignore_errors=True)
for old in ("projects", "es/projects"):
    shutil.rmtree(out / old, ignore_errors=True)
assets.mkdir()
page("index.html", "", "es/", "en", "Home Renovations in Atlanta, GA | IQ Home Renovations", "Home renovations in Atlanta, GA for property flips, Airbnb rentals and PadSplit co-living conversions. Call IQ Home Renovations at (678) 373-7491.", "")
page("index.html", "es/", "", "es", "Renovación de casas en Atlanta, GA | IQ Home Renovations", "Renovación de casas en Atlanta, GA para reventa, Airbnb y conversiones a PadSplit y co-living. Llama a IQ Home Renovations al (678) 373-7491.", "../")
page("privacy.html", "privacy.html", "es/privacy.html", "en", "Privacy | IQ Home Renovations", "This website has no cookies, ads or visitor tracking. What happens to what you write here and who to ask.", "")
page("privacy.html", "es/privacy.html", "privacy.html", "es", "Privacidad | IQ Home Renovations", "Este sitio no usa cookies, anuncios ni rastreo. Qué pasa con lo que escribes aquí y a quién preguntar.", "../")
for p in projects:
    part = lambda s, i: s.strip("{}").split("|")[i]
    path = f"projects/{p['slug']}.html"
    for i, lang in enumerate(("en", "es")):
        here_, there = (path, "es/" + path) if lang == "en" else ("es/" + path, path)
        page("project.html", here_, there, lang, f"{part(p['title'], i)} | IQ Home Renovations", f"{part(p['state'], i)}. {part(p['text'], i)}", "../" * here_.count("/"), project=p)
# GitHub shows this page for any missing address, at any depth, so its links start at the root of the host
root = "/" + SITE.split("/", 3)[3]
page("404.html", "404.html", "es/", "en", "Page not found | IQ Home Renovations", "This page does not exist.", root, index=False)

for name in used:
    shutil.copy(here / "img" / f"{name}.webp", assets)
shutil.copy(here / "mona-sans.woff2", assets)
shutil.copy(here / "site.js", assets)
mark = Image.open(here / "img" / "mark.webp").convert("RGB")
for n in (180, 192, 512):
    icon = Image.new("RGB", (n, n), "white")
    m = mark.resize((round(n * .84), round(n * .84 * mark.height / mark.width)), Image.LANCZOS)
    icon.paste(m, ((n - m.width) // 2, (n - m.height) // 2))
    icon.save(assets / f"icon-{n}.png", optimize=True)
(out / "site.webmanifest").write_text(json.dumps({"name": "IQ Home Renovations", "short_name": "IQ Home", "start_url": "./", "display": "browser", "background_color": "#fcfdfd", "theme_color": "#141b47",
    "icons": [{"src": f"assets/icon-{n}.png", "sizes": f"{n}x{n}", "type": "image/png"} for n in (192, 512)]}, indent=1), encoding="utf-8")
pages = ["", "es/", "privacy.html", "es/privacy.html"] + [f"{l}projects/{p['slug']}.html" for p in projects for l in ("", "es/")]
(out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}{p}</loc></url>\n" for p in pages) + "</urlset>\n", encoding="utf-8")
(out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8")
(out / ".nojekyll").touch()
print("waiting for:", ", ".join(k for k, v in facts.items() if not v) or "nothing")
