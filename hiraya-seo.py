#!/usr/bin/env python3
"""HIRAYA week-one SEO fixes. Safe to run more than once.

Run it on the export source folder before zipping, and/or on the server
(~/public_html) after unzipping. It changes:
  1. index.html   - new <title>, meta description, space in the H1
  2. every page outside cms/ - removes footer links to cms/login and cms/doctor-login
  3. cms/login.html, cms/doctor-login.html - adds a noindex robots tag
  4. every page and script outside cms/ - full Clark branch address (floor, unit, landmarks)
  5. .htaccess    - only with --htaccess: adds the old-URL redirect block at the top

Usage:
  python3 hiraya-seo.py SITE_FOLDER [--htaccess] [--verify-url URL] [--dry-run]
"""
import argparse, os, re, shutil, sys, time, urllib.request, urllib.error

TITLE = "Lifestyle Medicine Clinic in Quezon City &amp; Clark | HIRAYA"
DESCRIPTION = ("Physician-led lifestyle medicine in Quezon City and Clark: weight wellness, "
               "men's and women's health, hormones and sexual wellness. Book a consultation online.")
ROBOTS = '<meta name="robots" content="noindex, nofollow">'
LOGIN_PAGES = ["cms/login.html", "cms/doctor-login.html"]

HTACCESS_BLOCK = r"""# BEGIN HIRAYA OLD URL REDIRECTS
<IfModule mod_rewrite.c>
RewriteEngine On
RewriteRule ^doctors(/.*)?$ /? [R=301,L]
RewriteRule ^about/?$ /? [R=301,L]
RewriteRule ^contact/?$ /? [R=301,L]
RewriteRule ^book/?$ /? [R=301,L]
RewriteRule ^care(/.*)?$ /? [R=301,L]
RewriteRule ^services/?$ /? [R=301,L]
RewriteRule ^services-directory\.html$ /? [R=301,L]
RewriteRule ^resources/?$ /health-journals? [R=301,L]
RewriteRule ^magazine/peptide-therapy/?$ /precision-peptide-therapy? [R=301,L]
RewriteRule ^magazine/testosterone-replacement-therapy/?$ /understanding-trt? [R=301,L]
RewriteRule ^magazine/gender-affirming-care/?$ /services/trans-health? [R=301,L]
RewriteRule ^magazine/?$ /health-journals? [R=301,L]
</IfModule>
# END HIRAYA OLD URL REDIRECTS
"""

SKIP_DIRS = {"cms", "uploads", "backup", "backups", "screenshots", "site-v2", "v2", "backend", "node_modules", ".git"}


def read(p):
    with open(p, "r", encoding="utf-8", errors="surrogateescape") as f:
        return f.read()


def write(p, text, dry):
    if dry:
        return
    with open(p, "w", encoding="utf-8", errors="surrogateescape", newline="") as f:
        f.write(text)


def fix_home(root, dry, log):
    p = os.path.join(root, "index.html")
    if not os.path.isfile(p):
        log.append("index.html: NOT FOUND, skipped")
        return
    s = orig = read(p)
    # Title
    new_title = "<title>%s</title>" % TITLE
    s, n = re.subn(r"<title\b[^>]*>.*?</title>", new_title, s, count=1, flags=re.S | re.I)
    if n == 0:
        s, n = re.subn(r"(<head\b[^>]*>)", r"\1\n" + new_title, s, count=1, flags=re.I)
    log.append("index.html: title %s" % ("set" if n else "NOT SET (no <head> found)"))
    # Meta description
    meta = '<meta name="description" content="%s">' % DESCRIPTION
    pat = r"<meta\b[^>]*name\s*=\s*[\"']description[\"'][^>]*>"
    if re.search(pat, s, flags=re.I):
        s = re.sub(pat, lambda m: meta, s, count=1, flags=re.I)
        log.append("index.html: meta description replaced")
    else:
        s, n = re.subn(r"(<title\b[^>]*>.*?</title>)", lambda m: m.group(1) + "\n" + meta, s, count=1, flags=re.S | re.I)
        log.append("index.html: meta description %s" % ("added" if n else "NOT ADDED"))
    # H1: make sure "Helping you" and "live your best." have a space between them
    m = re.search(r"<h1\b[^>]*>.*?</h1>", s, flags=re.S | re.I)
    if m:
        h1 = m.group(0)
        fixed = re.sub(r"(</span>|<br\s*/?>)(?=<span\b)", r"\1 ", h1, flags=re.I)
        fixed = re.sub(r"you<br", "you <br", fixed)
        if fixed != h1:
            s = s[:m.start()] + fixed + s[m.end():]
            log.append("index.html: H1 space added")
        else:
            log.append("index.html: H1 already has its space (no change)")
    else:
        log.append("index.html: no <h1> tag in the file (it may be rendered by script); check by eye")
    if s != orig:
        write(p, s, dry)


LINK_RE = re.compile(
    r"(?:<li\b[^>]*>\s*)?<a\b[^>]*href\s*=\s*[\"'][^\"']*cms/(?:doctor-)?login(?:\.html)?(?:[?#][^\"']*)?[\"'][^>]*>.*?</a>(?:\s*(?:\u00b7|&middot;|&#183;|\||\u2022)(?=\s*<))?(?:\s*</li>)?",
    re.S | re.I)


def fix_footer_links(root, dry, log):
    total, files = 0, []
    for d, dirs, fs in os.walk(root):
        rel = os.path.relpath(d, root)
        top = rel.split(os.sep)[0]
        if top in SKIP_DIRS:
            dirs[:] = []
            continue
        for f in fs:
            if not f.lower().endswith(".html"):
                continue
            p = os.path.join(d, f)
            s = read(p)

            def drop(m):
                txt = m.group(0)
                # keep list wrappers balanced: only drop <li> if both ends were matched
                opened = re.match(r"<li\b", txt, re.I) is not None
                closed = re.search(r"</li>\s*$", txt, re.I) is not None
                if opened and not closed:
                    return re.match(r"<li\b[^>]*>\s*", txt, re.I).group(0)
                if closed and not opened:
                    return re.search(r"\s*</li>\s*$", txt, re.I).group(0)
                return ""
            new, n = LINK_RE.subn(drop, s)
            if n:
                total += n
                files.append("%s (%d)" % (os.path.relpath(p, root), n))
                write(p, new, dry)
    log.append("footer login links removed: %d in %d file(s)%s" % (total, len(files), (": " + ", ".join(files)) if files else ""))


def fix_noindex(root, dry, log):
    for rel in LOGIN_PAGES:
        p = os.path.join(root, rel)
        if not os.path.isfile(p):
            log.append("%s: NOT FOUND, skipped (add the robots tag by hand if this page lives elsewhere)" % rel)
            continue
        s = read(p)
        pat = r"<meta\b[^>]*name\s*=\s*[\"']robots[\"'][^>]*>"
        if re.search(pat, s, flags=re.I):
            new = re.sub(pat, lambda m: ROBOTS, s, count=1, flags=re.I)
        else:
            new, n = re.subn(r"(<head\b[^>]*>)", lambda m: m.group(1) + "\n" + ROBOTS, s, count=1, flags=re.I)
            if n == 0:
                log.append("%s: no <head> found, NOT changed" % rel)
                continue
        if new != s:
            write(p, new, dry)
            log.append("%s: noindex set" % rel)
        else:
            log.append("%s: noindex already there" % rel)


# Clark branch address, in TAL's own words (Dec 17, 2026). The street, barangay
# and city lines already on the site stay as they are.
CLARK_OLD_LINE1 = "Romer Pawnshop Building"
CLARK_LINE1 = "Romer Pawnshop Bldg. 2nd floor, Unit 2FA"
CLARK_LANDMARKS = "(across Cafe Noelle and in front of Villa Angela Tricycle Terminal)"
NOT_BLOCK_END = r"(?:(?!</article>|</section>|<h[1-6]\b)[\s\S])"
CLARK_BLOCK_RE = re.compile(
    re.escape(CLARK_OLD_LINE1) + r"(?P<a>" + NOT_BLOCK_END + r"{1,120}?)"
    + r"Villa Angela, Sto\. Rosario(?P<b>" + NOT_BLOCK_END + r"{1,120}?)"
    + r"Angeles City, Pampanga")


def fix_clark_address(root, dry, log):
    blocks, lone, files = 0, 0, []
    for d, dirs, fs in os.walk(root):
        rel = os.path.relpath(d, root)
        if rel.split(os.sep)[0] in SKIP_DIRS:
            dirs[:] = []
            continue
        for f in fs:
            if not f.lower().endswith((".html", ".js", ".json")):
                continue
            p = os.path.join(d, f)
            s = read(p)
            if CLARK_OLD_LINE1 not in s:
                continue

            def full(m):
                return (CLARK_LINE1 + m.group("a") + "Villa Angela, Sto. Rosario" + m.group("b")
                        + "Angeles City, Pampanga"
                        + (" " if m.group("b").strip() == "," else m.group("b")) + CLARK_LANDMARKS)
            new, nb = CLARK_BLOCK_RE.subn(full, s)
            # Any other mention (alt text, scripts) gets the floor and unit only.
            nl = new.count(CLARK_OLD_LINE1)
            new = new.replace(CLARK_OLD_LINE1, CLARK_LINE1)
            if nb or nl:
                blocks += nb
                lone += nl
                files.append("%s (%d block%s%s)" % (os.path.relpath(p, root), nb, "" if nb == 1 else "s",
                                                    ", %d other mention%s" % (nl, "" if nl == 1 else "s") if nl else ""))
                write(p, new, dry)
    log.append("Clark address updated: %d address block(s), %d other mention(s) in %d file(s)%s"
               % (blocks, lone, len(files), (": " + ", ".join(files)) if files else ""))


def status_of(url):
    req = urllib.request.Request(url, headers={"User-Agent": "hiraya-seo-check", "Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return None


def fix_htaccess(root, dry, verify_url, log):
    p = os.path.join(root, ".htaccess")
    s = read(p) if os.path.isfile(p) else ""
    pat = r"# BEGIN HIRAYA OLD URL REDIRECTS.*?# END HIRAYA OLD URL REDIRECTS\n?"
    if re.search(pat, s, flags=re.S):
        new = re.sub(pat, lambda m: HTACCESS_BLOCK, s, count=1, flags=re.S)
    else:
        new = HTACCESS_BLOCK + "\n" + s
    if new == s:
        log.append(".htaccess: redirect block already up to date")
        return
    if dry:
        log.append(".htaccess: redirect block would be written (dry run)")
        return
    backup = p + ".bak-seo-" + time.strftime("%Y%m%d-%H%M%S")
    if os.path.isfile(p):
        shutil.copy2(p, backup)
    write(p, new, False)
    log.append(".htaccess: redirect block written (backup %s)" % os.path.basename(backup))
    if verify_url:
        code = status_of(verify_url)
        if code is None or code >= 500:
            if os.path.isfile(backup):
                shutil.copy2(backup, p)
            log.append(".htaccess: site check returned %s, ROLLED BACK to the backup" % code)
        else:
            log.append(".htaccess: site check %s OK" % code)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--htaccess", action="store_true", help="also add the redirect block to ROOT/.htaccess (server only)")
    ap.add_argument("--verify-url", help="after the .htaccess change, load this URL and roll back on a 5xx")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    root = os.path.abspath(os.path.expanduser(a.root))
    if not os.path.isdir(root):
        sys.exit("Folder not found: " + root)
    log = []
    fix_home(root, a.dry_run, log)
    fix_footer_links(root, a.dry_run, log)
    fix_noindex(root, a.dry_run, log)
    fix_clark_address(root, a.dry_run, log)
    if a.htaccess:
        fix_htaccess(root, a.dry_run, a.verify_url, log)
    print(("DRY RUN, nothing written\n" if a.dry_run else "") + "\n".join("- " + l for l in log))


if __name__ == "__main__":
    main()
