#!/usr/bin/env python3
"""Write the four English topic pages from the data below.

    python3 tools/landing/make.py        # then: python3 tools/i18n/build.py

Each page mirrors one of the App Store custom product pages of December 2026
(PhotoSendrv2 specs/custom-product-pages-dec-2026.md) and links to it with
?ppid=, so App Store Connect counts what each page brings in. The pictures
are that page's App Store screenshots, per language, in media/lp/<lang>/
(tools/landing/images.sh). The English pages are the source; build.py
translates them like the rest of the site. Every claim here must be true of
the app on the App Store: check the support page before changing one.
"""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APP = "https://apps.apple.com/app/id514665066"

PAGES = {
 "holiday-cards.html": dict(
  ppid="6b763d60-a2bc-49df-b193-0ee0ee790aab",
  short="Holiday cards", blurb="Email a photo card today, or print it at home",
  title="Photo Christmas cards to email or print at home — PhotoSendr",
  desc="Make a photo holiday card on your iPhone or iPad in a design you make your own, then email it to everyone today or print it at home with every envelope addressed for you.",
  kicker="Holiday cards",
  h1="Photo Christmas cards you can send today",
  lead="Too late to mail cards? Make a card from your own photos, in a design you make your own, and email it to everyone today. Or print it at home tonight, with every envelope addressed for you.",
  note="Free on iPhone, iPad and Mac · Making and sending cards is free",
  shots=("cards", ["Send a photo card today", "Pick a design, make it yours", "Your words, in handwriting",
                    "One email for each person", "A code that opens the album"]),
  reasons=[
   ("Your photos, your design",
    "Pick a design and your photos, then make it yours: the layout, the paper colour, the font and the size of the text. Horizontal or vertical, one side or two, 6 x 4 or 7 x 5 inches."),
   ("Your words, in handwriting",
    "Write the greeting and sign it in a handwriting font, or keep it in print. On iPad and Mac, Pro lets you move every photo and line of text wherever you like."),
   ("One email for each person",
    "Pick the people from your list and PhotoSendr writes one email for each of them, card and all, from your own Mail app. Nobody sees who else got it."),
   ("A code that opens the album",
    "The card carries a code that opens the photos behind it in any browser, with no app and no account. People in the US can order prints of the ones they like."),
  ],
  feature=("Or print them at home tonight",
   ["PhotoSendr makes a print-ready PDF that prints at actual size on Letter or A4 paper, and it can print the envelopes too, each one addressed from your list.",
    "Prefer a printed pack? Order 10 to 100 cards on matte or gloss paper, mailed to you in the US."],
   [("cards-print", "Every envelope addressed for you"), ("cards-people", "Your Christmas list in one place")]),
  faq=[
   ("Is it free?",
    "Yes. Making a card, emailing it and printing it at home are free. A card's album uses a share link: the free plan has one live link at a time, for 7 days, and up to 5 new links a month. One card can go to as many people as you like."),
   ("Do the people I send it to need the app?",
    "No. The card arrives as an email, and its code opens the album in any web browser, with no app and no account."),
   ("How long does the album behind the code stay up?",
    "Seven days on the free plan. With Pro a link lasts 7, 30 or 90 days, and a permanent link keeps the code working for as long as you have Pro."),
   ("Can I order printed cards?",
    "Yes, in packs of 10, 20, 50 or 100, mailed to an address in the US. Allow a few days for printing and delivery."),
   ("Which devices does it work on?",
    "iPhone and iPad with iOS 18 or later, and Mac with macOS 15 or later."),
  ]),
 "photo-frame.html": dict(
  ppid="dcb05602-ecd6-48a9-b7d1-43b68a2433f1",
  short="Photo frame", blurb="Turn an old iPad into a digital photo frame",
  title="Turn an old iPad into a digital photo frame — PhotoSendr",
  desc="Turn an old iPad or iPhone into a photo frame that plays up to 1,000 photos from your albums, picks up new photos from your iPhone by itself, and sleeps at night.",
  kicker="Photo frame",
  h1="Your old iPad is now a photo frame",
  lead="Turn an old iPad into a photo frame. It plays up to 1,000 photos from your albums and shared albums. Add more from your iPhone and they show up by themselves.",
  note="Free on iPhone, iPad and Mac · Frame Mode is free",
  shots=("frame", ["Your old iPad is now a photo frame", "Add photos from your iPhone", "Add a clock and countdowns", "Up to 1,000 photos from your albums",
                    "Scan to show it on any screen"]),
  reasons=[
   ("New photos show up by themselves",
    "Add photos to a set on your iPhone. With iCloud Backup on, an iPad signed in to the same Apple Account plays the set and picks up the new photos on its own. Backup is free and uses your own iCloud."),
   ("Up to 1,000 photos from your albums",
    "A frame can play your Favorites, your own albums and shared albums you've joined in Photos: up to 500 photos from an album and 1,000 in all. It keeps copies sized for the screen, so it plays without a connection."),
   ("A clock, countdowns and sunrise",
    "Add the time and date, a countdown to a day you're looking forward to, and sunrise and sunset, in the corner you choose. With Pro, the weather too. Or keep the screen to photos only."),
   ("It sleeps at night",
    "Choose the hours it sleeps, or let it sleep when the room goes dark. Asleep, the screen goes black at its lowest brightness and nothing plays."),
   ("Show it on any screen",
    "A frame link plays a set full screen in any web browser, on a TV, a computer or another tablet. Scan its code to open it, and new photos in the set reach the screen by themselves."),
  ],
  feature=None,
  faq=[
   ("How do I start it?",
    "In Settings, choose the sets or albums under Frame Mode and tap Start Frame, or touch and hold the PhotoSendr icon on the Home Screen and choose Start Frame. The screen stays on while it plays."),
   ("How do I leave Frame Mode?",
    "Double-tap the screen, tap it with two fingers, shake the device, hold three fingers on the screen for 3 seconds, or press Esc on a keyboard. You can set a PIN so nobody else can leave it."),
   ("Do I need Pro?",
    "No. Frame Mode, the clock, countdowns, sunrise and sunset, albums from Photos, sleep and iCloud Backup are free. The weather is part of Pro. A free set holds up to 20 items and Pro sets up to 150, so a frame link, which plays one set, shows more with Pro."),
   ("Which iPads work?",
    "Any iPad or iPhone that runs iOS 18 or iPadOS 18 or later."),
  ]),
 "share-full-quality.html": dict(
  ppid="3e71cc57-cf3b-441a-a06e-3a63be663b85",
  short="One-link sharing", blurb="Photos, videos and files with one link",
  title="Share photos, videos and files with one link — PhotoSendr",
  desc="Share a whole set of photos, videos and files with one link that opens in any browser, with no app or account. Links expire on their own or when you say.",
  kicker="Sharing",
  h1="Photos, videos and files, with one link",
  lead="Share a whole set of photos, videos and files with one link that anyone can open, with no app or account. The link expires when you say.",
  note="Free on iPhone, iPad and Mac · One live link free, more with Pro",
  shots=("sharing", ["Share a whole set in one tap", "Photos, videos and files together",
                      "No account needed to open", "Links that expire when you say"]),
  reasons=[
   ("Easy to view and download",
    "Photos in a link are resized to at most 2,048 pixels on the long side, so they load quickly on any screen. Everyone can download them one at a time or all at once in a single zip. Videos are prepared to play in any browser. To send full-size photos, use AirDrop or Files."),
   ("Photos, videos and files together",
    "Put photos, videos, scanned PDFs and other files in one set, in the order you want, and share them all with one tap."),
   ("Nobody needs an account",
    "The link opens in any web browser: full screen, as a slideshow, or as a grid. Nobody has to sign up, install anything or join an album."),
   ("Links that expire when you say",
    "A link expires on its own after 7 days, or the moment you expire it, and the shared copies are deleted. You can see how many times it was opened, and give each person their own link."),
  ],
  feature=None,
  faq=[
   ("Is it free?",
    "Yes. The free plan has 3 sets of up to 20 items, one video up to 30 seconds per set, and one live link at a time for 7 days, with up to 5 new links a month. A free link holds up to 250 MB; Pro links have no size cap. Pro adds sets of up to 150 items, full-length videos, and as many live links as you like for 7, 30 or 90 days, with stats for each."),
   ("Where are the shared photos kept?",
    "In the app's iCloud storage, behind an address nobody can guess, until the link expires or you expire it. Then they are deleted."),
   ("Can I change what a link shows?",
    "Yes. Update a link and everyone holding it sees the set as it looks now. The address stays the same."),
   ("Can I send by email instead?",
    "Yes. PhotoSendr can email the photos as attachments, or as one PDF, from your own Mail app, and AirDrop and Files take the full-size files."),
  ]),
 "family-album.html": dict(
  ppid="fd18a343-4d05-4895-9159-262b922f94d3",
  short="Family album", blurb="A family photo album shared with one link",
  title="A private family photo album shared with one link — PhotoSendr",
  desc="Gather family photos into sets and share them with one link that anyone who has it can open, with no app, no feed, no ads and no strangers.",
  kicker="Family album",
  h1="A family photo album, with no feeds and no ads",
  lead="A private photo album for your family. No feeds, no ads, no strangers. Gather photos into sets and share one link: anyone who has it can open it, no app needed.",
  note="Free on iPhone, iPad and Mac · No account to make",
  shots=("gallery", ["Your family's private album", "One link, everyone sees", "Organized into sets",
                      "No feeds. No ads. No strangers.", "Your people, synced through iCloud"]),
  reasons=[
   ("One link, everyone sees",
    "Share a set and the whole family opens it in a browser, on any phone, tablet or computer. The link isn't listed anywhere: anyone who has it can open it, so send it only to the people you mean."),
   ("Organized into sets",
    "Keep a set for each part of family life: the kids, the grandparents, a trip, a house. Free gives you 3 sets of 20; with Pro, as many sets as you like, of up to 150 items."),
   ("No feeds. No ads. No strangers.",
    "There's nothing to follow and nothing to scroll. Nobody needs an account to look, and the app has no tracking or advertising."),
   ("Your people, synced through iCloud",
    "Keep your family's names and addresses in People, ready to send to again, and in sync on your iPhone, iPad and Mac through your own iCloud."),
  ],
  feature=None,
  faq=[
   ("Is the album private?",
    "The link is unlisted and its address can't be guessed, but anyone who has it can open it. It's for sending to the people you choose, not for public posting."),
   ("How long does a shared link last?",
    "Seven days on the free plan, and 7, 30 or 90 days with Pro. You can expire it sooner, and the shared copies are deleted. Your sets stay on your devices and in your iCloud Backup."),
   ("Can family members print the photos?",
    "Yes. Anyone with the link who lives in the US can order prints of the photos they want and pay for their own."),
   ("Can the album play on a frame?",
    "Yes. Frame Mode plays your sets on an old iPad, and a frame link plays a set on any screen with a browser."),
  ]),
}

STRIP_LABEL = "Screenshots"
MORE_TITLE = "More with PhotoSendr"
CLOSING = ("Ready when you are", "PhotoSendr is free to download and free to send from. Pro is there when you want more.")
SHOT_FILES = {
 "cards": ["cards-1", "cards-2", "cards-3", "cards-4", "cards-5"],
 "frame": ["frame-1", "frame-2", "frame-3", "frame-4", "frame-5"],
 "sharing": ["sharing-2", "sharing-3", "sharing-4", "sharing-5"],
 "gallery": ["gallery-1", "gallery-2", "gallery-3", "gallery-4", "gallery-5"],
}
W, H = 560, 1217


def e(s):
    return escape(s, quote=True)


def badge(ppid):
    return ('<a class="appstore" href="%s?ppid=%s" aria-label="Download PhotoSendr on the App Store">'
            '<img src="appstore-badge.svg" alt="Download on the App Store"></a>' % (APP, ppid))


def img(name, alt, eager=False):
    return ('<img src="media/lp/en/%s.webp" alt="%s" width="%d" height="%d"%s>'
            % (name, e(alt), W, H, "" if eager else ' loading="lazy" decoding="async"'))


def page(slug, p):
    group, alts = p["shots"]
    shots = "\n".join("    <li>%s</li>" % img(f, a, i < 2) for i, (f, a) in enumerate(zip(SHOT_FILES[group], alts)))
    reasons = "\n".join('  <section>\n    <h2>%s</h2>\n    <p>%s</p>\n  </section>' % (e(h), e(t)) for h, t in p["reasons"])
    feature = ""
    if p["feature"]:
        h, paras, pics = p["feature"]
        feature = ('\n<div class="feature">\n  <div>\n    <h2>%s</h2>\n%s\n  </div>\n  <div class="pics">\n%s\n  </div>\n</div>\n'
                   % (e(h), "\n".join("    <p>%s</p>" % e(x) for x in paras),
                      "\n".join("    %s" % img(f, a) for f, a in pics)))
    faq = "\n".join('  <details>\n    <summary>%s</summary>\n    <p>%s</p>\n  </details>' % (e(q), e(a)) for q, a in p["faq"])
    more = "\n".join('    <li><a href="%s"><strong>%s</strong><span>%s</span></a></li>' % (s, e(o["short"]), e(o["blurb"]))
                     for s, o in PAGES.items() if s != slug)
    more += '\n    <li><a href="index.html"><strong>PhotoSendr</strong><span>%s</span></a></li>' % e("Everything the app does")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(p["title"])}</title>
<meta name="description" content="{e(p["desc"])}">
<meta name="apple-itunes-app" content="app-id=514665066">
<link rel="icon" type="image/png" href="logo.png">
<link rel="apple-touch-icon" href="logo.png">
<link rel="stylesheet" href="/lp.css">
<!-- i18n:head --><!-- /i18n:head -->
<!-- Foliàire Analytics: counts visits to these site pages (see privacy.html#website).
     Never on view.html or frame.html, whose addresses carry private share ids. -->
<script>window.FOLIAIRE_SITE_ID = 'bc951ceee02811b2be41aeb4';</script>
<script async src="https://foliairestudio.com/analytics/foliaire.js"></script>
</head>
<body>
<!-- Made by tools/landing/make.py: edit the data there, run it, then tools/i18n/build.py. -->
<div class="wrap topbar">
  <nav><a href="index.html">← PhotoSendr</a></nav>
  <!-- i18n:switcher --><!-- /i18n:switcher -->
</div>

<header class="wrap hero">
  <img class="logo" src="logo.png" alt="" width="64" height="64">
  <p class="kicker">{e(p["kicker"])}</p>
  <h1>{e(p["h1"])}</h1>
  <p class="lead">{e(p["lead"])}</p>
  {badge(p["ppid"])}
  <p class="note">{e(p["note"])}</p>
</header>

<section class="strip" aria-label="{e(STRIP_LABEL)}">
  <ul>
{shots}
  </ul>
</section>

<main class="wrap">
<div class="reasons">
{reasons}
</div>
{feature}
<section class="faq">
  <h2>Questions</h2>
{faq}
</section>

<nav class="more" aria-label="{e(MORE_TITLE)}">
  <h2>{e(MORE_TITLE)}</h2>
  <ul>
{more}
  </ul>
</nav>

<section class="closing">
  <h2>{e(CLOSING[0])}</h2>
  <p>{e(CLOSING[1])}</p>
  {badge(p["ppid"])}
</section>
</main>

<footer>
  © 2026 FRANCESCO BERTOCCI, LLC · PhotoSendr<br>
  <a href="pricing.html">Pricing</a> <a href="privacy.html">Privacy</a> <a href="terms.html">Terms</a> <a href="support.html">Support</a>
</footer>
</body>
</html>
"""


if __name__ == "__main__":
    for slug, p in PAGES.items():
        (ROOT / slug).write_text(page(slug, p), "utf-8")
        print("wrote", slug)
