#!/usr/bin/env python3
"""Build the translated copies of the PhotoSendr site.

The English pages at the repo root (index, support, privacy, terms) are the
only source of truth. This script reads them, swaps every piece of visible
text for its translation from tools/i18n/<lang>.json, and writes
/<folder>/<page>.html for each language. English stays at the root.

    python3 tools/i18n/build.py            # build all languages
    python3 tools/i18n/build.py --check    # build, exit 1 if anything is untranslated

After an English edit, run it: new or changed sentences are added to every
<lang>.json with a null value (the page shows English there until someone
fills them in), and translations whose English no longer exists move to that
file's "_stale" section so they can be reused. It also refreshes the
generated head block (hreflang, canonical, og, switcher styles) and the
language switcher in the English pages, between the i18n:* markers.

How text is split: a "string" is a run of text and inline tags (a, strong,
b, em, span, code, small, br) between any other tags. Inline tags that carry
attributes become numbered placeholders (<a1>...</a1>) so an href can change
without invalidating the translation; translations must keep them. alt,
aria-label, title and placeholder attributes, and the description/og meta
contents, are strings too. Standard library only.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SITE = "https://photosendr.com"

# code, folder, hreflang, og:locale, native name
LANGS = [
    ("en", "", "en", "en_US", "English"),
    ("it", "it", "it", "it_IT", "Italiano"),
    ("fr", "fr", "fr", "fr_FR", "Français"),
    ("de", "de", "de", "de_DE", "Deutsch"),
    ("es", "es", "es", "es_ES", "Español"),
    ("pt-BR", "pt-br", "pt-BR", "pt_BR", "Português (Brasil)"),
]
TOPICS = ["holiday-cards.html", "photo-frame.html", "share-full-quality.html", "family-album.html"]  # tools/landing/make.py
PAGES = ["index.html", "support.html", "privacy.html", "terms.html", "pricing.html"] + TOPICS
LEGAL = {"privacy.html", "terms.html"}

# The lifetime price stands alone, with no words for the tables to translate.
LIFETIME = {"it": "49,99 USD", "fr": "49,99 $US", "de": "49,99 $", "es": "49,99 US$", "pt-BR": "US$ 49,99"}

INLINE = {"a", "strong", "b", "em", "span", "code", "small", "br", "sup", "sub", "abbr"}
VOID = {"br"}
TRANSLATE_ATTRS = ("alt", "aria-label", "title", "placeholder")
TOKEN = re.compile(r"(<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)", re.S | re.I)
TAGNAME = re.compile(r"<\s*(/)?\s*([a-zA-Z][\w-]*)")
ATTR = re.compile(r'([\w:-]+)\s*=\s*"([^"]*)"')


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def tag_info(tok):
    """(name, is_close, has_attrs) for a tag token, or None for text/comments/scripts."""
    if not tok.startswith("<") or tok.startswith("<!") or re.match(r"<(script|style)\b", tok, re.I):
        return None
    m = TAGNAME.match(tok)
    if not m:
        return None
    return m.group(2).lower(), bool(m.group(1)), bool(ATTR.search(tok))


def is_inline(tok):
    info = tag_info(tok)
    return info is not None and info[0] in INLINE


# ---- Splitting a page into strings ------------------------------------------

def runs(html):
    """Yield ("text", key, prefix, placeholders, suffix) for each string and
    ("raw", text) for everything else, in order."""
    toks = [t for t in TOKEN.split(html) if t != ""]
    i, n = 0, len(toks)
    while i < n:
        tok = toks[i]
        info = tag_info(tok)
        if tok.startswith("<") and not is_inline(tok):
            yield ("raw", tok)
            i += 1
            continue
        if tok.startswith("<") and info is None:  # comment/script/style
            yield ("raw", tok)
            i += 1
            continue
        # Gather a run of text + inline tags.
        j = i
        while j < n and (not toks[j].startswith("<") or is_inline(toks[j])):
            j += 1
        yield from split_run(toks[i:j])
        i = j


def split_run(run):
    # Peel whitespace and wrapping inline tags into prefix/suffix.
    pre, post = [], []
    while True:
        changed = False
        while run and not run[0].startswith("<") and not run[0].strip():
            pre.append(run.pop(0)); changed = True
        while run and not run[-1].startswith("<") and not run[-1].strip():
            post.insert(0, run.pop()); changed = True
        if run and run[0].startswith("<"):
            name, close, _ = tag_info(run[0])
            if not close and name not in VOID and closes_at_end(run):
                pre.append(run.pop(0)); post.insert(0, run.pop()); changed = True
        if not changed:
            break
    text = "".join(t for t in run if not t.startswith("<"))
    if not re.search(r"[A-Za-zÀ-ÿ]", text):
        yield ("raw", "".join(pre + run + post))
        return
    # Leading/trailing unbalanced inline tags (e.g. a <br> at the edge) stay outside.
    holders, key_parts, stack, count = {}, [], [], 0
    for t in run:
        if t.startswith("<"):
            name, close, attrs = tag_info(t)
            if close:
                ph = stack.pop() if stack else None
                key_parts.append("</%s>" % ph if ph else t)
            elif attrs:
                count += 1
                ph = "%s%d" % (name, count)
                holders[ph] = t
                if name not in VOID:
                    stack.append(ph)
                key_parts.append("<%s>" % ph)
            else:
                if name not in VOID:
                    stack.append(name)
                key_parts.append(t)
        else:
            key_parts.append(t)
    yield ("text", norm("".join(key_parts)), "".join(pre), holders, "".join(post))


def closes_at_end(run):
    depth = 0
    for k, t in enumerate(run):
        if t.startswith("<"):
            name, close, _ = tag_info(t)
            if name in VOID:
                continue
            depth += -1 if close else 1
            if depth == 0 and k != len(run) - 1:
                return False
    return depth == 0


def attr_strings(tok):
    """Translatable attribute values in a tag token."""
    out = []
    name = (tag_info(tok) or ("",))[0]
    for a, v in ATTR.findall(tok):
        if a in TRANSLATE_ATTRS and v.strip():
            out.append(v)
        elif name == "meta" and a == "content" and re.search(
                r'(name="description"|property="og:(title|description)")', tok):
            out.append(v)
    return out


def strings_of(html):
    """Every translatable string of a page, in order, without duplicates."""
    seen, out = set(), []
    body = strip_generated(html)
    for r in runs(body):
        keys = []
        if r[0] == "text":
            keys.append(r[1])
        else:
            for t in TOKEN.split(r[1]):
                if t.startswith("<") and tag_info(t):
                    keys += [norm(v) for v in attr_strings(t)]
        for k in keys:
            if k not in seen and k != "PhotoSendr":
                seen.add(k)
                out.append(k)
    return out


# ---- Generated blocks ------------------------------------------------------

MARK = re.compile(r"(<!-- i18n:(\w[\w-]*) -->)(.*?)(<!-- /i18n:\2 -->)", re.S)


def strip_generated(html):
    return MARK.sub(lambda m: m.group(1) + m.group(4), html)


def fill(html, name, content):
    def rep(m):
        if m.group(2) != name:
            return m.group(0)
        return m.group(1) + content + m.group(4)
    return MARK.sub(rep, html)


def page_url(code, page):
    folder = next(l[1] for l in LANGS if l[0] == code)
    base = "/" + (folder + "/" if folder else "")
    return base + ("" if page == "index.html" else page)


def share_image(code, page, html):
    # The picture link previews show (Messages, Mail, WhatsApp, Slack...), one per
    # language and kind of page; made by tools/share-image/make.py. Its contents are
    # in the address, so a new picture isn't hidden by an app's saved copy.
    folder = next(l[1] for l in LANGS if l[0] == code) or "en"
    name = "%s-%s.jpg" % (folder, page[:-5])
    if not (ROOT / "media/share" / name).exists():
        name, page = "%s.jpg" % folder, "index.html"
    pic = ROOT / "media/share" / name
    version = hashlib.md5(pic.read_bytes()).hexdigest()[:8]
    head = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S)
    alt = "PhotoSendr" if page == "index.html" else "PhotoSendr: " + norm(re.sub(r"<[^>]+>", "", head.group(1)))
    return ['<meta property="og:image" content="%s/media/share/%s?v=%s">' % (SITE, name, version),
            '<meta property="og:image:width" content="1200">',
            '<meta property="og:image:height" content="630">',
            '<meta property="og:image:alt" content="%s">' % alt.replace('"', "&quot;"),
            '<meta name="twitter:card" content="summary_large_image">']


def head_block(code, page, html):
    lines = ["", '<!-- Generated by tools/i18n/build.py from the English page; edit the English page, then run it. -->']
    lines.append('<link rel="canonical" href="%s%s">' % (SITE, page_url(code, page)))
    for c, _, hl, _, _ in LANGS:
        lines.append('<link rel="alternate" hreflang="%s" href="%s%s">' % (hl, SITE, page_url(c, page)))
    lines.append('<link rel="alternate" hreflang="x-default" href="%s%s">' % (SITE, page_url("en", page)))
    loc = next(l[3] for l in LANGS if l[0] == code)
    title = re.search(r"<title>(.*?)</title>", html, re.S)
    desc = re.search(r'<meta name="description" content="([^"]*)"', html)
    if title:
        lines.append('<meta property="og:title" content="%s">' % norm(title.group(1)).replace('"', "&quot;"))
    if desc:
        lines.append('<meta property="og:description" content="%s">' % desc.group(1))
    lines.append('<meta property="og:type" content="website">')
    lines.append('<meta property="og:url" content="%s%s">' % (SITE, page_url(code, page)))
    lines.append('<meta property="og:locale" content="%s">' % loc)
    for l in LANGS:
        if l[0] != code:
            lines.append('<meta property="og:locale:alternate" content="%s">' % l[3])
    lines.extend(share_image(code, page, html))
    lines.append('<link rel="stylesheet" href="/i18n.css">')
    lines.append('<script src="/i18n.js"></script>')
    return "\n".join(lines) + "\n"


def switcher(code, page, ui):
    u = ui[code]
    cur = next(l for l in LANGS if l[0] == code)
    items = []
    for c, _, hl, _, native in LANGS:
        here = ' aria-current="page"' if c == code else ""
        items.append('<li><a href="%s" hreflang="%s" lang="%s" data-lang="%s"%s>%s</a></li>'
                     % (page_url(c, page), hl, hl, c, here, native))
    globe = ('<svg class="langglobe" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" '
             'stroke-width="1.6" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/>'
             '<path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/></svg>')
    return ('<nav class="lang" translate="no" aria-label="%s"><details><summary>%s<span>%s</span></summary>'
            '<ul>%s</ul></details></nav>') % (u["language"], globe, cur[4], "".join(items))


# ---- Translating a page ----------------------------------------------------

def markup(s):
    return sorted(re.findall(r"</?[a-z]+\d*\s*/?>", s)) + ["LLC"] * s.count("FRANCESCO BERTOCCI, LLC")


def same_markup(key, val):
    """A translation must keep the key's tags (and the legal name) exactly."""
    return markup(key) == markup(val)


def translate(html, code, page, table, ui, missing, bad=None):
    bad = [] if bad is None else bad
    folder = next(l[1] for l in LANGS if l[0] == code)

    def tr(key):
        v = table.get(key)
        if v is not None and not same_markup(key, v):
            bad.append(key)
            v = None
        if v is None:
            if key not in missing:
                missing.append(key)
            return None
        return v

    def fix_tag(tok):
        info = tag_info(tok)
        if not info:
            return tok
        wanted = set(attr_strings(tok))
        def rep_attr(m):
            a, v = m.group(1), m.group(2)
            if v in wanted and norm(v) != "PhotoSendr":
                t = tr(norm(v))
                if t is not None:
                    v = t.replace('"', "&quot;")
            if folder and a in ("href", "src", "poster"):
                v = relink(v)
            return '%s="%s"' % (a, v)
        tok = ATTR.sub(rep_attr, tok)
        if info[0] == "html" and not info[1]:
            tok = re.sub(r'lang="[^"]*"', 'lang="%s"' % code, tok)
        return tok

    out = []
    for r in runs(html):
        if r[0] == "raw":
            parts = TOKEN.split(r[1])
            for t in parts:
                if t.startswith("<script") and folder:
                    t = t.replace("'logo.json'", "'../logo.json'")
                    t = re.sub(r'^(<script\b[^>]*\bsrc=")([^"]*)"', lambda m: m.group(1) + relink(m.group(2)) + '"', t)
                out.append(fix_tag(t) if t.startswith("<") else t)
            continue
        _, key, pre, holders, post = r
        val = tr(key) if key != "PhotoSendr" else None
        if val is None:
            # English, but still with fixed links/attributes.
            val = key
        def put(m):
            close, ph = m.group(1), m.group(2)
            if ph in holders:
                return "</%s>" % re.sub(r"\d+$", "", ph) if close else fix_tag(holders[ph])
            return m.group(0)
        val = re.sub(r"<(/?)([a-z]+\d+)>", put, val)
        out.append("".join(fix_tag(t) if t.startswith("<") else t for t in TOKEN.split(pre)))
        out.append(val)
        out.append("".join(fix_tag(t) if t.startswith("<") else t for t in TOKEN.split(post)))
    return "".join(out)


def relink(v):
    if not v or re.match(r"^(/|#|[a-z]+:)", v):
        return v
    path, _, frag = v.partition("#")
    if path == "index.html":
        return "./" + ("#" + frag if frag else "")
    if path in PAGES:
        return v
    return "../" + v


# ---- Tables ----------------------------------------------------------------

def load_table(code):
    p = HERE / ("%s.json" % code)
    if p.exists():
        return json.loads(p.read_text("utf-8"))
    return {}


def sync_table(code, data, page_strings):
    """Rewrite <code>.json in source order: every current English string per
    page, its translation or null; anything no longer in the English moves
    to _stale."""
    flat = {}
    for pg, d in data.items():
        if pg.startswith("_"):
            continue
        for k, v in d.items():
            if v is not None:
                flat.setdefault(k, v)
    stale = dict(data.get("_stale", {}))
    used = set()
    out = {}
    for pg in PAGES:
        out[pg] = {}
        for k in page_strings[pg]:
            out[pg][k] = flat.get(k)
            used.add(k)
    for k, v in flat.items():
        if k not in used:
            stale[k] = v
    for k in list(stale):
        if k in used:
            del stale[k]
    if stale:
        out["_stale"] = stale
    (HERE / ("%s.json" % code)).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", "utf-8")
    return {k: v for d in (out[p] for p in PAGES) for k, v in d.items() if v is not None}


def main():
    check = "--check" in sys.argv
    ui = json.loads((HERE / "ui.json").read_text("utf-8"))
    sources = {pg: (ROOT / pg).read_text("utf-8") for pg in PAGES}
    for pg, html in sources.items():
        for m in ("head", "switcher"):
            if "<!-- i18n:%s -->" % m not in html:
                sys.exit("%s is missing the <!-- i18n:%s --><!-- /i18n:%s --> markers" % (pg, m, m))
    page_strings = {pg: strings_of(html) for pg, html in sources.items()}

    def finish(html, code, pg):
        html = fill(html, "head", head_block(code, pg, html))
        html = fill(html, "switcher", switcher(code, pg, ui))
        note = ""
        if pg in LEGAL and code != "en":
            note = '<p class="muted legalnote">%s</p>' % ui[code]["legalNote"].replace("{page}", pg)
        return fill(html, "legal-note", note)

    # English: refresh the generated blocks in place.
    for pg, html in sources.items():
        (ROOT / pg).write_text(finish(strip_generated(html), "en", pg), "utf-8")

    report, total_missing = [], 0
    for code, folder, _, _, _ in LANGS[1:]:
        table = sync_table(code, load_table(code), page_strings)
        (ROOT / folder).mkdir(exist_ok=True)
        for pg, html in sources.items():
            missing, bad = [], []
            html = translate(strip_generated(html), code, pg, table, ui, missing, bad)
            for k in dict.fromkeys(bad):
                report.append("  %s/%s: markup or legal name differs from the English, using English: %s" % (folder, pg, k[:90]))
                total_missing += 1
            if pg in TOPICS:
                # Each language shows its own App Store screenshots.
                html = html.replace("media/lp/en/", "media/lp/%s/" % code)
            if pg == "index.html":
                # And the card as the app writes it in that language.
                html = html.replace("media/home/en/", "media/home/%s/" % code)
                html = html.replace('<div class="amt">$49.99</div>', '<div class="amt">%s</div>' % LIFETIME[code])
            (ROOT / folder / pg).write_text(finish(html, code, pg), "utf-8")
            if missing:
                total_missing += len(missing)
                report.append("  %s/%s: %d untranslated" % (folder, pg, len(missing)))
    print("Built %d languages x %d pages." % (len(LANGS) - 1, len(PAGES)))
    if report:
        print("Untranslated strings (shown in English until filled in tools/i18n/<lang>.json):")
        print("\n".join(report))
    if check and total_missing:
        sys.exit(1)


if __name__ == "__main__":
    main()
