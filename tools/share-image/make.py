#!/usr/bin/env python3
"""Make the pictures link previews show (og:image), one per kind of page and language.

    python3 tools/share-image/make.py           # rebuild the pages, redraw what changed
    python3 tools/share-image/make.py --check   # fail if a picture no longer matches its page

The words come from the pages themselves, so a new headline or price only needs a
run of this. Pictures: media/share/<lang>.jpg (home, support, legal) and
media/share/<lang>-<page>.jpg. made.json remembers what each was drawn from.
"""
import hashlib, html, json, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BUILD = ROOT / "tools/i18n/build.py"
MADE = HERE / "made.json"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
LANGS = {"en": "", "it": "it", "fr": "fr", "de": "de", "es": "es", "pt-BR": "pt-br"}
# page: (scene in share-image.html, which sentence of the page's introduction goes under the headline)
SCENES = {"index.html": ("home", 0), "photo-frame.html": ("frame", 1), "family-album.html": ("album", -1),
          "holiday-cards.html": ("cards", 1), "share-full-quality.html": ("link", 0), "pricing.html": ("pricing", 0)}


def text(s):
    return re.sub(r"[ \n\t]+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def find(rx, page, where):
    m = re.search(rx, page, re.S)
    if not m:
        sys.exit("%s: nothing matches %s" % (where, rx))
    return text(m.group(1))


def words(code, name):
    where = "/".join(filter(None, [LANGS[code], name]))
    page = (ROOT / where).read_text("utf-8")
    scene, n = SCENES[name]
    d = {"lang": code, "scene": scene}
    if scene == "home":
        d["title"] = find(r"<title>PhotoSendr — (.*?)</title>", page, where)
        d["sub"] = find(r'<p class="tag">(.*?)</p>', page, where)
        return d
    d["title"] = find(r"<h1[^>]*>(.*?)</h1>", page, where)
    intro = find(r"</h1>\s*<p[^>]*>(.*?)</p>", page, where)
    d["sub"] = re.split(r"(?<=[.!?])\s+(?=[^\s?!])", intro)[n]
    if scene == "pricing":
        d["plans"] = [[text(x) for x in p] for p in
                      re.findall(r'<div class="plan[^"]*"><h2>(.*?)</h2><div class="price">(.*?)<small>(.*?)</small>', page, re.S)]
        if len(d["plans"]) != 3:
            sys.exit("%s: expected three plans" % where)
    return d


def picture(code, name):
    base = LANGS[code] or "en"
    return "%s.jpg" % base if name == "index.html" else "%s-%s.jpg" % (base, name[:-5])


def stamp(d):
    h = hashlib.sha256(json.dumps(d, ensure_ascii=False, sort_keys=True).encode())
    files = [HERE / "share-image.html", ROOT / "logo.png"] + sorted((ROOT / "media/home").glob("lake-*.webp"))
    if d["scene"] == "cards":
        files += sorted((ROOT / "media/home" / d["lang"]).glob("holiday-*.webp"))
    for f in files:
        h.update(f.read_bytes())
    return h.hexdigest()[:16]


def draw(job):
    name, d, tmp = job
    big, small = Path(tmp) / (name + ".png"), Path(tmp) / (name + ".small.png")
    shot = lambda: subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                                   "--user-data-dir=%s/%s.profile" % (tmp, name), "--force-device-scale-factor=2", "--window-size=1200,630",
                                   "--virtual-time-budget=3000", "--screenshot=%s" % big,
                                   "file://%s#%s" % (HERE / "share-image.html", quote(json.dumps(d, ensure_ascii=False)))],
                                   capture_output=True, timeout=60)
    for _ in range(4):   # headless Chrome sometimes dies as it starts
        if shot().returncode == 0 and big.exists():
            break
    else:
        sys.exit("Chrome could not draw " + name)
    subprocess.run(["sips", "-z", "630", "1200", big, "--out", small], check=True, capture_output=True)
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "88", small, "--out", ROOT / "media/share" / name],
                   check=True, capture_output=True)
    print(name, flush=True)


def main():
    check = "--check" in sys.argv
    if not check:
        subprocess.run([sys.executable, BUILD], check=True)
    made = json.loads(MADE.read_text()) if MADE.exists() else {}
    want = {picture(c, n): words(c, n) for n in SCENES for c in LANGS}
    old = [n for n, d in want.items() if made.get(n) != stamp(d) or not (ROOT / "media/share" / n).exists()]
    if check:
        if old:
            sys.exit("Out of date, run tools/share-image/make.py: " + ", ".join(old))
        print("All %d link preview pictures match their pages." % len(want))
        return
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp, ThreadPoolExecutor(4) as pool:
        list(pool.map(draw, [(n, want[n], tmp) for n in old]))
    MADE.write_text(json.dumps({n: stamp(d) for n, d in want.items()}, indent=1) + "\n")
    subprocess.run([sys.executable, BUILD], check=True)   # the pages name each picture by its contents


if __name__ == "__main__":
    main()
