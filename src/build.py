"""Builds ../index.html (one self-contained file) from index.src.html.
{English|Español} becomes a pair of language spans; {{name}} becomes an embedded file."""
import base64, math, pathlib, random, re
import plan
here = pathlib.Path(__file__).parent
s = (here / "index.src.html").read_text(encoding="utf-8")
uri = lambda p, m: f"data:{m};base64," + base64.b64encode(p.read_bytes()).decode()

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

s = s.replace("%TREE%", tree(728, 520, 64, 11)).replace("%TREE2%", tree(468, 209, 27, 5)).replace("%BEFORE%", plan.before()).replace("%AFTER%", plan.after())
topics = {"t1": "Property flip|Remodelación para reventa", "t2": "Short-term rental|Alquiler de corta estadía",
          "t3": "Co-living conversion|Conversión a co-living", "t4": "Interior renovation|Renovación interior"}
for k, v in topics.items():
    s = s.replace("{{" + k + "}}", v)
head, body = s.split("<body>")
main, script = body.rsplit("<script>", 1)
main = re.sub(r"(?<!\{)\{([^{}|]+)\|([^{}|]+)\}(?!\})", r'<span class="en" lang="en">\1</span><span class="es" lang="es">\2</span>', main)
s = head + "<body>" + main + "<script>" + script
s = s.replace("{{font}}", uri(here / "mona-sans-latin.woff2", "font/woff2"))
for p in (here / "img").glob("*.webp"):
    s = s.replace("{{" + p.stem + "}}", uri(p, "image/webp"))
assert "{{" not in s, "unresolved placeholder"
(here.parent / "index.html").write_text(s, encoding="utf-8")
print(len(s) // 1024, "KB")
