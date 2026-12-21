"""Builds ../index.html (single self-contained file) from index.src.html.
{English|Español} becomes a pair of language spans; {{name}} becomes an embedded file."""
import base64, pathlib, re
here = pathlib.Path(__file__).parent
s = (here / "index.src.html").read_text(encoding="utf-8")
uri = lambda p, m: f"data:{m};base64," + base64.b64encode(p.read_bytes()).decode()
rooms = ""
for n in range(1, 8):
    single = n in (4, 7)
    new = " new" if n >= 5 else ""
    beds = "<i></i>" * (1 if single else 2)
    rooms += f'<div class="cell room{new}" style="grid-area:r{n}"><span>{{Room|Cuarto}} {n}</span><span class="beds" aria-hidden="true">{beds}</span></div>\n      '
s = s.replace("%ROOMS%", rooms.strip())
topics = {"t1": "Property flip|Remodelación para reventa", "t2": "Short-term rental|Alquiler de corta estadía",
          "t3": "Co-living conversion|Conversión a co-living", "t4": "Interior renovation|Renovación interior"}
for k, v in topics.items():
    s = s.replace("{{" + k + "}}", v)
head, body = s.split("<body>")
main, script = body.rsplit("<script>", 1)
main = re.sub(r"(?<!\{)\{([^{}|]+)\|([^{}|]+)\}(?!\})", r'<span class="en" lang="en">\1</span><span class="es" lang="es">\2</span>', main)
s = head + "<body>" + main + "<script>" + script
s = s.replace("{{font}}", uri(here / "archivo-latin.woff2", "font/woff2"))
for p in (here / "img").glob("*.webp"):
    s = s.replace("{{" + p.stem + "}}", uri(p, "image/webp"))
assert "{{" not in s, "unresolved placeholder"
(here.parent / "index.html").write_text(s, encoding="utf-8")
print(len(s) // 1024, "KB")
