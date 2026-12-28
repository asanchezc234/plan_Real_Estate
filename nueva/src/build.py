"""Builds ../index.html, ../privacy.html, ../404.html, ../assets/ and ../sitemap.xml.
{English|Español} becomes a pair of language spans; {{name}} becomes the address of a file in assets/."""
import base64, datetime, hashlib, math, pathlib, random, re, shutil
import crane, houses, plan

# Public address. Change it here when the site moves to its own domain.
SITE = "https://asanchezc234.github.io/plan_Real_Estate/"

# WhatsApp number in international format, digits only, such as "16785550100".
# Confirmed by the owner on 2026-12-24. Empty: the page offers calls and email only.
WHATSAPP = "16783737491"

here = pathlib.Path(__file__).parent
s = (here / "index.src.html").read_text(encoding="utf-8")
assets = here.parent / "assets"
assets.mkdir(exist_ok=True)

def asset(p):
    shutil.copyfile(p, assets / p.name)
    return "assets/" + p.name

def both(html):
    """{English|Español} becomes one span per language."""
    return re.sub(r"(?<!\{)\{([^{}|]+)\|([^{}|]+)\}(?!\})", r'<span class="en" lang="en">\1</span><span class="es" lang="es">\2</span>', html)

def contact(html):
    """[[wa:A||B]] keeps A when there is a WhatsApp number and B when there is none."""
    return re.sub(r"\[\[wa:(.*?)\|\|(.*?)\]\]", lambda m: m[1] if WHATSAPP else m[2], html, flags=re.S).replace("%WA%", WHATSAPP)

def secure(html):
    """Lets the browser run only this page's own script, fonts, pictures and videos."""
    code = re.search(r"<script>(.*?)</script>", html, re.S)[1]
    key = base64.b64encode(hashlib.sha256(code.encode()).digest()).decode()
    return html.replace("%SECURITY%", f"""<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self' 'sha256-{key}'; style-src 'unsafe-inline'; img-src 'self' data:; media-src 'self'; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">""")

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

s = contact(re.sub(r"%HOUSE-(\w)%", lambda m: houses.panel(m[1], tree), s))
s = s.replace("%TREE%", tree(728, 520, 64, 11)).replace("%TREES%", "".join(tree(x, 300, n, seed) for x, n, seed in [(232, 56, 3), (640, 50, 11), (905, 58, 8), (1180, 50, 21), (1440, 60, 14)])).replace("%CRANE%", crane.section()).replace("%TREE2%", tree(468, 209, 27, 5)).replace("%BEFORE%", plan.before()).replace("%AFTER%", plan.after())
topics = {"t1": "Property flip|Remodelación para reventa", "t2": "Short-term rental|Alquiler de corta estadía",
          "t3": "Co-living conversion|Conversión a co-living", "t4": "Interior renovation|Renovación interior"}
for k, v in topics.items():
    s = s.replace("{{" + k + "}}", v)
head, body = s.split("<body>")
main, script = body.rsplit("<script>", 1)
main = both(main)
s = head + "<body>" + main + "<script>" + script
s = s.replace("{{font}}", asset(here / "mona-sans.woff2"))
for p in (here / "img").glob("favicon-*"):  # tab and phone icons, linked by name in the page heads
    asset(p)
for p in (here / "img").glob("*.webp"):
    if "{{" + p.stem + "}}" in s:
        s = s.replace("{{" + p.stem + "}}", asset(p))
for p in (here / "img").glob("*.mp4"):
    if "{{" + p.name + "}}" in s:
        s = s.replace("{{" + p.name + "}}", asset(p))
# The 3D model, bundled from src/model/ (see README). The query changes with the file, so browsers never keep an old one.
model = here / "model.js"
s = s.replace("{{model.js}}", asset(model) + "?" + hashlib.sha256(model.read_bytes()).hexdigest()[:8])
s = s.replace("%SITE%", SITE)
assert "{{" not in s, "unresolved placeholder"
(here.parent / "index.html").write_text(secure(s), encoding="utf-8")

style = re.search(r"<style>.*?</style>", s, re.S)[0]
layout = (here / "page.html").read_text(encoding="utf-8")
home = "/" + SITE.split("/", 3)[3]  # 404.html is served from any address, so its links start at the root
for name, title, meta in [
    ("privacy", "Privacy", f'<meta name="description" content="How the IQ Home Renovations website treats your information.">\n<link rel="canonical" href="{SITE}privacy.html">'),
    ("404", "Page not found", '<meta name="robots" content="noindex">'),
]:
    content = (here / f"{name}.html").read_text(encoding="utf-8")
    page = both(contact(layout).replace("%CONTENT%", contact(content)).replace("%TITLE%", title).replace("%META%", meta))
    page = page.replace("%STYLE%", style.replace("url(assets/", "url(%HOME%assets/")).replace("%HOME%", home)
    (here.parent / f"{name}.html").write_text(secure(page), encoding="utf-8")

(here.parent / "sitemap.xml").write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>{SITE}</loc><lastmod>{datetime.date.today()}</lastmod></url>
  <url><loc>{SITE}privacy.html</loc></url>
</urlset>
''', encoding="utf-8")
print(len(s) // 1024, "KB")
