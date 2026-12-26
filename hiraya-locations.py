#!/usr/bin/env python3
"""HIRAYA Locations menu + Quezon City page, podcast removed (Dec 2026). Safe to run more than once.

Needs ~/hiraya-angeles.py next to it. Run after hiraya-angeles.py and before hiraya-online.py:
    python3 ~/hiraya-locations.py ~/public_html --dry-run
    python3 ~/hiraya-locations.py ~/public_html
Undo (puts back the files saved before a run):
    python3 ~/hiraya-locations.py ~/public_html --restore ~/backups/hiraya-locations-<time>

It changes:
  1. writes /locations/ and /quezon-city/
  2. menus: "Podcasts" becomes a "Locations" drop-down (Angeles Clark, Quezon City), also on phones,
     on the Angeles pages and in the Content Studio article template
  3. homepage: takes out the podcast section; /podcast/ now goes to the homepage
  4. chat assistant answer and old footers: no more podcast mentions
  5. "HIRAYA Quezon City" clinic headings link to the new page; sitemap gets both pages
"""
import argparse, html, importlib.util, json, os, re, shutil, sys, time
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("hy_angeles", os.path.join(HERE, "hiraya-angeles.py"))
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
e, read = A.e, A.read
SITE, TEL, PHONE, EMAIL, WA = A.SITE, A.TEL, A.PHONE, A.EMAIL, A.WA
STAMP = time.strftime("%Y%m%d-%H%M%S")
BACKUP = os.path.expanduser("~/backups/hiraya-locations-" + STAMP)
HOME = os.path.expanduser("~")
MARK = "hiraya-locations page"
QC_MAPS = "https://maps.google.com/maps?q=Family+Hearing+and+Speech+Center,+7+M.+Castro,+Tandang+Sora,+Quezon+City"
ANG, QC, LOC, ONLINE = "/angeles-clark/", "/quezon-city/", "/locations/", "/online-consultation/"

MENU_CSS = """<style id="hy-loc-css">
.hy-loc{position:relative}
.hy-loc>a{display:block;white-space:nowrap}
.hy-loc>a svg{width:10px;height:10px;margin-left:6px;vertical-align:middle;opacity:.7}
.hy-loc-menu{position:absolute;left:0;top:100%;padding-top:10px;min-width:250px;display:none;z-index:1000}
.hy-loc:hover .hy-loc-menu,.hy-loc:focus-within .hy-loc-menu{display:block}
.hy-loc-box{background:#fff;border:1px solid #dbd5d1;border-radius:14px;padding:8px;box-shadow:0 18px 40px rgba(8,59,80,.16)}
.hy-loc .hy-loc-box a{display:block;padding:10px 14px;border-radius:9px;color:#083b50!important;text-decoration:none;white-space:nowrap;font-size:14px;font-weight:600;line-height:1.35;text-shadow:none}
.hy-loc .hy-loc-box a:hover,.hy-loc .hy-loc-box a:focus-visible{background:#f0f4f5;text-decoration:none}
.hy-loc .hy-loc-box small{display:block;font-size:12.5px;font-weight:400;color:#3e6f80}
@media(max-width:860px){.top .hy-loc{display:none}}
</style>"""
CARET = '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M6 9l6 6 6-6" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
MENU = ('<div class="hy-loc"><a href="%s" aria-haspopup="true">Locations%s</a><div class="hy-loc-menu"><div class="hy-loc-box">'
        '<a href="%s">Angeles Clark<small>Sto. Rosario, Angeles City</small></a>'
        '<a href="%s">Quezon City<small>Tandang Sora, by appointment</small></a>'
        '<a href="%s">Online consultation<small>By Google Meet</small></a></div></div></div>') % (LOC, CARET, ANG, QC, ONLINE)

OLD_MENU_RE = re.compile(r'<div class="hy-loc">.*?</div></div></div>', re.S)
DRAW_RE = re.compile(r'(<a href="/quezon-city/">Quezon City Clinic</a>)(?!\s*<a href="/online-consultation/")')
DESK_RE = re.compile(r'<a href="/?#podcasts">\s*Podcasts\s*</a>')
MOB_RE = re.compile(r'<a href="/?#podcasts" data-md-link>\s*Podcasts\s*</a>')
FOOT_RE = re.compile(r'(<a\b[^>]*href=")/podcast/("[^>]*>)Podcast(</a>)')
QC_HEAD_RE = re.compile(r'(<h3 class="(?:svc-)?loc-name">)\s*HIRAYA Quezon City\s*(</h3>)')
ANG_NAV = '<nav aria-label="Main"><a href="/angeles-clark/">Angeles Clark</a>'
ANG_FOOT = '<nav aria-label="Footer"><a href="/">Home</a><a href="/angeles-clark/">Angeles Clark</a><a href="/#about">'
SKIP_DIRS = {"uploads", "backup", "screenshots", "site-v2", "v2", "backend", "podcast", "node_modules"}
SKIP_FILES = {"Podcast.dc.html", "HIRAYA Clinic (standalone).html"}
saved = []


def write(p, t, dry):
    if dry:
        return
    if os.path.isfile(p):
        b = os.path.join(BACKUP, os.path.relpath(p, HOME))
        if not os.path.exists(b):
            os.makedirs(os.path.dirname(b), exist_ok=True)
            shutil.copy2(p, b)
            saved.append(p)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", errors="surrogateescape", newline="") as f:
        f.write(t)


A.write = write

QC_VISIT = ('<h2>Visit HIRAYA Quezon City</h2><address><strong>Family Hearing and Speech Center</strong><br>7 M. Castro, Tandang Sora<br>'
            'Quezon City, 1116 Metro Manila</address><p><strong>Hours:</strong> Mon\u2013Sat, 9 AM \u2013 7 PM. Sunday by appointment.</p>'
            '<p><strong>Visits:</strong> By appointment only. No walk-ins yet.</p>')

PAGES = [
 {"path": QC, "crumb": "Quezon City",
  "title": "Lifestyle & Sexual Health Clinic in Quezon City | HIRAYA",
  "desc": "HIRAYA Quezon City in Tandang Sora: physician-led men's and women's health, sexual health, hormone and weight care. By appointment only. Book online.",
  "eyebrow": "Tandang Sora, Quezon City", "h1": "Lifestyle and Sexual Health Clinic in Quezon City",
  "lead": "Physician-led care for men's and women's health, sexual health, hormones and weight in Tandang Sora. Visits are by appointment only, so please book before you come.",
  "img": "/img/hero-clinic-consult.jpg", "alt": "A HIRAYA physician in consultation with a patient",
  "wa": "Hi HIRAYA, I'd like to book an appointment at the Quezon City clinic.",
  "hint": "Choose HIRAYA Quezon City if the booking form asks for a clinic, or mention it in your message.",
  "sections": [
   {"t": "cards", "h": "Care you can ask about", "items": [
     ("Sexual health", "Private consultations and screening for sexual wellness concerns.", "/services/intimacy"),
     ("Men's health", "Testosterone, fertility, performance and general men's care.", "/services/mens-health"),
     ("Women's health", "Cycle, PCOS, menopause and routine wellness checks.", "/services/womens-health"),
     ("Trans health", "Hormone therapy consultations and monitoring.", "/services/trans-health"),
     ("Weight wellness", "Physician-guided weight and metabolic care.", "/services/weight-wellness"),
     ("Longevity and wellness", "Biomarker testing and long-term health planning.", "/services/longevity-blueprint"),
     ("Mental health", "Individual therapy, couples counseling and screening.", "/services/mental-health"),
     ("Health and life coaching", "Support with food, sleep, movement, stress and life changes.", "/services/wellness-consultations")]},
   {"t": "callout", "h": "Check your service first", "p": "Some tests and treatments may only be available at our Angeles Clark clinic. Tell us what you need when you book and we'll confirm which clinic can see you."},
   {"t": "steps", "h": "How to book", "items": [
     ("Request a day", "Book online, call or message us on WhatsApp. Mention the Quezon City clinic."),
     ("Wait for confirmation", "We confirm your appointment within 24 hours. Please don't travel until you hear from us."),
     ("Arrive 15 minutes early", "That leaves time for check-in and intake forms. Bring any recent lab results."),
     ("Leave with a written plan", "It lists your labs, follow-ups and any treatment.")]},
   {"t": "faq", "h": "Before you come in", "items": [
     ("Can I walk in?", "Not yet. The Quezon City clinic sees patients by appointment only."),
     ("Where exactly is the clinic?", "At the Family Hearing and Speech Center, 7 M. Castro, Tandang Sora, Quezon City."),
     ("What are the hours?", "Appointments run Monday to Saturday, 9 AM to 7 PM. Sunday visits are by appointment."),
     ("Is there another HIRAYA clinic?", "Yes. HIRAYA Angeles Clark is in Sto. Rosario, Angeles City, open Monday to Saturday, 9 AM to 6 PM.")]}]},
 {"path": LOC, "crumb": "Locations",
  "title": "Clinic Locations: Angeles City, Clark & Quezon City | HIRAYA",
  "desc": "Find a HIRAYA Lifestyle Clinic: Angeles Clark in Sto. Rosario, Angeles City, and Quezon City in Tandang Sora. See addresses, hours and directions.",
  "h1": "HIRAYA clinic locations"},
]


def acts(wa):
    return ('<a class="btn p" href="/#book">Book online</a><a class="btn s" href="%s" target="_blank" rel="noopener">Message on WhatsApp</a>'
            % e(WA + "?text=" + quote(wa)))


def mapbox(img, url, alt):
    return ('<a class="map" href="%s" target="_blank" rel="noopener"><img src="%s" alt="%s" loading="lazy"><span>Open in Maps</span>'
            '<small>Map data \u00a9 Google</small></a>' % (e(url), img, e(alt)))


def contact():
    return ('<p><strong>Phone:</strong> <a href="tel:%s">%s</a></p><p><strong>Email:</strong> <a href="mailto:%s">%s</a></p>' % (TEL, PHONE, EMAIL, EMAIL))


def visit_block(inner, m, extra):
    return '<section class="visit"><div class="w"><div>%s%s<div class="acts">%s</div></div>%s</div></section>' % (inner, contact(), extra, m)


def body(p):
    go = lambda u: '<a class="btn p" href="%s" target="_blank" rel="noopener">Get directions</a>' % e(u)
    crumb = '<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a> &rsaquo; %s</nav>'
    if p["path"] == QC:
        return ('<div class="w">' + crumb % ('<a href="%s">Locations</a> &rsaquo; Quezon City' % LOC)
                + '<div class="hero"><div><p class="eye">%s</p><h1>%s</h1><p class="lead">%s</p><div class="acts">%s</div><p class="hint">%s</p></div>'
                  '<div class="hero-img"><img src="%s" alt="%s" fetchpriority="high"></div></div>'
                % (e(p["eyebrow"]), e(p["h1"]), e(p["lead"]), acts(p["wa"]), e(p["hint"]), p["img"], e(p["alt"]))
                + "\n".join(A.section(s) for s in p["sections"]) + "</div>"
                + visit_block(QC_VISIT, mapbox("/img/map-quezon-city.jpg", QC_MAPS, "Map to HIRAYA Quezon City"), go(QC_MAPS))
                + '<div class="w sib"><h2>Closer to Pampanga?</h2><div class="links"><a href="%s">HIRAYA Angeles Clark</a><a href="%s">All locations</a></div></div>' % (ANG, LOC))
    ang = ('<h2>Angeles Clark</h2><address><strong>Romer Pawnshop Bldg. 2nd floor, Unit 2FA</strong><br>Villa Angela, Sto. Rosario<br>Angeles City, Pampanga<br>'
           '(across Cafe Noelle and in front of Villa Angela Tricycle Terminal)</address><p><strong>Hours:</strong> Mon\u2013Sat, 9 AM \u2013 6 PM. Closed Sunday.</p>')
    more = lambda u, t: '<a class="btn p" href="%s">%s</a>' % (u, t)
    d = lambda u: '<a class="btn s" href="%s" target="_blank" rel="noopener">Get directions</a>' % e(u)
    return ('<div class="w">' + crumb % "Locations" + '<div style="padding:20px 0 40px"><h1>%s</h1><p class="lead">Two clinics, one team of physicians. Choose the one closest to you.</p></div></div>' % e(p["h1"])
            + visit_block(ang, mapbox("/img/map-angeles-clark.jpg", A.MAPS, "Map to HIRAYA Angeles Clark"), more(ANG, "See Angeles Clark") + d(A.MAPS))
            + visit_block(QC_VISIT.replace("Visit HIRAYA Quezon City", "Quezon City"), mapbox("/img/map-quezon-city.jpg", QC_MAPS, "Map to HIRAYA Quezon City"),
                          more(QC, "See Quezon City") + d(QC_MAPS)).replace('class="visit"', 'class="visit" style="background:#fff"'))


def schema(p):
    url = SITE + p["path"]
    clinic = {"@type": "MedicalClinic", "@id": SITE + QC + "#clinic", "name": "HIRAYA Lifestyle Clinic - Quezon City", "url": SITE + QC,
              "telephone": TEL, "email": EMAIL, "image": SITE + "/img/hero-clinic-consult.jpg", "hasMap": QC_MAPS,
              "address": {"@type": "PostalAddress", "streetAddress": "Family Hearing and Speech Center, 7 M. Castro, Tandang Sora",
                          "addressLocality": "Quezon City", "addressRegion": "Metro Manila", "postalCode": "1116", "addressCountry": "PH"},
              "parentOrganization": {"@type": "Organization", "name": "HIRAYA Lifestyle Clinic, Inc.", "url": SITE + "/"}}
    crumbs = [("Home", SITE + "/"), ("Locations", SITE + LOC)] + ([("Quezon City", url)] if p["path"] == QC else [])
    g = [{"@type": "WebPage", "@id": url + "#page", "url": url, "name": p["title"], "description": p["desc"]},
         {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]}]
    if p["path"] == QC:
        g.insert(0, clinic)
    return json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False).replace("</", "<\\/")


def page(p, extras):
    url = SITE + p["path"]
    t, d = e(p["title"]), e(p["desc"])
    img = SITE + p.get("img", "/img/hero-clinic-consult.jpg")
    return "".join(["<!DOCTYPE html>\n<!-- ", MARK, ' -->\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n',
        "<title>", t, '</title>\n<meta name="description" content="', d, '">\n<link rel="canonical" href="', url, '">\n',
        '<meta property="og:type" content="website">\n<meta property="og:title" content="', t, '">\n<meta property="og:description" content="', d,
        '">\n<meta property="og:url" content="', url, '">\n<meta property="og:image" content="', img, '">\n',
        '<link rel="icon" type="image/png" href="/brand/Icon%20-%20Colored.png">\n<link rel="preconnect" href="https://fonts.googleapis.com">\n',
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n',
        '<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">\n',
        extras, '\n<script type="application/ld+json">', schema(p), "</script>\n<style>", A.CSS, "</style>\n", MENU_CSS, "\n</head>\n<body>\n",
        '<header class="top"><div class="w"><a href="/" aria-label="HIRAYA home"><img src="/brand/Primary%20-%20Colored.svg" alt="HIRAYA Lifestyle Clinic"></a>\n',
        '<nav aria-label="Main">', MENU, '<a href="/#doctors">Doctors</a><a href="/#faq">FAQ</a><a href="tel:', TEL, '">', PHONE, '</a><a class="btn p" href="/#book">Book</a></nav></div></header>\n<main>\n',
        body(p), "\n</main>\n", '<footer><div class="w"><img src="/brand/Primary%20-%20Reverse.svg" alt="HIRAYA"><nav aria-label="Footer"><a href="/">Home</a><a href="', ANG,
        '">Angeles Clark</a><a href="', QC, '">Quezon City</a><a href="/#about">About</a><a href="/#doctors">Doctors</a><a href="/#faq">FAQ</a><a href="/#contact">Contact</a></nav>\n',
        "<span>\u00a9 2026 HIRAYA Lifestyle Clinic, Inc.</span></div></footer>\n</body>\n</html>\n"])


def do_pages(root, dry, log):
    extras = A.head_extras(root)
    for i in ("/img/map-quezon-city.jpg", "/img/map-angeles-clark.jpg", "/img/hero-clinic-consult.jpg"):
        if not os.path.isfile(root + i):
            log.append("WARNING: image %s not found" % i)
    for p in PAGES:
        f = os.path.join(root, p["path"].strip("/"), "index.html")
        old = read(f) if os.path.isfile(f) else ""
        if old and MARK not in old:
            log.append(p["path"] + " SKIPPED: another page is already there")
            continue
        new = page(p, extras)
        log.append(p["path"] + (" already up to date" if new == old else " written"))
        if new != old:
            write(f, new, dry)


def add_css(s):
    if 'id="hy-loc-css"' in s:
        return re.sub(r'<style id="hy-loc-css">.*?</style>', lambda m: MENU_CSS, s, count=1, flags=re.S)
    return s.replace("</head>", MENU_CSS + "\n</head>", 1)


def patch(s, rel):
    notes = []
    s2, n = DESK_RE.subn(lambda m: MENU, OLD_MENU_RE.sub(lambda m: MENU, s))
    s2, m = MOB_RE.subn(lambda m: '<a href="%s">Angeles Clark Clinic</a>\n        <a href="%s">Quezon City Clinic</a>' % (ANG, QC), s2)
    s2, o = DRAW_RE.subn(lambda m: m.group(1) + '\n        <a href="%s">Online Consultation</a>' % ONLINE, s2)
    s2, k = FOOT_RE.subn(r"\g<1>/locations/\g<2>Locations\g<3>", s2)
    s2, q = QC_HEAD_RE.subn(lambda m: '%s<a data-hy-qc="1" href="%s" style="color:inherit;text-underline-offset:4px">HIRAYA Quezon City</a>%s' % (m.group(1), QC, m.group(2)), s2)
    a = 0
    if "hiraya-angeles page" in s2:
        if ANG_NAV in s2:
            s2 = s2.replace(ANG_NAV, '<nav aria-label="Main">' + MENU, 1)
            a = 1
        s2 = s2.replace(ANG_FOOT, ANG_FOOT.replace('<a href="/#about">', '<a href="%s">Quezon City</a><a href="/#about">' % QC), 1)
    if n or a or 'id="hy-loc-css"' in s2:
        if "</head>" not in s2:
            notes.append("NO </head>")
        s2 = add_css(s2)
    if rel == "index.html":
        i = s2.find('<section class="podcasts"')
        if i >= 0:
            j = s2.find("</section>", i)
            if j < 0 or "<section" in s2[i + 8:j]:
                sys.exit("STOP: podcast section edges are unclear, nothing more written")
            s2 = s2[:i] + s2[j + len("</section>"):]
            notes.append("podcast section removed (%d characters)" % (j - i))
    for c, t in ((n, "menu"), (m, "phone menu"), (o, "online link in phone menu"), (k, "footer"), (q, "QC heading link"), (a, "Angeles page menu")):
        if c:
            notes.append(t + (" x%d" % c if c > 1 else ""))
    return s2, notes


def do_html(root, dry, log):
    files = []
    for d, ds, fs in os.walk(root):
        ds[:] = [x for x in ds if x not in SKIP_DIRS and not x.startswith(".")]
        files += [os.path.join(d, f) for f in fs if f.endswith(".html") and f not in SKIP_FILES]
    files.append(os.path.join(os.path.dirname(root), "hiraya-cms", "post-template.html"))
    count = 0
    for f in sorted(files):
        if not os.path.isfile(f):
            continue
        s = read(f)
        rel = os.path.relpath(f, root)
        new, notes = patch(s, rel)
        if new != s:
            write(f, new, dry)
            count += 1
            log.append(rel + ": " + ", ".join(notes))
    log.append("%d pages changed" % count)


def do_misc(root, dry, log):
    f = os.path.join(root, ".htaccess")
    s = read(f)
    new = re.sub(r"(RewriteRule \^podcast/\S+ )/#podcasts ", r"\1/ ", s)
    if new != s:
        write(f, new, dry)
        log.append(".htaccess: /podcast/ now goes to the homepage")
    f = os.path.join(root, "assistant-kb.js")
    if os.path.isfile(f):
        s = read(f)
        new = s.replace('"Is there a podcast or magazine?"', '"Is there a magazine?"')
        new = new.replace("Yes. Living at Your Best is the clinic podcast, and the Magazine carries articles written by the physicians. Both sit under Resources.",
                          "Yes. The Magazine carries articles written by the physicians.")
        new = re.sub(r'"h": "/resources/",(\s*)"l": "Podcast and magazine"', r'"h": "/health-journals",\1"l": "Magazine"', new)
        if new != s:
            write(f, new, dry)
        log.append("assistant-kb.js: podcast mentions left: %d" % len(re.findall("podcast", new, re.I)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--restore", metavar="DIR")
    a = ap.parse_args()
    root = os.path.abspath(os.path.expanduser(a.root))
    if not os.path.isfile(os.path.join(root, "index.html")):
        sys.exit("No index.html in " + root)
    if a.restore:
        src, n = os.path.abspath(os.path.expanduser(a.restore)), 0
        for d, _, fs in os.walk(src):
            for x in fs:
                p = os.path.join(d, x)
                shutil.copy2(p, os.path.join(HOME, os.path.relpath(p, src)))
                n += 1
        for p in PAGES:
            f = os.path.join(root, p["path"].strip("/"), "index.html")
            if os.path.isfile(f) and MARK in read(f):
                os.remove(f)
        print("Restored %d files" % n)
        return
    log = []
    do_pages(root, a.dry_run, log)
    do_html(root, a.dry_run, log)
    do_misc(root, a.dry_run, log)
    A.PAGES, A.EXTRA_SITEMAP = PAGES, []
    A.do_studio_sitemap(root, a.dry_run, False, log)
    A.do_sitemap(root, a.dry_run, False, log)
    print(("DRY RUN, nothing written\n" if a.dry_run else "") + "\n".join("- " + x for x in log))
    if saved:
        print("Backup of %d files: %s" % (len(saved), BACKUP))


if __name__ == "__main__":
    main()
