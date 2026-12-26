#!/usr/bin/env python3
"""HIRAYA online consultation (telehealth) pages (Dec 2026). Safe to run more than once.

Needs ~/hiraya-angeles.py and ~/hiraya-locations.py next to it. Run LAST, after both:
    python3 ~/hiraya-online.py ~/public_html --dry-run
    python3 ~/hiraya-online.py ~/public_html
Undo: python3 ~/hiraya-online.py ~/public_html --restore ~/backups/hiraya-online-<time>

It writes /online-consultation/ and four service pages under it, adds a link strip above the footer of
the matching service pages, links from the clinic pages, and adds the pages to the sitemap.
"""
import argparse, importlib.util, json, os, re, shutil, sys
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("hy_loc", os.path.join(HERE, "hiraya-locations.py"))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
A, e, read = L.A, L.e, L.read
HUB = L.ONLINE
L.MARK = "hiraya-online page"
L.BACKUP = os.path.expanduser("~/backups/hiraya-online-" + L.STAMP)
URGENT = ("Need urgent care?", "Online visits are not for emergencies. For chest pain, trouble breathing, heavy bleeding or thoughts of harming yourself, go to the nearest emergency room now.")
STEPS = ("steps", "How an online visit works", [
    ("Request a schedule", "Book online or message us on WhatsApp. Say that you want an online visit and what it's for."),
    ("We confirm the details", "Within 24 hours we confirm your time, the fee, how to pay, and whether an online visit suits your concern."),
    ("Join on Google Meet", "Open the link in a quiet, private place. Have your medicines list and recent lab results ready."),
    ("Get your next steps", "Your physician explains the plan, including any tests, follow-ups or clinic visit you need.")])
Q_PAY = ("How much is it and how do I pay?", "We confirm the fee and payment steps when you book, before your visit.")
Q_WHERE = ("Can I join from outside Angeles or Quezon City?", "Yes, follow-ups can be done from anywhere with a stable connection. If you need an exam or tests, we'll tell you before you travel.")
Q_PRIV = ("Is it private?", "Your visit is one-on-one with your physician. Use headphones and a private room on your side if you can.")
Q_FIRST = ("Can my first visit be online?", "First visits usually happen at the clinic because your physician may need to examine you and take baseline labs. Message us about your concern and we'll tell you if you can start online.")


def sec(k, h, x):
    d = {"t": k, "h": h}
    d["p" if k == "callout" else "items"] = x
    return d


PAGES = [
 {"path": HUB, "crumb": "Online consultation", "nav": "All online visits",
  "title": "Online Doctor Consultation (Telehealth) Philippines | HIRAYA",
  "desc": "Talk to a HIRAYA physician on Google Meet. Online follow-ups for sexual health, hormones, menopause and mental health, plus an online weight program.",
  "eyebrow": "Telehealth in the Philippines", "h1": "Online Doctor Consultation in the Philippines",
  "lead": "See a HIRAYA physician by Google Meet for follow-ups, lab reviews, coaching and our online weight program. If you need an exam or tests, we'll guide you to our Angeles or Quezon City clinic.",
  "img": "/img/hero-clinic-confidence.jpg", "alt": "A smiling woman at home", "wa": "Hi HIRAYA, I'd like to book an online consultation.",
  "sections": [
   sec("cards", "What you can do online", [
     ("Sexual health", "Go over concerns, results and follow-up care in private.", HUB + "sexual-health/"),
     ("Hormone therapy", "Review symptoms, labs and dose adjustments.", HUB + "hormone-therapy/"),
     ("Weight loss", "A physician-guided program with online check-ins.", HUB + "weight-loss/"),
     ("Menopause and PCOS", "Talk through symptoms, results and long-term care.", HUB + "menopause-pcos/"),
     ("Mental health", "Individual therapy and couples counseling.", "/services/mental-health"),
     ("Health and life coaching", "Support with food, sleep, stress and life changes.", "/services/wellness-consultations")]),
   sec(*STEPS),
   sec("cards", "Online or at the clinic?", [
     ("Online usually works for", "Going over lab results, follow-ups, dose reviews, counseling, coaching and questions about your plan.", None),
     ("Please come in for", "Blood, urine and swab tests, Pap smears and other procedures, or new pain, bleeding, fever or sores.", None)]),
   sec("callout", *URGENT),
   sec("faq", "Common questions", [Q_FIRST, ("What do I need?", "A phone or computer with a camera, a stable connection and Google Meet. No special equipment is needed."), Q_PAY, Q_WHERE, Q_PRIV])]},
 {"path": HUB + "sexual-health/", "crumb": "Sexual health", "nav": "Sexual health",
  "title": "Online Sexual Health Consultation Philippines | HIRAYA",
  "desc": "Private online sexual health follow-ups with a HIRAYA physician on Google Meet. Discuss STI results, ED, libido and next steps without judgment.",
  "eyebrow": "Online consultation", "h1": "Online Sexual Health Consultation in the Philippines",
  "lead": "Some conversations are easier from home. Talk to a physician on Google Meet about results, symptoms, performance or prevention, without judgment.",
  "img": "/img/hero-clinic-mens-consult.jpg", "alt": "A patient talking with a physician", "wa": "Hi HIRAYA, I'd like to ask about an online sexual health consultation.",
  "alert": ("Possible HIV exposure in the last 72 hours?", "Don't wait for an online visit. Call now, or go to a hospital emergency room or HIV treatment hub. PEP must start within 72 hours."),
  "sections": [
   sec("cards", "What we can talk about online", [
     ("STI results", "What your results mean, and which treatment or repeat tests you may need.", None),
     ("Erectile dysfunction and libido", "Possible causes, lab results and how your plan is working.", "/services/mens-health"),
     ("Prevention", "Which tests to take and when to take them, based on your situation.", None),
     ("Partner concerns", "How to talk to a partner and plan testing together.", None)]),
   sec("callout", "What still needs a clinic visit", "Tests need a blood, urine or swab sample. Sores, discharge, pelvic or testicular pain and fever also need an exam. You can get tested at our Angeles Clark clinic."),
   sec(*STEPS),
   sec("faq", "Common questions", [Q_FIRST, ("Can I get tested without coming in?", "No. We need a sample to run the test, but your physician can go over the results with you online."), Q_PRIV, Q_PAY]),
   sec("links", "Related care", [("STD testing in Angeles", "/angeles-clark/std-testing/"), ("ED care in Angeles", "/angeles-clark/erectile-dysfunction/"), ("Sexual wellness services", "/services/intimacy")])]},
 {"path": HUB + "hormone-therapy/", "crumb": "Hormone therapy", "nav": "Hormone therapy",
  "title": "Online Hormone Therapy Consultation Philippines | HIRAYA",
  "desc": "Online hormone therapy follow-ups with a HIRAYA physician: TRT, menopause and gender-affirming care. Review labs, symptoms and doses on Google Meet.",
  "eyebrow": "Online consultation", "h1": "Online Hormone Therapy Consultation in the Philippines",
  "lead": "Once your baseline is set, most hormone follow-ups can happen online. Your physician reviews your symptoms and labs, then adjusts your plan safely.",
  "img": "/img/photo-peptide-consult.jpg", "alt": "A physician reviewing results with a patient", "wa": "Hi HIRAYA, I'd like to ask about an online hormone therapy consultation.",
  "sections": [
   sec("cards", "Who this is for", [
     ("Testosterone care for men", "Low energy, low libido or a TRT plan that needs review.", "/services/mens-health"),
     ("Menopause and perimenopause", "Hot flashes, sleep changes and mood shifts.", HUB + "menopause-pcos/"),
     ("Gender-affirming hormones", "Respectful follow-ups and lab monitoring.", "/services/trans-health"),
     ("Bioidentical hormones (BHRT)", "Questions about whether it fits you, and ongoing monitoring.", "/services/longevity-blueprint#why-bhrt")]),
   sec("callout", "Why labs come first", "Symptoms alone can't confirm a hormone problem. You need blood tests and a physician's review before treatment, then regular labs to keep your levels safe."),
   sec(*STEPS),
   sec("callout", "Get help right away", "Go to an emergency room for chest pain, sudden trouble breathing, or pain and swelling in one leg, especially if you take hormones."),
   sec("faq", "Common questions", [Q_FIRST, ("I already take hormones from another doctor. Can you help?", "Yes. Prepare your current medicines, doses and latest lab results so the physician can review them with you."), ("How often will I need labs?", "It depends on your treatment and results. Your physician will give you a schedule."), Q_WHERE, Q_PAY])]},
 {"path": HUB + "weight-loss/", "crumb": "Weight loss", "nav": "Weight loss",
  "title": "Online Weight Loss Program with a Doctor, Philippines | HIRAYA",
  "desc": "A physician-guided online weight loss program in the Philippines: initial consult, labs before any prescription, follow-ups and doctor chat.",
  "eyebrow": "Online program", "h1": "Online Weight Loss Program with a Doctor",
  "lead": "Lose weight with a physician guiding you, from wherever you are. You start with a consult and labs, then check in online as your plan is adjusted.",
  "img": "/img/hero-clinic-community.jpg", "alt": "Women talking together on a sofa", "wa": "Hi HIRAYA, I'd like to ask about the online weight loss program.",
  "sections": [
   sec("cards", "What the program includes", [
     ("Initial physician consult", "We review your goals, medical history and what you've already tried.", None),
     ("Labs before medication", "Your physician checks your results before any prescription.", None),
     ("Medication when suitable", "It isn't right for everyone, and your physician will explain why.", None),
     ("Follow-ups and doctor chat", "Check-ins to adjust your dose, food plan and habits.", None)]),
   sec("steps", "How to start", [
     ("Book your consult", "Request a time online or on WhatsApp and mention the online weight program."),
     ("Complete your labs", "We'll tell you which tests you need and where you can have them done."),
     ("Get your plan", "It covers food, movement, sleep and medication if it suits you."),
     ("Check in online", "We track your progress and side effects, then adjust.")]),
   sec("callout", "Tell us before you start", "Let your physician know if you're pregnant, breastfeeding or planning a pregnancy, have diabetes, or have had pancreatitis, thyroid cancer or an eating disorder. Some treatments won't be safe for you."),
   sec("faq", "Common questions", [("Is it really online?", "Your consult and check-ins are online. You'll still need lab tests, and your physician may ask you to come in if something needs an exam."), ("Will I get a prescription right away?", "Not automatically. Your physician reviews your history and labs first, and medication is only one option."), ("How much weight will I lose?", "Results vary from person to person. Your physician will help you set a realistic goal."), Q_PAY]),
   sec("links", "Related care", [("Weight wellness program", "/services/weight-wellness"), ("Weight loss in Angeles", "/angeles-clark/weight-loss/")])]},
 {"path": HUB + "menopause-pcos/", "crumb": "Menopause and PCOS", "nav": "Menopause and PCOS",
  "title": "Online Menopause & PCOS Consultation Philippines | HIRAYA",
  "desc": "Online follow-ups for menopause, perimenopause and PCOS with a HIRAYA physician. Review symptoms, labs and treatment on Google Meet.",
  "eyebrow": "Online consultation", "h1": "Online Menopause and PCOS Consultation in the Philippines",
  "lead": "Irregular periods, hot flashes, weight changes or poor sleep deserve a real answer. Go over your symptoms, results and options with a physician online.",
  "img": "/img/hero-clinic-consult.jpg", "alt": "A physician talking with a patient", "wa": "Hi HIRAYA, I'd like to ask about an online menopause or PCOS consultation.",
  "sections": [
   sec("cards", "When to talk to us", [
     ("Perimenopause", "Often starts in the late 30s or 40s, with irregular periods, night sweats, sleep or mood changes.", "/menopause-and-perimenopause-care"),
     ("Menopause", "Confirmed after 12 months without a period. Care can ease hot flashes and vaginal dryness.", "/menopause-and-perimenopause-care"),
     ("PCOS (also called PMOS)", "Irregular periods, acne, excess hair growth, weight gain or trouble conceiving.", "/services/womens-health"),
     ("Reviewing your results", "Bring labs or an ultrasound report and go through them with a physician.", None)]),
   sec("callout", "Don't wait for an online visit if", "You have any bleeding after menopause, very heavy bleeding, severe pelvic pain, or a positive pregnancy test with pain or bleeding. You need to be examined in person."),
   sec(*STEPS),
   sec("faq", "Common questions", [Q_FIRST, ("Do I need tests?", "Usually, yes. Hormone and metabolic labs help confirm what's going on. Tests are done in person."), ("Can I have a Pap smear or ultrasound online?", "No, those need a visit. Your physician can explain the results online."), Q_WHERE, Q_PAY]),
   sec("links", "Related care", [("Women's health", "/services/womens-health"), ("Women's health in Angeles", "/angeles-clark/womens-health/")])]},
]


def body(p):
    hub = p["path"] == HUB
    crumb = '<a href="/">Home</a> &rsaquo; ' + ("Online consultation" if hub else '<a href="%s">Online consultation</a> &rsaquo; %s' % (HUB, e(p["crumb"])))
    alert = ""
    if p.get("alert"):
        alert = '<aside class="alert"><div><h2>%s</h2><p>%s</p></div><a class="btn" href="tel:%s">Call %s</a></aside>' % (e(p["alert"][0]), e(p["alert"][1]), L.TEL, L.PHONE)
    sib = "".join('<a href="%s">%s</a>' % (q["path"], e(q["nav"])) for q in PAGES if q is not p)
    wa = e(L.WA + "?text=" + quote(p["wa"]))
    return ('<div class="w"><nav class="crumb" aria-label="Breadcrumb">%s</nav><div class="hero"><div><p class="eye">%s</p><h1>%s</h1><p class="lead">%s</p>'
            '<div class="acts"><a class="btn p" href="%s" target="_blank" rel="noopener">Ask on WhatsApp</a><a class="btn s" href="/#book">Book online</a></div>'
            '<p class="hint">Say that you want an online visit so we can check if it suits your concern.</p></div>'
            '<div class="hero-img"><img src="%s" alt="%s" fetchpriority="high"></div></div>%s%s</div>'
            '<section class="visit"><div class="w"><div><h2>Need to come in?</h2><p><strong>Angeles Clark:</strong> Mon\u2013Sat, 9 AM \u2013 6 PM, Sto. Rosario, Angeles City.</p>'
            '<p><strong>Quezon City:</strong> by appointment only, Tandang Sora.</p>%s<div class="acts"><a class="btn p" href="%s">See Angeles Clark</a><a class="btn s" href="%s">See Quezon City</a></div></div>'
            '<div><h2>More online care</h2><div class="links">%s</div></div></div></section>') % (
            crumb, e(p["eyebrow"]), e(p["h1"]), e(p["lead"]), wa, p["img"], e(p["alt"]), alert, "\n".join(A.section(s) for s in p["sections"]),
            L.contact(), L.ANG, L.QC, sib)


def schema(p):
    url = L.SITE + p["path"]
    crumbs = [("Home", L.SITE + "/"), ("Online consultation", L.SITE + HUB)] + ([] if p["path"] == HUB else [(p["crumb"], url)])
    org = {"@type": "MedicalOrganization", "@id": L.SITE + "/#org", "name": "HIRAYA Lifestyle Clinic", "url": L.SITE + "/", "telephone": L.TEL}
    g = [org, {"@type": "MedicalWebPage", "@id": url + "#page", "url": url, "name": p["title"], "description": p["desc"], "publisher": {"@id": org["@id"]}},
         {"@type": "Service", "name": p["h1"], "serviceType": "Telehealth consultation", "provider": {"@id": org["@id"]}, "areaServed": {"@type": "Country", "name": "Philippines"}, "url": url},
         {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]}]
    return json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False).replace("</", "<\\/")


L.PAGES, L.body, L.schema = PAGES, body, schema

STRIPS = {
 "services/intimacy.html": ("sexual-health/", "Prefer to talk from home?", "Ask about an online sexual health consultation"),
 "services/mens-health.html": ("hormone-therapy/", "Already have your labs?", "Ask about online hormone follow-ups"),
 "services/trans-health.html": ("hormone-therapy/", "Need a hormone follow-up?", "Ask about online hormone follow-ups"),
 "services/longevity-blueprint.html": ("hormone-therapy/", "On hormone therapy?", "Ask about online hormone follow-ups"),
 "services/weight-wellness.html": ("weight-loss/", "Prefer to do this from home?", "See the online weight loss program"),
 "services/womens-health.html": ("menopause-pcos/", "Prefer to talk from home?", "Ask about online menopause and PCOS care"),
 "services/mental-health.html": ("", "Prefer to talk from home?", "See how online consultations work"),
 "services/life-coaching.html": ("", "Prefer to talk from home?", "See how online consultations work"),
 "services/wellness-consultations.html": ("", "Prefer to talk from home?", "See how online consultations work"),
}
STRIP_RE = re.compile(r'<aside class="hy-online".*?</aside>\n?', re.S)


def strip(x):
    return ('<aside class="hy-online" style="background:#f5f3f2;padding:34px 24px;text-align:center;font-size:17px;line-height:1.5;color:#083b50">%s '
            '<a href="%s" style="color:#083b50;font-weight:700;text-decoration:underline;text-underline-offset:4px">%s</a></aside>\n') % (e(x[1]), HUB + x[0], e(x[2]))


def do_links(root, dry, log):
    for rel, x in STRIPS.items():
        f = os.path.join(root, rel)
        if not os.path.isfile(f):
            log.append(rel + " NOT FOUND")
            continue
        s = read(f)
        new = STRIP_RE.sub("", s)
        i = new.rfind('<footer')
        if i < 0:
            log.append(rel + " WARNING: no footer, link not added")
            continue
        new = new[:i] + strip(x) + new[i:]
        if new != s:
            L.write(f, new, dry)
            log.append(rel + ": online link strip")
    link = '<a href="%s">Online consultation</a>' % HUB
    for d in ("angeles-clark", "quezon-city"):
        for r, _, fs in os.walk(os.path.join(root, d)):
            for n in fs:
                f = os.path.join(r, n)
                s = read(f) if n == "index.html" else ""
                m = re.search(r'<div class="w sib">.*?<div class="links">.*?(?=</div>)', s, re.S)
                if m and link not in m.group(0):
                    L.write(f, s[:m.end()] + link + s[m.end():], dry)
                    log.append(os.path.relpath(f, root) + ": online link")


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
                shutil.copy2(p, os.path.join(L.HOME, os.path.relpath(p, src)))
                n += 1
        for p in PAGES:
            f = os.path.join(root, p["path"].strip("/"), "index.html")
            if os.path.isfile(f) and L.MARK in read(f):
                os.remove(f)
        print("Restored %d files" % n)
        return
    log = []
    for p in PAGES:
        if not os.path.isfile(root + p["img"]):
            log.append("WARNING: image %s not found" % p["img"])
    L.do_pages(root, a.dry_run, log)
    do_links(root, a.dry_run, log)
    A.PAGES, A.EXTRA_SITEMAP = PAGES, []
    A.do_studio_sitemap(root, a.dry_run, False, log)
    A.do_sitemap(root, a.dry_run, False, log)
    print(("DRY RUN, nothing written\n" if a.dry_run else "") + "\n".join("- " + x for x in log))
    if L.saved:
        print("Backup of %d files: %s" % (len(L.saved), L.BACKUP))


if __name__ == "__main__":
    main()
