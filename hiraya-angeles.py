#!/usr/bin/env python3
"""HIRAYA Angeles Clark pages (Dec 2026). Safe to run more than once.

Run on the server (from ~/public_html) after hiraya-seo.py and hiraya-ui.py:
    python3 ~/hiraya-angeles.py ~/public_html --dry-run
    python3 ~/hiraya-angeles.py ~/public_html

It changes:
  1. writes seven pages:
       /angeles-clark/  /angeles-clark/std-testing/  /angeles-clark/mens-health/
       /angeles-clark/womens-health/  /angeles-clark/trans-health/
       /angeles-clark/weight-loss/  /angeles-clark/erectile-dysfunction/
     A page already there that this script didn't make is left alone.
  2. homepage + four service pages: the "HIRAYA Angeles Clark" clinic heading links to the matching page
  3. services/mens-health.html: new title and meta description
  4. sitemap.xml: adds the seven pages and the two doctor pages that were missing
Undo:  python3 ~/hiraya-angeles.py ~/public_html --remove
(--remove takes out 1, 2 and the seven sitemap entries, and restores the men's health title.)
"""
import argparse, html, json, os, re, shutil, sys, time

VERSION = "1"
MARK = "<!-- hiraya-angeles page v%s -->" % VERSION
SITE = "https://hirayalifestyle.clinic"
HUB = "/angeles-clark/"
MAPS = "https://maps.google.com/maps?q=Romer+Pawnshop,+Santo+Rosario+St,+Angeles,+Pampanga"
WA = "https://wa.me/639055003237"
TEL = "+639055003237"
PHONE = "0905-500-3237"
EMAIL = "wellness@hirayalifestyle.com"

MENS_OLD_TITLE = "Men's Health \u2014 HIRAYA Lifestyle Clinic"
MENS_TITLE = "Men's Health Clinic in Quezon City &amp; Clark | HIRAYA"
MENS_OLD_DESC = "Root-cause men's care for the issues that don't get talked about."
MENS_DESC = ("Physician-led men's health care in Quezon City and Angeles-Clark, including testosterone, "
             "lab panels and STI packages. Book a consultation.")

HIV = "HIV antigen/antibody (4th gen, finger prick)"
SYPH = "Syphilis antibody (finger prick)"
CTNG = "Chlamydia and gonorrhea rapid test"

PAGES = [
 {
  "path": HUB, "crumb": "Angeles Clark", "nav": "Clinic overview",
  "title": "Sexual Health & Lifestyle Clinic in Angeles City, Clark | HIRAYA",
  "desc": "HIRAYA Angeles Clark: STD testing, men's and women's health, weight loss and trans health. Villa Angela, Sto. Rosario, Angeles City. Open Mon\u2013Sat.",
  "eyebrow": "Angeles City, Pampanga",
  "h1": "Sexual Health and Lifestyle Clinic in Angeles City, Clark",
  "lead": "STD testing, men's and women's health, hormones and weight care in one private clinic in Sto. Rosario. You talk to a physician first, then decide together which tests or treatment make sense.",
  "img": "/img/hero-clinic-mens-consult.jpg", "alt": "A physician talking with a patient on a sofa",
  "book": "/#book", "wa": "Hi HIRAYA, I'd like to book a visit at Angeles Clark.",
  "sections": [
   {"t": "cards", "h": "What you can book in Angeles", "items": [
     ("STD and HIV testing", "Panels for HIV, syphilis, chlamydia, gonorrhea and hepatitis, plus PrEP/PEP baseline labs.", HUB + "std-testing/"),
     ("Erectile dysfunction", "A 12-test panel and a private talk with a physician.", HUB + "erectile-dysfunction/"),
     ("Medical weight loss", "Physician-guided programs with labs, medication when suitable, and coaching.", HUB + "weight-loss/"),
     ("Men's health and TRT", "Testosterone, fertility and semen analysis, and panels for people who lift.", HUB + "mens-health/"),
     ("Women's health", "Pap smear, HPV DNA test, cycle, PCOS and menopause evaluations.", HUB + "womens-health/"),
     ("Trans health", "Hormone therapy consultations and lab monitoring.", HUB + "trans-health/"),
     ("Longevity and wellness", "The 90+ biomarker Blueprint, peptides and IV therapy.", "/services/longevity-blueprint"),
     ("Vitality and hormones", "Hormone care and whole-body health assessment.", "/services/vitality-longevity"),
     ("Mental health", "Individual therapy, couples counseling and screening.", "/services/mental-health"),
     ("Life coaching", "Support through life changes, purpose and resilience.", "/services/life-coaching"),
     ("Health coaching", "Unhurried consultations on food, sleep, movement and stress.", "/services/wellness-consultations"),
     ("Not sure what you need?", "Book a general consultation and decide with a physician.", "/#book"),
   ]},
   {"t": "steps", "h": "How your first visit works", "items": [
     ("Book ahead", "Choose a day online, or call or message us. We confirm within 24 hours."),
     ("Arrive 15 minutes early", "That leaves time for check-in and intake forms. Bring any recent lab results so we don't repeat them."),
     ("Talk to your physician", "New patients get 60 to 90 minutes for history, exam and screening recommendations."),
     ("Leave with a written plan", "It lists the labs to draw, your follow-ups and any treatment."),
   ]},
   {"t": "faq", "h": "Before you come in", "items": [
     ("Can I get an STD test here?", "Yes. Panels start with HIV, syphilis, chlamydia and gonorrhea, and a physician reviews your results with you. See the STD testing page for what each panel covers."),
     ("I'm coming from Clark, Mabalacat or San Fernando. How do I get there?", "Use the directions button below, or look for the Villa Angela Tricycle Terminal. The clinic is in the building in front of it, on the 2nd floor."),
     ("Where exactly is the clinic?", "On the 2nd floor of the Romer Pawnshop Building, Unit 2FA, in Villa Angela, Sto. Rosario. It is across from Cafe Noelle and in front of the Villa Angela Tricycle Terminal."),
     ("When is it open?", "Monday to Saturday, 9 AM to 6 PM. The clinic is closed on Sundays."),
     ("Do I need an appointment?", "Please book ahead so a physician is free when you arrive."),
     ("How do I pay?", "At the clinic, on the day of your visit. We take cash, Visa, Mastercard, JCB, GCash and Maya."),
     ("Do you accept HMO cards?", "We are cash-pay first and give itemized receipts you can submit for reimbursement. If you need an HMO-routed visit, ask our care coordinator before booking."),
   ]},
  ]},
 {
  "path": HUB + "std-testing/", "crumb": "STD Testing", "nav": "STD and HIV testing",
  "title": "STD & HIV Testing in Angeles City, Clark | HIRAYA",
  "desc": "Confidential STD (STI) and HIV testing in Angeles City, Pampanga. See what each panel covers, when to test after exposure and how to book. Open Mon\u2013Sat.",
  "eyebrow": "Sexual health in Angeles Clark",
  "h1": "STD and HIV Testing in Angeles City, Clark",
  "lead": "Private, judgment-free STD (STI) testing with a physician who explains your results. Pick a panel below, or book a consultation if you're not sure what you need.",
  "img": "/img/carousel-wellness-4.jpg", "alt": "A woman resting with her eyes closed",
  "book": "/services/intimacy#svc-booking", "wa": "Hi HIRAYA, I'd like to book STI testing at Angeles Clark.",
  "alert": ("Possible HIV exposure in the last 72 hours?", "Don't wait for a test date. PEP has to start within 72 hours, and sooner is better. Call us now to ask about availability. If we're closed or can't see you today, go to a hospital emergency room or an HIV treatment hub."),
  "sections": [
   {"t": "table", "h": "What each panel tests for", "head": ("Panel", "Tests included"), "items": [
     ("STI Express 4", [HIV, SYPH, CTNG]),
     ("STI Secure 4+", [HIV, SYPH, "Chlamydia and gonorrhea by PCR (urine)"]),
     ("STI \"HIM\" Protect", [HIV, SYPH, CTNG, "Hepatitis B antigen", "Hepatitis C antibody", "Medical service"]),
     ("STI \"HER\" Protect", [HIV, SYPH, CTNG, "Candida, Trichomonas and Gardnerella", "Hepatitis B antigen", "Hepatitis C", "Medical consultation"]),
     ("PrecisionCare PrEP/PEP", [HIV, "Hepatitis B surface antigen", "Hepatitis C", "Liver enzymes (ALT, AST)", "Creatinine with eGFR", "Medical service"]),
   ], "note": "Hepatitis-only panels are also available. Ask us which one fits."},
   {"t": "text", "h": "When to test after a possible exposure", "paras": [
     "Testing too early can miss an infection. According to the US CDC, a finger-prick HIV antigen/antibody test can usually detect HIV 18 to 90 days after exposure.",
     "Tell us the date of your last possible exposure when you book. Your physician may test you now and again later, so an early negative isn't mistaken for a final answer.",
     "A reactive rapid HIV test is not a diagnosis. It needs a confirmatory test, and we will explain the next step in private."]},
   {"t": "steps", "h": "How to prepare", "items": [
     ("Hold your urine", "If your panel uses a urine sample, don't urinate for 1 to 2 hours before your visit."),
     ("Eat normally", "Most STI panels don't need fasting. Fast only if you're also having glucose or lipid tests."),
     ("Pause sex for 24 hours", "It helps avoid unclear results."),
   ]},
   {"t": "faq", "h": "Common questions", "items": [
     ("Is an STD the same as an STI?", "In everyday use, yes. STI is the newer term, because many infections never cause symptoms. The tests are the same."),
     ("I have no symptoms. Should I still test?", "Many STIs cause no symptoms, so testing is often the only way to know. It makes sense after a new partner, a partner's diagnosis or a condom break."),
     ("Which chlamydia and gonorrhea test is in each panel?", "STI Secure 4+ uses a PCR urine test. Express 4, HIM Protect and HER Protect use a rapid test. Your physician can help you choose."),
     ("Is it confidential?", "Yes. Consultations happen in private rooms, and a physician reviews your results with you directly."),
   ]},
  ]},
 {
  "path": HUB + "mens-health/", "crumb": "Men's Health", "nav": "Men's health and TRT",
  "title": "Men's Health Clinic & TRT in Angeles City, Clark | HIRAYA",
  "desc": "Men's health clinic in Angeles City, Pampanga: testosterone testing and TRT, erectile dysfunction, fertility and lifter panels, reviewed by a physician.",
  "eyebrow": "Men's health in Angeles Clark",
  "h1": "Men's Health Clinic in Angeles City, Clark",
  "lead": "Low energy, low drive or trouble with erections usually has a cause worth checking. We start with your history and lab work, then build treatment around what they show.",
  "img": "/img/mens-health-1.jpg", "alt": "A man lifting a dumbbell",
  "book": None, "wa": "Hi HIRAYA, I'd like to book a men's health consultation at Angeles Clark.",
  "sections": [
   {"t": "cards", "h": "What brings men in", "items": [
     ("Fatigue and low drive", "Tiredness that sleep doesn't fix, less interest in sex, or brain fog.", None),
     ("Erection problems", "Often linked to blood sugar, cholesterol, thyroid or hormones, so we check those too.", HUB + "erectile-dysfunction/"),
     ("Trying for a baby", "Hormone tests and a semen analysis in one package.", None),
     ("Training and body composition", "Hormone, liver, kidney and metabolic checks for people who lift.", None),
   ]},
   {"t": "table", "h": "Lab packages", "head": ("Package", "What it checks"), "items": [
     ("TRT Initial Screening", ["Total testosterone and estradiol", "FSH, LH, SHBG and prolactin", "TSH", "CBC, lipid profile and urinalysis"]),
     ("TRT Monitoring", ["Total testosterone and estradiol", "CBC", "Urinalysis"]),
     ("Erectile Dysfunction Panel", ["Fasting blood sugar and HbA1c", "Cholesterol, HDL, LDL and triglycerides", "TSH, FT4 and FT3", "CBC, liver and kidney function"]),
     ("Male Fertility", ["Total testosterone, FSH and LH", "Semen analysis"]),
     ("Body Builder Screening (Basic)", ["22 tests across hormones, liver, kidney, electrolytes, glucose and lipids"]),
     ("Metabolic Reboot (Comprehensive)", ["34 tests, adding IGF-1, DHEAS, full thyroid, vitamins B12 and D, and iron studies"]),
   ]},
   {"t": "text", "h": "Testosterone therapy, done with lab work", "paras": [
     "Testosterone replacement is for men whose symptoms and blood tests both point to a deficiency. We don't start it from a symptom checklist.",
     "If you begin treatment, we recheck your testosterone, estradiol, blood count and urinalysis on a schedule and adjust the dose when needed.",
     "Planning to have children? Tell us first. Testosterone therapy can lower sperm production, and your physician can talk through other options."]},
   {"t": "faq", "h": "Common questions", "items": [
     ("Do I need to know which test to get?", "No. Describe what you've noticed and the physician will recommend the right labs."),
     ("When should testosterone be checked?", "Morning is usually best, because levels are highest then. Ask for an early slot; the clinic opens at 9 AM."),
     ("Can follow-ups be online?", "Yes, telehealth follow-ups are available once your baseline is set. Lab draws are done at the clinic."),
   ]},
   {"t": "links", "items": [("Read: Understanding TRT", "/understanding-trt"), ("Read: Andropause symptoms men ignore", "/andropause-symptoms-men-ignore"), ("All men's health services", "/services/mens-health")]},
  ]},
 {
  "path": HUB + "womens-health/", "crumb": "Women's Health", "nav": "Women's health",
  "title": "Women's Health Clinic in Angeles City, Clark | HIRAYA",
  "desc": "Women's health in Angeles City, Pampanga: Pap smear, HPV DNA test, PCOS (PMOS) and menopause evaluations and STI screening. Book ahead, Mon\u2013Sat.",
  "eyebrow": "Women's health in Angeles Clark",
  "h1": "Women's Health Clinic in Angeles City, Clark",
  "lead": "Time to talk about your cycle, screening or symptoms without being rushed. Book a routine check, or bring the concern you've been putting off.",
  "img": "/img/hero-clinic-confidence.jpg", "alt": "A smiling woman in a bright room",
  "book": "/services/womens-health#svc-booking", "wa": "Hi HIRAYA, I'd like to book a women's health visit at Angeles Clark.",
  "sections": [
   {"t": "table", "h": "Screening and evaluations", "head": ("Package", "What it includes"), "items": [
     ("Women's Health Package", ["Pap smear", "Glucose, CBC and urinalysis", "Cholesterol, HDL, LDL and triglycerides"]),
     ("Cervical Cancer Screening", ["Pap smear", "HPV DNA test (PCR)"]),
     ("PCOS (PMOS) Evaluation", ["Total testosterone, LH and FSH", "Fasting blood sugar and lipid profile", "Pelvic ultrasound by referral"]),
     ("Menopause and Perimenopause Evaluation", ["FSH, LH and estradiol", "TSH", "Lipid profile and fasting blood sugar"]),
     ("STI \"HER\" Protect", ["HIV, syphilis, hepatitis B and C", "Chlamydia and gonorrhea", "Candida, Trichomonas and Gardnerella"]),
   ], "note": "PMOS is the newer name for PCOS."},
   {"t": "cards", "h": "Worth getting checked", "items": [
     ("Changes in your period", "Missed, irregular, very heavy or very painful periods.", None),
     ("Discharge, itch or odor", "Common and usually treatable once we know the cause.", None),
     ("Hot flashes and poor sleep", "Perimenopause can begin in your late 30s or 40s.", None),
     ("Trying to conceive", "Planning ahead, or trying for a while without success.", None),
   ]},
   {"t": "callout", "h": "Get urgent care instead", "p": "Go to an emergency room for heavy bleeding that soaks a pad an hour, severe pelvic pain, fainting, or pain or bleeding when you may be pregnant."},
   {"t": "faq", "h": "Common questions", "items": [
     ("How should I prepare for a Pap smear?", "Book it for when you're not on your period. For two days before, avoid sex, douching and vaginal creams or medicines."),
     ("What is the HPV DNA test for?", "It looks for the HPV types that can lead to cervical cancer. A Pap smear looks for cell changes. The cervical screening package includes both."),
     ("Is the pelvic ultrasound done at the clinic?", "It is arranged by referral. Your physician will tell you if you need one."),
   ]},
   {"t": "links", "items": [("Read: Women's wellness checkup guide", "/womens-wellness-checkup-guide"), ("Read: Menopause and perimenopause care", "/menopause-and-perimenopause-care"), ("All women's health services", "/services/womens-health")]},
  ]},
 {
  "path": HUB + "trans-health/", "crumb": "Trans Health", "nav": "Trans health",
  "title": "Trans Health & Hormone Therapy in Angeles, Clark | HIRAYA",
  "desc": "Gender-affirming hormone therapy consultations and lab monitoring in Angeles City, Pampanga. Confidential, physician-led care for trans patients.",
  "eyebrow": "Trans health in Angeles Clark",
  "h1": "Trans Health and Hormone Therapy in Angeles City, Clark",
  "lead": "Affirming care at your pace, whether you're asking first questions, starting hormones or already taking them and want proper monitoring.",
  "img": "/img/hero-clinic-consult.jpg", "alt": "A physician and patient talking at a table",
  "book": "/services/trans-health", "wa": "Hi HIRAYA, I'd like to book a trans health consultation at Angeles Clark.",
  "sections": [
   {"t": "cards", "h": "What you can book", "items": [
     ("Hormone therapy consultation", "Evaluation and management for both feminizing and masculinizing therapy.", None),
     ("Hormone therapy labs", "A baseline before you start and rechecks as your dose is adjusted.", None),
     ("Mental health consultation", "Support and evaluation, including for gender dysphoria.", None),
     ("Sexual health", "STI testing and PrEP/PEP baseline labs, with no assumptions about your body or partners.", HUB + "std-testing/"),
   ]},
   {"t": "steps", "h": "Starting hormone therapy", "items": [
     ("Talk about your goals", "Share your history, health conditions, medicines and what you hope will change."),
     ("Get baseline labs", "The feminizing therapy package covers testosterone, estradiol, CBC, urinalysis, liver enzymes, lipids and potassium."),
     ("Review and decide", "Your physician explains expected effects, risks and timing, including fertility."),
     ("Follow up", "We recheck your labs from time to time and adjust your dose."),
   ]},
   {"t": "text", "h": "Already taking hormones?", "paras": [
     "If you've been getting hormones on your own, you can still come in. Bring the names and doses of what you take, and any past results.",
     "Please don't change or stop your dose before your visit. Leg swelling, chest pain or sudden shortness of breath needs an emergency room right away."]},
   {"t": "faq", "h": "Common questions", "items": [
     ("Should I think about fertility first?", "Yes. Hormone therapy can affect fertility, sometimes permanently. Raise it before you start so you can weigh your options."),
     ("Can follow-ups be online?", "Yes. Telehealth follow-ups are available, and labs can be drawn at the Angeles clinic."),
     ("What if I'm not ready for hormones?", "That's fine. You can book a consultation just to ask questions."),
   ]},
   {"t": "links", "items": [("All trans health services", "/services/trans-health")]},
  ]},
 {
  "path": HUB + "weight-loss/", "crumb": "Weight Loss", "nav": "Medical weight loss",
  "title": "Medical Weight Loss Clinic in Angeles City, Clark | HIRAYA",
  "desc": "Doctor-guided weight loss in Angeles City, Pampanga: lab work first, then a plan covering food, habits and GLP-1 medication when suitable. Book a consultation.",
  "eyebrow": "Weight wellness in Angeles Clark",
  "h1": "Medical Weight Loss in Angeles City, Clark",
  "lead": "Hormones, sleep, medicines and conditions like PCOS can all affect weight. A physician checks what is going on in your body first, then builds a plan you can keep.",
  "img": "/img/hero-clinic-consult.jpg", "alt": "A physician and patient talking at a table",
  "book": None, "wa": "Hi HIRAYA, I'd like to book a weight loss consultation at Angeles Clark.",
  "sections": [
   {"t": "steps", "h": "How the program works", "items": [
     ("Consultation", "We go through your goals, medical history and current medicines."),
     ("Baseline labs", "You get tested before anything is prescribed."),
     ("Your plan", "It covers food, daily habits and medication, if medication suits you."),
     ("Check-ins", "We track your progress and adjust the plan or dose."),
   ]},
   {"t": "table", "h": "Choose a program", "head": ("Program", "What it includes"), "items": [
     ("Essential Weight Wellness, 4 weeks", ["Initial consultation and unlimited follow-ups", "Priority chat with your physician", "4 weeks of GLP medication, if prescribed", "Can be done fully online"]),
     ("Elite Weight Wellness, 12 weeks", ["Closer monitoring with a 6-pillar lifestyle tracker", "2 peptides, if prescribed", "Smart scale with body composition"]),
     ("Metabolic Reboot (Comprehensive)", ["34 lab tests covering hormones, thyroid, blood sugar, liver, kidney and nutrients", "A good start if you want data before choosing a program"]),
   ]},
   {"t": "text", "h": "Is GLP-1 medication right for you?", "paras": [
     "GLP-1 medicines reduce appetite and work alongside changes in food and activity. They need a prescription and follow-up, and they are not for everyone.",
     "Tell your physician if you are pregnant, breastfeeding or planning a pregnancy, or if you have had pancreatitis, gallbladder disease, medullary thyroid cancer or MEN 2 (you or a family member). Also mention diabetes medicines, because doses may need to change.",
     "Be careful with pens sold through social media or without a prescription. You can't be sure what is in them or how they were stored."]},
   {"t": "faq", "h": "Common questions", "items": [
     ("Do I have to take medication?", "No. Your physician may suggest it, but the plan can be built on food, movement, sleep and coaching."),
     ("Can you help if I have PCOS?", "Yes. PCOS affects hormones and metabolism, so we look at both when planning your care."),
     ("How much weight will I lose?", "It varies from person to person. Your physician will set realistic goals with you after your labs."),
   ]},
   {"t": "links", "items": [("All weight wellness programs", "/services/weight-wellness")]},
  ]},
 {
  "path": HUB + "erectile-dysfunction/", "crumb": "Erectile Dysfunction", "nav": "Erectile dysfunction",
  "title": "Erectile Dysfunction Treatment in Angeles City, Clark | HIRAYA",
  "desc": "Private erectile dysfunction consultation and 12-test panel in Angeles City, Pampanga. Find the cause with a physician before choosing treatment.",
  "eyebrow": "Men's health in Angeles Clark",
  "h1": "Erectile Dysfunction Care in Angeles City, Clark",
  "lead": "Trouble getting or keeping an erection is common and usually treatable. Talk to a physician in private and find out what's behind it, not just how to cover it up.",
  "img": "/img/carousel-wellness-1.jpg", "alt": "A man looking to the side in a bright room",
  "book": None, "wa": "Hi HIRAYA, I'd like to book a private men's health consultation at Angeles Clark.",
  "sections": [
   {"t": "cards", "h": "What can cause it", "items": [
     ("Blood flow", "High blood pressure, high cholesterol, diabetes and smoking can narrow the vessels involved.", None),
     ("Hormones", "Low testosterone and thyroid problems can lower desire and performance.", None),
     ("Medicines", "Some blood pressure medicines and antidepressants can contribute. Don't stop them on your own.", None),
     ("Stress and sleep", "Anxiety, low mood, poor sleep and relationship strain all play a part.", None),
   ]},
   {"t": "table", "h": "The Erectile Dysfunction Panel", "head": ("Area", "Tests"), "items": [
     ("Blood sugar", ["Fasting blood sugar", "HbA1c"]),
     ("Heart and circulation", ["Total cholesterol, HDL, LDL and triglycerides"]),
     ("Thyroid", ["TSH, FT4 and FT3"]),
     ("General health", ["Complete blood count", "Liver and kidney function"]),
   ], "note": "Testosterone is not part of this panel. Your physician can add it if your symptoms suggest it."},
   {"t": "text", "h": "Why it's worth a check-up", "paras": [
     "Erection problems can show up before heart disease does, because the same blood vessel changes cause both. That's why we look at your blood sugar and cholesterol, not only your symptoms.",
     "Treatment may include lifestyle changes, managing an underlying condition, prescription medicine or counseling."]},
   {"t": "callout", "h": "Safety first with ED medicines", "p": "Never take ED tablets with nitrates (often used for chest pain) or with poppers. Together they can drop your blood pressure dangerously. Avoid tablets bought without a prescription. Go to an emergency room for chest pain, or for an erection that lasts more than 4 hours."},
   {"t": "faq", "h": "Common questions", "items": [
     ("Do I need to fast before the panel?", "Yes, because it includes fasting blood sugar. Ask us how many hours to fast when you book."),
     ("Is the consultation private?", "Yes. You talk one-on-one with a physician in a private room."),
     ("I'm young. Can I still have ED?", "Yes, it can happen at any age. In younger men, stress, sleep and anxiety are common factors, but it's still worth checking."),
   ]},
   {"t": "links", "items": [("Men's health in Angeles", HUB + "mens-health/"), ("All men's health services", "/services/mens-health")]},
  ]},
]

# file on disk -> page its Angeles heading should link to
LINK_TARGETS = {
  "index.html": HUB,
  "services/intimacy.html": HUB + "std-testing/",
  "services/mens-health.html": HUB + "mens-health/",
  "services/womens-health.html": HUB + "womens-health/",
  "services/trans-health.html": HUB + "trans-health/",
}
LINK_ATTR = 'data-hy-angeles="1"'
HEAD_RE = re.compile(r'(<h3 class="(?:svc-)?loc-name">)\s*(HIRAYA Angeles Clark)\s*(</h3>)')
UNLINK_RE = re.compile(r'<a data-hy-angeles="1"[^>]*>(HIRAYA Angeles Clark)</a>')
EXTRA_SITEMAP = ["/dr-clharize-urcia/", "/dr-christian-platon/"]

CSS = """
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;font-family:'Plus Jakarta Sans',system-ui,-apple-system,'Segoe UI',sans-serif;color:#083b50;background:#fff;font-size:17px;line-height:1.6;-webkit-font-smoothing:antialiased}
a{color:inherit}img{max-width:100%;display:block}.w{max-width:1120px;margin:0 auto;padding:0 24px}
.top{border-bottom:1px solid #dbd5d1}.top .w{display:flex;align-items:center;justify-content:space-between;gap:20px;min-height:88px}
.top img{height:54px;width:auto}.top nav{display:flex;gap:26px;align-items:center;font-size:15px;font-weight:500}.top nav a{text-decoration:none}.top nav a:hover{text-decoration:underline;text-underline-offset:5px}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:12px 26px;border-radius:999px;font-weight:600;font-size:16px;text-decoration:none;border:1.5px solid #083b50}
.btn.p{background:#083b50;color:#fff}.btn.p:hover{background:#0d4f6a}.btn.s:hover{background:#f5f3f2}
a:focus-visible,summary:focus-visible{outline:3px solid #437e90;outline-offset:3px;border-radius:6px}
.crumb{font-size:14px;padding:18px 0;color:#3e6f80}.crumb a{text-decoration:none}.crumb a:hover{text-decoration:underline}
.hero{display:grid;grid-template-columns:1.1fr .9fr;gap:56px;align-items:center;padding:20px 0 64px}
.eye{color:#2f6677;font-weight:600;font-size:16px;margin:0 0 12px}
h1{font-size:46px;line-height:1.12;letter-spacing:-.025em;font-weight:800;margin:0 0 20px;text-wrap:balance}
.lead{font-size:19px;color:#2f6172;margin:0 0 28px;max-width:34em}.acts{display:flex;flex-wrap:wrap;gap:12px}
.hint{font-size:15px;color:#3e6f80;margin:16px 0 0;max-width:36em}
.hero-img{border-radius:24px;overflow:hidden;aspect-ratio:1/1;background:#e6e2df}.hero-img img{width:100%;height:100%;object-fit:cover}
.alert{background:#083b50;color:#fff;border-radius:20px;padding:26px 30px;margin:0 0 64px;display:flex;gap:28px;align-items:center;justify-content:space-between}
.alert h2{font-size:22px;margin:0 0 6px;color:#fff}.alert p{margin:0;max-width:46em;color:#dce8ec}.alert .btn{background:#fff;color:#083b50;border-color:#fff;flex:none}
section.b{padding:0 0 64px}h2{font-size:32px;line-height:1.2;letter-spacing:-.015em;font-weight:800;margin:0 0 24px;text-wrap:balance}
.cards{display:grid;grid-template-columns:repeat(2,1fr);gap:0 48px}.card{border-top:1px solid #dbd5d1;padding:22px 0;text-decoration:none;display:block}
.card h3{font-size:20px;margin:0 0 6px;font-weight:700}.card p{margin:0;color:#2f6172}a.card h3{text-decoration:underline;text-decoration-color:#9fbdc7;text-underline-offset:5px}a.card:hover h3{text-decoration-color:#083b50}
table{width:100%;border-collapse:collapse}th{text-align:left;font-size:15px;color:#3e6f80;font-weight:600;padding:0 20px 12px 0}
td{border-top:1px solid #dbd5d1;padding:18px 20px 18px 0;vertical-align:top}td:first-child{font-weight:700;width:34%}td ul{margin:0;padding:0;list-style:none;color:#2f6172}
.note{font-size:15px;color:#3e6f80;margin:14px 0 0}
ol.steps{margin:0;padding:0;list-style:none;display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:32px;counter-reset:s}
ol.steps li{counter-increment:s}ol.steps li:before{content:counter(s);display:block;font-weight:800;font-size:28px;color:#437e90;line-height:1;margin-bottom:12px}
ol.steps h3{font-size:18px;margin:0 0 6px}ol.steps p{margin:0;color:#2f6172;font-size:16px}
.text p{max-width:42em;margin:0 0 14px;color:#2f6172}
.callout{background:#f5f3f2;border-radius:20px;padding:28px 30px}.callout h2{font-size:22px;margin:0 0 8px}.callout p{margin:0;max-width:46em}
details{border-top:1px solid #dbd5d1}details:last-of-type{border-bottom:1px solid #dbd5d1}summary{cursor:pointer;font-weight:700;font-size:18px;padding:18px 0}details p{margin:0 0 20px;max-width:44em;color:#2f6172}
.links{display:flex;flex-wrap:wrap;gap:12px 32px}.links a{font-weight:600;text-underline-offset:5px}
.visit{background:#f5f3f2;padding:64px 0}.visit .w{display:grid;grid-template-columns:1fr 1fr;gap:56px;align-items:center}
.visit address{font-style:normal;margin:0 0 18px}.visit p{margin:0 0 8px}.visit .acts{margin-top:24px}.map{border-radius:20px;overflow:hidden;position:relative;display:block;background:#e6e2df;aspect-ratio:4/3}.map img{width:100%;height:100%;object-fit:cover}
.map span{position:absolute;left:12px;bottom:12px;background:#fff;border-radius:999px;padding:6px 14px;font-size:14px;font-weight:600}.map small{position:absolute;right:10px;bottom:8px;font-size:12px;background:rgba(255,255,255,.85);padding:1px 6px;border-radius:4px}
.sib{padding-top:48px;padding-bottom:48px}.sib h2{font-size:22px;margin:0 0 14px}
footer{background:#083b50;color:#dce8ec;font-size:15px}footer .w{padding-top:36px;padding-bottom:36px;display:flex;flex-wrap:wrap;gap:20px 40px;justify-content:space-between;align-items:center}footer img{height:44px;width:auto}footer nav{display:flex;flex-wrap:wrap;gap:8px 24px}footer a{text-decoration:none}footer a:hover{text-decoration:underline}
@media(max-width:860px){.top .w{min-height:72px}.top img{height:42px}.top nav a:not(.btn){display:none}.top .btn{min-height:44px;padding:10px 20px;font-size:15px}
.hero{grid-template-columns:1fr;gap:32px;padding-bottom:48px}h1{font-size:34px}.lead{font-size:18px}.hero-img{aspect-ratio:4/3}
.alert{flex-direction:column;align-items:flex-start;margin-bottom:48px}.cards,.visit .w{grid-template-columns:1fr}.visit .w{gap:32px}section.b{padding-bottom:48px}h2{font-size:27px}
table,tbody,tr,td{display:block;width:100%}thead{display:none}td{padding:0 0 16px;border:0}td:first-child{width:auto;border-top:1px solid #dbd5d1;padding:16px 0 4px}}
"""

e = lambda s: html.escape(s, quote=True)


def read(p):
    with open(p, encoding="utf-8", errors="surrogateescape", newline="") as f:
        return f.read()


def write(p, t, dry):
    if dry:
        return
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", errors="surrogateescape", newline="") as f:
        f.write(t)


def head_extras(root):
    """Google tag lines copied from the homepage so the new pages are tracked the same way."""
    try:
        t = read(os.path.join(root, "index.html"))
    except OSError:
        return ""
    out = re.findall(r'<script\b[^>]*src\s*=\s*["\']https://www\.googletagmanager\.com/[^"\']+["\'][^>]*>\s*</script>', t, re.I)
    for m in re.finditer(r'<script(?![^>]*\bsrc\b)[^>]*>(?:(?!</script>).)*?(?:gtag\(\s*[\'"]config|googletagmanager\.com/gtm\.js)(?:(?!</script>).)*</script>', t, re.I | re.S):
        out.append(m.group(0))
    return "\n".join(dict.fromkeys(out))


def section(s):
    k = s["t"]
    h = "<h2>%s</h2>" % e(s["h"]) if s.get("h") else ""
    if k == "cards":
        b = ""
        for t, p, u in s["items"]:
            inner = "<h3>%s</h3><p>%s</p>" % (e(t), e(p))
            b += '<a class="card" href="%s">%s</a>' % (u, inner) if u else '<div class="card">%s</div>' % inner
        b = '<div class="cards">%s</div>' % b
    elif k == "steps":
        b = '<ol class="steps">%s</ol>' % "".join("<li><h3>%s</h3><p>%s</p></li>" % (e(t), e(p)) for t, p in s["items"])
    elif k == "table":
        rows = "".join("<tr><td>%s</td><td><ul>%s</ul></td></tr>" % (e(n), "".join("<li>%s</li>" % e(x) for x in xs)) for n, xs in s["items"])
        b = "<table><thead><tr><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody></table>" % (e(s["head"][0]), e(s["head"][1]), rows)
        if s.get("note"):
            b += '<p class="note">%s</p>' % e(s["note"])
    elif k == "text":
        b = '<div class="text">%s</div>' % "".join("<p>%s</p>" % e(p) for p in s["paras"])
    elif k == "faq":
        b = "".join("<details><summary>%s</summary><p>%s</p></details>" % (e(q), e(a)) for q, a in s["items"])
    elif k == "callout":
        return '<section class="b"><div class="callout">%s<p>%s</p></div></section>' % (h, e(s["p"]))
    elif k == "links":
        b = '<div class="links">%s</div>' % "".join('<a href="%s">%s</a>' % (u, e(t)) for t, u in s["items"])
    return '<section class="b">%s%s</section>' % (h, b)


def schema(p):
    url = SITE + p["path"]
    crumbs = [("Home", SITE + "/"), ("Angeles Clark", SITE + HUB)]
    if p["path"] != HUB:
        crumbs.append((p["crumb"], url))
    clinic = {
        "@type": "MedicalClinic", "@id": SITE + HUB + "#clinic", "name": "HIRAYA Lifestyle Clinic - Angeles Clark",
        "url": SITE + HUB, "telephone": TEL, "email": EMAIL, "image": SITE + "/img/hero-clinic-consult.jpg",
        "address": {"@type": "PostalAddress",
                    "streetAddress": "Romer Pawnshop Bldg. 2nd floor, Unit 2FA, Villa Angela, Sto. Rosario",
                    "addressLocality": "Angeles City", "addressRegion": "Pampanga", "addressCountry": "PH"},
        "hasMap": MAPS,
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], "opens": "09:00", "closes": "18:00"}],
        "parentOrganization": {"@type": "Organization", "name": "HIRAYA Lifestyle Clinic, Inc.", "url": SITE + "/"}}
    g = [clinic, {"@type": "MedicalWebPage", "@id": url + "#page", "url": url, "name": html.unescape(p["title"]),
                  "description": p["desc"], "about": {"@id": clinic["@id"]}},
         {"@type": "BreadcrumbList", "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]}]
    return json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False).replace("</", "<\\/")


def page(p, extras):
    from urllib.parse import quote
    url = SITE + p["path"]
    wa = WA + "?text=" + quote(p["wa"])
    if p["book"]:
        acts = '<a class="btn p" href="%s">Book online</a><a class="btn s" href="%s" target="_blank" rel="noopener">Message on WhatsApp</a>' % (p["book"], e(wa))
        hint = "Choose HIRAYA Angeles Clark if the booking form asks for a clinic, or mention it in your message."
        top = p["book"]
    else:
        acts = '<a class="btn p" href="%s" target="_blank" rel="noopener">Book on WhatsApp</a><a class="btn s" href="tel:%s">Call %s</a>' % (e(wa), TEL, PHONE)
        hint = "Tell us your preferred day and that you'd like the Angeles Clark clinic."
        top = wa
    crumb = '<a href="/">Home</a> &rsaquo; ' + ("Angeles Clark" if p["path"] == HUB else '<a href="%s">Angeles Clark</a> &rsaquo; %s' % (HUB, e(p["crumb"])))
    alert = ""
    if p.get("alert"):
        alert = '<aside class="alert"><div><h2>%s</h2><p>%s</p></div><a class="btn" href="tel:%s">Call %s</a></aside>' % (e(p["alert"][0]), e(p["alert"][1]), TEL, PHONE)
    sib = "".join('<a href="%s">%s</a>' % (q["path"], e(q["nav"])) for q in PAGES if q is not p)
    return """<!DOCTYPE html>
%s
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<link rel="canonical" href="%s">
<meta property="og:type" content="website">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:url" content="%s">
<meta property="og:image" content="%s">
<link rel="icon" type="image/png" href="/brand/Icon%%20-%%20Colored.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
%s
<script type="application/ld+json">%s</script>
<style>%s</style>
</head>
<body>
<header class="top"><div class="w"><a href="/" aria-label="HIRAYA home"><img src="/brand/Primary%%20-%%20Colored.svg" alt="HIRAYA Lifestyle Clinic"></a>
<nav aria-label="Main"><a href="%s">Angeles Clark</a><a href="/#doctors">Doctors</a><a href="/#faq">FAQ</a><a href="tel:%s">%s</a><a class="btn p" href="%s">Book</a></nav></div></header>
<main>
<div class="w">
<nav class="crumb" aria-label="Breadcrumb">%s</nav>
<div class="hero"><div><p class="eye">%s</p><h1>%s</h1><p class="lead">%s</p><div class="acts">%s</div><p class="hint">%s</p></div>
<div class="hero-img"><img src="%s" alt="%s" fetchpriority="high"></div></div>
%s
%s
</div>
<section class="visit" id="visit"><div class="w"><div><h2>Visit HIRAYA Angeles Clark</h2>
<address><strong>Romer Pawnshop Bldg. 2nd floor, Unit 2FA</strong><br>Villa Angela, Sto. Rosario<br>Angeles City, Pampanga<br>(across Cafe Noelle and in front of Villa Angela Tricycle Terminal)</address>
<p><strong>Hours:</strong> Mon\u2013Sat, 9 AM \u2013 6 PM. Closed Sunday.</p>
<p><strong>Phone:</strong> <a href="tel:%s">%s</a></p>
<p><strong>Email:</strong> <a href="mailto:%s">%s</a></p>
<div class="acts"><a class="btn p" href="%s" target="_blank" rel="noopener">Get directions</a></div></div>
<a class="map" href="%s" target="_blank" rel="noopener"><img src="/img/map-angeles-clark.jpg" alt="Map to HIRAYA Angeles Clark" loading="lazy"><span>Open in Maps</span><small>Map data \u00a9 Google</small></a></div></section>
<div class="w sib"><h2>More at Angeles Clark</h2><div class="links">%s</div></div>
</main>
<footer><div class="w"><img src="/brand/Primary%%20-%%20Reverse.svg" alt="HIRAYA"><nav aria-label="Footer"><a href="/">Home</a><a href="%s">Angeles Clark</a><a href="/#about">About</a><a href="/#doctors">Doctors</a><a href="/#faq">FAQ</a><a href="/#contact">Contact</a></nav>
<span>\u00a9 2026 HIRAYA Lifestyle Clinic, Inc.</span></div></footer>
</body>
</html>
""" % (MARK, e(p["title"]), e(p["desc"]), url, e(p["title"]), e(p["desc"]), url, SITE + p["img"], extras, schema(p), CSS,
       HUB, TEL, PHONE, e(top), crumb, e(p["eyebrow"]), e(p["h1"]), e(p["lead"]), acts, e(hint), p["img"], e(p["alt"]), alert,
       "\n".join(section(s) for s in p["sections"]), TEL, PHONE, EMAIL, EMAIL, e(MAPS), e(MAPS), sib, HUB)


def do_pages(root, dry, remove, log):
    extras = head_extras(root)
    for p in PAGES:
        f = os.path.join(root, p["path"].strip("/"), "index.html")
        rel = p["path"]
        mine = os.path.isfile(f) and "hiraya-angeles page" in read(f)
        if remove:
            if mine:
                if not dry:
                    os.remove(f)
                log.append(rel + " removed")
            continue
        if os.path.isfile(f) and not mine:
            log.append(rel + " SKIPPED: a page is already there that this script didn't make")
            continue
        for a in (p["img"], "/img/map-angeles-clark.jpg"):
            if not os.path.isfile(root + a):
                log.append("WARNING %s: image %s not found in the site folder" % (rel, a))
        new = page(p, extras)
        if mine and read(f) == new:
            log.append(rel + " already up to date")
        else:
            write(f, new, dry)
            log.append(rel + " written")
    if remove and not dry:
        for p in sorted(PAGES, key=lambda x: -len(x["path"])):
            try:
                os.rmdir(os.path.join(root, p["path"].strip("/")))
            except OSError:
                pass
    if not remove:
        log.append("Google tag copied from the homepage" if extras else "no Google tag found in index.html to copy")


def do_links(root, dry, remove, log):
    for rel, target in LINK_TARGETS.items():
        f = os.path.join(root, rel)
        if not os.path.isfile(f):
            log.append(rel + " NOT FOUND, no link added")
            continue
        s = read(f)
        new = UNLINK_RE.sub(r"\1", s)
        n = 1
        if not remove:
            new, n = HEAD_RE.subn(lambda m: '%s<a %s href="%s" style="color:inherit;text-underline-offset:4px">%s</a>%s' % (m.group(1), LINK_ATTR, target, m.group(2), m.group(3)), new)
        if not n:
            log.append(rel + " WARNING: Angeles heading not found, no link added")
        elif new != s:
            write(f, new, dry)
            log.append("%s: Angeles link %s" % (rel, "removed" if remove else "-> " + target))
        else:
            log.append(rel + ": no link change needed")


def do_mens(root, dry, remove, log):
    f = os.path.join(root, "services/mens-health.html")
    if not os.path.isfile(f):
        return
    s = read(f)
    t, d = (MENS_OLD_TITLE, MENS_OLD_DESC) if remove else (MENS_TITLE, MENS_DESC)
    new, a = re.subn(r"<title>.*?</title>", lambda m: "<title>%s</title>" % t, s, count=1, flags=re.S)
    new, b = re.subn(r'<meta\s+name="description"[^>]*>', lambda m: '<meta name="description" content="%s" />' % d, new, count=1)
    if new != s:
        write(f, new, dry)
    log.append("services/mens-health.html: title %s, description %s" % ("ok" if a else "NOT FOUND", "ok" if b else "NOT FOUND"))


def do_studio_sitemap(root, dry, remove, log):
    """The Content Studio rebuilds sitemap.xml from its own list, so keep the pages in that list too."""
    f = os.path.join(os.path.dirname(root), "hiraya-cms", "sitemap.json")
    if not os.path.isfile(f):
        return
    lst = json.loads(read(f))
    mine = [p["path"].strip("/") + "/index.html" for p in PAGES]
    new = [x for x in lst if x not in mine]
    if not remove:
        new += mine + [x.strip("/") + "/index.html" for x in EXTRA_SITEMAP
                       if x.strip("/") + "/index.html" not in new and os.path.isfile(os.path.join(root, x.strip("/"), "index.html"))]
    if new != lst:
        write(f, json.dumps(new, indent=4, ensure_ascii=False), dry)
    log.append("Studio sitemap list: %d pages (was %d)" % (len(new), len(lst)))


def do_sitemap(root, dry, remove, log):
    f = os.path.join(root, "sitemap.xml")
    if not os.path.isfile(f):
        log.append("sitemap.xml NOT FOUND")
        return
    s = read(f)
    new = s
    if remove:
        for p in PAGES:
            new = re.sub(r"\s*<url>\s*<loc>%s</loc>(?:(?!</url>)[\s\S])*</url>" % re.escape(SITE + p["path"]), "", new)
    else:
        add = [p["path"] for p in PAGES] + [x for x in EXTRA_SITEMAP if os.path.isfile(os.path.join(root, x.strip("/"), "index.html"))]
        for x in add:
            if "<loc>%s</loc>" % (SITE + x) not in new:
                new = new.replace("</urlset>", "  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n</urlset>" % (SITE + x, time.strftime("%Y-%m-%d")))
    if new != s:
        write(f, new, dry)
    log.append("sitemap.xml: %d URLs (was %d)" % (new.count("<loc>"), s.count("<loc>")))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--remove", action="store_true")
    a = ap.parse_args()
    root = os.path.abspath(os.path.expanduser(a.root))
    if not os.path.isfile(os.path.join(root, "index.html")):
        sys.exit("No index.html in " + root)
    log = []
    for fn in (do_pages, do_links, do_mens, do_studio_sitemap, do_sitemap):
        fn(root, a.dry_run, a.remove, log)
    print(("DRY RUN, nothing written\n" if a.dry_run else "") + "\n".join("- " + x for x in log))


if __name__ == "__main__":
    main()
