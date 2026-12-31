#!/usr/bin/env python3
"""
Ingenieria website, SEO build step.

Run from anywhere:   python3 tools/build.py
Re-running is safe (idempotent). It rewrites the .html files in place, then
regenerates gallery.html, sitemap.xml, robots.txt and _redirects, and finally
checks every internal link, image and #anchor. It exits non-zero on a broken link.

What it does to every page:
  * bakes the shared header + footer into the HTML (crawlers see every nav link)
  * sets one consistent <head> block: title, description, canonical, robots,
    Open Graph + Twitter tags, all on SITE_URL
  * normalises internal links to one URL per page ("/" for home, "page.html")
  * adds width/height/decoding/loading to every <img>, eager + high priority
    for the first (hero) image
  * adds a BreadcrumbList where a page has none

Edit PAGES for titles/descriptions, GALLERY for gallery photos, COVERAGE for
news, video and client-post coverage. Change SITE_URL once the custom domain is live.
"""
import glob
import hashlib
import html
import html.parser
import json
import os
import re
import struct
import subprocess
import sys
from datetime import date

# The site's public address. Used ONLY where search engines and social networks need a full
# URL: canonical tags, og:/twitter: tags, structured data, sitemap.xml, robots.txt and llms.txt.
# Links between pages are always root-relative ("/about/"), so the site works on any host.
# It must be an address that actually loads: arraysingenieria.com, connected in Cloudflare Pages.
SITE_URL = "https://arraysingenieria.com"
# Any of these in existing markup are rewritten to SITE_URL.
KNOWN_HOSTS = re.compile(r"https?://(?:(?:www\.)?arraysingenieria\.(?:com|netlify\.app)|arrays-9mj\.pages\.dev|arraysingenieria\.pages\.dev)")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS_SOURCES = ("components", "main", "calculator", "india-map-data", "quote", "questionnaire")


def _asset_version():
    """Short hash of the CSS, fonts and JS sources: changes whenever they change, so browsers never reuse stale files."""
    h = hashlib.sha1(b"3")  # raise the number to give every file a new address, if a wrong copy is ever stored somewhere
    for rel in ["assets/css/fonts.css", "assets/css/style.css"] + [f"assets/js/{n}.js" for n in JS_SOURCES]:
        with open(os.path.join(ROOT, rel), "rb") as fh:
            h.update(fh.read())
    return h.hexdigest()[:8]


def write_min_assets():
    """style.min.css (fonts + styles) and *.min.js, minified. Pages load only the minified files."""
    try:
        import rcssmin, rjsmin
        cssmin, jsmin = rcssmin.cssmin, rjsmin.jsmin
    except ImportError:  # pip install rcssmin rjsmin for real minification; this fallback only trims comments/space
        cssmin = lambda c: re.sub(r"\s*([{};:,])\s*", r"\1", re.sub(r"/\*.*?\*/", "", c, flags=re.S))
        jsmin = lambda j: j
    css = "".join(open(os.path.join(ROOT, f"assets/css/{n}.css"), encoding="utf8").read() for n in ("fonts", "style"))
    open(os.path.join(ROOT, "assets/css/style.min.css"), "w", encoding="utf8").write(cssmin(css))
    for n in JS_SOURCES:
        src = open(os.path.join(ROOT, f"assets/js/{n}.js"), encoding="utf8").read()
        open(os.path.join(ROOT, f"assets/js/{n}.min.js"), "w", encoding="utf8").write(jsmin(src))


ASSET_VERSION = _asset_version()
BRAND = "Arrays Ingenieria"
LEGAL = "Arrays Ingenieria Pvt. Ltd."
TODAY = date.today().isoformat()

# ---------------------------------------------------------------- pages ----
# path: URL path; title <= 60 chars; desc <= ~158 chars; crumb: breadcrumb name.
PAGES = {
    "index.html": dict(path="/", crumb="Home",
        title="Arrays Ingenieria | Ex-Army Solar EPC Company in India",
        desc="Our entire team is ex-army. ISO-certified solar EPC, installation & commissioning and civil works across India, for Tata Power, Jay Shree Tea and more."),
    "about.html": dict(path="/about.html", crumb="About",
        title="About Arrays Ingenieria | Ex-Army Solar EPC Team, India",
        desc="Founded in 2018 by Lt. Gen. A.R. Prasad (Retd) and run by an all ex-army team, Arrays Ingenieria is an ISO 9001, 14001 and 45001 solar EPC company."),
    "projects.html": dict(path="/projects.html", crumb="Projects",
        title="Solar Projects Across India | Arrays Ingenieria Portfolio",
        desc="Solar EPC projects by Arrays Ingenieria: 300 MW SECI piling, 14.36 MW YIAPL, 10 MW DCM Hisar, Assam tea-estate solar plants and industrial rooftops."),
    "gallery.html": dict(path="/gallery.html", crumb="Gallery",
        title="Photo & Video Gallery | Arrays Ingenieria Solar Projects",
        desc="Photos and videos of Arrays Ingenieria solar power plants, inaugurations, awards, certifications and news coverage from Assam to Karnataka."),
    "recognition.html": dict(path="/recognition.html", crumb="News & Media",
        title="Arrays Ingenieria in the News | CM Inauguration, TV & Press",
        desc="Koomber solar plant inaugurated by Assam CM Dr Himanta Biswa Sarma; coverage on CMO Assam, The Sentinel, NE Reports, Prerna Bharati and Dainik Bhaskar."),
    "achievements.html": dict(path="/achievements.html", crumb="Achievements",
        title="Awards, Client Certificates & ISO | Arrays Ingenieria",
        desc="Client appreciation from Jay Shree Tea, Super Smelters & Bharat Petroleum, ISO 9001, 14001 & 45001 certification and other recognition we have earned."),
    "industries.html": dict(path="/industries.html", crumb="Industries",
        title="Solar for Every Industry in India | Arrays Ingenieria",
        desc="Solar for 30 industries in India, from steel, textile and food plants to hospitals, schools and mines: plant size, site checks, costs and current rules."),
    "insights.html": dict(path="/insights.html", crumb="Insights",
        title="Solar Insights India 2027 | Arrays Ingenieria Guides",
        desc="Solar in India, January 2027: new PM Surya Ghar deadlines, ALMM List-II, GST at 5%, CAPEX vs OPEX, net metering, open access and 180 GW installed."),
    "services.html": dict(path="/services.html", crumb="Services",
        title="Solar EPC Services Across India | Arrays Ingenieria",
        desc="Eight solar services from one ex-army team: CAPEX EPC, turnkey EPC, installation & commissioning, ground-mount, rooftop, piling, civil works and O&M."),
    "service-ground-mount.html": dict(path="/service-ground-mount.html", crumb="Ground-Mount Solar",
        title="Ground-Mount Solar Power Plants | Arrays Ingenieria",
        desc="Utility and industrial ground-mount solar plants designed, built and commissioned across India by Arrays Ingenieria, from piling to grid connection."),
    "service-rooftop.html": dict(path="/service-rooftop.html", crumb="Rooftop Solar",
        title="Rooftop Solar EPC for Industry in India | Arrays Ingenieria",
        desc="On-grid RCC and metal-sheet rooftop solar for factories, institutions and businesses across India, installed and commissioned by Arrays Ingenieria."),
    "service-epc.html": dict(path="/service-epc.html", crumb="EPC Turnkey",
        title="Turnkey Solar EPC Contractor in India | Arrays Ingenieria",
        desc="Turnkey solar EPC from Arrays Ingenieria: engineering, procurement and construction under single-window responsibility, including Tata Power EPC projects."),
    "service-piling.html": dict(path="/service-piling.html", crumb="Pile Foundations",
        title="Solar Pile Foundation & Piling | Arrays Ingenieria",
        desc="Specialist solar pile-foundation and piling works by Arrays Ingenieria, proven on the 300 MW SECI park at Koppal and 5.5 MW Tata Motors, Jamshedpur."),
    "service-civil.html": dict(path="/service-civil.html", crumb="Civil Works & Fencing",
        title="Solar Civil Works, Fencing & Walls | Arrays Ingenieria",
        desc="Solar civil works by Arrays Ingenieria: pre-cast boundary walls, RCC works and chain-link fencing, including the 14.36 MW YIAPL project in Uttar Pradesh."),
    "service-om.html": dict(path="/service-om.html", crumb="O&M & Support",
        title="Solar O&M and Maintenance Services | Arrays Ingenieria",
        desc="Solar plant operations & maintenance, statutory compliance and lifecycle support from Arrays Ingenieria to keep every plant at peak output."),
    "privacy-policy.html": dict(path="/privacy-policy.html", crumb="Privacy Policy",
        title="Privacy Policy (DPDP, GDPR, CCPA) | Arrays Ingenieria",
        desc="How Arrays Ingenieria Pvt. Ltd. handles the details you send through our contact form: what we collect, why, how long we keep it, and your rights."),
    "terms.html": dict(path="/terms.html", crumb="Terms of Use",
        title="Terms of Use and Legal Notices | Arrays Ingenieria Pvt. Ltd.",
        desc="Terms for using the Arrays Ingenieria website: copyright in our brand and content, permitted use, scraping, liability, governing law and legal notices."),
    "404.html": dict(path=None, crumb=None,
        title="Page Not Found (404) | Arrays Ingenieria Solar EPC India",
        desc="Sorry, this page could not be found. Explore Arrays Ingenieria's solar projects, services, case studies and news, or contact our engineering team."),
}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import (PROJECTS, FAQ, GLOSSARY, CLIENTS, LEADER_QUOTES, NATIONAL_FACTS, POLICY_DATES, SCHEMES, TIMELINE,  # noqa: E402
                     PANCHAMRIT, PANCHAMRIT_URL, KOOMBER_ALBUM, KOILAMARI_ALBUM, KOILAMARI_FILM, BORPATRA_ALBUM, INSIGHTS, TRACK_RECORD, LATEST, CALCULATOR_FAQ)
from articles import ARTICLES, IMG, RETURNS, S as ART_SRC  # noqa: E402  long-form guides, one page each
import industries as IND  # noqa: E402  one page per industry
import states as ST  # noqa: E402  one page per state, and the all-India table
import solar_data as SD  # noqa: E402  installed solar, city yields and the sizing sums
import explore as EX  # noqa: E402  which industry and state pages the other pages lead to
import services as SV  # noqa: E402  the services page: what we do, for whom, and who does what
import questionnaire as QZ  # noqa: E402  the solar questionnaire: papers, planning tables and the figures its script uses
import profile as PROFILE  # noqa: E402  founder & CEO profile page
import industry_extra as IX
import scenes as SCN  # noqa: E402  the animated drawings: one per industry, and the strip above the footer

PAGES.update({
    "capex-solar-epc.html": dict(path="/capex-solar-epc.html", crumb="CAPEX Solar EPC", parent="services",
        title="CAPEX Solar EPC Company in India | Arrays Ingenieria",
        desc="Own your solar plant outright. Arrays Ingenieria designs, supplies, builds and commissions rooftop and ground-mount solar on the CAPEX model."),
    "solar-installation-commissioning.html": dict(path="/solar-installation-commissioning.html", crumb="Installation & Commissioning",
        parent="services", title="Solar Installation & Commissioning (I&C) | Arrays Ingenieria",
        desc="Solar I&C for EPC companies, developers and plant owners: structures, modules, cabling, earthing, testing and commissioning by an all ex-army team."),
    "solar-for-tea-estates.html": dict(path="/solar-for-tea-estates.html", crumb="Solar for Tea Estates", parent="industries",
        title="Solar Power for Tea Estates in Assam | Arrays Ingenieria",
        desc="Solar for tea estates: 20+ plants in Assam for Goodricke, Jay Shree Tea and others, a worked example, garden-land rules, banking and generators."),
    "faq.html": dict(path="/faq.html", crumb="FAQ",
        title="Solar EPC FAQs: CAPEX, I&C & Civil Works | Arrays Ingenieria",
        desc="Answers on CAPEX solar, installation & commissioning, civil works, DG synchronisation, net-metering and working with Arrays Ingenieria."),
    "clients.html": dict(path="/clients.html", crumb="Clients & Partners",
        title="Clients & Partners | Arrays Ingenieria Solar EPC India",
        desc="Arrays Ingenieria's clients and partners: Tata Power, Jay Shree Tea (BK Birla Group), Goodricke, Sustvest, Super Smelters, Tata Motors and more."),
    "solar-glossary.html": dict(path="/solar-glossary.html", crumb="Solar Glossary",
        title="Solar Glossary: EPC, CAPEX, I&C Terms | Arrays Ingenieria",
        desc="Plain-English definitions of solar terms: EPC, I&C, CAPEX vs OPEX, net metering, kWp, ALMM, pile foundations, DG synchronisation and more."),
    "ex-servicemen-led-msme.html": dict(path="/ex-servicemen-led-msme.html", crumb="Our Ex-Army Team",
        title="Ex-Servicemen Solar EPC Company in India | Arrays Ingenieria",
        desc="Our entire team is ex-army. Founded by Lt. Gen. A.R. Prasad (Retd), Arrays Ingenieria builds solar plants with army discipline: Olive Green to Go Green."),
    "solar-schemes-india.html": dict(path="/solar-schemes-india.html", crumb="Solar Schemes in India",
        title="Government Solar Schemes in India 2027 | Arrays Ingenieria",
        desc="Solar schemes in India for 2027: PM Surya Ghar from 4 January, PM-KUSUM dates, ALMM List-II, GST at 5%, depreciation, net metering and RCO."),
    "leadership.html": dict(path="/leadership.html", crumb="Message from the Leadership",
        title="Message from the Leadership | Arrays Ingenieria Solar",
        desc="A message from Lt. Gen. A.R. Prasad (Retd), AVSM, VSM, ADC, Ph.D, Chief Executive Officer of Arrays Ingenieria, and its all ex-army solar team."),
    "how-it-works.html": dict(path="/how-it-works.html", crumb="How It Works",
        title="How It Works: Your Solar Project | Arrays Ingenieria",
        desc="How a solar project with Arrays Ingenieria works: how solar makes power, CAPEX vs I&C, each step from site survey to commissioning, and who owns what."),
    "quality-safety.html": dict(path="/quality-safety.html", crumb="Quality & Safety",
        title="Quality, Safety & Environment (ISO) | Arrays Ingenieria",
        desc="ISO 9001, ISO 14001 and ISO 45001 certified: how Arrays Ingenieria's all ex-army team builds solar plants safely, to quality and with care for the site."),
    "where-we-work.html": dict(path="/where-we-work.html", crumb="Where We Work",
        title="Solar EPC in Every Indian State | Arrays Ingenieria",
        desc="Solar EPC across India: our projects, a page of rules, sunshine and costs for every state, and the power company and regulator of all 36."),
    "free-solar-quote.html": dict(path="/free-solar-quote.html", crumb="Free Solar Quote",
        title="Get a Free Solar Quote | Arrays Ingenieria Solar EPC",
        desc="Free, no-obligation solar quote from Arrays Ingenieria: CAPEX solar EPC, installation & commissioning and civil works. Tell us your bill and we call you."),
    "solar-questionnaire.html": dict(path="/solar-questionnaire.html", crumb="Solar Questionnaire",
        title="Solar Questionnaire: Is Your Site Ready? | Arrays Ingenieria",
        desc="Answer six short steps and see the solar plant your factory, farm or building could take, what limits it, which rules apply and what to fix first."),
    "solar-savings-calculator.html": dict(path="/solar-savings-calculator.html", crumb="Solar Savings Calculator",
        title="Solar Savings Calculator for India | Arrays Ingenieria",
        desc="Free solar savings calculator for India. Enter your monthly bill to see the plant size, yearly savings and payback, and download a PDF report."),
    "contact.html": dict(path="/contact.html", crumb="Contact",
        title="Contact Arrays Ingenieria | Solar EPC, Greater Noida",
        desc="Contact Arrays Ingenieria for solar EPC, installation & commissioning or civil works. Corporate office Greater Noida, branch office Madhubani, Bihar."),
})
PAGES[PROFILE.FILE] = dict(path="/" + PROFILE.FILE, crumb="Lt. Gen. A.R. Prasad (Retd)", parent="about", title=PROFILE.SEO_TITLE,
                           desc=PROFILE.DESC, kind="profile")
for _p in PROJECTS:
    PAGES[_p["file"]] = dict(path="/" + _p["file"], crumb=_p["short"], parent="projects", title=_p["title"], desc=_p["desc"])
for _a in ARTICLES:
    PAGES[_a["file"]] = dict(path="/" + _a["file"], crumb=_a["short"], parent="insights", title=_a["seo_title"], desc=_a["desc"],
                             kind="article", published=_a["date"], modified=_a["updated"], section=_a["tag"])
for _e in IND.INDUSTRIES:
    PAGES[_e["file"]] = dict(path="/" + _e["file"], crumb=_e["short"], parent="industries", title=_e["title"], desc=_e["desc"], kind="industry")


state_page = ST.page


for _e in ST.STATES:
    PAGES[state_page(_e["name"])] = dict(path="/" + state_page(_e["name"]), crumb=_e["name"], parent="where", title=_e["title"], desc=_e["desc"], kind="state")


def write_page(fname, html_text):
    os.makedirs(os.path.dirname(page_path(fname)), exist_ok=True)
    open(page_path(fname), "w", encoding="utf8").write(html_text)


def page_url(fname):
    """Clean, folder-style URL of a page: /about/ (no .html, always a trailing slash)."""
    return "/" if fname == "index.html" else "/" + fname[:-5] + "/"


def page_path(fname):
    """Where a page lives on disk: about.html -> about/index.html, so the server needs no rewrites."""
    if fname in ("index.html", "404.html"):
        return os.path.join(ROOT, fname)
    return os.path.join(ROOT, fname[:-5], "index.html")


for _f, _m in PAGES.items():
    if _m["path"]:
        _m["path"] = page_url(_f)
PARENTS = {"about": ("About", "/about/"), "services": ("Services", "/services/"), "projects": ("Projects", "/projects/"),
           "industries": ("Industries", "/industries/"), "insights": ("Insights", "/insights/"),
           "gallery": ("Photo & Video Gallery", "/gallery/"), "where": ("Where We Work", "/where-we-work/")}
SERVICE_PAGES = [p for p in PAGES if p.startswith("service-")]
for _p in SERVICE_PAGES:
    PAGES[_p].setdefault("parent", "services")

# ------------------------------------------------------------ gallery ----
# (src, categories, caption, alt). Captions are visible text; alt describes the image.
GALLERY_CATS = [
    ("cm", "CM Inauguration, Koomber"),
    ("koilamari", "Koilamari, New Plant"),
    ("borpatra", "Borpatra Inauguration"),
    ("projects", "Solar Projects"),
    ("events", "Inaugurations & Events"),
    ("media", "News & Media"),
    ("leadership", "Leadership & Honours"),
    ("certificates", "Awards & Certifications"),
]
GALLERY = [
    ("assets/photos/arrays-ingenieria-ex-servicemen-led-orangajuli-tea-estate-450kwp-solar-inauguration-ribbon.jpg", "projects events",
     "Orangajuli Tea Estate, Udalguri (Assam): 450 kW ground-mount solar plant inaugurated on Janmashtami 2026",
     "Ribbon-cutting at the 450 kW Orangajuli Tea Estate solar plant in Udalguri, Assam, built by Arrays Ingenieria (still from NE Reports video)"),
    ("assets/photos/arrays-ingenieria-seci-300mw-koppal-karnataka-solar-pile-foundation.jpg", "projects", "SECI 300 MW solar park: pile-foundation works, Koppal, Karnataka",
     "SECI 300 MW solar park pile-foundation works at Koppal, Karnataka by Arrays Ingenieria"),
    ("assets/photos/arrays-ingenieria-yiapl-14-36mw-solar-civil-works-fencing-uttar-pradesh.jpg", "projects", "YIAPL 14.36 MW solar project: supply, civil works & chain-link fencing, Uttar Pradesh",
     "YIAPL 14.36 MW solar power project civil works and fencing in Uttar Pradesh by Arrays Ingenieria"),
    ("assets/photos/arrays-ingenieria-dcm-hisar-10mw-ground-mount-solar-civil-works.jpg", "projects", "DCM Hisar: 10 MW ground-mount solar & civil works, Haryana",
     "DCM Hisar 10 MW ground-mount solar project in Haryana, Arrays Ingenieria solar EPC"),
    ("assets/photos/arrays-ingenieria-tata-motors-jamshedpur-5-5mw-solar-piling.jpg", "projects", "Tata Motors, Jamshedpur: 5.5 MW solar piling & civil works",
     "Tata Motors 5.5 MW solar piling and civil works in Jamshedpur by Arrays Ingenieria"),
    ("assets/photos/arrays-ingenieria-super-smelters-1980kwp-solar-plant-asansol.jpg", "projects", "Super Smelters Ltd., Asansol: 1980.3 kWp solar plant with Tata Power Solar",
     "Super Smelters 1980.3 kWp industrial solar plant in Asansol by Arrays Ingenieria with Tata Power Solar"),
    ("assets/photos/arrays-ingenieria-jayshree-tea-estate-1mw-ground-mount-solar-sonari-assam.jpg", "projects", "Jayshree Tea Estate, Sonari (Assam): 1 MW ground-mount on-grid solar",
     "Jayshree Tea Estate 1 MW ground-mount solar plant in Sonari, Assam by Arrays Ingenieria"),
    ("assets/photos/arrays-ingenieria-towkok-tea-estate-535kwp-ground-mount-solar-assam.jpg", "projects", "Towkok Tea Estate, Assam: 535 kWp ground-mount on-grid solar",
     "Towkok Tea Estate 535 kWp ground-mount solar plant in Assam by Arrays Ingenieria"),
    ("assets/photos/arrays-ingenieria-manjushree-tea-estate-500kwp-ground-mount-solar-assam.jpg", "projects", "Manjushree Tea Estate, Assam: 500 kWp ground-mount on-grid solar",
     "Manjushree Tea Estate 500 kWp ground-mount solar plant in Assam by Arrays Ingenieria"),
    ("assets/photos/arrays-ingenieria-assam-1711kwp-on-grid-rooftop-solar.jpg", "projects", "1711.66 kWp on-grid rooftop solar PV, Assam",
     "1711.66 kWp on-grid rooftop solar PV plant in Assam by Arrays Ingenieria"),
    ("assets/photos/arrays-ingenieria-jay-shree-tea-1035kwp-grid-connected-solar.jpg", "projects", "1035 kWp grid-connected solar power generation system",
     "1035 kWp grid-connected solar power system by Arrays Ingenieria"),
    ("assets/photos/arrays-ingenieria-appl-kakajan-tea-estate-solar-assam.jpg", "projects", "APPL Kakajan Tea Estate, Assam: solar project",
     "APPL Kakajan Tea Estate solar project in Assam by Arrays Ingenieria"),
    ("assets/photos/arrays-ingenieria-tata-motors-pantnagar-solar-carport.jpg", "projects", "Tata Motors, Pantnagar: solar carport / parking shed",
     "Tata Motors Pantnagar solar carport built by Arrays Ingenieria"),
    ("assets/photos/arrays-ingenieria-balaji-action-tesa-sitarganj-rooftop-solar.jpg", "projects", "Balaji Action Tesa, Sitarganj: rooftop solar",
     "Balaji Action Tesa rooftop solar project in Sitarganj by Arrays Ingenieria"),
    ("assets/photos/arrays-ingenieria-tata-steel-noamundi-jharkhand-solar.jpg", "projects", "Tata Steel, Noamundi (Jharkhand): solar project",
     "Tata Steel solar project at Noamundi, Jharkhand by Arrays Ingenieria"),
    ("assets/photos/arrays-ingenieria-ramnagar-uttarakhand-ground-mount-solar.jpg", "projects", "Ramnagar, Uttarakhand: ground-mount solar project",
     "Ramnagar ground-mount solar project in Uttarakhand by Arrays Ingenieria"),
    ("assets/photos/arrays-ingenieria-industrial-rooftop-solar-array.jpg", "projects", "Large industrial rooftop solar array",
     "Large industrial rooftop solar array installed by Arrays Ingenieria"),
    ("assets/photos/arrays-ingenieria-tata-motors-jamshedpur-precast-boundary-wall.jpg", "projects", "Pre-cast boundary wall for Tata Motors, Jamshedpur",
     "Pre-cast boundary wall civil works for Tata Motors, Jamshedpur by Arrays Ingenieria"),
    ("assets/photos/arrays-ingenieria-madhepura-bihar-solar-pile-foundation-fencing.jpg", "projects", "Solar pile foundation & chain-link fencing, Madhepura, Bihar",
     "Solar pile foundation and chain-link fencing in Madhepura, Bihar by Arrays Ingenieria"),
    ("assets/photos/arrays-ingenieria-solar-plant-earthing-electrical-safety-works.jpg", "projects", "Earthing & electrical safety works on a solar plant",
     "Solar plant earthing and electrical safety works by Arrays Ingenieria"),
    ("assets/press/arrays-ingenieria-super-smelters-1980kwp-solar-inauguration-tata-power-solar.jpg", "events", "1980.3 kWp solar plant inauguration with Tata Power Solar",
     "Inauguration of the 1980.3 kWp solar plant built by Arrays Ingenieria with Tata Power Solar"),
    ("assets/photos/arrays-ingenieria-solar-power-plant-inauguration-ceremony.jpg", "events", "Solar power plant inauguration ceremony",
     "Solar power plant inauguration ceremony, Arrays Ingenieria"),
    ("assets/press/arrays-ingenieria-solar-plant-commissioning-ceremony.jpg", "events", "Switching on clean power: solar plant commissioning",
     "Solar power plant commissioning ceremony, Arrays Ingenieria"),
    ("assets/press/arrays-ingenieria-solar-project-ground-breaking-ceremony.jpg", "events", "Ground-breaking ceremony for a solar project",
     "Ground-breaking ceremony for an Arrays Ingenieria solar project"),
    ("assets/news/arrays-ingenieria-koomber-595kwp-solar-cm-inauguration-prerna-bharati.jpg", "media cm",
     "Prerna Bharati, 2 Oct 2026: Arrays Ingenieria welcomes the Chief Minister at the Koomber solar plant inauguration",
     "Prerna Bharati Hindi newspaper report on the 595 kWp Koomber Tea Garden solar plant inauguration with Arrays Ingenieria"),
    ("assets/news/arrays-ingenieria-koomber-595kwp-solar-cm-inauguration-azad-sipahi.jpg", "media cm",
     "Azad Sipahi, Ranchi, 3 Oct 2026: solar power plant inaugurated at Assam's Koomber tea garden",
     "Azad Sipahi Hindi newspaper report on the Koomber Tea Garden solar plant inauguration with Arrays Ingenieria"),
    ("assets/news/prerna-bharati-orangajuli-450kw-solar-ingenieria.jpg", "media",
     "Prerna Bharati, 5 Sep 2026: veteran-led Arrays Ingenieria commissions 450 kW solar plant at Orangajuli Tea Estate, Assam",
     "Prerna Bharati Hindi newspaper report on the 450 kW solar plant built by Arrays Ingenieria at Orangajuli Tea Estate, Udalguri, Assam"),
    ("assets/news/barpatra-tea-estate-230kw-solar-ingenieria.jpg", "media",
     "25 Sep 2026: 230 kW on-grid solar plant starts at Barpatra Tea Estate (Goodricke Group), Sonari, Assam",
     "Hindi newspaper report on the 230 kW solar plant built by Arrays Ingenieria at Barpatra Tea Estate, Sonari, Assam"),
    ("assets/news/arrays-ingenieria-borpatra-tea-estate-230kwp-solar-newspaper-print.jpg", "media",
     "Print edition: Barpatra Tea Estate 230 kW solar plant, Dibrugarh/Sonari, 25 Sep 2026",
     "Printed Hindi newspaper page on the Barpatra Tea Estate 230 kW solar plant by Arrays Ingenieria"),
    ("assets/news/arrays-ingenieria-tcpl-vaishali-319kwp-rooftop-solar-dainik-bhaskar.jpg", "media", "Dainik Bhaskar: 319 kWp rooftop solar at TCPL Greenery Agro (Tata Consumer), Vaishali",
     "Dainik Bhaskar report on the 319 kWp rooftop solar plant by Arrays Ingenieria in Vaishali, Bihar"),
    ("assets/news/arrays-ingenieria-super-smelters-1980kwp-rooftop-inauguration-hindi-daily.jpg", "media", "1980.3 kWp solar plant inaugurated at Super Smelters with Tata Power Solar",
     "Newspaper report on the 1980.3 kWp Super Smelters solar plant inauguration, Arrays Ingenieria"),
    ("assets/news/arrays-ingenieria-super-smelters-jamuria-rooftop-solar-newspaper.jpg", "media", "Jamuria: 1980.3 kWp rooftop solar plant inaugurated at Super Smelters",
     "Newspaper report on the Super Smelters rooftop solar plant in Jamuria by Arrays Ingenieria"),
    ("assets/press/arrays-ingenieria-lt-gen-ar-prasad-india-today-analysis.jpg", "media", "India Today: expert analysis on the India–China faceoff",
     "Lt. Gen. A.R. Prasad (Retd), founder of Arrays Ingenieria, on India Today"),
    ("assets/press/arrays-ingenieria-lt-gen-ar-prasad-india-tv-analysis.jpg", "media", "India TV: border & defence coverage",
     "Lt. Gen. A.R. Prasad (Retd) of Arrays Ingenieria on India TV"),
    ("assets/press/arrays-ingenieria-ceo-lt-gen-ar-prasad-with-defence-minister-rajnath-singh.jpg", "leadership", "With Defence Minister Shri Rajnath Singh",
     "Lt. Gen. A.R. Prasad (Retd) of Arrays Ingenieria with Defence Minister Shri Rajnath Singh"),
    ("assets/press/arrays-ingenieria-founder-lt-gen-ar-prasad-defcom-india-keynote.jpg", "leadership", "Keynote at DEFCOM India",
     "Lt. Gen. A.R. Prasad (Retd) of Arrays Ingenieria delivering the keynote at DEFCOM India"),
    ("assets/press/arrays-ingenieria-ceo-lt-gen-ar-prasad-meeting-national-leadership.jpg", "leadership", "Lt. Gen. A.R. Prasad (Retd) at an official meeting",
     "Lt. Gen. A.R. Prasad (Retd), founder and CEO of Arrays Ingenieria, at an official meeting"),
    ("assets/certs/arrays-ingenieria-iso-9001-certificate.jpg", "certificates", "ISO 9001:2015 Quality Management System",
     "ISO 9001:2015 quality management certificate of Arrays Ingenieria Pvt. Ltd."),
    ("assets/certs/arrays-ingenieria-iso-14001-certificate.jpg", "certificates", "ISO 14001:2015 Environmental Management System",
     "ISO 14001:2015 environmental management certificate of Arrays Ingenieria Pvt. Ltd."),
    ("assets/certs/arrays-ingenieria-iso-45001-certificate.jpg", "certificates", "ISO 45001:2018 Occupational Health & Safety",
     "ISO 45001:2018 occupational health and safety certificate of Arrays Ingenieria Pvt. Ltd."),
    ("assets/certs/arrays-ingenieria-india-5000-msme-award.jpg", "certificates", "India 5000 Best MSME Awards: nomination for quality excellence (2024)",
     "India 5000 Best MSME Award for Quality Excellence nomination, Arrays Ingenieria Pvt. Ltd."),
    ("assets/certs/goodricke-appreciation-koomber-595kwp-arrays-ingenieria-signed.jpg", "certificates cm",
     "Goodricke: Certificate of Appreciation, installation & commissioning of 595 kWp at Koomber Tea Garden",
     "Goodricke certificate of appreciation to Arrays Ingenieria for the 595 kWp Koomber Tea Garden solar plant"),
    ("assets/harmutty/arrays-ingenieria-ex-servicemen-led-harmutty-tea-estate-400kwp-solar-ground-mount-array-inauguration-banner.jpg", "projects events",
     "Harmutty Tea Estate, North Lakhimpur: 400 kWp ground-mounted on-grid solar plant, inaugurated 7 Oct 2026",
     "The 400 kWp ground-mounted solar array at Harmutty Tea Estate, North Lakhimpur, Assam, installed and commissioned by Arrays Ingenieria"),
    ("assets/harmutty/arrays-ingenieria-ex-servicemen-led-harmutty-tea-estate-400kwp-solar-inauguration-banner.jpg", "events",
     "Harmutty Tea Estate, North Lakhimpur: inauguration banner of the 400 kWp solar plant, 7 October 2026",
     "Inauguration banner of the 400 kWp ground-mounted on-grid solar plant at Harmutty Tea Estate, Laluk, North Lakhimpur, Assam, 7 October 2026: Tata Power Solar, Goodricke, Sustvest and Arrays Ingenieria"),
    ("assets/harmutty/arrays-ingenieria-ex-servicemen-led-harmutty-tea-estate-400kwp-solar-acdb-inauguration-ribbon.jpg", "events",
     "Harmutty Tea Estate: the plant's AC distribution board ready for the inauguration, 7 Oct 2026",
     "AC distribution board of the 400 kWp Harmutty Tea Estate solar plant decorated for the inauguration"),
    ("assets/harmutty/arrays-ingenieria-ex-servicemen-led-harmutty-tea-estate-400kwp-solar-certificate-of-appreciation-handover.jpg", "events certificates",
     "Harmutty Tea Estate: Goodricke's certificate of appreciation handed to Arrays Ingenieria",
     "Goodricke's certificate of appreciation for the 400 kWp Harmutty solar plant handed to Arrays Ingenieria"),
    ("assets/certs/goodricke-appreciation-harmutty-400kwp-arrays-ingenieria.jpg", "certificates",
     "Goodricke: Certificate of Appreciation, installation & commissioning of 400 kWp at Harmutty Tea Estate",
     "Goodricke certificate of appreciation to Arrays Ingenieria for the 400 kWp Harmutty Tea Estate solar plant, North Lakhimpur, Assam"),
    ("assets/certs/goodricke-appreciation-borpatra-230kwp-arrays-ingenieria-signed.jpg", "certificates",
     "Goodricke: Certificate of Appreciation, installation & commissioning of 230 kWp at Borpatra Tea Garden",
     "Goodricke certificate of appreciation to Arrays Ingenieria for the 230 kWp Borpatra Tea Garden solar plant"),
    ("assets/certs/arrays-ingenieria-jay-shree-tea-towkok-535kwp-certificate-of-appreciation-signed.jpg", "certificates", "Jay Shree Tea (BK Birla Group): appreciation for 535 kWp Towkok solar",
     "Jay Shree Tea certificate of appreciation to Arrays Ingenieria for the 535 kWp Towkok solar plant"),
    ("assets/certs/arrays-ingenieria-jay-shree-tea-500kwp-certificate-of-appreciation-signed.jpg", "certificates", "Jay Shree Tea: appreciation for 500 kWp ground-mount solar",
     "Jay Shree Tea certificate of appreciation to Arrays Ingenieria for a 500 kWp solar plant"),
    ("assets/certs/arrays-ingenieria-jay-shree-tea-dewan-735kwp-certificate-of-appreciation.jpg", "certificates", "Jay Shree Tea: appreciation for 735 kWp, Dewan Tea Estate",
     "Jay Shree Tea certificate of appreciation to Arrays Ingenieria for the 735 kWp Dewan Tea Estate solar plant"),
    ("assets/certs/arrays-ingenieria-jay-shree-tea-burtoll-620kwp-certificate-of-appreciation.jpg", "certificates", "Jay Shree Tea: appreciation for 620 kWp, Burtoll Tea Estate",
     "Jay Shree Tea certificate of appreciation to Arrays Ingenieria for the 620 kWp Burtoll Tea Estate solar plant"),
    ("assets/certs/arrays-ingenieria-jay-shree-tea-labac-585kwp-certificate-of-appreciation.jpg", "certificates", "Jay Shree Tea: appreciation for 585 kWp, Labac Tea Estate",
     "Jay Shree Tea certificate of appreciation to Arrays Ingenieria for the 585 kWp Labac Tea Estate solar plant"),
    ("assets/certs/arrays-ingenieria-super-smelters-certificate-of-appreciation-signed.jpg", "certificates", "Super Smelters Ltd.: letter of appreciation, 1980.3 kWp solar",
     "Super Smelters Ltd. letter of appreciation to Arrays Ingenieria for the 1980.3 kWp solar plant"),
    ("assets/certs/arrays-ingenieria-bharat-petroleum-certificate-of-appreciation.jpg", "certificates", "Bharat Petroleum: appreciation for RCC rooftop on-grid solar",
     "Bharat Petroleum certificate of appreciation to Arrays Ingenieria for rooftop solar"),
]

# ----------------------------------------------------------- coverage ----
# Every place Arrays Ingenieria has been reported on. One list drives the
# News & Media page, the home-page "In the News" section, the "featured in"
# strips, the gallery videos and the structured data. Quotes are verbatim from
# the source; keep them that way. kind: tv | online | print | client.
# date: ISO (YYYY-MM-DD or YYYY-MM) or None when the source shows no date.
COVERAGE = [
    dict(id="prerana-bharati-koomber-video", kind="tv", outlet="Prerana Bharati Digital (PBNN)", place="Silchar, Assam",
         platform="YouTube", date="2026-10-01", youtube="XYA1zfqmqlU",
         headline="595 kW solar plant inaugurated at Koomber tea garden",
         original="कूम्बर चाय बागान में 595 किलो वाट सौर संयंत्र का उद्घाटन",
         summary="Prerana Bharati's news video on the Chief Minister of Assam inaugurating the 595 kWp ground-mounted, on-grid "
                 "solar plant at Koomber Tea Garden, installed by Arrays Ingenieria under the 3.11 MW Goodricke Tea Estates Solar "
                 "Programme.",
         url="https://www.youtube.com/watch?v=XYA1zfqmqlU",
         also=[("Facebook", "https://www.facebook.com/story.php?story_fbid=1502310741932902&id=100064619714592", "Video on Facebook"),
               ("YouTube", "https://www.youtube.com/@preranabhartidigital", "Prerana Bharati on YouTube")],
         img="assets/news/arrays-ingenieria-koomber-595kwp-solar-cm-inauguration-prerana-bharati-video.jpg",
         alt="Prerana Bharati news video: 595 kWp Koomber Tea Garden solar plant, built by Arrays Ingenieria, inaugurated by the Chief Minister of Assam"),
    dict(id="ne-reports-orangajuli", kind="tv", outlet="NE Reports", place="Dibrugarh, Assam", platform="Facebook",
         date="2026-09",
         headline="Janmashtami launch: 450 kW solar plant at Orangajuli Tea Estate, Udalguri",
         summary="NE Reports filmed the ribbon-cutting at the 450 kW ground-mount solar plant Arrays Ingenieria built for "
                 "Goodricke Group's Orangajuli Tea Estate, commissioned on Janmashtami.",
         url="https://www.facebook.com/reel/1678209397245830/",
         img="assets/photos/arrays-ingenieria-ex-servicemen-led-orangajuli-tea-estate-450kwp-solar-inauguration-ribbon.jpg",
         alt="Ribbon-cutting at the 450 kW Orangajuli Tea Estate solar plant built by Arrays Ingenieria (still from the NE Reports video)"),
    dict(id="sonari-live", kind="tv", outlet="Sonari Live", place="Sonari, Assam", platform="Facebook", date=None,
         headline="Exclusive: 230 kW solar project launched at Borpatra tea garden",
         summary="Sonari Live's exclusive report on the launch of the 230 kW solar plant Arrays Ingenieria built at "
                 "Goodricke's Borpatra Tea Garden: \"বৰপাত্ৰা চাহ বাগিচাত ২৩০ কিলোৱাট সৌৰ শক্তি প্ৰকল্পৰ শুভাৰম্ভ\".",
         url="https://www.facebook.com/100089972142580/videos/1069048716104190/",
         img="assets/news/arrays-ingenieria-borpatra-230kwp-solar-sonari-live-report.jpg",
         alt="Sonari Live exclusive report on the 230 kW Borpatra solar plant built by Arrays Ingenieria"),
    dict(id="news-axom", kind="tv", outlet="News Axom", place="Nagaon, Assam", platform="Facebook", date=None,
         headline="A new era of solar power at Borpatra tea garden: 230 kW project launched",
         summary="News Axom TV on the 230 kW plant at Borpatra: \"Important step towards decarbonization, 230 kw solar project "
                 "at Barpatra.\"",
         url="https://www.facebook.com/61564147994036/videos/122210117936471599/",
         img="assets/news/arrays-ingenieria-borpatra-230kwp-solar-news-axom-report.jpg",
         alt="News Axom TV report on the 230 kW Borpatra solar plant built by Arrays Ingenieria"),
    dict(id="news-axom-koomber", kind="tv", outlet="News Axom", place="Nagaon, Assam", platform="Facebook", date="2026-10",
         headline="Video report: the Koomber Tea Estate solar plant inauguration",
         summary="News Axom's video report from the inauguration of the 595 kWp solar plant at Koomber Tea Estate, which Arrays "
                 "Ingenieria installed, opened by the Chief Minister of Assam.",
         url="https://www.facebook.com/61564147994036/videos/122210688668471599/",
         img="assets/koomber/arrays-ingenieria-ex-servicemen-led-koomber-tea-estate-595kwp-solar-cm-cuts-ribbon-595kwp-solar-plant.jpg",
         alt="The Chief Minister of Assam cuts the ribbon at the Koomber solar plant built by Arrays Ingenieria, covered by News Axom"),
    dict(id="sentinel-jayshree", kind="online", outlet="The Sentinel", place="Assam", platform="sentinelassam.com",
         date="2025-05-22",
         headline="Assam: AIPL commissions 1 MW solar power plant at Jayshree Tea Estate",
         summary="Assam's English daily reports that Arrays Ingenieria installed 1 MW of solar at Jayshree Tea Estates in "
                 "Sonari under Tata Power's EPC contract: 535 kWp at Towkok and 500 kWp at Manjushree, the first renewable "
                 "project in the 80-year history of Jayshree Tea & Industries (BK Birla Group).",
         quote="Arrays Ingenieria is a unique MSME founded by ex-servicemen, symbolizing a disciplined, mission-driven "
               "transition from OG (Olive Green-the military uniform) to GG (Go Green-renewable energy).",
         url="https://www.sentinelassam.com/north-east-india-news/assam-news/assam-aipl-commissions-1-mw-solar-power-plant-at-jayshree-tea-estate",
         img="assets/photos/arrays-ingenieria-jayshree-tea-estate-1mw-ground-mount-solar-sonari-assam.jpg",
         alt="Jayshree Tea Estate 1 MW solar plant in Sonari, Assam, reported by The Sentinel"),
    dict(id="sentinel-koomber", kind="online", outlet="The Sentinel", place="Guwahati, Assam", platform="sentinelassam.com",
         date="2026-10-01",
         headline="Assam: Himanta Biswa Sarma Inaugurates 595 kWp Solar Plant at Koomber Tea Estate",
         summary="Reports the Chief Minister's inauguration of the 595 kWp ground-mounted, on-grid plant at Koomber Tea Estate, "
                 "Cachar, part of the 3.11 MW Goodricke Tea Estates Solar Programme for which Arrays Ingenieria is the "
                 "installation partner.",
         quote="It also aligns with the government's efforts to promote its Green Assam mission and increase the adoption of "
               "sustainable energy solutions.",
         url="https://www.sentinelassam.com/breakingnews/assam-himanta-biswa-sarma-inaugurates-595-kwp-solar-plant-at-koomber-tea-estate",
         social_text="Assam Chief Minister Dr Himanta Biswa Sarma on Thursday inaugurated a 595 kWp ground-mounted on-grid solar "
                     "power plant at Koomber Tea Estate in Cachar district, marking another step towards promoting clean energy in "
                     "the state's tea industry.",
         also=[("Instagram", "https://www.instagram.com/p/Dd89-ViDQcG/"),
               ("Facebook", "https://www.facebook.com/100066523279937/posts/pfbid05Ug3kevPqUdUBp7ZyFbD8Eix3hYRzu78MVR8yNixHt17o5B3cShMNFXW1o4Mw1Y8l/")],
         img="assets/koomber/arrays-ingenieria-ex-servicemen-led-koomber-tea-estate-595kwp-solar-cm-inaugurates-595kwp-solar-plant-ribbon-cutting.jpg",
         alt="Chief Minister Dr Himanta Biswa Sarma inaugurates the 595 kWp Koomber solar plant, reported by The Sentinel"),
    dict(id="prerna-bharati-koomber", kind="print", outlet="Prerna Bharati", place="Silchar, Assam", lang="hi",
         date="2026-10-02",
         headline="Arrays Ingenieria welcomes Chief Minister Dr Himanta Biswa Sarma at the Koomber tea garden solar plant inauguration",
         original="ऐरेज़ इंजीनिरिया ने कूम्बर चाय बागान सौर संयंत्र उद्घाटन पर माननीय मुख्यमंत्री डॉ. हिमंत विश्वशर्मा का किया स्वागत",
         summary="In print and online: on behalf of CEO Lt. Gen. A.R. Prasad (Retd), Shri Ranveer Singh welcomed the Chief Minister "
                 "with a traditional Assamese gamosa at the 595 kWp plant, which Arrays Ingenieria installed with a team including "
                 "ex-servicemen Shri Birendra and Shri Dinesh. The paper notes the company's motto, \"From Olive Green to Go Green\".",
         url="https://www.preranabharati.com/%E0%A4%90%E0%A4%B0%E0%A5%87%E0%A4%9C%E0%A4%BC-%E0%A4%87%E0%A4%82%E0%A4%9C%E0%A5%80%E0%A4%A8%E0%A4%BF%E0%A4%B0%E0%A4%BF%E0%A4%AF%E0%A4%BE-%E0%A4%A8%E0%A5%87-%E0%A4%95%E0%A5%82%E0%A4%AE%E0%A5%8D%E0%A4%AC%E0%A4%B0-%E0%A4%9A%E0%A4%BE%E0%A4%AF-%E0%A4%AC%E0%A4%BE%E0%A4%97%E0%A4%BE%E0%A4%A8-%E0%A4%B8%E0%A5%8C%E0%A4%B0-%E0%A4%B8%E0%A4%82%E0%A4%AF%E0%A4%82%E0%A4%A4%E0%A5%8D%E0%A4%B0-%E0%A4%89%E0%A4%A6%E0%A5%8D%E0%A4%98%E0%A4%BE%E0%A4%9F%E0%A4%A8-%E0%A4%AA%E0%A4%B0-%E0%A4%AE%E0%A4%BE%E0%A4%A8%E0%A4%A8%E0%A5%80%E0%A4%AF-%E0%A4%AE%E0%A5%81%E0%A4%96%E0%A5%8D%E0%A4%AF%E0%A4%AE%E0%A4%82%E0%A4%A4%E0%A5%8D%E0%A4%B0%E0%A5%80-%E0%A4%A1%E0%A5%89.-%E0%A4%B9%E0%A4%BF%E0%A4%AE%E0%A4%82%E0%A4%A4-%E0%A4%B5%E0%A4%BF%E0%A4%B6%E0%A5%8D%E0%A4%B5%E0%A4%B6%E0%A4%B0%E0%A5%8D%E0%A4%AE%E0%A4%BE-%E0%A4%95%E0%A4%BE-%E0%A4%95%E0%A4%BF%E0%A4%AF%E0%A4%BE-%E0%A4%B8%E0%A5%8D%E0%A4%B5%E0%A4%BE%E0%A4%97%E0%A4%A4/",
         also=[("Facebook", "https://www.facebook.com/preranabharatisilchar", "Prerana Bharati on Facebook")],
         img="assets/news/arrays-ingenieria-koomber-595kwp-solar-cm-inauguration-prerna-bharati.jpg",
         alt="Prerna Bharati report: Arrays Ingenieria welcomes the Chief Minister of Assam at the 595 kWp Koomber solar plant inauguration"),
    dict(id="azad-sipahi-koomber", kind="print", outlet="Azad Sipahi", place="Ranchi, Jharkhand", lang="hi",
         date="2026-10-03",
         headline="Solar power plant inaugurated at Assam's Koomber tea garden",
         original="असम के कूंबर चाय बागान में सौर ऊर्जा संयंत्र का उद्घाटन",
         summary="The Ranchi Hindi daily reports from Guwahati that the Chief Minister of Assam inaugurated the 595 kWp grid-connected "
                 "solar plant at Koomber, that Arrays Ingenieria welcomed him with a traditional gamosa, and that the company, set "
                 "up by ex-servicemen, was the installation partner alongside Tata Power Solar, Goodricke and Sustvest.",
         img="assets/news/arrays-ingenieria-koomber-595kwp-solar-cm-inauguration-azad-sipahi.jpg",
         alt="Azad Sipahi Hindi newspaper report on the 595 kWp Koomber Tea Garden solar plant inauguration with Arrays Ingenieria"),
    dict(id="hindusthan-samachar-koomber", kind="online", outlet="Hindusthan Samachar", place="Cachar, Assam (national news agency)",
         platform="hindusthansamachar.in", lang="hi", date="2026-10-01",
         headline="Chief Minister inaugurates 595 kWp ground-mounted on-grid solar plant in Assam",
         original="असम में 595 केवीपी ग्राउंड -माउंटेड ऑन-ग्रिड सौर ऊर्जा संयंत्र का मुख्यमंत्री ने किया उद्घाटन",
         summary="The national news agency reports the Chief Minister's inauguration at Koomber Tea Garden, Cachar: Arrays Ingenieria "
                 "was the installation partner alongside Tata Power Solar, Goodricke and Sustvest; Shri Ranveer Singh welcomed the "
                 "Chief Minister with a traditional gamosa on behalf of CEO Lt. Gen. A.R. Prasad (Retd); and the plant was built by the "
                 "company's team, including ex-servicemen Birendra and Dinesh.",
         quote="ऐरेज इंजीनिरिया पूर्व सैनिकों द्वारा स्थापित एक एमएसएमई है। कंपनी का ध्येय वाक्य फ्रॉम ऑलिव ग्रीन टू गो ग्रीन है।",
         quote_lang="hi",
         url="https://www.hindusthansamachar.in/Encyc/2026/10/1/ASSAM-KACHHAR-CM-INAUGURATES-SOLAR-POWER-PLANT.php",
         img="assets/koomber/arrays-ingenieria-ex-servicemen-led-koomber-tea-estate-595kwp-solar-welcomes-cm-with-assamese-gamosa.jpg",
         alt="Arrays Ingenieria welcomes the Chief Minister of Assam with a gamosa at Koomber, as reported by Hindusthan Samachar"),
    dict(id="india-today-ne-koomber", kind="online", outlet="India Today NE", place="Guwahati, Assam", platform="indiatodayne.in",
         lang="en", date="2026-10-01",
         headline="Assam CM inaugurates 595 kWp Solar Power Plant at Koomber Tea Estate",
         summary="India Today's North East edition reports the Chief Minister's inauguration of the 595 kWp ground-mounted, on-grid "
                 "plant at Koomber Tea Estate, part of the 3.11 MW Goodricke Tea Estates Solar Programme, the plant Arrays Ingenieria "
                 "installed as installation partner.",
         quote="The initiative is expected to strengthen the use of renewable energy in the tea industry, a key sector of Assam's "
               "economy, while supporting the state's efforts to advance its Green Assam mission.",
         url="https://www.indiatodayne.in/assam/story/assam-cm-inaugurates-595-kwp-solar-power-plant-at-koomber-tea-estate-1457597-2026-10-01",
         img="assets/koomber/arrays-ingenieria-ex-servicemen-led-koomber-tea-estate-595kwp-ground-mount-solar-plant.jpg",
         alt="The 595 kWp Koomber Tea Estate solar plant built by Arrays Ingenieria, reported by India Today NE"),
    dict(id="cmo-assam-koomber", kind="official", outlet="Chief Minister's Office, Assam", handle="@CMOfficeAssam",
         place="Official handle of the Chief Minister of Assam", date="2026-10-01",
         headline="HCM inaugurates 595 kWp solar plant at Koomber Tea Estate",
         quote="HCM Dr @himantabiswa inaugurated a 595 kWp Ground-Mounted On-Grid Solar Power Plant at Koomber Tea Estate today. "
               "Part of the 3.11 MW Goodricke Tea Estates Solar Programme, this initiative empowers iconic tea industry with clean "
               "energy and accelerates the mission towards a Green Assam.",
         summary="The Chief Minister's Office announced the inauguration on X and Facebook, with photos from Koomber.",
         links=[("X", "https://x.com/CMOfficeAssam/status/2105545750054928662"),
                ("Facebook", "https://www.facebook.com/cmofficeassam/photos/d41d8cd9/1422387263413542/?set=a.302403535411926")],
         img="assets/koomber/arrays-ingenieria-ex-servicemen-led-koomber-tea-estate-595kwp-solar-cm-cuts-ribbon-595kwp-solar-plant.jpg",
         alt="The Chief Minister of Assam cuts the ribbon at Koomber Tea Estate"),
    dict(id="kaushik-rai-koomber", kind="official", outlet="Shri Kaushik Rai, MLA, Lakhipur", handle="@iKaushikRai",
         place="Member of the Assam Legislative Assembly", date="2026-10-01",
         headline="\"Glad to see Arrays Ingenieria deliver critical renewable infrastructure\"",
         quote="Glad to see Arrays Ingenieria, an MSME spearheaded by ex-servicemen under Lt Gen AR Prasad (Retd), deliver critical "
               "renewable infrastructure with uncompromising military discipline.",
         summary="Writing after joining the Chief Minister at the inauguration of the 595 kWp plant at Koomber Tea Garden under the "
                 "Goodricke green initiative.",
         links=[("X", "https://x.com/iKaushikRai/status/2105642116089008488"),
                ("Facebook", "https://www.facebook.com/100065189221572/posts/pfbid0MmznkBYfeKxNF66pmnNDk3iEFfGnY1wan7LNwMDm4316vznz3bg86ZkZwAgdjheHl/")],
         img="assets/koomber/arrays-ingenieria-ex-servicemen-led-koomber-tea-estate-595kwp-solar-cm-reviews-solar-plant-with-mlas.jpg",
         alt="The Chief Minister with MLAs at the Koomber solar plant"),
    dict(id="rajdeep-goala-koomber", kind="official", outlet="Shri Rajdeep Goala, MLA, Udharbond", handle="@RajdeepGoala14",
         place="Member of the Assam Legislative Assembly", date="2026-10-01",
         headline="\"Particularly encouraging to witness Arrays Ingenieria\"",
         quote="It is particularly encouraging to witness Arrays Ingenieria, an MSME led by ex-servicemen under the stewardship of "
               "Lt. Gen. A.R. Prasad (Retd.), translating its expertise, precision and institutional discipline into critical "
               "renewable-energy infrastructure.",
         summary="Writing after joining the Chief Minister at the inauguration of the 595 kWp solar plant at Koomber Tea Garden, "
                 "\"a significant milestone under the Goodricke Green Initiative\", and calling it \"a meaningful step towards a "
                 "cleaner, more resilient and future-ready Barak Valley.\"",
         links=[("X", "https://x.com/RajdeepGoala14/status/2105730931860574342"),
                ("Facebook", "https://www.facebook.com/100063684971835/posts/1732055695593913/")],
         img="assets/koomber/arrays-ingenieria-ex-servicemen-led-koomber-tea-estate-595kwp-solar-cm-and-officials-at-solar-site.jpg",
         alt="The Chief Minister of Assam with MLAs at the Koomber solar plant built by Arrays Ingenieria"),
    dict(id="pallab-lochan-das-koomber", kind="official", outlet="Shri Pallab Lochan Das, MLA, Biswanath", handle="@pallablochandas",
         place="Member of the Assam Legislative Assembly", date="2026-10-01",
         headline="\"A new chapter in Assam's clean-energy journey\"",
         quote="A new chapter in Assam's clean-energy journey! HCM Dr. @himantabiswa inaugurated a 595 kWp ground-mounted, on-grid "
               "solar power plant at Koomber Tea Estate, part of Goodricke Tea Estates' 3.11 MW solar programme. From Assam's "
               "iconic tea gardens to a greener energy…",
         summary="Posting photos from the Chief Minister's inauguration of the 595 kWp plant at Koomber Tea Estate.",
         links=[("X", "https://x.com/pallablochandas/status/2105636063217885672")],
         img="assets/koomber/arrays-ingenieria-ex-servicemen-led-koomber-tea-estate-595kwp-solar-cm-speaks-at-solar-plant-site.jpg",
         alt="The Chief Minister of Assam speaks at the Koomber solar plant site"),
    dict(id="hub-network-orangajuli", kind="online", outlet="Hub Network", place="Guwahati, Assam", platform="hubnetwork.in",
         date="2026-09-04",
         headline="Assam tea garden gets 450 kWp solar plant as clean energy push gathers pace",
         summary="Reports the commissioning of the 450 kWp ground-mounted plant at Orangajuli Tea Garden, Panerihaat, Udalguri, by "
                 "Arrays Ingenieria, the installation partner for the 3.11 MW TPREL and SustVest programme covering 18 Goodricke tea "
                 "estates, with the plant inaugurated by garden manager Daljit Singh Maan.",
         quote="For Arrays Ingenieria, the project also reflects its 'Olive Green to Go Green' philosophy.",
         url="https://hubnetwork.in/assam-tea-garden-gets-450-kwp-solar-plant-as-clean-energy-push-gathers-pace/",
         img="assets/photos/arrays-ingenieria-ex-servicemen-led-orangajuli-tea-estate-450kwp-solar-inauguration-ribbon.jpg",
         alt="Orangajuli Tea Estate 450 kW solar plant inauguration, reported by Hub Network"),
    dict(id="prerna-bharati-orangajuli", kind="print", outlet="Prerna Bharati", place="Silchar, Assam", lang="hi",
         date="2026-09-05",
         headline="New green-energy initiative in Assam on Janmashtami: 450 kW solar plant starts",
         original="जन्माष्टमी पर असम में हरित ऊर्जा की नई पहल, ४५० किलोवाट सौर संयंत्र शुरू",
         summary="Arrays Ingenieria's 450 kW grid-connected ground-mount plant at Orangajuli Tea Estate, Udalguri, is part "
                 "of the 3.11 MW solar programme for Goodricke tea estates by Tata Power Renewable Energy and Sustvest. "
                 "With it, the company has commissioned solar plants at 18 tea gardens in Assam.",
         img="assets/news/prerna-bharati-orangajuli-450kw-solar-ingenieria.jpg",
         alt="Prerna Bharati Hindi newspaper report on the 450 kW solar plant built by Arrays Ingenieria at Orangajuli Tea Estate, Udalguri, Assam"),
    dict(id="barpatra-230kw", kind="print", outlet="Dainik Purvoday", place="Jorhat, Assam", lang="hi",
         date="2026-09-26",
         headline="230 kW solar plant starts at Barpatra Tea Estate",
         original="बरपात्रा टीई में 230 किलोवाट का सौर संयंत्र शुरू",
         summary="Arrays Ingenieria, turnkey implementing partner, commissions a 230 kW on-grid ground-mount plant at "
                 "Goodricke Group's Barpatra Tea Estate, bringing its total to 19 on-grid solar plants in Assam's tea gardens.",
         img="assets/news/dainik-purvoday-borpatra-230kw-solar-arrays-ingenieria.jpg",
         extra="assets/news/arrays-ingenieria-borpatra-tea-estate-230kwp-solar-newspaper-print.jpg",
         alt="Dainik Purvoday report on the 230 kW solar plant built by Arrays Ingenieria at Barpatra Tea Estate, Assam"),
    dict(id="northeast-chronicle-borpatra", kind="print", outlet="Northeast Chronicle", place="Dibrugarh, Assam", lang="en",
         date="2026-09-27",
         headline="230 kWp solar plant successfully commissioned at Borpatra tea estate",
         summary="Clean energy push in Assam's tea sector: Arrays Ingenieria commissions a 230 kWp on-grid ground-mounted plant "
                 "at Goodricke's Borpatra Tea Estate as turnkey implementing partner of the 3.11 MW TPREL and SustVest programme, "
                 "among 19 on-grid plants it has installed across Assam's historic tea estates.",
         quote="Arrays Ingenieria's \"Olive Green to Go Green\" initiative, under which the veteran-led company applies "
               "military-grade discipline and engineering expertise to renewable energy projects.",
         img="assets/news/northeast-chronicle-borpatra-230kwp-solar-arrays-ingenieria.jpg",
         extra="assets/news/arrays-ingenieria-borpatra-230kwp-tata-power-media-monitor.jpg",
         alt="Northeast Chronicle report: 230 kWp solar plant commissioned by Arrays Ingenieria at Borpatra tea estate"),
    dict(id="prerna-bharati-borpatra", kind="print", outlet="Prerna Bharati", place="Silchar, Assam", lang="hi",
         date="2026-09-26",
         headline="230 kW solar plant starts at Borpatra Tea Estate; 19 on-grid solar plants in Assam so far",
         original="बोरपात्रा टी एस्टेट में २३० किलोवाट का सौर संयंत्र शुरू",
         summary="Green energy for Goodricke Group's tea garden: Prerna Bharati reports that Arrays Ingenieria has now "
                 "installed 19 on-grid solar plants in Assam.",
         img="assets/news/prerna-bharati-borpatra-230kw-solar-arrays-ingenieria.jpg",
         alt="Prerna Bharati report on the 230 kW Borpatra solar plant by Arrays Ingenieria"),
    dict(id="purvanchal-prahari-borpatra", kind="print", outlet="Purvanchal Prahari", place="Dibrugarh, Assam", lang="hi",
         date="2026-09-26",
         headline="230 kW solar project starts at Borpatra tea garden",
         original="बोरपात्रा चाय बागान में 230 किलोवाट सौर परियोजना शुरू",
         summary="Arrays Ingenieria starts a 230 kWp on-grid solar project at Borpatra, connected to the grid after APDCL "
                 "permissions and bi-directional net-metering approval.",
         img="assets/news/purvanchal-prahari-borpatra-230kw-solar-arrays-ingenieria.jpg",
         alt="Purvanchal Prahari report on the Borpatra 230 kW solar project by Arrays Ingenieria"),
    dict(id="swarajati-borpatra", kind="print", outlet="Swarajati", place="Sonari, Assam", lang="as",
         date="2026-09-27",
         headline="Arrays Ingenieria starts a 230 kWp on-grid solar project at Assam's Borpatra tea garden",
         original="অসমৰ বৰপাত্ৰা চাহ বাগিচাত এৰেজ ইনজেনিয়েৰিয়াই ২৩০ কিলোৱাট পিকৰ অন-গ্ৰিড সৌৰ শক্তি প্ৰকল্প আৰম্ভ",
         summary="The Assamese daily reports 19 on-grid solar projects installed in Assam's historic tea gardens.",
         img="assets/news/swarajati-borpatra-230kwp-solar-arrays-ingenieria.jpg",
         extra="assets/news/swarajati-borpatra-230kwp-solar-arrays-ingenieria-continued.jpg",
         alt="Swarajati Assamese report on the 230 kWp Borpatra solar project by Arrays Ingenieria"),
    dict(id="dainik-janambhumi-borpatra", kind="print", outlet="Dainik Janambhumi", place="Sonari, Assam", lang="as",
         date="2026-09-27",
         headline="On-grid solar project at Borpatra tea garden: a step towards cutting carbon emissions",
         original="বৰপাত্ৰ চাহ বাগিচাত অন-গ্ৰিড সৌৰশক্তি প্ৰকল্প",
         summary="Front-page report on the 230 kWp solar plant at Borpatra as a step towards reducing carbon emissions.",
         img="assets/news/dainik-janambhumi-borpatra-solar-arrays-ingenieria.jpg",
         alt="Dainik Janambhumi report on the Borpatra on-grid solar project by Arrays Ingenieria"),
    dict(id="janambhumi-online-borpatra", kind="print", outlet="Janambhumi (online)", place="Assam", lang="as",
         date="2026-09-26",
         headline="230 kWp on-grid solar project begins at Borpatra tea garden",
         summary="Janambhumi's online report on the commissioning of the Borpatra plant by the ex-servicemen-led Arrays "
                 "Ingenieria.",
         img="assets/news/janambhumi-borpatra-230kw-solar-arrays-ingenieria.jpg",
         alt="Janambhumi online report on the Borpatra solar plant by Arrays Ingenieria"),
    dict(id="niyomiya-barta-borpatra", kind="print", outlet="Niyomiya Barta", place="Charaideo, Assam", lang="as",
         date="2026-09-27",
         headline="On-grid solar project begins at Borpatra tea garden",
         original="বৰপাত্ৰ বাগিচাত অন-গ্ৰিড সৌৰশক্তি প্ৰকল্প আৰম্ভ",
         summary="Reports the ex-servicemen-led MSME Arrays Ingenieria starting the 230 kWp ground-mounted plant at Borpatra.",
         img="assets/news/niyamiya-barta-borpatra-solar-arrays-ingenieria.jpg",
         alt="Niyomiya Barta Assamese report on the Borpatra solar project by Arrays Ingenieria"),
    dict(id="bhaskar-tcpl", kind="print", outlet="Dainik Bhaskar", place="Hajipur, Bihar", lang="hi",
         date="2024-04-03",
         headline="Bhagwanpur solar plant to generate 319 kW of power",
         original="भगवानपुर में सोलर पावर ग्रिड से 319 किलोवाट बिजली का होगा उत्पादन",
         summary="Dainik Bhaskar reports on the 319 kWp rooftop solar plant built by Arrays Ingenieria for TCPL Greenery "
                 "Agro (Tata Consumer Products) in Vaishali district, Bihar.",
         img="assets/news/arrays-ingenieria-tcpl-vaishali-319kwp-rooftop-solar-dainik-bhaskar.jpg",
         alt="Dainik Bhaskar report on the 319 kWp rooftop solar plant by Arrays Ingenieria in Vaishali, Bihar"),
    dict(id="sanmarg-supersmelters", kind="print", outlet="Sanmarg", place="Jamuria, West Bengal", lang="hi", date=None,
         headline="1980.3 kWp solar plant installed for environmental protection at Super Smelters",
         original="पर्यावरण संरक्षण के लिए लगाया गया 1980.3 केवी का सोलर प्लांट",
         summary="Super Smelters, the largest industrial unit in the area, inaugurates a 1980.3 kWp rooftop solar plant "
                 "built with Tata Power Solar and Arrays Ingenieria (AIPL), about 2 MW of clean power.",
         img="assets/news/arrays-ingenieria-super-smelters-1980kwp-rooftop-inauguration-hindi-daily.jpg",
         alt="Sanmarg newspaper report on the 1980.3 kWp Super Smelters solar plant inauguration, Arrays Ingenieria"),
    dict(id="supersmelters-rooftop", kind="print", outlet="Hindi daily, Jamuria", place="Jamuria, West Bengal", lang="hi", date=None,
         headline="1980.3 kWp rooftop solar power plant inaugurated at Super Smelters",
         original="जामुड़िया : सुपर स्मेलटर्स कारखाना में 1980.3 केडब्ल्यूपी रूफटॉप सोलर पावर प्लांट का हुआ उद्घाटन",
         summary="The inauguration ceremony of the 1980.3 kWp rooftop plant at Super Smelters, with Lt. Gen. Ashish Ranjan "
                 "Prasad (Retd) of Arrays Ingenieria among the guests.",
         img="assets/news/arrays-ingenieria-super-smelters-jamuria-rooftop-solar-newspaper.jpg",
         alt="Newspaper report on the Super Smelters rooftop solar plant in Jamuria built by Arrays Ingenieria"),
    dict(id="jayshree-towkok", kind="client", outlet="Jay Shree Tea & Industries Ltd.", place="BK Birla Group",
         date="2025-05-22",
         headline="Jay Shree Tea commissions 1 MW solar plant in Assam",
         quote="Our sincere thanks to Lieutenant General Ashish Ranjan Prasad (Retd) and the team at Arrays Ingenieria "
               "for their partnership in bringing this vision to life.",
         summary="Announcing 535 kWp at Towkok and 500 kWp at Manjushree Tea Estate, installed under Tata Power's EPC "
                 "contract and implemented by Arrays Ingenieria, a veteran-led MSME.",
         links=[("Instagram", "https://www.instagram.com/p/DJ8xow6Sklv/"),
                ("Facebook", "https://www.facebook.com/jayshree.tea/posts/we-are-proud-to-announce-the-commissioning-of-a-1-mw-solar-power-plant-at-our-to/992080983078401/"),
                ("LinkedIn", "https://www.linkedin.com/posts/jayshreetea-sustainability-solarpower-share-7331237620603084800-V592/")],
         img="assets/photos/arrays-ingenieria-towkok-tea-estate-535kwp-ground-mount-solar-assam.jpg",
         alt="Towkok Tea Estate 535 kWp solar plant in Assam built by Arrays Ingenieria"),
    dict(id="jayshree-dewan", kind="client", outlet="Jay Shree Tea & Industries Ltd.", place="BK Birla Group",
         date="2025-11-24",
         headline="Solar for the Dewan Group of Tea Estates: Dewan, Labac & Burtoll",
         quote="The solar power systems were executed by Arrays Ingenieria Private Limited (AIPL), an organisation "
               "established and operated by ex-servicemen, under Tata Power's EPC contract. Their precision, discipline "
               "and commitment to excellence ensured seamless implementation across all three locations.",
         summary="New solar power plants at three Jay Shree Tea gardens in Assam, all executed by Arrays Ingenieria.",
         links=[("Instagram", "https://www.instagram.com/reel/DRcNrhXEyFT/")],
         img="assets/press/arrays-ingenieria-solar-plant-commissioning-ceremony.jpg",
         alt="Solar power plant commissioning ceremony, Arrays Ingenieria"),
]
# The founder's appearances as a defence expert on national TV (existing section).
NATIONAL_TV = ["India Today", "Aaj Tak", "India TV"]

KIND_LABEL = {"tv": "News channel", "online": "Online news", "print": "Newspaper", "client": "Client post", "official": "Official handle"}
MONTHS = "January February March April May June July August September October November December".split()


def fmt_date(iso):
    if not iso:
        return ""
    parts = [int(p) for p in iso.split("-")]
    return f"{MONTHS[parts[1] - 1]} {parts[0]}" if len(parts) == 2 else f"{parts[2]} {MONTHS[parts[1] - 1][:3]} {parts[0]}"


def time_tag(iso):
    return f'<time datetime="{iso}">{fmt_date(iso)}</time>' if iso else ""


def cov(kind):
    return by_date([c for c in COVERAGE if c["kind"] == kind])


PLAY_SVG = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>'
FB_SVG = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M24 12.07C24 5.41 18.63 0 12 0S0 5.4 0 12.07C0 18.1 4.39 23.1 10.13 24v-8.44H7.08v-3.49h3.04V9.41c0-3.02 1.8-4.7 4.54-4.7 1.31 0 '
          '2.68.24 2.68.24v2.97h-1.5c-1.5 0-1.96.93-1.96 1.89v2.26h3.33l-.53 3.5h-2.8V24C19.62 23.1 24 18.1 24 12.07"/></svg>')
EXT_SVG = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
           'stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>')
ARROW_SVG = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
             'stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>')
PLATFORM_ICON = {
    "X": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.24 2.25h3.31l-7.23 8.26 8.5 11.24h-6.66l-5.21-6.82-5.97 6.82H1.68l7.73-8.84L1.25 2.25h6.83l4.71 6.23zm-1.16 17.52h1.83L7.08 4.13H5.12z"/></svg>',
    "Instagram": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/></svg>',
    "Facebook": FB_SVG,
    "YouTube": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 0 0 .5 6.2 31 31 0 0 0 0 12a31 31 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 0 0 2.1-2.1A31 31 0 0 0 24 12a31 31 0 0 0-.5-5.8zM9.6 15.6V8.4l6.2 3.6z"/></svg>',
    "LinkedIn": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/></svg>',
}

# ----------------------------------------------------- header / footer ----
# Industries named in the menu on every page, in this order; the rest are one click away on the industries page
_IND = {e["file"]: e for e in [IND.TEA] + IND.INDUSTRIES}
TOP_INDUSTRIES = [(_IND[f"solar-for-{k}.html"]["short"], f"solar-for-{k}.html") for k in (
    "steel-plants", "textile-mills", "automotive-tyre-plants", "pharma-chemicals", "food-beverage-fmcg", "cold-storage", "tea-estates",
    "warehouses-logistics", "hospitals", "schools-universities", "government-psu-defence")]
# Top-level menu: (label, href, page keys that light it up, dropdown items or None)
NAV = [
    ("About", "about.html", {"about", "clients", "achievements"}, [
        ("About Us", "about.html"), ("Message from the Leadership", "leadership.html"), ("Our Founder & CEO", "lt-gen-ashish-ranjan-prasad.html"), ("Our Ex-Army Team", "ex-servicemen-led-msme.html"),
        ("Quality & Safety", "quality-safety.html"), ("Clients & Partners", "clients.html"), ("Achievements", "achievements.html")]),
    ("Services", "services.html", {"services", "how"}, [
        ("All Services", "services.html"), ("CAPEX Solar EPC", "capex-solar-epc.html"), ("Installation & Commissioning", "solar-installation-commissioning.html"),
        ("EPC Turnkey", "service-epc.html"), ("Ground-Mount Solar", "service-ground-mount.html"), ("Rooftop Solar", "service-rooftop.html"),
        ("Pile Foundations", "service-piling.html"), ("Civil Works & Fencing", "service-civil.html"), ("O&M & Support", "service-om.html"),
        ("How It Works", "how-it-works.html")]),
    ("Industries", "industries.html", {"industries"}, TOP_INDUSTRIES + [("All Industries", "industries.html")]),
    ("Projects", "projects.html", {"projects", "gallery", "where"}, [
        ("All Projects", "projects.html"), ("Case Studies", "projects.html#case-studies"),
        ("Where We Work", "where-we-work.html"), ("Photo & Video Gallery", "gallery.html")]),
    ("News & Media", "recognition.html", {"recognition"}, None),
    ("Resources", "insights.html", {"insights", "faq", "questionnaire", "calculator"}, [
        ("Solar Savings Calculator", "solar-savings-calculator.html"), ("Solar Questionnaire", "solar-questionnaire.html"), ("Solar Plant Cost", "solar-plant-cost-india.html"), ("Solar Insights", "insights.html"), ("Government Solar Schemes", "solar-schemes-india.html"),
        ("Solar Glossary", "solar-glossary.html"), ("FAQ", "faq.html")]),
    ("Contact", "contact.html", {"contact"}, None),
]
CARET = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'


def render_header(page_key, fname=""):
    items = ['<a class="nav-home" href="/">Home</a>']
    for i, (label, href, keys, sub) in enumerate(NAV):
        on = page_key in keys
        cls = ' class="active"' if on else ""
        cur = ' aria-current="page"' if href == fname else ""
        if not sub:
            items.append(f'<a href="{href}"{cls}{cur}>{esc(label)}</a>')
            continue
        wide = " sub--wide" if len(sub) > 6 else ""
        subs = "".join(f'<a href="{h}"{" aria-current=" + chr(34) + "page" + chr(34) if h == fname else ""}>{esc(t)}</a>' for t, h in sub)
        items.append(f'<div class="nav-item has-sub{" active" if on else ""}">'
                     f'<a href="{href}" class="nav-top{" active" if on else ""}"{cur}>{esc(label)}</a>'
                     f'<button class="sub-toggle" type="button" aria-expanded="false" aria-controls="sub-{i}" aria-label="Show {esc(label)} menu">{CARET}</button>'
                     f'<div class="sub{wide}" id="sub-{i}">{subs}</div></div>')
    links = "".join(items)
    return f"""<header class="header scrolled solid" id="header">
    <div class="container nav">
      <a href="/" class="brand" aria-label="Arrays Ingenieria, home">
        <img src="assets/img/logo-wordmark.svg" alt="INGENIERIA, Arrays Ingenieria Pvt. Ltd." class="brand-logo" width="690" height="72" />
      </a>
      <nav class="nav-links" id="navLinks" aria-label="Primary">{links}<a class="nav-quote" href="free-solar-quote.html">Get a Free Quote</a></nav>
      <div class="nav-cta">
        <a href="projects.html" class="btn btn--outline">Our Work</a>
        <a href="free-solar-quote.html" class="btn btn--sun">Get a Quote</a>
        <button class="menu-toggle" id="menuToggle" aria-label="Toggle menu" aria-expanded="false" aria-controls="navLinks">
          <span></span><span></span><span></span>
        </button>
      </div>
    </div>
  </header>"""


def _footer_links(title, links, more):
    items = "".join(f'<li><a href="{f}">{html.escape(t)}</a></li>' for t, f in links + [more])
    return f'<div><h2 class="footer__h">{title}</h2><ul>{items}</ul></div>'


# The industries are in the menu of every page, so the footer names only the states: all of them, in alphabetical order
FOOTER_MORE = _footer_links("Solar by State", [(n, state_page(n)) for n in sorted(e["name"] for e in ST.STATES)], ("Every state, side by side", "where-we-work.html#states"))


FOOTER = f"""<section class="cta-strip" aria-label="Contact Arrays Ingenieria">
    <div class="container cta-strip__in">
      <div class="cta-strip__txt"><span class="eyebrow">Talk to an engineer</span><h2>Planning a solar plant? <span class="text-sun">Let's build it together.</span></h2>
        <p>CAPEX solar EPC, installation &amp; commissioning and civil works across India, by an all ex-army team that works with military discipline. Tell us about your site and an engineer will get back to you.</p></div>
      <div class="cta-strip__btns">
        <a class="btn btn--sun" href="free-solar-quote.html">Get a Free Quote {ARROW_SVG}</a>
        <a class="btn btn--ghost" href="mailto:arraysingenieria@gmail.com?subject=Solar%20project%20enquiry">Email arraysingenieria@gmail.com</a>
      </div>
    </div>
  </section>
  <div class="foot-scene">
    <picture><source media="(prefers-reduced-motion: reduce)" srcset="assets/scenes/footer-day.svg#still" /><img src="assets/scenes/footer-day.svg" alt="" width="1600" height="220" loading="lazy" decoding="async" /></picture>
  </div>
  <footer class="footer">
    <div class="container">
      <div class="footer__top">
        <div class="footer__brand">
          <div class="logo">
            <img src="assets/img/logo-wordmark.svg" alt="INGENIERIA, Arrays Ingenieria Pvt. Ltd." class="brand-logo" width="690" height="72" />
          </div>
          <p>Developing Green Energy for the Nation. Our entire team is ex-army. We are an ISO-certified MSME delivering solar installation, EPC and civil works across India.</p>
          <a href="mailto:arraysingenieria@gmail.com" class="footer-email">
            <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:8px;" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg>arraysingenieria@gmail.com
          </a>
        </div>
        <div>
          <h2 class="footer__h">Company</h2>
          <ul>
            <li><a href="about.html">About Us</a></li>
            <li><a href="leadership.html">Message from the Leadership</a></li>
            <li><a href="lt-gen-ashish-ranjan-prasad.html">Our Founder &amp; CEO</a></li>
            <li><a href="ex-servicemen-led-msme.html">Our Ex-Army Team</a></li>
            <li><a href="quality-safety.html">Quality &amp; Safety</a></li>
            <li><a href="clients.html">Clients &amp; Partners</a></li>
            <li><a href="achievements.html">Achievements</a></li>
            <li><a href="recognition.html">News &amp; Media</a></li>
            <li><a href="contact.html">Contact</a></li>
          </ul>
        </div>
        <div>
          <h2 class="footer__h">Services</h2>
          <ul>
            <li><a href="services.html">All Services</a></li>
            <li><a href="capex-solar-epc.html">CAPEX Solar EPC</a></li>
            <li><a href="solar-installation-commissioning.html">Installation &amp; Commissioning</a></li>
            <li><a href="service-epc.html">EPC Turnkey</a></li>
            <li><a href="service-ground-mount.html">Ground-Mount Solar</a></li>
            <li><a href="service-rooftop.html">Rooftop Solar</a></li>
            <li><a href="service-piling.html">Pile Foundations</a></li>
            <li><a href="service-civil.html">Civil Works &amp; Fencing</a></li>
            <li><a href="service-om.html">O&amp;M &amp; Support</a></li>
            <li><a href="how-it-works.html">How It Works</a></li>
          </ul>
        </div>
        <div>
          <h2 class="footer__h">Explore</h2>
          <ul>
            <li><a href="projects.html">Projects &amp; Case Studies</a></li>
            <li><a href="gallery.html">Photo &amp; Video Gallery</a></li>
            <li><a href="industries.html">Solar by Industry</a></li>
            <li><a href="where-we-work.html">Where We Work</a></li>
            <li><a href="solar-plant-cost-india.html">Solar Plant Cost</a></li>
            <li><a href="solar-schemes-india.html">Government Solar Schemes</a></li>
            <li><a href="insights.html">Solar Insights</a></li>
            <li><a href="solar-savings-calculator.html">Solar Savings Calculator</a></li>
            <li><a href="solar-questionnaire.html">Solar Questionnaire</a></li>
            <li><a href="solar-glossary.html">Solar Glossary</a></li>
            <li><a href="faq.html">FAQ</a></li>
          </ul>
        </div>
        <div class="footer__reg">
          <h2 class="footer__h">Registrations</h2>
          <p>
            <b>CIN:</b> U45309DL2018PTC340544<br/>
            <b>PAN:</b> AARCA4610L<br/>
            <b>GST (UP):</b> 09AARCA4610L1ZC<br/>
            <b>GST (Bihar):</b> 10AARCA4610L1ZT<br/>
            <b>Udyam:</b> UDYAM-DL-03-0023905
          </p>
        </div>
      </div>
      <div class="footer__more">{FOOTER_MORE}</div>
      <div class="footer__bottom">
        <span>© <span id="year">{date.today().year}</span> Arrays Ingenieria Pvt. Ltd. All rights reserved.</span>
        <span class="footer-legal"><a href="privacy-policy.html">Privacy Policy</a><a href="terms.html">Terms of Use</a><a href="gallery.html">Gallery</a></span>
        <span class="made">Developing Green Energy for the Nation 🌱</span>
      </div>
    </div>
  </footer>

  <nav class="contact-dock" aria-label="Quick contact">
    <a class="cd-mail" href="mailto:arraysingenieria@gmail.com?subject=Solar%20project%20enquiry" aria-label="Email Us at arraysingenieria@gmail.com"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg><span>Email Us</span></a>
    <a class="cd-quote" href="free-solar-quote.html"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg><span>Free Solar Quote</span></a>
  </nav>
  <button class="to-top" id="toTop" aria-label="Back to top">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg>
  </button>"""


# ----------------------------------------------------- coverage blocks ----
def esc(s):
    return html.escape(s, quote=True)


def initials(name):
    return "".join(w[0] for w in re.findall(r"[A-Za-z]+", name) if w[0].isupper())[:3]


# Site-wide order for news and photos: the Chief Minister's inauguration first, then the other plant inaugurations,
# then everything else about our plants, and coverage of our leadership last. Newest first within each group.
INAUGURATION_KEYS = ("koilamari", "harmutty", "borpatra", "barpatra", "orangajuli", "supersmelters", "super-smelters", "jayshree", "towkok")
LEADER_KEYS = ("prasad", "founder", "ceo", "national-tv", "leadership")


def news_rank(c):
    text = (c["id"] + " " + c.get("headline", "")).lower()
    if "koomber" in text:
        return 0
    if any(k in text for k in INAUGURATION_KEYS):
        return 1
    if any(k in text for k in LEADER_KEYS):
        return 3
    return 2


def by_date(items):
    newest = sorted(items, key=lambda c: c["date"] or "0000", reverse=True)
    return sorted(newest, key=news_rank)


def yt_card(c, lead=False, with_id=True, dated=True):
    """A YouTube report as a lightweight facade: a local thumbnail and a play button. YouTube's player (and its cookies)
    loads only when the visitor presses play, from the privacy-enhanced youtube-nocookie.com domain."""
    ident = f' id="{c["id"]}"' if with_id else ""
    cls = "tv-card tv-card--yt reveal" + (" tv-card--lead" if lead else "")
    links = "".join(f'<a href="{u}" target="_blank" rel="noopener">{PLATFORM_ICON[n]} {esc(item[2] if len(item) > 2 else n)}</a>'
                    for item in c.get("also", []) for n, u in [item[:2]])
    orig = f'<span class="tv-orig" lang="hi">{esc(c["original"])}</span>' if c.get("original") else ""
    return f"""<article class="{cls}"{ident}>
        <button type="button" class="tv-thumb yt-facade" data-yt="{c['youtube']}" aria-label="Play the video: {esc(c['headline'])} ({esc(c['outlet'])}, loads YouTube)">
          <img src="{c['img']}" alt="{esc(c['alt'])}" data-eager="1" /><span class="tv-onair"><i></i>News video</span><span class="vc-play">{PLAY_SVG}</span><span class="yt-note">Plays from YouTube</span>
        </button>
        <span class="tv-body">
          <span class="tv-outlet"><span class="tv-mono">PB</span><span><b>{esc(c['outlet'])}</b><small>{esc(c['place'])} · on {c['platform']}</small></span></span>
          <h3 class="tv-title">{esc(c['headline'])}</h3>{orig}
          <span class="tv-sum">{esc(c['summary'])}</span>
          <span class="tv-foot">{time_tag(c['date']) if dated else ''}<a class="tv-go" href="{c['url']}" target="_blank" rel="noopener">Watch on YouTube {EXT_SVG}</a>{f'<a class="tv-go" href="{WATCH_BY_SRC[c["youtube"]]["file"]}">Video Page</a>' if c.get("youtube") in WATCH_BY_SRC else ""}</span>
          <span class="tv-more">{links}</span>
        </span>
      </article>"""


def yt_block(ids):
    vids = [c for c in COVERAGE if c["id"] in ids and c.get("youtube")]
    if not vids:
        return ""
    return ('\n    <div class="kv-head reveal"><span class="cm-kicker">In the news</span><b>On YouTube</b></div>\n    <div class="tv-grid tv-grid--yt">'
            + "".join(yt_card(c, with_id=False) for c in vids) + "</div>")


def tv_card(c, lead=False, with_id=True, eager=False, dated=True):
    if c.get("youtube"):
        return yt_card(c, lead, with_id, dated)
    img = c.get("img") or c["bg"]
    tile = "" if c.get("img") else f'<span class="tv-tile"><b>{esc(c["outlet"])}</b><small>News report · {esc(c["place"])}</small></span>'
    cls = "tv-card reveal" + (" tv-card--lead" if lead else "") + ("" if c.get("img") else " tv-card--tile")
    ident = f' id="{c["id"]}"' if with_id else ""
    w = WATCH_BY_SRC.get(c["id"])
    target = f'href="{w["file"]}"' if w else f'href="{c["url"]}" target="_blank" rel="noopener"'
    return f"""<a class="{cls}"{ident} {target}>
        <span class="tv-thumb"><img src="{img}" alt="{esc(c['alt'])}"{' data-eager="1"' if eager else ''} />{tile}<span class="tv-onair"><i></i>News channel</span><span class="vc-play">{PLAY_SVG}</span></span>
        <span class="tv-body">
          <span class="tv-outlet"><span class="tv-mono">{initials(c['outlet'])}</span><span><b>{esc(c['outlet'])}</b><small>{esc(c['place'])} · on {c['platform']}</small></span></span>
          <h3 class="tv-title">{esc(c['headline'])}</h3>
          <span class="tv-sum">{esc(c['summary'])}</span>
          <span class="tv-foot">{time_tag(c['date']) if dated else ''}<span class="tv-go">{"Watch the Report" if w else "Watch the report " + EXT_SVG}</span></span>
        </span>
      </a>"""


def render_tv(with_ids=True):
    items = cov("tv")
    cards = [tv_card(c, lead=(i == 0), with_id=with_ids) for i, c in enumerate(items)]
    return '<div class="tv-grid">\n      ' + "\n      ".join(cards) + "\n    </div>"


def press_item(c):
    cap = esc(f"{c['outlet']}{', ' + fmt_date(c['date']) if c['date'] else ''}: {c['headline']}")
    if c.get("url"):
        thumb = (f'<a class="press-thumb" href="{c["url"]}" target="_blank" rel="noopener" tabindex="-1">'
                 f'<img src="{c["img"]}" alt="{esc(c["alt"])}" /></a>')
    else:
        thumb = (f'<div class="press-thumb" data-full="{c["img"]}" data-gallery="press" data-caption="{cap}" tabindex="0" role="button" '
                 f'aria-label="View the {esc(c["outlet"])} clipping full size"><img src="{c["img"]}" alt="{esc(c["alt"])}" />'
                 f'<span class="press-zoom">View clipping</span></div>')
    orig = f'\n          <p class="press-orig" lang="{c.get("lang", "hi")}">{esc(c["original"])}</p>' if c.get("original") else ""
    qlang = f' lang="{c["quote_lang"]}"' if c.get("quote_lang") else ""
    quote = (f'\n          <blockquote class="press-quote"{qlang}><p>“{esc(c["quote"])}”</p><cite>{esc(c["outlet"])}</cite></blockquote>'
             if c.get("quote") else "")
    actions = []
    if c.get("url"):
        actions.append(f'<a class="press-link" href="{c["url"]}" target="_blank" rel="noopener">Read on {esc(c["outlet"])} {EXT_SVG}</a>')
    else:
        actions.append(f'<span class="press-link" data-full="{c["img"]}" data-gallery="press-read" data-caption="{cap}" tabindex="0" role="button">Read the clipping</span>')
    for item in c.get("also", []):
        n, u, label = item[0], item[1], (item[2] if len(item) > 2 else item[0])
        actions.append(f'<a class="press-link" href="{u}" target="_blank" rel="noopener">{PLATFORM_ICON[n]} {esc(label)}</a>')
    if c.get("extra"):
        actions.append(f'<span class="press-link" data-full="{c["extra"]}" data-gallery="press-read" data-caption="{cap} (print edition)" tabindex="0" role="button">See the printed page</span>')
    src = f'<span class="press-kind">{KIND_LABEL[c["kind"]]}</span><b>{esc(c["outlet"])}</b><span>{esc(c["place"])}</span>{time_tag(c["date"])}'
    return f"""<article class="press-item reveal" id="{c['id']}">
        {thumb}
        <div class="press-body">
          <div class="press-src">{src}</div>
          <h3>{esc(c['headline'])}</h3>{orig}
          <p>{esc(c['summary'])}</p>{quote}
          <div class="press-actions">{''.join(actions)}</div>
        </div>
      </article>"""


def render_press():
    items = by_date(cov("online") + cov("print"))
    return '<div class="press-list">\n      ' + "\n      ".join(press_item(c) for c in items) + "\n    </div>"


def client_post(c, with_id=True, tag="our client"):
    links = "".join(f'<a class="cp-link cp-{n.lower()}" href="{u}" target="_blank" rel="noopener">{PLATFORM_ICON[n]}{n}</a>'
                    for n, u in c["links"])
    ident = f' id="{c["id"]}"' if with_id else ""
    return f"""<article class="client-post reveal"{ident}>
        <div class="cp-head"><span class="cp-mono">{initials(c['outlet'])}</span><div><b>{esc(c['outlet'])}</b><span>{esc(c['place'])}{" · " + tag if tag else ""}</span></div>{time_tag(c['date'])}</div>
        <h3>{esc(c['headline'])}</h3>
        <blockquote class="cp-quote"><p>“{esc(c['quote'])}”</p></blockquote>
        <p class="cp-sum">{esc(c['summary'])}</p>
        <div class="cp-links"><span>Read the original post on</span>{links}</div>
      </article>"""


EMBED_SCRIPTS = {
    "X": '<script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>',
    "Facebook": '<div id="fb-root"></div><script async defer crossorigin="anonymous" src="https://connect.facebook.net/en_US/sdk.js#xfbml=1&amp;version=v19.0"></script>',
    "Instagram": '<script async src="https://www.instagram.com/embed.js"></script>',
}
PLATFORM_NAME = {"X": "X", "Facebook": "Facebook", "Instagram": "Instagram"}


def social_embed(platform, url, name, handle, text, iso):
    """The platform's official embed; the inner markup is a post-style card shown until (or if) the embed loads."""
    when = fmt_date(iso)
    card = (f'<span class="se-head"><span class="se-ava">{initials(name)}</span><span class="se-who"><b>{esc(name)}</b>'
            f'<small>{esc(handle)}</small></span><span class="se-logo se-logo--{platform.lower()}">{PLATFORM_ICON[platform]}</span></span>'
            f'<span class="se-text">{esc(text)}</span>'
            f'<span class="se-foot"><time datetime="{iso}">{when}</time><a href="{url}" target="_blank" rel="noopener">View on {PLATFORM_NAME[platform]}</a></span>')
    if platform == "X":
        tw = url.replace("https://x.com/", "https://twitter.com/") + "?ref_src=twsrc%5Etfw"
        inner = f'<blockquote class="se-card" data-embed-class="twitter-tweet" data-dnt="true" data-conversation="none"><p lang="en" dir="ltr">{card}</p><a href="{tw}"></a></blockquote>'
    elif platform == "Facebook":
        inner = (f'<div data-embed-class="fb-post" data-href="{url}" data-width="500" data-show-text="true">'
                 f'<blockquote cite="{url}" class="fb-xfbml-parse-ignore se-card">{card}</blockquote></div>')
    else:
        inner = (f'<blockquote class="se-card" data-embed-class="instagram-media" data-instgrm-permalink="{url}" data-instgrm-version="14" '
                 f'data-instgrm-captioned>{card}</blockquote>')
    # components.js swaps the card for the platform's official embed as the visitor scrolls near it.
    return f'<div class="se reveal" data-platform="{platform.lower()}">{inner}</div>'


def embed_items(ids=None):
    out = []
    for c in COVERAGE:
        if ids and c["id"] not in ids:
            continue
        if c["kind"] == "official":
            for platform, url in c["links"]:
                out.append((platform, url, c["outlet"], c["handle"], c["quote"], c["date"]))
        elif c.get("social_text"):
            for platform, url, *_ in c.get("also", []):
                if platform not in ("X", "Facebook", "Instagram") or "/story.php" in url or url.count("/") <= 3:
                    continue
                out.append((platform, url, c["outlet"], "thesentineldigital" if platform == "Instagram" else c["outlet"], c["social_text"], c["date"]))
    return out


def render_official(ids=None, with_ids=True):
    ids = ids or [c["id"] for c in COVERAGE if c["kind"] == "official" or c.get("social_text")]
    items = embed_items(ids)
    return '<div class="se-wall">\n      ' + "\n      ".join(social_embed(*i) for i in items) + "\n    </div>"


def render_clients():
    return ('<div class="client-posts">\n      ' + "\n      ".join(client_post(c) for c in by_date(cov("client")))
            + "\n    </div>")


def featured_list():
    seen, out = set(), []
    for c in cov("tv") + by_date(cov("online") + cov("print")):
        if c["outlet"] in seen or c["outlet"].startswith("Hindi daily"):
            continue
        seen.add(c["outlet"])
        tag = '<span class="fi-tv">TV</span>' if c["kind"] == "tv" else ""
        out.append(f'<li><a href="recognition.html#{c["id"]}">{tag}{esc(c["outlet"])}</a></li>')
    return "".join(out)


def render_featured_inner():
    national = "".join(f'<li><a href="recognition.html#national-tv"><span class="fi-tv">TV</span>{n}</a></li>' for n in NATIONAL_TV)
    return f"""<div class="featured-in reveal">
      <div class="fi-row"><span class="fi-label">Our work in the news</span><ul class="fi-list">{featured_list()}</ul></div>
      <div class="fi-row"><span class="fi-label">Shared by official handles</span><ul class="fi-list">{"".join(f'<li><a href="recognition.html#official-handles"><span class="fi-tv fi-off">OFFICIAL</span>{esc(c["outlet"])}</a></li>' for c in cov("official"))}</ul></div>
      <div class="fi-row"><span class="fi-label">Our founder on national TV</span><ul class="fi-list">{national}</ul></div>
    </div>"""


def render_press_band():
    return f"""<section class="featured-band" aria-label="Media coverage of Arrays Ingenieria">
  <div class="container">
    {render_featured_inner()}
  </div>
</section>"""


def home_clips():
    """Newspaper clippings for the home page: the Chief Minister's inauguration first, then the other inaugurations."""
    prints = [c for c in cov("print") if c.get("img")]
    rank = lambda c: 0 if "koomber" in c["id"] else 1 if ("borpatra" in c["id"] or "barpatra" in c["id"] or "orangajuli" in c["id"]) else 2
    return sorted(prints, key=rank)[:4]


def clip_card(c):
    return (f'<a class="hc-clip" href="recognition.html#{c["id"]}"><span class="hc-img"><img src="{c["img"]}" alt="{esc(c["outlet"])} newspaper clipping: {esc(c["headline"])}" /></span>'
            f'<span class="hc-cap"><b>{esc(c["outlet"])}</b></span></a>')


def render_home_news():
    """Video reports first (each with its thumbnail), then what the press and clients wrote, then the outlets. The dates are on the News & Media page."""
    videos = [c for c in cov("tv") if c.get("img")]
    videos = sorted(videos, key=lambda c: (not c.get("youtube"), "koomber" not in c["id"]))[:3]
    sentinel = next(c for c in COVERAGE if c["kind"] == "online")
    client = min(cov("client"), key=lambda c: c["date"] or "9999")
    def quote_card(c, label, d):
        return (f'<a class="quote-card reveal" data-d="{d}" href="recognition.html#{c["id"]}">'
                f'<span class="qc-src"><span class="press-kind">{label}</span><b>{esc(c["outlet"])}</b></span>'
                f'<span class="qc-head">{esc(c["headline"])}</span>'
                f'<blockquote><p>“{esc(c["quote"])}”</p></blockquote><span class="qc-go">Read the coverage {ARROW_SVG}</span></a>')
    return f"""<div class="home-videos">
      {"".join(tv_card(c, lead=False, with_id=False, eager=True, dated=False) for c in videos)}
    </div>
    <div class="home-clips">
      <p class="hc-title">From the newspapers</p>
      <div class="hc-row">{"".join(clip_card(c) for c in home_clips())}</div>
    </div>
    <div class="home-quotes">
      {quote_card(sentinel, KIND_LABEL['online'], 1)}
      {quote_card(client, KIND_LABEL['client'], 2)}
    </div>
    <div class="featured-in reveal">
      <div class="fi-row"><span class="fi-label">Our work in the news</span><ul class="fi-list">{featured_list()}</ul></div>
    </div>"""


def ist(d):
    """A schema.org date with a time zone (Google asks for one): 2026-10-01 -> 2026-10-01T12:00:00+05:30 (IST)."""
    return f"{d}T12:00:00+05:30" if d and len(d) == 10 else None  # month-only dates are left out, never guessed


def profile_url(post_url):
    """The account behind a post: https://x.com/handle/status/1 -> https://x.com/handle."""
    m = re.match(r"(https://[^/]+/[^/?#]+)", post_url)
    return m.group(1) if m else None


def image_rights():
    """Licence metadata for photos Arrays Ingenieria owns (Google image metadata)."""
    return {"creator": {"@type": "Organization", "name": LEGAL, "url": SITE_URL + "/"},
            "creditText": "Arrays Ingenieria", "copyrightNotice": f"\u00a9 {LEGAL}",
            "license": SITE_URL + "/terms/#copyright", "acquireLicensePage": SITE_URL + "/contact/"}


def coverage_ld():
    org = {"@id": SITE_URL + "/#organization"}
    items = []
    for c in COVERAGE:
        publisher = {"@type": "Organization", "name": c["outlet"]}
        if c["kind"] in ("client", "official"):
            node = {"@type": "SocialMediaPosting", "headline": c["headline"], "url": c["links"][0][1],
                    "sameAs": [u for _, u in c["links"][1:]] or None, "author": {"@type": "Person" if c["kind"] == "official" and c["outlet"].startswith(("Shri", "Dr")) else "Organization",
                               "name": c["outlet"], "url": profile_url(c["links"][0][1])},
                    "text": c["quote"], "articleBody": c["quote"], "about": org}
        elif c.get("youtube"):
            # the video itself is marked up on its own watch page; here it is a news item that points there
            node = {"@type": "CreativeWork", "genre": "News report (video)", "name": c.get("original") or c["headline"],
                    "alternativeHeadline": c["headline"], "description": c["summary"],
                    "url": SITE_URL + (watch_url(c["youtube"]) or "/recognition/"), "sameAs": c["url"], "publisher": publisher,
                    "about": org, "inLanguage": "hi"}
        elif c["kind"] == "tv":
            node = {"@type": "CreativeWork", "genre": "News report (video)", "name": c["headline"], "url": c["url"],
                    "publisher": publisher, "description": c["summary"], "about": org}
        else:
            node = {"@type": "NewsArticle", "headline": c.get("original") or c["headline"], "publisher": publisher,
                    "description": c["summary"], "about": org, "inLanguage": c.get("lang", "en")}
            if c.get("original"):
                node["alternativeHeadline"] = c["headline"]
            node["url"] = c.get("url")
            node["image"] = f"{SITE_URL}/{c['img']}" if not c.get("url") else None
        if ist(c["date"]):
            node["datePublished"] = ist(c["date"])
        items.append({k: v for k, v in node.items() if v is not None})
    return {"@context": "https://schema.org", "@type": "CollectionPage",
            "name": "Arrays Ingenieria in the news", "url": SITE_URL + "/recognition/",
            "about": org, "mainEntity": {"@type": "ItemList", "numberOfItems": len(items),
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": it} for i, it in enumerate(items)]}}


# ------------------------------------------- quotes, schemes, timeline ----
QUOTE_NOTE = ("Public statements on India's clean-energy and veterans' agenda, quoted from the official sources linked. "
              "They are national context for our work, not endorsements of Arrays Ingenieria. Official portraits used under the "
              "Government Open Data License – India; the Government of India does not endorse this website.")


def quote_figure(q, cls="lq-card"):
    words = f'“{esc(q["quote"])}”'
    reported = '<span class="lq-rep">As reported by PIB</span>' if q.get("reported") else ""
    photo = (f'<span class="lq-photo"><img src="{q["photo"]}" alt="{esc(q["photo_alt"])}" width="240" height="240" />'
             f'<span class="lq-tag">{q["mono"]}</span></span>')
    credit = (f'<span class="lq-credit">Photo: <a href="{q["photo_url"]}" target="_blank" rel="noopener">{esc(q["photo_credit"])}, '
              f'GODL-India</a></span>')
    return (f'<figure class="{cls}" id="quote-{q["id"]}">{photo}'
            f'<blockquote><p>{words}</p></blockquote>'
            f'<figcaption><b>{esc(q["who"])}</b><span>{esc(q["role"])}</span>'
            f'<small>{esc(q["context"])} · {time_tag(q["date"])}{reported}</small>'
            f'<a href="{q["url"]}" target="_blank" rel="noopener">Source: {esc(q["source"])} {EXT_SVG}</a>{credit}</figcaption></figure>')


def render_leader_quotes():
    slides = "".join(quote_figure(q, "lq-card lq-slide") for q in LEADER_QUOTES)
    return f"""<div class="lq-slider reveal" data-interval="7000">
      <div class="lq-track">{slides}</div>
      <div class="lq-nav"><button class="lq-prev" aria-label="Previous quote">&#8249;</button><div class="lq-dots"></div><button class="lq-next" aria-label="Next quote">&#8250;</button></div>
    </div>
    <p class="lq-note">{QUOTE_NOTE}</p>"""


def render_leader_grid():
    return ('<div class="lq-grid">' + "".join(quote_figure(q, "lq-card reveal") for q in LEADER_QUOTES)
            + f'</div>\n    <p class="lq-note">{QUOTE_NOTE}</p>')


def render_national_facts():
    cards = []
    for i, f in enumerate(NATIONAL_FACTS):
        cards.append(f'<a class="nf-card reveal" data-d="{i}" href="{f["url"]}" target="_blank" rel="noopener">'
                     f'<span class="nf-num"><span data-count="{f["num"]}">{f["num"]}</span><small>{f["suffix"]}</small></span>'
                     f'<span class="nf-lbl">{esc(f["label"])}</span><span class="nf-src">Source: {"MNRE data" if "solarquarter" in f["url"] else "PIB"} {EXT_SVG}</span></a>')
    return '<div class="nf-grid">' + "".join(cards) + "</div>"


SURYA_ENTRY = "/free-solar-quote/#segment=home&scheme=pm-surya-ghar"  # quote.js ticks the PM Surya Ghar box and marks the email


SCHEMES_CHECKED = "30 December 2026"  # when the status column of SCHEMES (content.py) was last checked


def render_schemes():
    nav = "".join(f'<a href="#scheme-{art_slug(t)}">{esc(t)}</a>' for t, *_ in SCHEMES)
    cards = []
    for i, (title, who, points, fit, src, url, guide, status) in enumerate(SCHEMES):
        pts = "".join(f"<li>{esc(p)}</li>" for p in points)
        source = (f'<a class="sc-src" href="{url}" target="_blank" rel="noopener">Source: {esc(src)} {EXT_SVG}</a>' if url
                  else f'<span class="sc-src">Source: {esc(src)}</span>')
        cards.append(f'<article class="scheme-card reveal" id="scheme-{art_slug(title)}" data-d="{i % 3}"><span class="sc-who">{esc(who)}</span><h3>{esc(title)}</h3>'
                     f'<span class="sc-status">{esc(status)}</span><ul>{pts}</ul><p class="sc-fit"><b>Where we fit:</b> {esc(fit)}</p>'
                     + (f'<a class="sc-guide" href="{SURYA_ENTRY}">Leave your details {ARROW_SVG}</a>' if guide == "pm-surya-ghar-subsidy.html" else "")
                     + f'<a class="sc-guide" href="{guide}">Read the full guide {ARROW_SVG}</a>{source}</article>')
    rows = "".join(f'<tr><th scope="row"><a href="#scheme-{art_slug(t)}">{esc(t)}</a></th><td>{esc(who)}</td><td>{esc(status)}</td><td><a href="{guide}">Guide</a></td></tr>'
                   for t, who, _p, _f, _s, _u, guide, status in SCHEMES)
    table = (f'<div class="cmp-wrap reveal" tabindex="0" role="region" aria-label="Schemes at a glance"><table class="cmp-table">'
             f'<caption class="sr-only">Solar schemes and policies at a glance, {SCHEMES_CHECKED}</caption>'
             f'<thead><tr><th scope="col">Scheme or policy</th><th scope="col">For</th><th scope="col">Status on {SCHEMES_CHECKED}</th><th scope="col">In depth</th></tr></thead><tbody>{rows}</tbody></table></div>')
    return (f'<nav class="sc-nav reveal" aria-label="Jump to a scheme">{nav}</nav>{table}'
            f'<div class="scheme-grid">' + "".join(cards) + "</div>")


def render_policy_dates():
    """The next solar dates, as a line with dots (POLICY_DATES in content.py)."""
    items = "".join(f'<li data-date="{iso}" data-after="{esc(after)}"><time datetime="{iso}">{int(iso[8:])} {MONTHS[int(iso[5:7]) - 1]}</time><b>{esc(title)}</b>'
                    f'<span>{esc(text)}</span><a href="{guide}">{esc(link)} {ARROW_SVG}</a></li>'
                    for iso, after, title, text, link, guide in POLICY_DATES)
    return (f'<div class="pdates-box reveal"><ol class="pdates" data-dates>{items}</ol></div>'
            f'<div class="section-cta reveal"><a class="btn btn--sun" href="{ARTICLES[0]["file"]}">Read the January 2027 Update {ARROW_SVG}</a></div>')


def render_scheme_guides():
    return '<div class="art-grid-cards">' + "".join(art_card(a, i) for i, a in enumerate(ARTICLES)) + "</div>"


def render_panchamrit():
    items = "".join(f'<li class="pa-item reveal" data-d="{i % 5}"><span class="pa-n">{i + 1}</span><p>{esc(t)}</p></li>'
                    for i, t in enumerate(PANCHAMRIT))
    return (f'<ol class="panchamrit">{items}</ol><p class="lq-note">The five commitments in the Prime Minister\'s words, from his '
            f'national statement at COP26, Glasgow, 1 November 2021 (<a href="{PANCHAMRIT_URL}" target="_blank" rel="noopener">PIB</a>).</p>')


def render_timeline():
    items = []
    for i, (label, iso, title, text, link) in enumerate(TIMELINE):
        side = "l" if i % 2 == 0 else "r"
        items.append(f'<li class="tl-item tl-{side} reveal"><span class="tl-dot" aria-hidden="true"></span>'
                     f'<div class="tl-card"><time datetime="{iso}">{label}</time><h3>{esc(title)}</h3><p>{esc(text)}</p>'
                     f'<a href="{link}">Read more →</a></div></li>')
    return '<ol class="timeline" data-timeline>' + "".join(items) + "</ol>"


KOOMBER_VIDEOS = [
    ("assets/video/arrays-ingenieria-ex-servicemen-led-koomber-tea-estate-595kwp-solar-assam-cm-inauguration-video-1.mp4", "assets/video/arrays-ingenieria-ex-servicemen-led-koomber-tea-estate-595kwp-solar-assam-cm-inauguration-video-1.jpg",
     "The Chief Minister of Assam cuts the ribbon at the 595 kWp Koomber Tea Estate solar plant installed by Arrays Ingenieria", "PT12S", "portrait"),
    ("assets/video/arrays-ingenieria-ex-servicemen-led-koomber-tea-estate-595kwp-solar-assam-cm-inauguration-video-2.mp4", "assets/video/arrays-ingenieria-ex-servicemen-led-koomber-tea-estate-595kwp-solar-assam-cm-inauguration-video-2.jpg",
     "The inauguration ceremony at the Koomber Tea Estate 595 kWp solar plant, 1 October 2026, Arrays Ingenieria installation partner", "PT12S", "landscape"),
]


def render_koomber_videos():
    dims = {poster: image_size(os.path.join(ROOT, poster)) or (16, 9) for _, poster, _, _, _ in KOOMBER_VIDEOS}
    # WebP poster when one exists next to the JPEG (smaller download before the video plays)
    psrc = {poster: (poster[:-4] + ".webp" if os.path.isfile(os.path.join(ROOT, poster.lstrip("/")[:-4] + ".webp")) else poster)
            for _, poster, _, _, _ in KOOMBER_VIDEOS}
    items = "".join(f'<figure class="kv kv--{o} reveal" data-d="{i}"><video data-poster="{psrc[poster]}" width="{dims[poster][0]}" height="{dims[poster][1]}" muted loop playsinline preload="none" data-autoplay '
                    f'aria-label="{esc(cap)}"><source src="{src[:-4]}.webm" type="video/webm" /><source src="{src}" type="video/mp4" /></video><figcaption>{esc(cap)} '
                    f'<a class="kv-watch" href="{WATCH_BY_SRC[src]["file"]}">Open the Video Page</a></figcaption></figure>'
                    for i, (src, poster, cap, _, o) in enumerate(KOOMBER_VIDEOS))
    return f'<div class="kv-grid">{items}</div>'


def render_film(src, autoplay=False):
    """One of our own films, wide. On its project page it runs by itself without sound (with a Pause button); elsewhere the visitor starts it,
    and until then only the preview picture is loaded (components.js)."""
    w = WATCH_BY_SRC[src]
    dims = image_size(os.path.join(ROOT, w["poster"])) or (16, 9)
    how = 'muted loop playsinline preload="none" data-autoplay' if autoplay else 'controls muted playsinline preload="none"'
    return (f'<figure class="kv kv--landscape kv--film reveal"><video data-poster="{w["poster"][:-4]}.webp" width="{dims[0]}" height="{dims[1]}" {how} '
            f'aria-label="{esc(w["name"])}"><source src="{src[:-4]}.webm" type="video/webm" /><source src="{src}" type="video/mp4" /></video>'
            f'<figcaption>{esc(w["name"])} <a class="kv-watch" href="{w["file"]}">Open the Video Page</a></figcaption></figure>')


VIDEO_DESC = (" Part of the 3.11 MW Goodricke Tea Estates Solar Programme developed by Tata Power Renewable Energy and Sustvest. "
              "Arrays Ingenieria (Ingenieria) is a solar EPC and installation MSME with an all ex-army team.")


def koomber_video_ld():
    return [{"@context": "https://schema.org", "@type": "VideoObject", "name": cap, "description": cap + "." + VIDEO_DESC,
             "embedUrl": f"{SITE_URL}/project-koomber-tea-estate-595kwp-solar-cm-inauguration.html#videos",
             "contentLocation": {"@type": "Place", "name": "Koomber Tea Estate, Cachar, Assam"},
             "contentUrl": f"{SITE_URL}/{src}", "thumbnailUrl": f"{SITE_URL}/{poster}", "uploadDate": ist("2026-10-01"),
             "duration": dur, "publisher": {"@id": SITE_URL + "/#organization"}} for src, poster, cap, dur, _ in KOOMBER_VIDEOS]


KOOMBER_CASE = "project-koomber-tea-estate-595kwp-solar-cm-inauguration.html"


def render_hero_cm():
    """Home hero, right side (below the buttons on phones): the plant the Chief Minister inaugurated.
    The home page gives the honour, not the date (owner, 31 December 2026); the date is on the project's own page."""
    src, alt = KOOMBER_ALBUM[0]
    return f"""<a class="hero-cm" href="{KOOMBER_CASE}">
      <span class="hero-cm__pic"><img src="{src}" alt="{esc(alt)}" data-eager="hero" /><span class="cm-badge">Inaugurated by the<b>Hon'ble Chief Minister of Assam</b></span></span>
      <span class="hero-cm__txt">
        <span class="hero-cm__t">595 kWp solar plant at Koomber Tea Estate</span>
        <span class="hero-cm__s">Dr Himanta Biswa Sarma cuts the ribbon on the plant our <span class="nobr">ex-army</span> team installed.</span>
        <span class="hero-cm__go">See the Inauguration {ARROW_SVG}</span>
      </span>
    </a>"""


def render_hero_new():
    """Home hero: one line about the newest plant (LATEST in content.py)."""
    return f'<a class="hero__new" href="{LATEST[0]}"><b>New</b><span>{esc(LATEST[1])}</span>{ARROW_SVG}</a>'


def render_cm_showcase(home=False):
    """The inauguration block. home: no date, no videos and no second headline, because the section's own heading says it already."""
    case = KOOMBER_CASE
    pics = KOOMBER_ALBUM[:4]
    badge = f'<span class="cm-badge"><b>{"595 kWp" if home else "1 Oct 2026"}</b>Koomber Tea Estate, Assam</span>'
    mosaic = "".join(f'<div class="cm-pic cm-pic--{i}" data-full="{src}" data-gallery="cm-show" data-caption="{esc(alt)}"><img src="{src}" alt="{esc(alt)}" data-eager="1" />{badge if i == 0 else ""}</div>'
                     for i, (src, alt) in enumerate(pics))
    chips = "".join(f'<a class="cm-chip" href="{u}" target="_blank" rel="noopener">{PLATFORM_ICON.get(n, "")}<span>{esc(lbl)}</span></a>' for lbl, n, u in [
        ("CM's Office on X", "X", "https://x.com/CMOfficeAssam/status/2105545750054928662"),
        ("CM's Office on Facebook", "Facebook", "https://www.facebook.com/cmofficeassam/photos/d41d8cd9/1422387263413542/?set=a.302403535411926"),
        ("MLA Kaushik Rai on X", "X", "https://x.com/iKaushikRai/status/2105642116089008488"),
        ("MLA Kaushik Rai on Facebook", "Facebook", "https://www.facebook.com/100065189221572/posts/pfbid0MmznkBYfeKxNF66pmnNDk3iEFfGnY1wan7LNwMDm4316vznz3bg86ZkZwAgdjheHl/"),
        ("MLA Rajdeep Goala on X", "X", "https://x.com/RajdeepGoala14/status/2105730931860574342"),
        ("MLA Rajdeep Goala on Facebook", "Facebook", "https://www.facebook.com/100063684971835/posts/1732055695593913/"),
        ("MLA Pallab Lochan Das on X", "X", "https://x.com/pallablochandas/status/2105636063217885672"),
        ("The Sentinel", "", "https://www.sentinelassam.com/breakingnews/assam-himanta-biswa-sarma-inaugurates-595-kwp-solar-plant-at-koomber-tea-estate"),
        ("The Sentinel on Instagram", "Instagram", "https://www.instagram.com/p/Dd89-ViDQcG/"),
        ("The Sentinel on Facebook", "Facebook", "https://www.facebook.com/100066523279937/posts/pfbid05Ug3kevPqUdUBp7ZyFbD8Eix3hYRzu78MVR8yNixHt17o5B3cShMNFXW1o4Mw1Y8l/")])
    rai = next(c for c in COVERAGE if c["id"] == "kaushik-rai-koomber")
    goala = next(c for c in COVERAGE if c["id"] == "rajdeep-goala-koomber")
    head = ("<h3>The 595 kWp solar plant at Koomber Tea Estate, Cachar</h3>" if home else
            """<span class="cm-kicker">Inaugurated by the Hon'ble Chief Minister of Assam</span>
        <h3>Dr Himanta Biswa Sarma opens the 595 kWp solar plant we installed at Koomber Tea Estate</h3>""")
    # without the videos on the page, a button leads to the video's own page
    watch = "" if not home else f'<a class="btn btn--sun" href="video-koomber-cm-ribbon-cutting.html">{PLAY_SVG} Watch the Ribbon-Cutting</a>'
    return f"""<div class="cm-show">
      <div class="cm-mosaic reveal">{mosaic}</div>
      <div class="cm-text reveal" data-d="1">
        {head}
        <p>Part of the 3.11 MW Goodricke Tea Estates Solar Programme with Tata Power Renewable Energy and Sustvest, with Arrays Ingenieria as installation partner.</p>
        <blockquote class="cm-quote"><p>“{esc(rai['quote'])}”</p><cite>{esc(rai['outlet'])}, on X and Facebook</cite></blockquote>
        <blockquote class="cm-quote"><p>“{esc(goala['quote'])}”</p><cite>{esc(goala['outlet'])}, on X and Facebook</cite></blockquote>
        <div class="cm-cta">{watch}<a class="btn btn--outline" href="{case}">See the Inauguration {ARROW_SVG}</a><a class="btn btn--ghost" href="{case}#album">Photo Album ({len(KOOMBER_ALBUM)})</a></div>
      </div>
      <div class="cm-chips reveal"><span>Shared and reported by</span>{chips}</div>
    </div>""" + (f"""
    <div class="kv-head reveal"><span class="cm-kicker">Watch</span><b>The inauguration on video</b></div>
    {render_koomber_videos()}""" if not home else "")


def render_track_record():
    rows = "".join(f"<tr><td>{esc(y)}</td><th scope=\"row\">{esc(site)}</th><td>{esc(cap)}</td><td>{esc(st)}</td><td>{esc(scope)}</td></tr>"
                   for y, site, cap, st, scope in sorted(TRACK_RECORD, key=lambda r: r[0][:4], reverse=True))
    return f"""<div class="tr-wrap reveal" tabindex="0" role="region" aria-label="Work experience table">
      <table class="tr-table">
        <thead><tr><th scope="col">Year</th><th scope="col">Site</th><th scope="col">Capacity</th><th scope="col">State</th><th scope="col">Our scope</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
    </div>"""



# Partners strip: EPC majors and developers first, then the plant owners we have built for (all documented on the site).
PARTNERS = ["Tata Power Renewable Energy", "Tata Power Solar", "Goodricke", "Sustvest", "Jay Shree Tea (BK Birla Group)", "M.K. Shah Exports",
            "Tata Motors", "Tata Steel", "Tata Consumer Products", "Super Smelters", "DCM Textile", "SECI", "Noida International Airport (YIAPL)",
            "Apar Industries", "Rossell India", "Amalgamated Plantations", "SRMB Steel", "Bharat Petroleum"]


def render_partners():
    names = "".join(f"<span>{esc(n)}</span>" for n in PARTNERS)
    plain = ", ".join(PARTNERS)
    return f"""<section class="partners" id="partners" aria-label="Clients and partners">
  <div class="container"><p class="partners__label">Trusted by India's leading EPC majors, developers and plant owners</p><p class="sr-only">Clients and partners: {esc(plain)}.</p></div>
  <div class="marquee" aria-hidden="true">
    <div class="marquee__track">{names}</div>
    <div class="marquee__track">{names}</div>
  </div>
</section>"""


BLOCKS = {
    "hero-cm": render_hero_cm,
    "hero-new": render_hero_new,
    "team": lambda: render_team(),
    "quality-detail": lambda: render_quality_detail(),
    "certificate-table": lambda: render_certificate_table(),
    "contact-detail": lambda: render_contact_detail(),
    "hero-team": lambda: HERO_TEAM,
    "price": lambda: render_price_text(),
    "payback": lambda: render_payback_text(),
    "partners": render_partners,
    "track-record": render_track_record,
    "press-tv": lambda: render_tv(),
    "press-print": render_press,
    "press-clients": render_clients,
    "press-home": render_home_news,
    "press-band": render_press_band,
    "videos": lambda: render_tv(with_ids=False),
    "leader-quotes": render_leader_quotes,
    "leader-grid": render_leader_grid,
    "national-facts": render_national_facts,
    "schemes": render_schemes,
    "policy-dates": render_policy_dates,
    "scheme-guides": render_scheme_guides,
    "guides-home": lambda: '<div class="art-grid-cards">' + "".join(art_card(a, i) for i, a in enumerate(ARTICLES[:6])) + "</div>",
    "timeline": render_timeline,
    "cm-showcase": render_cm_showcase,
    "cm-showcase-home": lambda: render_cm_showcase(home=True),
    "koomber-videos": render_koomber_videos,
    "press-official": render_official,
    "industries": lambda: render_industry_grid(),
    "tea-detail": lambda: render_tea_detail(),
    "tea-scene": lambda: scene_section(IND.TEA, industry_jump(IND.TEA)),
    "tea-film": lambda: render_film(KOILAMARI_FILM),
    "states": lambda: render_state_grid(),
    "state-table": lambda: render_state_table(),
    "panchamrit": render_panchamrit,
}


# ------------------------------------------------------ generated pages ----
def page_shell(page_key, body, og_image, og_alt, ld=None, extra_head="", script=""):
    """A complete page; the build fills in title, meta, canonical and header/footer.
    script: the page's own file, loaded after main.js because it uses its functions."""
    own = f'<script src="assets/js/{script}?v={ASSET_VERSION}"></script>\n' if script else ""
    ld_html = "".join('<script type="application/ld+json">\n' + json.dumps(x, ensure_ascii=False, indent=2) + "\n</script>\n"
                      for x in (ld or []))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<meta name="theme-color" content="#0f7a57" />
<title>x</title>
<meta property="og:image" content="{SITE_URL}/{og_image}" />
<meta property="og:image:alt" content="{esc(og_alt)}" />
<link rel="icon" type="image/png" sizes="32x32" href="assets/img/favicon-32.png" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Poppins:wght@500;600;700;800&display=swap" rel="stylesheet" />
<link rel="stylesheet" href="assets/css/style.css?v={ASSET_VERSION}" />
{extra_head}{ld_html}</head>
<body data-page="{page_key}">
<!-- build:header --><!-- /build:header -->

{body}

<!-- build:footer --><!-- /build:footer -->
<script src="assets/js/components.js?v={ASSET_VERSION}"></script>
<script src="assets/js/main.js?v={ASSET_VERSION}"></script>
{own}</body>
</html>
"""


# The entire team is ex-army (the owner's words). How a site is run is what /quality-safety/ and /how-it-works/ say.
HERO_TEAM = '<p class="hero-team"><b>All Ex-Army Team</b><span>ISO 9001 · 14001 · 45001</span></p>'
TEAM_POINTS = [
    ('<circle cx="10" cy="8" r="4"/><path d="M3 21v-1a7 7 0 0 1 10.5-6.06"/><path d="m15.5 18.5 2 2 4-4"/>',
     "One Person in Charge", "A named site lead runs your job, with direct access to our leadership."),
    ('<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/><path d="m9 15.5 2 2 4-4"/>',
     "A Plan for Every Day", "Work follows a written programme, agreed with you and reviewed daily."),
    ('<path d="M12 3 4.5 6v5.5c0 4.6 3.1 8 7.5 9.5 4.4-1.5 7.5-4.9 7.5-9.5V6L12 3z"/><path d="m9 12 2 2 4-4"/>',
     "Safety Without Shortcuts", "Method statements, a site safety plan and the right protective gear, under our ISO 45001 system."),
    ('<path d="M13 2 4 14h7l-1 8 9-12h-7l1-8z"/>',
     "Checked Before Switch-On", "Foundations, structure, cables and earthing are inspected as they go up. Then the plant is tested."),
]
TEAM_ROW = ("Our team", "All ex-army")


def render_team_card(tag="h2"):
    points = "".join(
        f'<li><span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{icon}</svg></span>'
        f"<span><b>{head}</b>{text}</span></li>" for icon, head, text in TEAM_POINTS)
    return f"""<div class="team-card reveal">
      <div class="team-card__txt"><span class="eyebrow">Discipline on Every Site</span>
        <{tag}>Our Entire Team <span class="text-sun nobr">Is Ex-Army</span></{tag}>
        <p>Lt. Gen. A.R. Prasad (Retd), former Signal Officer-in-Chief of the Indian Army, founded the company and leads it. We run a solar site the way we were trained to run an operation: plan it, brief it, do it safely, check it, hand it over.</p>
        <a class="btn btn--ghost" href="ex-servicemen-led-msme.html">Meet Our Ex-Army Team {ARROW_SVG}</a></div>
      <ul class="team-card__pts">{points}</ul>
    </div>"""


def render_team():
    return f"""<section class="section team-sec">
  <div class="container">
    {render_team_card()}
  </div>
</section>"""


def page_hero(img, alt, eyebrow, h1, lead, crumbs, photo="", team=False):
    """photo: a short line that says where the picture was taken, for pages about another place. team: add the ex-army line."""
    trail = '<a href="/">Home</a>' + "".join(
        f'<span>/</span><a href="{href}">{esc(name)}</a>' if href else f"<span>/</span>{esc(name)}" for name, href in crumbs)
    credit = f'\n  <p class="page-hero__photo">Photo: {photo}</p>' if photo else ""
    return f"""<section class="page-hero">
  <div class="page-hero__bg"><img src="{img}" alt="{esc(alt)}" /></div>
  <div class="container">
    <span class="eyebrow">{eyebrow}</span>
    <h1>{h1}</h1>
    <p>{lead}</p>{HERO_TEAM if team else ""}
    <nav class="breadcrumb" aria-label="Breadcrumb">{trail}</nav>
  </div>{credit}
</section>"""


PAGE_TITLES = {}  # filled lazily: file -> short label used for related links


def page_label(fname):
    return {"service-ground-mount.html": "Ground-Mount Solar", "service-rooftop.html": "Rooftop Solar",
            "service-epc.html": "EPC Turnkey", "service-piling.html": "Pile Foundations",
            "service-civil.html": "Civil Works & Fencing", "service-om.html": "O&M & Support",
            "capex-solar-epc.html": "CAPEX Solar EPC", "solar-installation-commissioning.html": "Installation & Commissioning",
            "solar-for-tea-estates.html": "Solar for Tea Estates"}.get(fname, PAGES[fname]["crumb"])


def case_card(p, d=0):
    img, alt = p["photos"][0] if p["photos"] else (p["hero"], p.get("hero_alt") or p["name"])
    return (f'<a class="case-card reveal" data-d="{d % 3}" href="{p["file"]}"><span class="cc-img"><img src="{img}" alt="{esc(alt)}" /></span>'
            f'<span class="cc-body"><span class="cc-tag">{esc(p["tag"])}</span><b>{esc(p["name"])}</b>'
            f'<span class="cc-meta">{esc(p["capacity"])} · {esc(p["location"])}</span>'
            f'<span class="cc-go">Read the case study {ARROW_SVG}</span></span></a>')


def render_case_cards(service=None, exclude=None, limit=None):
    items = [p for p in PROJECTS if (not service or service in p["services"]) and p["file"] != exclude]
    items = items[:limit] if limit else items
    return '<div class="case-grid">\n      ' + "\n      ".join(case_card(p, i) for i, p in enumerate(items)) + "\n    </div>"


def coverage_mini(ids):
    out = []
    for c in COVERAGE:
        if c["id"] in ids:
            out.append(f'<a class="cov-mini" href="recognition.html#{c["id"]}"><span class="press-kind">{KIND_LABEL[c["kind"]]}</span>'
                       f'<b>{esc(c["outlet"])}</b>{time_tag(c["date"])}<span class="cov-h">{esc(c["headline"])}</span></a>')
    return "".join(out)


# Standard installation & commissioning scope on our I&C contracts with EPC majors, grouped for reading.
IC_SCOPE = {
    "ground": [
        ("Civil works", ["Earth-pit chambers and covers (RCC/PCC)", "Foundations for inverters, ACDB, ITB and accessories", "Cable trenches", "Cube tests to validate concrete strength"]),
        ("Mechanical", ["Module mounting structure installation", "Module installation and interconnection", "Canopies for wall-mounted inverters and junction boxes"]),
        ("DC side", ["String wiring from modules to inverters, tagged and identified", "DC cables in conduit or tray", "MC4 connectors crimped male and female", "Array junction boxes"]),
        ("AC side and protection", ["Inverters and inverter terminal boxes", "AC distribution board (ACDB)", "LT AC cables in trays to the approved layout", "Reverse power relays installed and commissioned"]),
        ("Earthing and lightning", ["Earth electrodes and pits", "Earthing strips for structures, inverters and ACDB, including welding", "Lightning arrestors"]),
        ("Monitoring and cleaning", ["Data monitoring system (SCADA / power manager)", "Module cleaning system with pump and motor", "DWC pipe for RS485 communication cable"]),
        ("Safety and handover", ["Safety lines and safety posters", "Material unloading, storage under covers and care until handover", "Third-party validation of tools where required", "Testing, commissioning and handover"]),
    ],
    "rooftop": [
        ("Civil works", ["Earth-pit chambers and covers (RCC/PCC)", "Foundations for inverters, ACDB, ITB and accessories", "Cable trenches at ground level"]),
        ("Mechanical", ["Lifting and handling of all material to the roof", "Module mounting structure installation on the sheet roof", "Module installation and interconnection", "Canopies for wall-mounted inverters and junction boxes"]),
        ("DC side", ["String wiring from modules to inverters, tagged and identified", "DC cables in conduit or tray", "MC4 connectors crimped male and female", "Array junction boxes"]),
        ("AC side and protection", ["Inverters and inverter terminal boxes", "AC distribution board (ACDB)", "LT AC cables in trays to the approved layout", "Reverse power relays installed and commissioned"]),
        ("Earthing and lightning", ["Earth electrodes and pits", "Earthing strips for structures, inverters and ACDB, including welding", "Lightning arrestors"]),
        ("Roof safety and access", ["Skylight safety mesh", "Walkways and hand rails", "Safety lifelines for workers", "Scaffolding for installation"]),
        ("Monitoring, cleaning and handover", ["Data monitoring system (SCADA / power manager)", "Module cleaning system with pump and motor", "Safety posters, storage under covers and care until handover", "Testing, commissioning and handover"]),
    ],
}


def render_project_detail(p):
    out = ""
    if p.get("phases"):
        items = "".join(f'<li class="tl-item tl-{"l" if i % 2 == 0 else "r"} reveal"><span class="tl-dot" aria-hidden="true"></span>'
                        f'<div class="tl-card"><time>{esc(w)}</time><h3>{esc(t)}</h3><p>{esc(x)}</p></div></li>'
                        for i, (w, t, x) in enumerate(p["phases"]))
        out += f"""
<section class="section">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Project Timeline</span><h2>How the Project <span class="text-grad">Unfolded</span></h2><p>The work, stage by stage, as it was ordered and delivered.</p></div>
    <ol class="timeline" data-timeline>{items}</ol>
  </div>
</section>"""
    if p.get("detail"):
        cards = "".join(f'<div class="pd-card reveal" data-d="{i % 3}"><h3>{esc(h)}</h3><p>{esc(t)}</p></div>' for i, (h, t) in enumerate(p["detail"]))
        out += f"""
<section class="section section--soft">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">On Site</span><h2>Challenges and <span class="text-grad">How We Handled Them</span></h2></div>
    <div class="pd-grid">{cards}</div>
  </div>
</section>"""
    if p.get("ic_scope"):
        groups = "".join(f'<div class="ic-group reveal" data-d="{i % 3}"><h3>{esc(g)}</h3><ul>' + "".join(f"<li>{esc(x)}</li>" for x in items) + "</ul></div>"
                         for i, (g, items) in enumerate(IC_SCOPE[p["ic_scope"]]))
        out += f"""
<section class="section">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Installation &amp; Commissioning</span><h2>What Our I&amp;C Scope <span class="text-grad">Covered</span></h2><p>The standard {"rooftop" if p["ic_scope"] == "rooftop" else "ground-mount"} installation &amp; commissioning scope we deliver to EPC majors' specifications, after the mandatory quality and safety training and contractor safety sign-off.</p></div>
    <div class="ic-grid">{groups}</div>
    <div class="section-cta reveal"><a class="btn btn--outline" href="solar-plant-commissioning-checklist.html">The Full Commissioning Checklist</a><a class="btn btn--outline" href="solar-installation-commissioning.html">Our I&amp;C Service {ARROW_SVG}</a></div>
  </div>
</section>"""
    return out


def render_project_page(p):
    facts = [("Capacity", p["capacity"]), ("Plant type", p["kind"]), ("Location", p["location"]), ("Client", p["client"]),
             ("Partner / programme", p["partner"]), ("Our role", p["role"]), ("Year", p["year"])]
    specs = "".join(f'<div class="spec"><span>{k}</span><b>{esc(v)}</b></div>' for k, v in facts if v)
    body = "".join(f"\n      <p>{esc(x)}</p>" for x in p["body"])
    scope = "".join(f'\n        <li><span class="tick"></span>{esc(x)}</li>' for x in p["scope"])
    photos = ""
    if p["photos"]:
        photos = '\n      <h3>Photos</h3>\n      <div class="detail-photos">' + "".join(
            f'<div class="ph" data-full="{src}" data-gallery="case" data-caption="{esc(alt)}"><img src="{src}" alt="{esc(alt)}" /></div>'
            for src, alt in p["photos"]) + "</div>"
    docs = ""
    if p["docs"]:
        docs = f"""
<section class="section section--soft">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Documents</span><h2>Orders, Certificates &amp; <span class="text-grad">Press</span></h2><p>The documents behind this case study. Tap to view full size.</p></div>
    <div class="clip-grid">""" + "".join(
            f'\n      <div class="clip reveal" data-full="{src}" data-gallery="docs" data-caption="{esc(cap)}"><img src="{src}" alt="{esc(cap)}, Arrays Ingenieria" /><div class="ccap">{esc(cap)}</div></div>'
            for src, cap in p["docs"]) + "\n    </div>\n  </div>\n</section>"
    cov = ""
    if p["coverage"]:
        cov = f'\n      <h3>In the news</h3>\n      <div class="cov-list">{coverage_mini(p["coverage"])}</div>'
    impact = ""
    if p.get("impact"):
        im = p["impact"]
        paras = "".join(f"<p>{esc(x)}</p>" for x in im["paras"])
        srcs = "; ".join(f'<a href="{u}" target="_blank" rel="noopener">{esc(n)}</a>' for n, u in im["sources"])
        impact = f"""
<section class="section section--news impact-band">
  <div class="container">
    <div class="impact reveal"><span class="eyebrow">Why It Matters</span><h2>{esc(im['heading'])}</h2>{paras}<p class="src-note">Sources: {srcs}.</p></div>
  </div>
</section>"""
    extra = ""
    if p.get("official"):
        extra += f"""
<section class="section section--news" id="official">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">On Official Handles</span><h2>As Posted on <span class="text-sun">Official Handles</span></h2><p>The inauguration as posted by the Chief Minister's Office, MLAs Kaushik Rai and Rajdeep Goala, and The Sentinel, shown as the original posts.</p></div>
    {render_official(p["official"] + p["coverage"], with_ids=False)}
  </div>
</section>"""
    if p.get("people"):
        ppl = "".join(f'<li><span class="tick"></span>{esc(x)}</li>' for x in p["people"])
        extra += f"""
<section class="section">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Present at the Inauguration</span><h2>Leaders Who <span class="text-grad">Joined the Chief Minister</span></h2></div>
    <ul class="detail-list people-list reveal">{ppl}</ul>
  </div>
</section>"""
    if p.get("videos"):
        extra += f"""
<section class="section section--news" id="videos">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Video</span><h2>The Inauguration <span class="text-sun">on Video</span></h2><p>The Chief Minister of Assam inaugurates the plant, 1 October 2026.</p></div>
    {render_koomber_videos()}{yt_block(p["coverage"])}
  </div>
</section>"""
    if p.get("film"):
        extra += f"""
<section class="section section--news" id="film">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Video</span><h2>{esc(p["film_title"][0])} <span class="text-sun">{esc(p["film_title"][1])}</span></h2><p>{esc(p["film_lead"])}</p></div>
    {render_film(p["film"], True)}
  </div>
</section>"""
    if p.get("album"):
        album_h = p.get("album_title") or ("The Inauguration", "in Pictures")
        figs = "\n".join(f'      <figure class="g-item reveal" data-full="{src}" data-gallery="album" data-caption="{esc(alt)}"><img src="{src}" alt="{esc(alt)}" /><figcaption>{esc(alt)}</figcaption></figure>' for src, alt in p["album"])
        extra += f"""
<section class="section section--soft" id="album">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Photo Album</span><h2>{esc(album_h[0])} <span class="text-grad">{esc(album_h[1])}</span></h2><p>{esc(p.get("album_lead", ""))} Tap any photo to view it full size.</p></div>
    <div class="gallery-grid captioned">
{figs}
    </div>
  </div>
</section>"""
    sector, state = EX.PROJECTS[p["file"]]
    links = {f: page_label(f) for f in p["services"]}
    links.setdefault(f"solar-for-{sector}.html", "Solar for " + page_label(f"solar-for-{sector}.html"))
    links[state_page(state)] = f"Solar EPC in {state}"
    related = "".join(f'<a href="{f}">{esc(label)}</a>' for f, label in links.items())
    others = [q for q in PROJECTS if q["file"] != p["file"]]
    same = [q for q in others if q["cat"] == p["cat"]] + [q for q in others if q["cat"] != p["cat"]]
    hero_alt = p.get("hero_alt") or next((a for s, a in p["photos"] if s == p["hero"]), p["name"])
    body_html = page_hero(p["hero"], hero_alt, f"Case Study · {esc(p['tag'])}", esc(p["name"]), esc(p["intro"]),
                          [("Projects", "projects.html"), (p["short"], None)]) + f"""

<section class="section">
  <div class="container detail-grid">
    <div class="detail-body reveal">
      <span class="eyebrow">The Project</span>
      <h2>About the {esc(p['short'].split(' · ')[0])} project</h2>{body}
      <h3>Our scope of work</h3>
      <ul class="detail-list">{scope}
      </ul>{cov}{photos}
    </div>
    <aside class="detail-aside reveal" data-d="1">
      <div class="aside-card">
        <h2 class="aside-h">Project facts</h2>
        {specs}
      </div>
      <div class="aside-card cta">
        <h2 class="aside-h">Planning a similar project?</h2>
        <p>Talk to our ex-army team about EPC, installation &amp; commissioning or civil works.</p>
        <a class="btn btn--sun" href="free-solar-quote.html" style="width:100%;">Get a Free Quote</a>
      </div>
    </aside>
  </div>
</section>
{impact}{render_project_detail(p)}{extra}{docs}
<section class="section">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Related</span><h2>Services, Industry <span class="text-grad">and State</span></h2></div>
    <div class="svc-other reveal">{related}<a href="projects.html">All Projects &rarr;</a></div>
  </div>
</section>

<section class="section section--soft">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">More Case Studies</span><h2>Other Projects by <span class="text-grad">Arrays Ingenieria</span></h2></div>
    <div class="case-grid">{"".join(case_card(q, i) for i, q in enumerate(same[:3]))}</div>
  </div>
</section>"""
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": p["name"], "url": SITE_URL + "/" + p["file"],
           "description": p["desc"], "primaryImageOfPage": f"{SITE_URL}/{p['hero']}",
           "about": {"@type": "Place", "name": p["location"]},
           "mentions": [{"@type": "Organization", "name": x} for x in (p["client"], p["partner"]) if x],
           "publisher": {"@id": SITE_URL + "/#organization"}}]
    links = [c for c in COVERAGE if c["id"] in p["coverage"] + p.get("official", [])]
    if links:
        ld[0]["citation"] = [c.get("url") or c["links"][0][1] for c in links if c.get("url") or c.get("links")]
        ld[0]["subjectOf"] = [u for c in links for _, u, *_ in (c.get("links") or []) + (c.get("also") or [])]
    if p.get("album"):
        ld.append({"@context": "https://schema.org", "@type": "ImageGallery", "name": f"{p['name']}: {'photos' if p.get('album_title') else 'inauguration photos'}",
                   "url": f"{SITE_URL}{page_url(p['file'])}#album", "creator": image_rights()["creator"],
                   "image": [{"@type": "ImageObject", "contentUrl": f"{SITE_URL}/{src}", "caption": alt, **image_rights()}
                             for src, alt in p["album"]]})
    if p.get("videos"):
        pass  # the inauguration videos are marked up on their own watch pages (see WATCH)
        # the inauguration is described through the people it involved (it was an invitation-only event,
        # so Event markup, which Google reads as a public, ticketed event, does not fit)
        ld[0]["mentions"] += [
                       {"@type": "Person", "name": "Dr Himanta Biswa Sarma", "jobTitle": "Chief Minister of Assam",
                        "sameAs": ["https://x.com/himantabiswa"]},
                       {"@type": "Person", "name": "Shri Kaushik Rai", "jobTitle": "MLA, Lakhipur",
                        "sameAs": ["https://x.com/iKaushikRai"],
                        "subjectOf": "https://x.com/iKaushikRai/status/2105642116089008488"},
                       {"@type": "Person", "name": "Shri Rajdeep Goala", "jobTitle": "MLA, Udharbond",
                        "sameAs": ["https://x.com/RajdeepGoala14"],
                        "subjectOf": "https://x.com/RajdeepGoala14/status/2105730931860574342"},
                       {"@type": "Person", "name": "Shri Krishnendu Paul", "jobTitle": "Minister of Public Health Engineering and MLA, Patharkandi"},
                       {"@type": "Person", "name": "Dr Rajdeep Roy", "jobTitle": "MLA, Silchar"},
                       {"@type": "Person", "name": "Shri Pallab Lochan Das", "jobTitle": "MLA, Biswanath",
                        "sameAs": ["https://x.com/pallablochandas"],
                        "subjectOf": "https://x.com/pallablochandas/status/2105636063217885672"}]
        ld[0]["contentLocation"] = {"@type": "Place", "name": "Koomber Tea Estate",
                                    "address": {"@type": "PostalAddress", "addressRegion": "Assam", "addressLocality": "Cachar", "addressCountry": "IN"}}
    return page_shell("projects", body_html, p["hero"], hero_alt, ld)


def render_faq_page():
    items = "".join(f'\n      <details class="faq"{" open" if i == 0 else ""}><summary>{esc(q)}</summary><div class="faq-a">{esc(a)}</div></details>'
                    for i, (q, a) in enumerate(FAQ))
    ld = [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]
    body = page_hero("assets/photos/arrays-ingenieria-towkok-tea-estate-535kwp-ground-mount-solar-assam.jpg", "Towkok Tea Estate solar plant in Assam built by Arrays Ingenieria",
                     "Solar EPC, Answered", 'Frequently Asked <span class="text-sun">Questions</span>',
                     "What we do, how the CAPEX model works, what installation &amp; commissioning covers, and how to start a project with us.",
                     [("FAQ", None)]) + f"""

<section class="section">
  <div class="container">
    <div class="faq-list reveal">{items}
    </div>
    <div class="section-cta reveal"><a class="btn btn--sun" href="contact.html">Ask Us Anything {ARROW_SVG}</a><a class="btn btn--outline" href="solar-glossary.html">Solar Glossary</a></div>
  </div>
</section>

{render_explore("faq.html")}"""
    return page_shell("faq", body, "assets/photos/arrays-ingenieria-towkok-tea-estate-535kwp-ground-mount-solar-assam.jpg", "Towkok Tea Estate solar plant by Arrays Ingenieria", ld)


# ------------------------------------------------------------ articles ----
def art_slug(text):
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", text).lower()).strip("-")[:60]


def art_words(a):
    def flat(b):
        if isinstance(b, str):
            return b
        return " ".join(flat(x) if isinstance(x, (str, tuple, list)) else "" for x in b[1:])
    txt = " ".join(flat(b) for sec in a["sections"] for b in sec["blocks"]) + " " + " ".join(q + " " + ans for q, ans in a["faq"])
    return len(re.sub(r"<[^>]+>", " ", txt).split())


def art_block(b):
    """One block of an article body. A plain string is a paragraph (it may contain inline HTML)."""
    if isinstance(b, str):
        return f"\n        <p>{b}</p>"
    kind = b[0]
    if kind == "h3":
        return f'\n        <h3 id="{art_slug(b[1])}">{b[1]}</h3>'
    if kind in ("ul", "ol"):
        return f"\n        <{kind} class=\"art-list\">" + "".join(f"<li>{x}</li>" for x in b[1]) + f"</{kind}>"
    if kind == "table":
        _, caption, head, rows, *cls = b
        th = "".join(f'<th scope="col">{h}</th>' for h in head)
        if not cls and len(head) > 2:
            cls = ["stack"]  # on phones each row becomes a small card, and data-l puts the column's name in front of its cell
        label = [f' data-l="{esc(re.sub("<[^>]+>", "", h))}"' if "stack" in cls else "" for h in head]
        trs = "".join("<tr>" + "".join((f'<th scope="row">{c}</th>' if i == 0 else f"<td{label[i]}>{c}</td>") for i, c in enumerate(r)) + "</tr>" for r in rows)
        return (f'\n        <div class="{" ".join(["art-table"] + cls)}" tabindex="0" role="region" aria-label="{esc(re.sub("<[^>]+>", "", caption))}"><table>'
                f"<caption>{caption}</caption><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>")
    if kind == "note":
        _, title, text = b
        return f'\n        <aside class="art-note"><b>{title}</b><p>{text}</p></aside>'
    if kind == "warn":
        _, title, text = b
        return f'\n        <aside class="art-note art-note--warn"><b>{title}</b><p>{text}</p></aside>'
    if kind == "fig":
        _, src, alt, cap = b
        return (f'\n        <figure class="art-fig" data-full="{src}" data-gallery="article" data-caption="{esc(cap)}">'
                f'<img src="{src}" alt="{esc(alt)}" /><figcaption>{cap}</figcaption></figure>')
    if kind == "yt":
        c = next(x for x in COVERAGE if x["id"] == b[1])
        return '\n        <div class="art-video">' + yt_card(c, with_id=False) + "</div>"
    if kind == "stats":
        return '\n        <div class="art-stats">' + "".join(f"<div><b>{n}</b><span>{l}</span></div>" for n, l in b[1]) + "</div>"
    if kind == "steps":
        return '\n        <ol class="art-steps">' + "".join(f"<li><b>{t}</b><span>{x}</span></li>" for t, x in b[1]) + "</ol>"
    if kind == "quote":
        _, text, cite = b
        return f"\n        <blockquote class=\"art-quote\"><p>{text}</p><cite>{cite}</cite></blockquote>"
    if kind == "examples":
        by_file = {e["file"]: e for e in [IND.TEA] + IND.INDUSTRIES}
        rows = []
        for e in (by_file[f] for f in b[2]):
            ex = e["example"]
            x = SD.fit(**(ST.example_args(e) if ex.get("city") else ex["fit"]))["nm"]
            rows.append([f'<a href="{e["file"]}#example">{ex["who"]}</a><br>{x["size"]:,} kWp', rs(x["saving"]), f'{half(x["payback"])} years'])
        return art_block(("table", b[1], ["Site and plant", "Saves in year one", "Payback"], rows, "fit"))
    if kind == "cta":  # ("cta", text) or ("cta", text, button label, link)
        label, href = b[2:] or ("Get a Free Solar Quote", "free-solar-quote.html")
        return f'\n        <div class="art-cta"><p>{b[1]}</p><a class="btn btn--sun" href="{href}">{label} {ARROW_SVG}</a></div>'
    raise ValueError(f"unknown article block {kind}")


def art_card(a, d=0, cls="art-card"):
    return (f'<a class="{cls} reveal" data-d="{d % 3}" href="{a["file"]}" data-tag="{art_slug(a["tag"])}"><span class="ac-img"><img src="{a["hero"][0]}" alt="{esc(a["hero"][1])}" /></span>'
            f'<span class="ac-body"><span class="ins-tag">{esc(a["tag"])}</span><b>{esc(a["title"])}</b><span class="ins-sum">{esc(a["summary"])}</span>'
            f'<span class="ins-meta">{max(3, round(art_words(a) / 220))} min read · Updated {fmt_date(a["updated"])} {ARROW_SVG}</span></span></a>')


def render_article_page(a):
    words = art_words(a)
    mins = max(3, round(words / 220))
    toc = "".join(f'<li><a href="#{art_slug(sec["h"])}">{sec["h"]}</a></li>' for sec in a["sections"])
    toc += '<li><a href="#faq">Frequently asked questions</a></li><li><a href="#sources">Sources</a></li>'
    keys = "".join(f"<li>{t}</li>" for t in a["takeaways"])
    secs = "".join(f'\n      <section class="art-sec" id="{art_slug(sec["h"])}">\n        <h2>{sec["h"]}</h2>'
                   + "".join(art_block(b) for b in sec["blocks"]) + "\n      </section>" for sec in a["sections"])
    faq = "".join(f'<details class="faq"><summary>{esc(q)}</summary><div class="faq-a">{ans}</div></details>' for q, ans in a["faq"])
    srcs = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{esc(n)}</a></li>' for n, u in a["sources"])
    related = [x for x in ARTICLES if x["file"] in a.get("related", [])] or [x for x in ARTICLES if x["tag"] == a["tag"] and x is not a]
    related = (related + [x for x in ARTICLES if x is not a and x not in related])[:3]
    cases = [p for p in PROJECTS if p["file"] in a.get("cases", [])][:3]
    services = "".join(f'<a href="{f}">{esc(page_label(f))}</a>' for f in a.get("services", []))
    cases_html = ""
    if cases:
        cases_html = f"""
<section class="section section--soft">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">From Our Sites</span><h2>Case Studies <span class="text-grad">on This Topic</span></h2><p>Real plants built by our ex-army team, with the scope of work in detail.</p></div>
    <div class="case-grid">{"".join(case_card(p, i) for i, p in enumerate(cases))}</div>
  </div>
</section>"""
    inds, states = guide_readers(a["file"])
    readers = explore_section('Who This <span class="text-grad">Matters To</span>', "The same rule plays out differently on each site. " + PAGE_TEXT,
                              inds, states, "section" if cases else "section section--soft", "By Industry and State") if inds else ""
    plain = lambda t: html.unescape(re.sub(r"<[^>]+>", "", t))
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["desc"],
           "image": [f"{SITE_URL}/{a['hero'][0]}"], "datePublished": ist(a["date"]), "dateModified": ist(a["updated"]),
           "author": {"@type": "Organization", "name": "Arrays Ingenieria engineering team", "url": SITE_URL + "/about/"},
           "publisher": {"@id": SITE_URL + "/#organization"}, "mainEntityOfPage": SITE_URL + page_url(a["file"]),
           "articleSection": a["tag"], "keywords": ", ".join(a.get("keywords", [])), "wordCount": words, "inLanguage": "en-IN",
           "about": [{"@type": "Thing", "name": k} for k in a.get("keywords", [])[:5]],
           "citation": [u for _, u in a["sources"]]},
          {"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(ans)}} for q, ans in a["faq"]]}]
    for sec in a["sections"]:
        for b in sec["blocks"]:
            if not isinstance(b, str) and b[0] == "yt":
                c = next(x for x in COVERAGE if x["id"] == b[1])
                pass  # marked up on the video's own watch page
    body = page_hero(a["hero"][0], a["hero"][1], f"Guide · {esc(a['tag'])}", a["title"], esc(a["summary"]),
                     [("Insights", "insights.html"), (a["short"], None)]) + f"""
<div class="read-progress" aria-hidden="true"><span></span></div>
<section class="section art-wrap">
  <div class="container art-grid">
    <aside class="art-toc" aria-label="On this page">
      <details open><summary>On this page</summary><ol>{toc}</ol></details>
    </aside>
    <article class="art-body prose">
      <p class="art-byline">By the <a href="about.html">Arrays Ingenieria engineering team</a> · <time datetime="{a['updated']}">Updated {fmt_date(a['updated'])}</time> · {mins} min read</p>
      <div class="ins-keys"><b>Key takeaways</b><ul>{keys}</ul></div>{secs}
      <section class="art-sec" id="faq">
        <h2>Frequently asked questions</h2>
        <div class="faq-list">{faq}</div>
      </section>
      <section class="art-sec" id="sources">
        <h2>Sources</h2>
        <ol class="art-sources">{srcs}</ol>
        <p class="art-disclaimer">This guide explains public policy in plain language for planning purposes. Rules, rates and deadlines change: confirm the current position with the notifying authority, your DISCOM and your tax adviser before you commit. Last checked {fmt_date(a['updated'])}.</p>
      </section>
      <div class="art-author"><img src="assets/img/logo-wordmark.svg" alt="Ingenieria wordmark, Arrays Ingenieria" width="160" height="40" /><p><b>About the authors.</b> Arrays Ingenieria is a solar EPC and installation &amp; commissioning company with an all ex-army team. We work Pan-India, from Assam's tea estates to industrial rooftops. <a href="ex-servicemen-led-msme.html">Our story</a> · <a href="projects.html">Our projects</a></p></div>
      {f'<div class="svc-other art-services">{services}</div>' if services else ''}
    </article>
  </div>
</section>
{cases_html}
{readers}
<section class="section{" section--soft" if bool(cases) == bool(readers) else ""}">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Keep Reading</span><h2>Related <span class="text-grad">Guides</span></h2></div>
    <div class="art-grid-cards">{"".join(art_card(x, i) for i, x in enumerate(related))}</div>
    <div class="section-cta reveal"><a class="btn btn--outline" href="insights.html">All Solar Guides</a><a class="btn btn--outline" href="solar-schemes-india.html">Government Solar Schemes {ARROW_SVG}</a></div>
  </div>
</section>"""
    return page_shell("insights", body, a["hero"][0], a["hero"][1], ld)


def profile_alt(cap):
    """'With his wife at home' -> 'Lt. Gen. A.R. Prasad (Retd), founder of Arrays Ingenieria, with his wife at home'."""
    return "Lt. Gen. A.R. Prasad (Retd), founder of Arrays Ingenieria, " + (cap if cap.split()[0] == "Breaking-news" else cap[:1].lower() + cap[1:])


def render_profile_page():
    P = PROFILE
    a = dict(sections=P.SECTIONS, faq=P.FAQ)
    words = art_words(a)
    mins = max(3, round(words / 220))
    toc = "".join(f'<li><a href="#{art_slug(sec["h"])}">{sec["h"]}</a></li>' for sec in P.SECTIONS)
    toc += '<li><a href="#photos">Photographs</a></li><li><a href="#faq">Frequently asked questions</a></li><li><a href="#sources">Sources</a></li>'
    keys = "".join(f"<li>{t}</li>" for t in P.KEYS)
    secs = "".join(f'\n      <section class="art-sec" id="{art_slug(sec["h"])}">\n        <h2>{sec["h"]}</h2>'
                   + "".join(art_block(b) for b in sec["blocks"]) + "\n      </section>" for sec in P.SECTIONS)
    photos = "".join(f'<figure class="art-fig" data-full="{src}" data-gallery="profile" data-caption="{esc(cap)}">'
                     f'<img src="{src}" alt="{esc(profile_alt(cap))}" loading="lazy" /><figcaption>{esc(cap)}</figcaption></figure>'
                     for src, cap in P.GALLERY)
    faq = "".join(f'<details class="faq"><summary>{esc(q)}</summary><div class="faq-a">{ans}</div></details>' for q, ans in P.FAQ)
    srcs = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{esc(n)}</a></li>' for n, u in P.SOURCES)
    url = SITE_URL + page_url(P.FILE)
    person = {"@type": "Person", "@id": url + "#person", "name": "Ashish Ranjan Prasad",
              "alternateName": ["Lt. Gen. A.R. Prasad", "Lt Gen AR Prasad", "Lieutenant General Ashish Ranjan Prasad"],
              "honorificPrefix": "Lt. Gen. (Retd)", "honorificSuffix": "AVSM, VSM, ADC, Ph.D",
              "jobTitle": "Founder and Chief Executive Officer", "worksFor": {"@id": SITE_URL + "/#organization"},
              # plain links: an ImageObject needs a copyright line, and the company does not own the official photos and the TV stills
              "image": [f"{SITE_URL}/{src}" for src, _ in [P.PORTRAIT] + [b[1:3] for sec in P.SECTIONS for b in sec["blocks"] if b[0] == "fig" and "prasad" in b[1]]
                        + P.GALLERY],
              "url": url, "description": P.DESC,
              "alumniOf": {"@type": "CollegeOrUniversity", "name": "Birla Institute of Technology, Mesra"},
              "award": ["Ati Vishisht Seva Medal (AVSM), 2017", "Vishisht Seva Medal (VSM), 2016"],
              "hasOccupation": [{"@type": "Occupation", "name": "Signal Officer-in-Chief, Indian Army (retired 2018)"},
                                {"@type": "Occupation", "name": "Chief Executive Officer, Arrays Ingenieria Pvt. Ltd."}],
              "memberOf": {"@type": "Organization", "name": "Indian Army, Corps of Signals"},
              "knowsAbout": ["Military communications", "Corps of Signals", "Solar EPC", "Renewable energy", "Defence and national security"],
              "subjectOf": [u for _, u in P.SOURCES[:6]]}
    plain = lambda t: html.unescape(re.sub(r"<[^>]+>", "", t))
    ld = [{"@context": "https://schema.org", "@type": "ProfilePage", "@id": url, "url": url, "name": P.TITLE,
           "description": P.DESC, "datePublished": ist(P.PUBLISHED), "dateModified": ist(P.UPDATED), "inLanguage": "en-IN",
           "isPartOf": {"@id": SITE_URL + "/#website"}, "mainEntity": person},
          {"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(ans)}} for q, ans in P.FAQ]}]
    body = page_hero(P.HERO[0], P.HERO[1], "Our Founder &amp; CEO",
                     'Lt. Gen. Ashish Ranjan Prasad (Retd), <span class="text-sun">AVSM, VSM, ADC, Ph.D</span>', esc(P.SUMMARY),
                     [("About", "about.html"), ("Lt. Gen. A.R. Prasad (Retd)", None)]) + f"""
<div class="read-progress" aria-hidden="true"><span></span></div>
<section class="section art-wrap">
  <div class="container art-grid">
    <aside class="art-toc" aria-label="On this page">
      <details open><summary>On this page</summary><ol>{toc}</ol></details>
    </aside>
    <article class="art-body prose">
      <p class="art-byline">Profile by <a href="about.html">Arrays Ingenieria</a> · <time datetime="{P.UPDATED}">Updated {fmt_date(P.UPDATED)}</time> · {mins} min read</p>
      <figure class="art-fig" data-full="{P.PORTRAIT[0]}" data-gallery="profile" data-caption="Lt. Gen. Ashish Ranjan Prasad (Retd)"><img src="{P.PORTRAIT[0]}" alt="{esc(P.PORTRAIT[1])}" /><figcaption>Lt. Gen. Ashish Ranjan Prasad (Retd), founder and CEO of Arrays Ingenieria.</figcaption></figure>
      <div class="ins-keys"><b>Key facts</b><ul>{keys}</ul></div>{secs}
      <section class="art-sec" id="photos">
        <h2>Photographs</h2>
        <p>Moments from a life of service. Tap any photo to view it full size, or see more in the <a href="gallery.html">gallery</a>.</p>
        <div class="prof-photos">{photos}</div>
      </section>
      <section class="art-sec" id="faq">
        <h2>Frequently asked questions</h2>
        <div class="faq-list">{faq}</div>
      </section>
      <section class="art-sec" id="sources">
        <h2>Sources</h2>
        <ol class="art-sources">{srcs}</ol>
        <p class="art-disclaimer">This profile draws on public reports and official honours lists, linked above. Last checked {fmt_date(P.UPDATED)}.</p>
      </section>
      <div class="svc-other art-services"><a href="leadership.html">Message from the Leadership</a><a href="ex-servicemen-led-msme.html">Our Ex-Army Team</a><a href="recognition.html#national-tv">Our Founder on National TV</a><a href="projects.html">Our Projects</a></div>
    </article>
  </div>
</section>"""
    return page_shell("about", body, P.HERO[0], P.HERO[1], ld)


def render_insights_page():
    img = "assets/photos/arrays-ingenieria-industrial-rooftop-solar-array.jpg"
    tags = []
    for a in ARTICLES:
        if a["tag"] not in tags:
            tags.append(a["tag"])
    filters = '<button class="filter active" data-art-filter="all">All guides</button>' + "".join(
        f'<button class="filter" data-art-filter="{art_slug(t)}">{esc(t)}</button>' for t in tags)
    lead, rest = ARTICLES[0], ARTICLES[1:]
    # old one-page anchors (insights/#gst-on-solar-5-percent) still land on the right card
    anchors = "".join(f'<span id="{old}" class="anchor-alias"></span>' for a in ARTICLES for old in a.get("old_ids", []))
    ld = [{"@context": "https://schema.org", "@type": "Blog", "name": "Arrays Ingenieria Solar Insights", "url": SITE_URL + "/insights/",
           "publisher": {"@id": SITE_URL + "/#organization"},
           "blogPost": [{"@type": "BlogPosting", "headline": a["title"], "description": a["desc"], "url": SITE_URL + page_url(a["file"]),
                         "datePublished": ist(a["date"]), "dateModified": ist(a["updated"]), "image": f"{SITE_URL}/{a['hero'][0]}",
                         "author": {"@id": SITE_URL + "/#organization"}, "publisher": {"@id": SITE_URL + "/#organization"}} for a in ARTICLES]}]
    body = page_hero(img, "Industrial rooftop solar array installed by Arrays Ingenieria", "Solar Power in India, Explained",
                     'Solar Insights <span class="text-sun">&amp; Guides</span>',
                     f"{len(ARTICLES)} in-depth guides from our ex-army team on India's solar policy, taxes, schemes, standards "
                     "and how to build a plant that pays back. Updated for January 2027, every figure linked to its source.", [("Insights", None)]) + f"""

<section class="section" id="guides">
  <div class="container">{anchors}
    <a class="art-feature reveal" href="{lead['file']}" data-art-feature><span class="af-img"><img src="{lead['hero'][0]}" alt="{esc(lead['hero'][1])}" /></span>
      <span class="af-body"><span class="ins-tag">Latest · {esc(lead['tag'])}</span><b>{esc(lead['title'])}</b><span>{esc(lead['summary'])}</span><span class="btn btn--outline">Read the Guide {ARROW_SVG}</span></span></a>
    <div class="filters reveal" role="group" aria-label="Filter guides by topic">{filters}</div>
    <p class="sr-only" aria-live="polite" data-art-count></p>
    <div class="art-grid-cards" data-art-grid>{art_card(lead, 0).replace('class="art-card reveal"', 'class="art-card reveal is-hidden" data-lead="1"', 1)}{"".join(art_card(a, i) for i, a in enumerate(rest))}</div>
    <p class="art-empty" data-art-empty hidden>No guides in this topic yet. <a href="insights.html">See all guides</a>.</p>
  </div>
</section>

<section class="section section--soft">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Keep Learning</span><h2>Schemes, Glossary &amp; <span class="text-grad">Case Studies</span></h2><p>Plain-English definitions, straight answers and real projects.</p></div>
    <div class="svc-other reveal"><a href="solar-schemes-india.html">Government Solar Schemes</a><a href="solar-glossary.html">Solar Glossary</a><a href="faq.html">FAQ</a><a href="capex-solar-epc.html">CAPEX Solar EPC</a><a href="solar-installation-commissioning.html">What is I&amp;C?</a><a href="projects.html#case-studies">Case Studies &rarr;</a></div>
  </div>
</section>"""
    return page_shell("insights", body, img, "Industrial rooftop solar array installed by Arrays Ingenieria", ld)


def render_glossary_page():
    terms = sorted(GLOSSARY, key=lambda t: t[0].lower())
    def slug(t):
        return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
    letters = sorted({t[0][0].upper() for t in terms})
    index = "".join(f'<a href="#letter-{l}">{l}</a>' for l in letters)
    blocks, cur = [], None
    for term, definition in terms:
        l = term[0].upper()
        if l != cur:
            if cur:
                blocks.append("</dl>")
            blocks.append(f'<h2 class="gl-letter" id="letter-{l}">{l}</h2><dl class="gl-list">')
            cur = l
        blocks.append(f'<div class="gl-item" id="{slug(term)}"><dt>{esc(term)}</dt><dd>{esc(definition)}</dd></div>')
    blocks.append("</dl>")
    ld = [{"@context": "https://schema.org", "@type": "DefinedTermSet", "name": "Solar glossary",
           "url": SITE_URL + "/solar-glossary.html", "publisher": {"@id": SITE_URL + "/#organization"},
           "hasDefinedTerm": [{"@type": "DefinedTerm", "name": t, "description": d,
                               "url": f"{SITE_URL}/solar-glossary.html#{slug(t)}"} for t, d in terms]}]
    body = page_hero("assets/photos/arrays-ingenieria-industrial-rooftop-solar-array.jpg", "Industrial rooftop solar array installed by Arrays Ingenieria",
                     "Solar Terms in Plain English", 'Solar <span class="text-sun">Glossary</span>',
                     "The words you will meet when planning a solar plant, from CAPEX and I&amp;C to kWp and net metering.",
                     [("Insights", "insights.html"), ("Solar Glossary", None)]) + f"""

<section class="section">
  <div class="container gl-wrap">
    <nav class="gl-index reveal" aria-label="Glossary index">{index}</nav>
    {"".join(blocks)}
    <div class="section-cta reveal"><a class="btn btn--outline" href="faq.html">Read the FAQ {ARROW_SVG}</a><a class="btn btn--outline" href="insights.html">Solar Guides</a></div>
  </div>
</section>"""
    return page_shell("insights", body, "assets/photos/arrays-ingenieria-industrial-rooftop-solar-array.jpg", "Rooftop solar array by Arrays Ingenieria", ld)


def render_services_page():
    """The services hub: the page behind "Services" in the menu (it used to be a section of the home page). Text in services.py."""
    cards = "".join(
        f'''<article class="svc svc--full reveal" data-d="{i % 3}"><span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{s["icon"]}</svg></span>
        <h3><a href="{s["file"]}">{esc(s["name"])}</a></h3><p>{s["text"]}</p>
        <ul class="detail-list">{"".join(f'<li><span class="tick"></span>{esc(x)}</li>' for x in s["points"])}</ul>
        <p class="svc-proof"><b>We built:</b> <a href="{s["proof"][1]}">{esc(s["proof"][0])}</a></p></article>'''
        for i, s in enumerate(SV.SERVICES))
    cards += f'''<article class="svc svc--full svc--ask reveal" data-d="2"><h3>Not Sure Which?</h3><p>Answer a few questions about your roof or land and your power use. You get a plant size and the list of papers to keep ready, at once.</p>
        <a class="btn btn--sun" href="solar-questionnaire.html">Start the Questionnaire {ARROW_SVG}</a></article>'''
    which = "".join(f'<tr><th scope="row">{esc(a)}</th><td><a href="{f}">{esc(n)}</a></td><td>{esc(send)}</td></tr>' for a, f, n, send in SV.WHICH)
    who = "".join("<tr><th scope=\"row\">" + "</th><td>".join([esc(r[0]), "</td><td>".join(esc(x) for x in r[1:])]) + "</td></tr>" for r in SV.WHO_DOES_WHAT)
    by_file = {p["file"]: p for p in PROJECTS}
    cases = "".join(case_card(by_file[f], i) for i, f in enumerate((KOOMBER_CASE, "project-koilamari-tea-estate-350kwp-solar.html", "project-seci-300mw-koppal-pile-foundation.html")))
    img = "assets/photos/arrays-ingenieria-dcm-hisar-10mw-ground-mount-solar-civil-works.jpg"
    alt = "Ground-mounted solar plant at DCM Hisar, Haryana, with civil works by Arrays Ingenieria"
    scroll = 'tabindex="0" role="region" aria-label="{} (scrolls sideways on small screens)"'
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Solar EPC services of Arrays Ingenieria", "url": SITE_URL + "/services/",
           "about": {"@id": SITE_URL + "/#organization"},
           "mainEntity": {"@type": "ItemList", "numberOfItems": len(SV.SERVICES), "itemListElement": [
               {"@type": "ListItem", "position": i + 1, "item": {"@type": "Service", "name": s["name"], "description": html.unescape(s["text"]),
                "url": SITE_URL + page_url(s["file"]), "provider": {"@id": SITE_URL + "/#organization"}, "areaServed": {"@type": "Country", "name": "India"}}}
               for i, s in enumerate(SV.SERVICES)]}},
          faq_ld(SV.FAQ)]
    body = page_hero(img, alt, "What We Do", 'Solar EPC <span class="text-sun">Services</span>',
                     "From one row of piles to a finished plant. Pick the part you need, or hand us the whole job.",
                     [("Services", None)], team=True) + f"""
<section class="section">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Eight Services, One Team</span><h2>What We <span class="text-grad">Do for You</span></h2><p>We build solar plants for factories, tea estates, institutions, EPC companies and developers, anywhere in India.</p></div>
    <div class="services__grid">{cards}</div>
  </div>
</section>

<section class="section section--soft" id="which-service">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Find Your Service</span><h2>Which Service <span class="text-grad">Do You Need?</span></h2><p>Find the line that sounds like you. The last column says what to send us first, so our answer is quick.</p></div>
    <div class="cmp-wrap reveal" {scroll.format("Which service suits you")}><table class="cmp-table cmp-table--guide cmp-table--stack">
      <thead><tr><th scope="col">Your situation</th><th scope="col">The service</th><th scope="col">What to send us first</th></tr></thead><tbody>{which}</tbody></table></div>
    <div class="section-cta reveal"><a class="btn btn--sun" href="free-solar-quote.html">Get a Free Quote {ARROW_SVG}</a><a class="btn btn--outline" href="contact.html">Contact Us</a></div>
  </div>
</section>

<section class="section" id="who-does-what">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Scope of Work</span><h2>Who Does What <span class="text-grad">on Each Job</span></h2><p>The usual split. Your contract lists every item in writing, so nothing is left between two companies.</p></div>
    <div class="cmp-wrap reveal" {scroll.format("Who does what")}><table class="cmp-table">
      <thead><tr><th scope="col">Task</th><th scope="col">CAPEX or turnkey EPC</th><th scope="col">Installation &amp; commissioning</th><th scope="col">Piling and civil only</th></tr></thead><tbody>{who}</tbody></table></div>
    <div class="section-cta reveal"><a class="btn btn--outline" href="how-it-works.html">Every Step, From Enquiry to Switch-On {ARROW_SVG}</a></div>
  </div>
</section>

{render_team()}

<section class="section section--soft">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Our Work</span><h2>One Job <span class="text-grad">of Each Kind</span></h2><p>Installation, a complete EPC, and foundations.</p></div>
    <div class="case-grid">{cases}</div>
    <div class="section-cta reveal"><a class="btn btn--outline" href="projects.html">All Projects {ARROW_SVG}</a></div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">FAQ</span><h2>Questions About <span class="text-grad">Our Services</span></h2></div>
    {faq_list(SV.FAQ)}
  </div>
</section>"""
    return page_shell("services", body, img, alt, ld)


def simple_table(label, cols, rows, cls=""):
    """A table that scrolls sideways inside its own frame on small screens. Cells are ready HTML; the first one is the row's heading."""
    head = "".join(f'<th scope="col">{c}</th>' for c in cols)
    body = "".join(f'<tr><th scope="row">{r[0]}</th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>" for r in rows)
    return (f'<div class="cmp-wrap reveal" tabindex="0" role="region" aria-label="{label} (scrolls sideways on small screens)">'
            f'<table class="cmp-table cmp-table--guide{cls}">\n      <thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')


def render_quality_detail():
    """Quality and safety page: the checks at each stage, and the questions buyers ask."""
    ld = json.dumps(faq_ld(SV.QUALITY_FAQ), ensure_ascii=False, indent=2)
    return f"""<section class="section" id="checks">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Inspection Plan</span><h2>What We Check, <span class="text-grad">Stage by Stage</span></h2><p>A fault is cheapest to fix on the day it is made. So each stage is checked before the next one covers it.</p></div>
    {simple_table("Checks at each stage", ["Stage", "What is checked", "What goes on file"], [[esc(c) for c in row] for row in SV.CHECKS])}
    <div class="section-cta reveal"><a class="btn btn--outline" href="solar-plant-commissioning-checklist.html">The Full Commissioning Checklist {ARROW_SVG}</a></div>
  </div>
</section>

{render_team()}

<section class="section section--soft">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">FAQ</span><h2>Questions on <span class="text-grad">Quality and Safety</span></h2></div>
    {faq_list(SV.QUALITY_FAQ)}
  </div>
</section>

<script type="application/ld+json">
{ld}
</script>"""


def render_certificate_table():
    """Achievements page: every client certificate in one table, with its case study."""
    plants = [c for c in SV.CERTIFICATES if c[4]]
    rows = [[esc(client), f'<a href="{f}">{esc(plant)}</a>' if f else esc(plant), f"{kwp:,g} kWp", esc(place)] for client, plant, kwp, place, f in SV.CERTIFICATES]
    return f"""<section class="section section--soft" id="certificate-list">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">For Your Purchase Team</span><h2>Every Client Certificate <span class="text-grad">in One Table</span></h2><p>Ten plants, {sum(c[2] for c in SV.CERTIFICATES) / 1000:.1f} MWp in all. The plant names lead to their case studies. The signed letters are above, full size.</p></div>
    {simple_table("Client certificates", ["Client", "Plant", "Size", "Place"], rows)}
    <div class="section-cta reveal"><a class="btn btn--outline" href="projects.html">All Projects {ARROW_SVG}</a><a class="btn btn--outline" href="clients.html">Clients &amp; Partners</a></div>
  </div>
</section>"""


def render_contact_detail():
    """Contact page: what to send with a first message, and what happens next."""
    rows = [[esc(want), esc(send), f'<a href="{f}">{esc(label)}</a>'] for want, send, f, label in SV.WRITE_US]
    steps = "".join(f'<div class="value-card reveal" data-d="{i}"><span class="vc-n">0{i + 1}</span><b>{esc(h)}</b><p>{esc(x)}</p></div>' for i, (h, x) in enumerate(SV.NEXT_STEPS))
    return f"""<section class="section">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Before You Write</span><h2>What to Send <span class="text-grad">With Your Message</span></h2><p>None of it is a must. It just gets you a better answer, sooner.</p></div>
    {simple_table("What to send with your message", ["You want", "What helps us answer", "Read more"], rows)}
  </div>
</section>

<section class="section section--soft">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">After You Write</span><h2>What Happens <span class="text-grad">Next</span></h2></div>
    <div class="value-grid">{steps}</div>
    <div class="section-cta reveal"><a class="btn btn--sun" href="free-solar-quote.html">Get a Free Quote {ARROW_SVG}</a><a class="btn btn--outline" href="how-it-works.html">How It Works</a><a class="btn btn--outline" href="where-we-work.html">Where We Work</a></div>
  </div>
</section>"""


def render_clients_page():
    cards = []
    for i, (name, rel, what, files) in enumerate(CLIENTS):
        links = "".join(f'<a href="{f}">{esc(PAGES[f]["crumb"])} →</a>' for f in files)
        cards.append(f'<article class="client-card reveal" data-d="{i % 3}"><span class="cl-rel">{esc(rel)}</span><h3>{esc(name)}</h3>'
                     f'<p>{esc(what)}</p>{f"<div class=cl-links>{links}</div>" if links else ""}</article>')
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Clients and partners of Arrays Ingenieria",
           "url": SITE_URL + "/clients.html", "about": {"@id": SITE_URL + "/#organization"},
           "mentions": [{"@type": "Organization", "name": n} for n, *_ in CLIENTS]}]
    body = page_hero("assets/photos/arrays-ingenieria-super-smelters-1980kwp-solar-plant-asansol.jpg", "Super Smelters rooftop solar plant built by Arrays Ingenieria with Tata Power Solar",
                     "Trusted by India's Leading Names", 'Clients &amp; <span class="text-sun">Partners</span>',
                     "EPC majors, developers and plant owners who have engaged our ex-army team for installation, EPC and civil works.",
                     [("Clients & Partners", None)]) + f"""
<!-- build:partners --><!-- /build:partners -->

<section class="section">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Who We Work With</span><h2>Our Clients &amp; <span class="text-grad">What We Built for Them</span></h2><p>Each engagement is backed by a work order, purchase order, certificate or news report. Follow the links for the full case studies.</p></div>
    <div class="client-grid">
      {"".join(cards)}
    </div>
  </div>
</section>

<!-- build:press-band --><!-- /build:press-band -->

<section class="section section--soft">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Case Studies</span><h2>Projects in <span class="text-grad">Detail</span></h2></div>
    <!-- build:cases --><!-- /build:cases -->
  </div>
</section>"""
    return page_shell("clients", body, "assets/photos/arrays-ingenieria-super-smelters-1980kwp-solar-plant-asansol.jpg", "Super Smelters solar plant by Arrays Ingenieria", ld)


QUOTE_SEGMENTS = [
    ("industry", "Factory or industry", "Plants, warehouses, smelters, processing units",
     '<path d="M3 21V10l6 4V10l6 4V6l6 4v11z"/><path d="M7 17h2M13 17h2"/>'),
    ("tea", "Tea estate", "Tea gardens and factories in Assam and beyond",
     '<path d="M12 21c-5-3-8-7-8-11 4 0 7 2 8 5 1-3 4-5 8-5 0 4-3 8-8 11z"/><path d="M12 21v-6"/>'),
    ("commercial", "Commercial building", "Offices, hospitals, schools, hotels, fuel stations",
     '<path d="M4 21V4h10v17M14 9h6v12"/><path d="M8 8h2M8 12h2M8 16h2"/>'),
    ("epc", "EPC company or developer", "You need an installation, civil or piling partner",
     '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1"/>'),
    ("home", "Home or housing society", "A rooftop system for your house or your society",
     '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/>'),
    ("other", "Something else", "Government, farms, trusts or anything else",
     '<circle cx="12" cy="12" r="9"/><path d="M9.5 9a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 .9-1 1.7M12 17h.01"/>'),
]
# the answer to the form's first question that suits a visitor who comes from an industry page: by group, then the exceptions
SEGMENT_OF = {"heavy": "industry", "making": "industry", "food": "industry", "building": "commercial", "public": "other", "developers": "epc",
              "tea-estates": "tea", "farms-agriculture": "other", "warehouses-logistics": "industry", "housing-societies": "home",
              "hospitals": "commercial", "schools-universities": "commercial"}
QUOTE_SERVICES = ["Complete solar plant (design, supply, build, commission)", "Installation & commissioning only",
                  "Pile foundations & civil works", "Fencing, roads & drainage", "O&M for an existing plant", "Advice: not sure yet"]
QUOTE_STATES = ["Assam", "Arunachal Pradesh", "Meghalaya", "Tripura", "Mizoram", "Manipur", "Nagaland", "Sikkim", "West Bengal",
                "Bihar", "Jharkhand", "Odisha", "Uttar Pradesh", "Uttarakhand", "Delhi", "Haryana", "Punjab", "Himachal Pradesh",
                "Jammu & Kashmir", "Ladakh", "Rajasthan", "Gujarat", "Maharashtra", "Goa", "Madhya Pradesh", "Chhattisgarh",
                "Karnataka", "Kerala", "Tamil Nadu", "Andhra Pradesh", "Telangana", "Puducherry", "Chandigarh",
                "Andaman & Nicobar Islands", "Dadra & Nagar Haveli and Daman & Diu", "Lakshadweep"]


def q_cards(name, items, cls="q-opt", typ="radio", req=True):
    """Answer cards of the quote and questionnaire forms. An item is (value, inner HTML) or (value, inner HTML, key for the script)."""
    must = " required" if req and typ == "radio" else ""
    key = lambda k: f' data-key="{k[0]}"' if k else ""
    return "".join(f'<label class="{cls}"><input type="{typ}" name="{name}" value="{esc(v)}"{key(k)}{must} /><span class="q-opt__box">{b}</span></label>'
                   for v, b, *k in items)


def q_options(opts):
    return '<option value="">Select…</option>' + "".join(f"<option>{esc(x)}</option>" for x in opts)


def q_select(prefix, name, label, options, req=False, hint=""):
    """A drop-down with its label. options: ready-made <option> tags, see q_options()."""
    return (f'<div class="field"><label for="{prefix}-{name}">{label}{" *" if req else ""}</label><select id="{prefix}-{name}" name="{name}"'
            f'{" required" if req else ""}>{options}</select>{hint}</div>')


def render_quote_page():
    hero = "assets/koomber/arrays-ingenieria-ex-servicemen-led-koomber-tea-estate-595kwp-solar-cm-inaugurates-595kwp-solar-plant-ribbon-cutting.jpg"
    cards = q_cards

    def sel(name, label, opts, req=False):
        return q_select("q", name, label, q_options(opts), req)

    seg_cards = cards("segment", [(t, f'<span class="q-ic" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                                     f'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{ic}</svg></span>'
                                     f'<b>{esc(t)}</b><small>{esc(d)}</small>') for k, t, d, ic in QUOTE_SEGMENTS], "q-opt q-seg")
    seg_keys = "".join(f'<input type="hidden" disabled data-seg-key="{esc(t)}" value="{k}" />' for k, t, _, _ in QUOTE_SEGMENTS)
    svc_cards = cards("services", [(x, f"<b>{esc(x)}</b>") for x in QUOTE_SERVICES], "q-opt q-chk", "checkbox")
    own = cards("ownership", [
        ("Buy and own it (CAPEX)", "<b>Buy and own it</b><small>Usually the lowest lifetime cost, depending on finance and tariff; the savings and tax benefits are yours.</small>"),
        ("Pay per unit, no investment (OPEX)", "<b>No upfront investment</b><small>A separate developer finances and owns the plant under its own agreement and checks; you buy its power at an agreed tariff. With your permission we can introduce developers we build for.</small>"),
        ("Not sure, advise me", "<b>Not sure yet</b><small>Our engineer will compare both for you.</small>")])
    timeline = cards("timeline", [(x, f"<b>{esc(x)}</b>") for x in
                                  ["Within 1 month", "In 1 to 3 months", "In 3 to 6 months", "In 6 to 12 months", "Just exploring"]], "q-opt q-pill")

    def chips(items):
        return "".join(f'<button type="button" class="q-chip" data-bill="{v}">{l}</button>' for v, l in items)

    # what the script needs to start the form for a visitor from an industry or state page (or from a link with ?industry= or ?state=)
    start = {"industries": {industry_key(e): [e["short"], SEGMENT_OF.get(industry_key(e), SEGMENT_OF[e["group"]])] for e in [IND.TEA] + IND.INDUSTRIES},
             "states": {re.sub(r"[^a-z]+", "-", s.lower().replace("&", "and")): s for s in QUOTE_STATES}}
    start = json.dumps(start, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    rai = next(c for c in COVERAGE if c["id"] == "kaushik-rai-koomber")
    tick = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6L9 17l-5-5"/></svg>'

    body = page_hero(hero, "The Chief Minister of Assam inaugurates the 595 kWp Koomber solar plant installed by Arrays Ingenieria",
                     "Free Solar Quote · Takes about 1 minute",
                     'Get a Free <span class="text-sun">Solar Quote</span>',
                     "Answer a few quick questions, see an instant savings estimate, and get a free, no-obligation proposal from "
                     "the all ex-army team trusted by Tata Power, Goodricke and Jay Shree Tea.", [("Free Solar Quote", None)]) + f"""

<section class="section quote-section">
  <div class="container quote-grid">
    <form class="form-card quote-form reveal" id="quoteForm" action="https://formsubmit.co/arraysingenieria@gmail.com" method="POST"
          data-endpoint="https://formsubmit.co/ajax/arraysingenieria@gmail.com">
      <input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off" aria-hidden="true" />
      <input type="hidden" name="_subject" value="Free solar quote request, Arrays Ingenieria website" />
      <input type="hidden" name="_captcha" value="false" />
      <input type="hidden" name="_template" value="table" />
      <input type="hidden" name="lead_score" value="" />
      <input type="hidden" name="estimate_kwp" value="" />
      <input type="hidden" name="estimate_monthly_savings" value="" />
      <input type="hidden" name="estimate_cost" value="" />
      <input type="hidden" name="source" value="" />
      <input type="hidden" name="industry" value="" />
      {seg_keys}
      <script type="application/json" id="qStart">{start}</script>

      <div class="q-top">
        <div class="q-bar" aria-hidden="true"><span class="q-bar__fill"></span></div>
        <p class="q-count"><span class="q-steptxt">Step 1 of 6</span></p>
      </div>

      <fieldset class="q-step" data-step="1">
        <legend>Who is the solar plant for?</legend>
        <p class="q-sub">Pick one. It helps us send the right engineer.</p>
        <p class="q-from" data-from hidden></p>
        <div class="q-opts q-opts--3">{seg_cards}</div>
        <div class="q-nav"><span></span><button type="button" class="btn btn--sun" data-next>Continue {ARROW_SVG}</button></div>
      </fieldset>

      <fieldset class="q-step" data-step="2">
        <legend>What do you need from us?</legend>
        <p class="q-proof" data-proof hidden></p>
        <p class="q-sub">Tick all that apply.</p>
        <div class="q-opts">{svc_cards}</div>
        <div data-home-only hidden>
          <p class="q-label">The government subsidy for homes</p>
          <div class="q-opts q-opts--1"><label class="q-opt q-chk"><input type="checkbox" name="scheme" value="PM Surya Ghar entry" /><span class="q-opt__box"><span><b>Put me on your PM Surya Ghar list</b><small>The national portal takes new applications from 4 January 2027. We will call you about your roof and your papers. This is not a government application.</small></span></span></label></div>
        </div>
        <div data-plant-only>
          <p class="q-label">How would you like to pay for it?</p>
          <div class="q-opts q-opts--3">{own}</div>
        </div>
        <div class="q-nav"><button type="button" class="btn btn--outline" data-back>Back</button><button type="button" class="btn btn--sun" data-next>Continue {ARROW_SVG}</button></div>
      </fieldset>

      <fieldset class="q-step" data-step="3">
        <legend>Where is the site?</legend>
        <div class="field-row">
          {sel("state", "State", QUOTE_STATES, True)}
          <div class="field"><label for="q-city">City / district *</label><input type="text" id="q-city" name="city" placeholder="e.g. Sonari, Charaideo" maxlength="80" required /></div>
        </div>
        <div class="field-row">
          {sel("site_type", "Where will the panels go?", ["RCC (concrete) rooftop", "Metal-sheet rooftop", "Open land (ground-mount)", "Carport / parking", "Not sure yet"])}
          <div class="field"><label for="q-area">Free area available</label><div class="q-inline"><input type="number" id="q-area" name="area" min="0" step="any" inputmode="decimal" placeholder="e.g. 20000" /><select name="area_unit" aria-label="Area unit"><option>sq ft</option><option>sq m</option><option>acres</option><option>bigha</option></select></div></div>
        </div>
        <div class="field" data-service-only hidden><label for="q-scope">About the plant and the work *</label><textarea id="q-scope" name="scope_details" maxlength="1500" placeholder="For O&amp;M: capacity, age, inverter make and any performance issue. For piling, civil or I&amp;C: capacity, scope and whether drawings are ready."></textarea></div>
        <div class="field"><label for="q-capacity">Capacity in mind (optional)</label><div class="q-inline"><input type="number" id="q-capacity" name="capacity_kw" min="0" step="any" inputmode="decimal" placeholder="If you already know it" /><span class="q-unit">kWp</span></div></div>
        <div class="q-nav"><button type="button" class="btn btn--outline" data-back>Back</button><button type="button" class="btn btn--sun" data-next>Continue {ARROW_SVG}</button></div>
      </fieldset>

      <fieldset class="q-step" data-step="4" data-plant-step>
        <legend>How much power do you use?</legend>
        <p class="q-sub">Your bill lets us size the plant and estimate your savings right now.</p>
        <div class="field"><label for="q-bill">Average monthly electricity bill *</label><div class="q-inline q-money"><span class="q-unit">Rs</span><input type="number" id="q-bill" name="monthly_bill" min="1000" step="any" inputmode="numeric" placeholder="e.g. 200000" required /></div>
          <div class="q-chips" role="group" aria-label="Quick picks" data-business-only>{chips([(50000, "Rs 50k"), (200000, "Rs 2 lakh"), (500000, "Rs 5 lakh"), (1000000, "Rs 10 lakh+")])}</div>
          <div class="q-chips" role="group" aria-label="Quick picks" data-home-only hidden>{chips([(1500, "Rs 1,500"), (3000, "Rs 3,000"), (6000, "Rs 6,000"), (12000, "Rs 12,000+")])}</div></div>
        <div class="field-row">
          <div class="field"><label for="q-tariff">Tariff per unit (if known)</label><div class="q-inline q-money"><span class="q-unit">Rs</span><input type="number" id="q-tariff" name="tariff" min="1" max="30" step="0.1" inputmode="decimal" placeholder="8" /></div></div>
          {sel("connection", "Grid connection", ["LT (low tension)", "HT (high tension)", "Not sure"])}
        </div>
        <div class="field-row">
          <div class="field"><label for="q-load">Sanctioned load (optional)</label><div class="q-inline"><input type="number" id="q-load" name="sanctioned_load" min="0" step="any" inputmode="decimal" placeholder="e.g. 500" /><select name="load_unit" aria-label="Load unit"><option>kW</option><option>kVA</option></select></div></div>
          {sel("dg", "Do you run diesel generators?", ["Yes, regularly", "Only as backup", "No"])}
        </div>
        <div class="q-estimate" id="qEstimate" hidden>
          <p class="q-est__kicker">Your instant estimate</p>
          <div class="q-est__grid">
            <div><b data-est="size">-</b><span>Plant size</span></div>
            <div><b data-est="gen">-</b><span>Units made a year</span></div>
            <div><b data-est="save">-</b><span>Savings per month</span></div>
            <div><b data-est="co2">-</b><span>CO2 avoided a year</span></div>
          </div>
          <p class="q-est__loss" data-est="loss"></p>
          <p class="q-est__note"><span data-est="assume"></span> Every site is different, so we study yours before we send a price.</p>
        </div>
        <div class="q-nav"><button type="button" class="btn btn--outline" data-back>Back</button><button type="button" class="btn btn--sun" data-next>Continue {ARROW_SVG}</button></div>
      </fieldset>

      <fieldset class="q-step" data-step="5">
        <legend>When would you like to start?</legend>
        <div class="q-opts q-opts--pills">{timeline}</div>
        <div class="field-row">
          {sel("funding", "How will it be funded?", ["Own funds", "Bank or green loan", "Need financing options", "Not decided yet"])}
          {sel("role", "Your role", ["Owner / Director", "Plant or energy manager", "Engineer / consultant", "Purchase / procurement", "Other"])}
        </div>
        <div class="q-nav"><button type="button" class="btn btn--outline" data-back>Back</button><button type="button" class="btn btn--sun" data-next>Last Step {ARROW_SVG}</button></div>
      </fieldset>

      <fieldset class="q-step" data-step="6">
        <legend>Where should we send your free quote?</legend>
        <div class="q-summary" id="qSummary" hidden></div>
        <div class="field-row">
          <div class="field"><label for="q-name">Full name *</label><input type="text" id="q-name" name="name" autocomplete="name" maxlength="100" required /></div>
          <div class="field"><label for="q-company">Company / estate</label><input type="text" id="q-company" name="company" autocomplete="organization" maxlength="120" /></div>
        </div>
        <div class="field-row">
          <div class="field"><label for="q-phone">Mobile number *</label><input type="tel" id="q-phone" name="phone" placeholder="+91 " autocomplete="tel" inputmode="tel" pattern="[0-9+\\(\\)\\s\\-]{{7,20}}" title="Phone number: 7 to 20 digits, spaces, +, - or brackets" maxlength="20" required /></div>
          <div class="field"><label for="q-email">Work email *</label><input type="email" id="q-email" name="email" autocomplete="email" maxlength="254" required /></div>
        </div>
        <div class="field-row">
          {sel("contact_by", "Best way to reach you", ["Phone call", "WhatsApp", "Email"])}
          {sel("best_time", "Best time to call", ["Morning (9 to 12)", "Afternoon (12 to 4)", "Evening (4 to 7)", "Any time"])}
        </div>
        <div class="field"><label for="q-message">Anything else? (optional)</label><textarea id="q-message" name="message" maxlength="2000" placeholder="Existing plant, roof condition, deadlines, preferred module makes…"></textarea></div>
        {sel("heard_from", "How did you hear about us?", ["Google search", "News or TV", "Facebook / X / Instagram", "LinkedIn", "A client or colleague", "Event or exhibition", "Other"])}
        <p class="form-consent">By submitting this form, you agree to our <a href="/privacy-policy/">Privacy Policy</a>. We use your details only to prepare your quote and never add you to a mailing list.</p>
        <div class="q-nav"><button type="button" class="btn btn--outline" data-back>Back</button><button type="submit" class="btn btn--sun q-submit">Send Me My Free Quote {ARROW_SVG}</button></div>
        <ul class="q-assure"><li>{tick}Free</li><li>{tick}No obligation</li><li>{tick}Your details are used only to reply</li></ul>
        <div class="form-status" id="quoteStatus" role="status"></div>
      </fieldset>

      <div class="q-done" id="quoteDone" hidden>
        <span class="q-done__ic" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6L9 17l-5-5"/></svg></span>
        <h2>Thank you<span data-done-name></span>! Your request is in.</h2>
        <p>An engineer from our team will study your details and contact you to plan the next step. Meanwhile, see what we have built for others.</p>
        <p class="q-done__scheme" data-done-scheme hidden><b>You are on our PM Surya Ghar list.</b> Keep a recent power bill, a photo of the roof and your bank details ready. You apply yourself on the <a href="https://pmsuryaghar.gov.in/" target="_blank" rel="noopener">national portal</a>, which takes new applications from 4 pm on 4 January 2027.</p>
        <ol class="q-done__next"><li><b>Review</b>We study your site, load and goals.</li><li><b>Call &amp; survey</b>We talk, and survey the site where needed.</li><li><b>Proposal</b>Plant size, scope and price, with no obligation.</li></ol>
        <div class="q-nav q-nav--center"><a class="btn btn--outline" href="/projects/">See Our Projects</a><a class="btn btn--outline" href="/project-koomber-tea-estate-595kwp-solar-cm-inauguration/">Koomber: Inaugurated by the CM</a></div>
      </div>
    </form>

    <aside class="quote-trust reveal" data-d="1">
      <figure class="qt-photo"><img src="{hero}" alt="Chief Minister Dr Himanta Biswa Sarma inaugurates the 595 kWp Koomber Tea Estate solar plant installed by Arrays Ingenieria" />
        <figcaption><b>Inaugurated by the Chief Minister of Assam</b>595 kWp at Koomber Tea Estate, 1 October 2026</figcaption></figure>
      <ul class="qt-points">
        <li><b>Our entire team is ex-army</b>Military discipline on every site, led by Lt. Gen. A.R. Prasad (Retd).</li>
        <li><b>ISO 9001 · 14001 · 45001</b>Quality, environment and safety systems, certified.</li>
        <li><b>Trusted by industry</b>Tata Power, Goodricke, Jay Shree Tea, Sustvest, Super Smelters.</li>
        <li><b>20+ on-grid plants in Assam's tea gardens</b>Including Koomber, Harmutty and Koilamari in 2026.</li>
      </ul>
      <blockquote class="cm-quote qt-quote"><p>“{esc(rai['quote'])}”</p><cite>{esc(rai['outlet'])}</cite></blockquote>
    </aside>
  </div>
</section>

<section class="section section--soft">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">What Happens Next</span><h2>From Request to <span class="text-grad">Proposal</span></h2></div>
    <ol class="proc-steps q-next">
      <li class="reveal" data-d="0"><span class="st-n">1</span><div><b>We review your request</b><p>An engineer studies your site, load and goals.</p></div></li>
      <li class="reveal" data-d="1"><span class="st-n">2</span><div><b>We talk and survey</b><p>A call to understand your needs, then a site survey where needed.</p></div></li>
      <li class="reveal" data-d="2"><span class="st-n">3</span><div><b>You get a clear proposal</b><p>Plant size, scope of work and price, with no obligation.</p></div></li>
    </ol>
    <div class="section-cta reveal"><a class="btn btn--outline" href="/how-it-works/">How a Project Runs</a><a class="btn btn--outline" href="/faq/">Questions? Read the FAQ</a></div>
  </div>
</section>"""
    ld = [{"@context": "https://schema.org", "@type": "ContactPage", "name": "Get a free solar quote",
           "url": SITE_URL + page_url("free-solar-quote.html"), "about": {"@id": SITE_URL + "/#organization"},
           "potentialAction": {"@type": "QuoteAction", "agent": {"@type": "Person"}, "object": {"@id": SITE_URL + "/#organization"}}}]
    return page_shell("quote", body, hero, "Arrays Ingenieria: the 595 kWp Koomber solar plant inaugurated by the Chief Minister of Assam", ld, script="quote.js")


def render_questionnaire_page():
    """The solar questionnaire. The result is worked out in the browser by assets/js/questionnaire.js from the JSON block at the foot of the form."""
    hero, alt = IMG["industrial"]

    def pills(name, items):
        return '<div class="q-opts q-opts--pills">' + q_cards(name, [(v, f"<b>{esc(v)}</b>", k) for k, v in items], "q-opt q-pill", req=False) + "</div>"

    def boxes(name, items):
        return '<div class="q-opts">' + q_cards(name, [(v, f"<b>{esc(v)}</b>", k) for k, v in items], "q-opt q-chk", "checkbox") + "</div>"

    def choice(name, items, cls="q-opts"):
        return f'<div class="{cls}">' + q_cards(name, [(v, f"<b>{esc(v)}</b><small>{esc(d)}</small>", k) for k, v, d in items], req=False) + "</div>"

    def nav(label="Continue", back=True):
        return ('<div class="q-nav">' + ('<button type="button" class="btn btn--outline" data-back>Back</button>' if back else "<span></span>")
                + f'<button type="button" class="btn btn--sun" data-next>{label} {ARROW_SVG}</button></div>')

    sectors = '<option value="">Select…</option>' + "".join(
        f'<optgroup label="{esc(label)}">' + "".join(f'<option data-key="{QZ.key(e["file"])}">{esc(e["short"])}</option>' for e in [IND.TEA] + IND.INDUSTRIES if e["group"] == g) + "</optgroup>"
        for g, label in IND.GROUPS) + '<option data-key="other">Something else</option>'
    data = QZ.data(page_url, page_label, state_sun_text, example_note("{SUN}", priced=False))
    card = ex_card("", "", *([""] * 7), priced=False)
    block = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    m2 = SD.M2_PER_KWP
    space = art_block(("table", "Shade-free space a plant needs", ["Where", "For 1 kWp", "For 100 kWp"],
                       [[label, f"{m2[k]} sq m (about {round(m2[k] * 10.764, -1):.0f} sq ft)", f"{m2[k] * 100:,} sq m" + (" (about 0.45 acre)" if k == "ground" else "")]
                        for k, label in (("sheet", "Metal-sheet roof"), ("rcc", "Flat concrete roof"), ("ground", "Open land"), ("carport", "Car park"))]))
    hours = art_block(("table", "Share of a working day's units used in the main solar hours", ["Working pattern", "Share we assume"],
                       [[label, f"{SD.DAY_SHARE[k]:.0%}"] for k, label, _ in QZ.PATTERNS]))
    papers = "".join(art_block(("table", caption, ["Paper", "Why it is needed"], [[esc(name), esc(why)] for _, name, why in rows]))
                     for caption, rows in (("For a plant on your own site", QZ.PAPERS), ("For developers and EPC companies", QZ.PAPERS_DEV)))

    body = page_hero(hero, alt, "Solar Questionnaire · About 3 Minutes", 'Is Your Site <span class="text-sun">Ready for Solar?</span>',
                     "Answer six short steps. See how big a plant your site could take, what limits it and what to fix first.", [("Solar Questionnaire", None)]) + f"""

<section class="section quote-section" id="questionnaire">
  <div class="container quote-grid" id="qzGrid">
    <form class="form-card quote-form reveal" id="qzForm" action="https://formsubmit.co/arraysingenieria@gmail.com" method="POST"
          data-endpoint="https://formsubmit.co/ajax/arraysingenieria@gmail.com">
      <input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off" aria-hidden="true" />
      <input type="hidden" name="_subject" value="Solar questionnaire, Arrays Ingenieria website" />
      <input type="hidden" name="_captcha" value="false" />
      <input type="hidden" name="_template" value="table" />
      <noscript><p class="q-proof">JavaScript is off in your browser, so the result cannot be worked out here. Answer what you can and send it: an engineer will work it out for you.</p></noscript>

      <div class="q-top">
        <div class="q-bar" aria-hidden="true"><span class="q-bar__fill"></span></div>
        <p class="q-count"><span class="q-steptxt">Step 1 of 6</span></p>
      </div>

      <fieldset class="q-step">
        <legend>What kind of site is it?</legend>
        <div class="field-row">
          {q_select("z", "sector", "What happens there?", sectors, True)}
          {q_select("z", "state", "State or territory", q_options(name for name, *_ in ST.ALL_INDIA), True)}
        </div>
        <p class="q-label">Who owns the site?</p>
        {pills("owner", [("private", "Private company or person"), ("public", "Government or PSU"), ("trust", "Trust, society or institution")])}
        {nav(back=False)}
      </fieldset>

      <fieldset class="q-step">
        <legend>Where would the panels go?</legend>
        {choice("surface", [("sheet", "Metal-sheet roof", "Sheds, mills and warehouses"), ("rcc", "Concrete roof", "Flat RCC roofs"),
                            ("ground", "Open land", "Panels on the ground"), ("carport", "Car park", "Panels as the shade")])}
        <div class="field qz-gap"><label for="z-area">Free space without shade</label><div class="q-inline"><input type="number" id="z-area" name="free_space" min="1" step="any" inputmode="decimal" placeholder="e.g. 30000" /><select id="z-area-unit" name="space_unit" aria-label="Unit of the space"><option data-m2="0.09290304">sq ft</option><option data-m2="1">sq m</option><option data-m2="4046.856">acres</option></select></div><p class="qz-hint">A guess is fine. Leave it blank if you do not know.</p></div>
        <div data-when="surface=sheet,rcc"><p class="q-label">How old is the roof?</p>
          {pills("roof_age", [("new", "Under 10 years"), ("mid", "10 to 20 years"), ("old", "Over 20 years"), ("", "Not sure")])}</div>
        <div data-when="surface=sheet"><p class="q-label">Is any of this true of the roof?</p>
          {boxes("roof_condition", [("asbestos", "Asbestos-cement sheets"), ("leaks", "It leaks"), ("weak", "Rust or sagging")])}</div>
        <div data-when="surface=rcc"><p class="q-label">Is any of this true of the roof?</p>
          {boxes("roof_condition", [("leaks", "It leaks"), ("cracks", "Cracks or exposed steel")])}</div>
        <div data-when="surface=ground"><p class="q-label">Where does the land stand?</p>
          {pills("land", [("clear", "Ours, cleared for this use"), ("farm", "Ours, still farm land"), ("lease", "Leased"), ("open", "Not settled yet")])}</div>
        <div data-when="surface=sheet,rcc,carport"><p class="q-label">Do you own the property?</p>
          {pills("property", [("own", "Yes"), ("long", "Leased, over 15 years left"), ("short", "Leased, under 15 years left")])}</div>
        {nav()}
      </fieldset>

      <fieldset class="q-step" data-users-only>
        <legend>How much power do you use?</legend>
        <p class="q-sub">Your electricity bill has all of this. Units or the bill amount is enough.</p>
        <div class="field-row">
          <div class="field"><label for="z-units">Units a month</label><div class="q-inline"><input type="number" id="z-units" name="units_a_month" min="1" step="any" inputmode="decimal" placeholder="e.g. 60000" /><span class="q-unit">units</span></div></div>
          <div class="field"><label for="z-bill">Or the monthly bill</label><div class="q-inline q-money"><span class="q-unit">Rs</span><input type="number" id="z-bill" name="monthly_bill" min="1" step="any" inputmode="decimal" placeholder="e.g. 450000" /></div></div>
        </div>
        <div class="field-row">
          <div class="field"><label for="z-tariff">Rate per unit</label><div class="q-inline q-money"><span class="q-unit">Rs</span><input type="number" id="z-tariff" name="tariff" min="1" max="30" step="any" inputmode="decimal" placeholder="8" /></div><p class="qz-hint">Leave it blank and we use Rs 8.</p></div>
          <div class="field"><label for="z-load">Sanctioned load or contract demand</label><div class="q-inline"><input type="number" id="z-load" name="sanctioned_load" min="1" step="any" inputmode="decimal" placeholder="e.g. 400" /><select id="z-load-unit" name="load_unit" aria-label="Unit of the load"><option data-kw="1">kW</option><option data-kw="0.9">kVA</option></select></div></div>
        </div>
        {nav()}
      </fieldset>

      <fieldset class="q-step" data-users-only>
        <legend>When do you use it?</legend>
        <p class="q-sub" data-usual hidden></p>
        {choice("hours", QZ.PATTERNS)}
        <p class="q-label">How many days a week?</p>
        {pills("days_a_week", [("22", "5 days"), ("26", "6 days"), ("30", "7 days")])}
        <p class="q-label">How often does the power go?</p>
        {pills("power_cuts", [("rare", "Rarely"), ("some", "Some weeks"), ("often", "Most days")])}
        <p class="q-label">What is on site already?</p>
        {boxes("on_site", [("dg", "Diesel generator"), ("battery", "Battery storage"), ("solar", "A solar plant")])}
        {nav()}
      </fieldset>

      <fieldset class="q-step" data-users-only>
        <legend>What do you want from solar?</legend>
        {boxes("goals", [("bill", "A lower bill"), ("backup", "Power during cuts"), ("carbon", "To meet a renewable or carbon rule"), ("buyers", "Buyers ask for green power")])}
        <p class="q-label">How would you pay for it?</p>
        {pills("funding", [("own", "Our own money"), ("loan", "A loan"), ("subsidy", "With a subsidy"), ("opex", "No upfront payment"), ("open", "Not decided")])}
        <p class="q-label">When would you start?</p>
        {pills("start", [("soon", "Within 3 months"), ("mid", "In 3 to 6 months"), ("late", "In 6 to 12 months"), ("look", "Just looking")])}
        {nav()}
      </fieldset>

      <fieldset class="q-step">
        <legend>Which papers do you have?</legend>
        <p class="q-sub">Tick what you could send this week.</p>
        <div data-users-only>{boxes("papers", [(k, name) for k, name, _ in QZ.PAPERS])}</div>
        <div data-developers-only><p class="q-label">For developers and EPC companies</p>{boxes("papers", [(k, name) for k, name, _ in QZ.PAPERS_DEV])}</div>
        {nav("Show My Result")}
      </fieldset>

      <div class="qz-result" id="qzResult" hidden>
        <div class="qz-head"><p class="eyebrow">Your Result</p><h2 id="qzTitle" tabindex="-1">Your Result</h2><p class="qz-basis" data-r="basis"></p><ul class="qz-count" data-r="count"></ul>
          <p class="qz-print">Arrays Ingenieria Pvt. Ltd. · arraysingenieria.com/solar-questionnaire/ · arraysingenieria@gmail.com</p></div>
        <div data-r="plants"><div class="ex-grid" data-r="cards"></div>
          <p class="ex-price">Every site is different, so we study yours before we send a price.</p>
          <div class="ex-notes"><p class="ex-take"><b>What this means.</b> <span data-r="take"></span></p>
          <details class="ex-how"><summary>How we worked it out</summary><p data-r="how"></p></details></div></div>
        <h3>Is the Site Ready?</h3>
        <ul class="qz-checks" data-r="checks"></ul>
        <h3>Rules That Apply</h3>
        <dl class="rule-list" data-r="rules"></dl>
        <h3>Papers to Collect</h3>
        <ul class="qz-papers" data-r="papers"></ul>
        <h3>Read Next</h3>
        <ul class="qz-links" data-r="links"></ul>
        <div class="qz-tools"><button type="button" class="btn btn--outline" data-print>Print</button><button type="button" class="btn btn--outline" data-copy>Copy as Text</button><button type="button" class="btn btn--outline" data-edit>Change My Answers</button><button type="button" class="btn btn--outline" data-restart>Start Again</button></div>
        <p class="art-disclaimer qz-note">For planning only. Rules and tariffs change: confirm them with your DISCOM and your tax adviser before you commit. Rules checked {fmt_date(QZ.CHECKED)}.</p>
      </div>

      <fieldset class="qz-send" id="qzSend">
        <legend>Want an engineer to look at this?</legend>
        <p class="q-sub">Send us your answers and the result. Until you press the button, nothing has left your browser.</p>
        <div class="field-row">
          <div class="field"><label for="z-name">Full name *</label><input type="text" id="z-name" name="name" autocomplete="name" maxlength="100" required /></div>
          <div class="field"><label for="z-company">Company or site name</label><input type="text" id="z-company" name="company" autocomplete="organization" maxlength="120" /></div>
        </div>
        <div class="field-row">
          <div class="field"><label for="z-phone">Mobile number *</label><input type="tel" id="z-phone" name="phone" placeholder="+91 " autocomplete="tel" inputmode="tel" pattern="[0-9+\\(\\)\\s\\-]{{7,20}}" title="Phone number: 7 to 20 digits, spaces, +, - or brackets" maxlength="20" required /></div>
          <div class="field"><label for="z-email">Email *</label><input type="email" id="z-email" name="email" autocomplete="email" maxlength="254" required /></div>
        </div>
        <div class="field"><label for="z-message">Anything else? (optional)</label><textarea id="z-message" name="message" maxlength="2000" placeholder="City, deadlines, existing plant…"></textarea></div>
        <input type="hidden" name="result" value="" />
        <input type="hidden" name="estimate_cost" value="" />
        <input type="hidden" name="source" value="" />
        <p class="form-consent">By sending this form, you agree to our <a href="/privacy-policy/">Privacy Policy</a>. We use your details only to answer you and never add you to a mailing list.</p>
        <button type="submit" class="btn btn--sun">Send My Answers {ARROW_SVG}</button>
        <div class="form-status" id="qzStatus" role="status"></div>
      </fieldset>

      <div class="q-done" id="qzDone" hidden>
        <span class="q-done__ic" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6L9 17l-5-5"/></svg></span>
        <h2 tabindex="-1">Thank you<span data-done-name></span>. Your answers are with us.</h2>
        <p>An engineer will read them and contact you about the next step.</p>
      </div>
      <template id="qzCard">{card}</template>
      <script type="application/json" id="qzData">{block}</script>
    </form>

    <aside class="quote-trust reveal" data-d="1">
      <ul class="qt-points">
        <li><b>A plant size</b>One with a net meter, and one that never exports.</li>
        <li><b>What limits it</b>Your space, your load, the state's rule or your own use.</li>
        <li><b>What to fix first</b>Roof, papers and approvals, in order.</li>
        <li><b>The rules that apply</b>For your state, your industry and who owns the site.</li>
        <li><b>Private until you send it</b>The result is worked out in your browser.</li>
      </ul>
    </aside>
  </div>
</section>

<section class="section section--soft qz-static">
  <div class="container narrow">
    <div class="section-head center reveal"><span class="eyebrow">Behind the Result</span><h2>How the <span class="text-grad">Sums Work</span></h2></div>
    <p>The plant with a net meter aims at {SD.MODEL["COVERAGE"]:.0%} of your yearly units. It stops sooner if the space, the sanctioned load or the state's limit runs out first.</p>
    <p>The plant behind the meter is sized so that its midday output stays within your average daytime load. It never exports, so only working days count.</p>
    <p>These are planning figures. A site survey replaces them with measurements. The pages for each <a href="industries.html">industry</a> and each <a href="where-we-work.html#states">state</a> show the same sums on a worked example.</p>
    {space}
    {hours}
  </div>
</section>

<section class="section qz-static">
  <div class="container narrow">
    <div class="section-head center reveal"><span class="eyebrow">Get Ready</span><h2>Papers Worth <span class="text-grad">Collecting Now</span></h2><p>With these in one folder, a proposal and an application both move faster.</p></div>
    {papers}
  </div>
</section>

<section class="section section--soft qz-static">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">FAQ</span><h2>About the <span class="text-grad">Questionnaire</span></h2></div>
    {faq_list(QZ.FAQ)}
  </div>
</section>"""
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": "Solar Questionnaire", "url": SITE_URL + page_url("solar-questionnaire.html"),
           "description": PAGES["solar-questionnaire.html"]["desc"], "applicationCategory": "BusinessApplication", "operatingSystem": "Any",
           "browserRequirements": "Requires JavaScript", "isAccessibleForFree": True, "inLanguage": "en-IN",
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"}, "provider": {"@id": SITE_URL + "/#organization"}},
          faq_ld(QZ.FAQ)]
    return page_shell("questionnaire", body, hero, alt, ld, script="questionnaire.js")


CALC_TICK = '<span class="tick"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12l5 5L20 7"/></svg></span>'


def render_calculator_page():
    """The savings calculator (assets/js/calculator.js), how solar works, why go solar and the questions about cost and subsidy.
    All of it was on the home page until 31 December 2026, when the owner asked for a home page about the company only."""
    hero, alt = next((src, a) for src, a in KOILAMARI_ALBUM if "plant-beside-tea-factory" in src)
    m = SD.MODEL
    ticks = lambda items: '<ul class="benefit-list" style="margin-top:16px;">' + "".join(f"<li>{CALC_TICK}{x}</li>" for x in items) + "</ul>"
    rows = []
    for bill in (2500, 10000, 25000, 100000, 500000):
        r = SD.estimate(bill)
        rows.append([SD.inr(bill), f'{r["size"]:,.1f} kWp', lakh(r["gen"]), f'About {rs(r["monthly"])}', f'{round(r["size"] * SD.M2_PER_KWP["rcc"], -1):,.0f} sq m'])
    table = art_block(("table", "Five bills, at Rs 8 a unit and average sunlight", ["Monthly bill", "Plant size", "Power a year", "Saving a month", "Flat roof it needs"], rows))
    sums = rule_list([
        ("Your bill", f'{m["ENERGY_SHARE"]:.0%} of it counts as energy charges. Fixed charges stay as they are.'),
        ("Plant size", f'Big enough to make {m["COVERAGE"]:.0%} of the units you buy.'),
        ("Losses", f'{1 - m["PR"]:.0%} is taken off for wiring, inverter, heat and dust.'),
        ("Ageing", f'The plant makes {m["DEGRADATION"]:.1%} less each year, over {m["YEARS"]} years.'),
        ("Upkeep", f'{m["OM_RATE"]:.0%} of the cost of the plant each year.'),
        ("Tariff", f'Kept the same for all {m["YEARS"]} years. If your tariff goes up, you save more.'),
        ("Power sent to the grid", "Not counted. Only units you would otherwise buy count as savings."),
        ("Investment", "A rough figure before GST. The final price depends on rooftop or ground mount, location, distance and your site.")])
    flow = open(os.path.join(ROOT, "tools", "solar-flow.svg"), encoding="utf8").read().strip()
    steps = "".join(f'<div class="step reveal" data-d="{i}"><span class="n">{i}</span><div><h3 class="hs">{h}</h3><p>{p}</p></div></div>' for i, (h, p) in enumerate([
        ("Sunlight Captured", "The solar panels turn sunlight into DC power."),
        ("Converted to Power", "The inverter turns DC into the AC power your home or plant uses."),
        ("Grid-Connected", "Surplus power goes to the grid and is set against your bill through net metering."),
        ("Savings Delivered", "You buy fewer units, so the bill drops. We keep the plant running at its best.")], 1))
    body = page_hero(hero, alt, "Free Tool · No Sign-Up", 'Solar Savings <span class="text-sun">Calculator</span>',
                     "Enter your monthly bill. In seconds you see the plant size, the savings and the payback, and you can keep it all as a PDF.", [("Solar Savings Calculator", None)]) + f"""

<section class="section" id="calculator">
  <div class="container">
    <div class="calc-wrap reveal">
      <div class="calc-grid">
        <div>
          <span class="eyebrow" style="color:#fff;">Start Here</span>
          <h2>Work Out Your Savings</h2>
          <p>Type in your average monthly bill and press the button. Change the tariff if your bill shows a different one.</p>
          <ul class="calc-feats">
            <li>{CALC_TICK}Plant size &amp; rough investment</li>
            <li>{CALC_TICK}Monthly, yearly &amp; 25-year savings</li>
            <li>{CALC_TICK}CO₂ avoided, payback &amp; PDF report</li>
          </ul>
          <p class="calc-more">For a factory, hospital, school or farm, the <a href="solar-questionnaire.html">solar questionnaire</a> also looks at your roof, your sanctioned load and the rules in your state.</p>
        </div>
        <div class="calc-tool" id="solar-calculator">
          <div class="calc-form" id="calcForm">
            <div class="cf-row">
              <label for="calcBill">Average monthly electricity bill</label>
              <div class="cf-input"><span class="pfx">₹</span><input type="number" id="calcBill" value="25000" min="500" step="500" inputmode="numeric" /></div>
            </div>
            <div class="cf-2">
              <div class="cf-row">
                <label for="calcTariff">Tariff (₹/unit)</label>
                <div class="cf-input"><span class="pfx">₹</span><input type="number" id="calcTariff" value="8" min="1" step="0.5" /></div>
              </div>
              <div class="cf-row">
                <label for="calcSun">Sunlight in your region</label>
                <select id="calcSun">
                  <option value="4.0">Moderate (~4.0)</option>
                  <option value="4.3" selected>Average India (~4.3)</option>
                  <option value="4.6">High, RJ/GJ (~4.6)</option>
                </select>
              </div>
            </div>
            <div class="cf-row">
              <label for="calcType">Property type</label>
              <select id="calcType">
                <option value="home" data-res="1">Residential rooftop</option>
                <option value="commercial" selected>Commercial / Institutional</option>
                <option value="industrial">Industrial</option>
                <option value="ground">Utility ground-mount</option>
              </select>
            </div>
            <label class="cf-toggle" for="calcSubsidy">
              <input type="checkbox" id="calcSubsidy" />
              <span class="tg"></span>
              <em>Show the Govt. subsidy <b>(PM Surya Ghar, for homes)</b></em>
            </label>
            <button type="button" class="btn btn--sun" id="calcBtn" style="width:100%;">Calculate My Savings
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>
            </button>
          </div>

          <div class="calc-results" id="calcResults" hidden>
            <div class="cr-head">
              <div><span>Recommended system</span><b id="rSize">-</b></div>
              <span class="cr-tag">Personalised estimate</span>
            </div>
            <div class="cr-grid">
              <div class="cr"><span>Est. Investment</span><b id="rCost">-</b></div>
              <div class="cr"><span>Monthly Savings</span><b id="rSave">-</b></div>
              <div class="cr"><span>Payback Period</span><b id="rPayback">-</b></div>
              <div class="cr"><span>Annual Generation</span><b id="rGen">-</b></div>
              <div class="cr accent"><span>25-Year Savings</span><b id="r25">-</b></div>
              <div class="cr green"><span>CO₂ Offset / yr</span><b id="rCo2">-</b></div>
            </div>
            <p class="cr-note" id="rPrice"></p>
            <p class="cr-subsidy" id="rSubsidy" hidden></p>
            <p class="cr-eco" id="rEco">-</p>
            <p class="cr-assume" id="rAssume"></p>
            <div class="cr-actions">
              <button type="button" class="btn btn--primary" id="calcPdf">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12M7 10l5 5 5-5M5 21h14"/></svg>
                Download PDF Report
              </button>
              <a href="/free-solar-quote/" class="btn btn--outline" id="calcQuote">Get an Exact Quote</a>
            </div>
          </div>
        </div>
      </div>
    </div>
    <div class="art-cta entry-band reveal"><p><b>Solar for your home?</b> PM Surya Ghar takes new applications from 4 January 2027, with a subsidy of up to Rs&nbsp;78,000. <a href="pm-surya-ghar-subsidy.html">See the steps and dates</a></p><a class="btn btn--sun" href="/free-solar-quote/#segment=home&amp;scheme=pm-surya-ghar">Leave Your Details</a></div>
  </div>
</section>

<section class="section section--soft qz-static" id="examples">
  <div class="container narrow">
    <div class="section-head center reveal"><span class="eyebrow">Examples</span><h2>What Size of Plant <span class="text-grad">Fits Your Bill?</span></h2><p>The same sums as the calculator, worked out for five bills.</p></div>
    {table}
    <h3 class="calc-sums">How the Sums Work</h3>
    {sums}
  </div>
</section>

<section class="section how" id="how">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">How Solar Works</span><h2>How Solar <span class="text-grad">Cuts Your Bill</span></h2></div>
    <div class="how__grid">
      <div class="how__media reveal">
{flow}
      </div>
      <div class="steps">{steps}</div>
    </div>
    <div class="section-cta reveal"><a class="btn btn--outline" href="how-it-works.html">Every Step, From Enquiry to Switch-On {ARROW_SVG}</a></div>
  </div>
</section>

<section class="section section--soft" id="why-solar">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Why Go Solar</span><h2>What Solar Does <span class="text-grad">for a Business or Home</span></h2></div>
    <div class="prose reveal">
      <p>Electricity is one of the largest running costs for Indian factories, institutions and homes. A well-built <strong>solar power plant</strong> cuts that bill from its first month, protects you when tariffs rise, and usually pays for itself in <strong>3 to 5 years</strong>. It then keeps working for 25 years or more.</p>
      <p>Solar equipment carries 5% GST, a business that owns its plant can claim accelerated depreciation, and <strong>PM Surya Ghar</strong> supports home rooftops. <a href="solar-schemes-india.html">See every government scheme</a>.</p>
    </div>
    <div class="content-cols reveal" data-d="1" style="margin-top:40px;">
      <div>
        <h3>Built for Indian Conditions</h3>
        <p>From the deserts of Rajasthan to the tea gardens of Assam, we build ground-mount and rooftop plants that stand up to heat, monsoon and dust.</p>
        {ticks(["Cut electricity bills by up to 90%", "3 to 5 year payback, 25+ year working life", "Home subsidy &amp; accelerated depreciation"])}
      </div>
      <div>
        <h3>One Accountable Partner</h3>
        <p>No juggling of vendors. Our ex-army team delivers the whole plant under one roof, and is trusted by Tata Power Solar, Tata Steel, Tata Motors and more.</p>
        {ticks(["Tier-1 modules &amp; ISO-grade workmanship", "Approvals &amp; net metering, start to finish", "O&amp;M &amp; performance monitoring"])}
      </div>
    </div>
  </div>
</section>

<section class="section faq-section" id="faq">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">FAQ</span><h2>Cost, Savings <span class="text-grad">and Subsidy</span></h2></div>
    {faq_list(CALCULATOR_FAQ)}
    <div class="section-cta reveal"><a class="btn btn--sun" href="free-solar-quote.html">Get a Free Quote {ARROW_SVG}</a><a class="btn btn--outline" href="solar-plant-cost-india.html">What Changes the Price</a></div>
  </div>
</section>"""
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": "Solar Savings Calculator", "url": SITE_URL + page_url("solar-savings-calculator.html"),
           "description": PAGES["solar-savings-calculator.html"]["desc"], "applicationCategory": "FinanceApplication", "operatingSystem": "Any",
           "browserRequirements": "Requires JavaScript", "isAccessibleForFree": True, "inLanguage": "en-IN",
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"}, "provider": {"@id": SITE_URL + "/#organization"}},
          faq_ld(CALCULATOR_FAQ)]
    return page_shell("calculator", body, hero, alt, ld, script="calculator.js")


# ------------------------------------------------------- watch pages ----
# Google indexes a video only on a "watch page": a page whose main content is that one video.
# Each video gets one; everywhere else the video still plays, but only the watch page carries VideoObject markup.
_KV1, _KV2 = KOOMBER_VIDEOS[0], KOOMBER_VIDEOS[1]
_PB = next(c for c in COVERAGE if c["id"] == "prerana-bharati-koomber-video")
WATCH = [
    dict(file="video-koomber-cm-ribbon-cutting.html", kind="file", src=_KV1[0], poster=_KV1[1], dur=_KV1[3], orient=_KV1[4],
         h1="The Chief Minister Cuts the Ribbon at Koomber Solar Plant",
         title="Video: CM Opens Koomber 595 kWp Solar Plant, Assam",
         desc="Video: Assam Chief Minister Dr Himanta Biswa Sarma cuts the ribbon at the 595 kWp Koomber Tea Estate solar plant built by Arrays Ingenieria, 1 Oct 2026.",
         name=_KV1[2], date="2026-10-01"),
    dict(file="video-koomber-solar-plant-inauguration.html", kind="file", src=_KV2[0], poster=_KV2[1], dur=_KV2[3], orient=_KV2[4],
         h1="Inauguration of the 595 kWp Koomber Solar Plant",
         title="Video: Koomber 595 kWp Solar Plant Inauguration, Assam",
         desc="Video of the inauguration ceremony at the 595 kWp ground-mounted solar plant at Koomber Tea Estate, Assam, installed by Arrays Ingenieria, 1 Oct 2026.",
         name=_KV2[2], date="2026-10-01"),
    dict(file="video-koilamari-tea-estate-solar-plant-drone.html", kind="file", src=KOILAMARI_FILM, poster=KOILAMARI_FILM[:-4] + ".jpg", dur="PT35S",
         orient="landscape", h1="Koilamari Tea Estate Solar Plant From the Air",
         title="Video: 350 kWp Koilamari Tea Estate Solar Plant, Assam",
         desc="Drone film of the 350 kWp solar plant at Koilamari Tea Estate, North Lakhimpur, Assam: the tea factory, the module rows and the puja, 30 Dec 2026.",
         name="The 350 kWp solar plant at Koilamari Tea Estate, Assam, filmed by drone on inauguration day, EPC by Arrays Ingenieria",
         date="2026-12-30", shown="30 Dec 2026", place="Koilamari Tea Estate, North Lakhimpur, Assam", case="project-koilamari-tea-estate-350kwp-solar.html",
         about=["The film flies towards the plant with the estate's tea factory behind it, crosses the tea bushes beside the factory, circles the plot and "
                "rises over the module rows and the green inverter canopies. It ends with the puja at the AC panel and a last look at the whole plant.",
                "Arrays Ingenieria was the EPC contractor for the whole plant and completed it in record time. It was inaugurated on 30 December 2026.",
                "Filmed by drone the same day. Length: 35 seconds, no sound."]),
    dict(file="video-prerana-bharati-koomber-solar-report.html", kind="youtube", yt=_PB["youtube"], poster=_PB["img"],
         h1="News Report: 595 kW Solar Plant Inaugurated at Koomber Tea Garden",
         title="Video: Prerana Bharati Report on Koomber Solar Plant",
         desc="Prerana Bharati's Hindi news video on the Chief Minister inaugurating the 595 kWp Koomber Tea Garden solar plant installed by Arrays Ingenieria in Assam.",
         name=_PB["original"], date=_PB["date"], outlet=_PB["outlet"], url=_PB["url"], summary=_PB["summary"]),
]
# news reports posted as Facebook videos (shown in Facebook's own player). The date shown is the day of the event each report
# covers; Facebook's exact posting dates could not be read, so the markup uses the event date too (see the note in README).
_FB_EVENT = {"ne-reports-orangajuli": ("2026-09-04", "4 Sep 2026", "Orangajuli Tea Estate, Udalguri, Assam"),
             "sonari-live": ("2026-09-25", "25 Sep 2026", "Borpatra Tea Estate, Sonari, Assam"),
             "news-axom": ("2026-09-25", "25 Sep 2026", "Borpatra Tea Estate, Sonari, Assam"),
             "news-axom-koomber": ("2026-10-01", "1 Oct 2026", "Koomber Tea Estate, Cachar, Assam")}
_FB_PAGES = {
    "ne-reports-orangajuli": ("video-ne-reports-orangajuli-450kw-solar-launch.html",
        "NE Reports: Orangajuli 450 kW Solar Plant Launch",
        "Video: NE Reports on the Orangajuli 450 kW Solar Plant",
        "NE Reports video of the ribbon-cutting at the 450 kW ground-mount solar plant Arrays Ingenieria built at Orangajuli Tea Estate, Assam, on Janmashtami."),
    "sonari-live": ("video-sonari-live-borpatra-230kw-solar-report.html",
        "Sonari Live: Borpatra 230 kW Solar Plant Launched",
        "Video: Sonari Live on the Borpatra 230 kW Solar Plant",
        "Sonari Live's report on the launch of the 230 kW solar plant Arrays Ingenieria built at Goodricke's Borpatra Tea Garden in Sonari, Assam, in Sep 2026."),
    "news-axom": ("video-news-axom-borpatra-230kw-solar-report.html",
        "News Axom: Borpatra 230 kW Solar Project Launch",
        "Video: News Axom on the Borpatra 230 kW Solar Project",
        "News Axom TV's report on the 230 kW solar project at Borpatra Tea Garden, Assam, built by Arrays Ingenieria: a step towards decarbonisation, Sep 2026."),
    "news-axom-koomber": ("video-news-axom-koomber-595kwp-solar-inauguration.html",
        "News Axom: Koomber 595 kWp Solar Plant Inauguration",
        "Video: News Axom on the Koomber 595 kWp Solar Inauguration",
        "News Axom's video report from the CM's inauguration of the 595 kWp solar plant at Koomber Tea Estate, Assam, installed by Arrays Ingenieria, 1 Oct 2026."),
}
for _cid, (_file, _h1, _title, _desc) in _FB_PAGES.items():
    _c = next(c for c in COVERAGE if c["id"] == _cid)
    _d, _shown, _place = _FB_EVENT[_cid]
    WATCH.append(dict(file=_file, kind="facebook", fb=_c["url"], cid=_cid, poster=_c["img"], h1=_h1, title=_title, desc=_desc,
                      name=_c.get("original") or _c["headline"], date=_d, shown=_shown, place=_place,
                      outlet=_c["outlet"], url=_c["url"], summary=_c["summary"]))
for _w in WATCH:
    PAGES[_w["file"]] = dict(path=page_url(_w["file"]), crumb=_w["h1"], parent="gallery", title=_w["title"], desc=_w["desc"])
WATCH_BY_SRC = {w.get("src") or w.get("yt") or w.get("cid"): w for w in WATCH}


def watch_url(key):
    """The watch page of a video file path or YouTube id, for links from other pages."""
    w = WATCH_BY_SRC.get(key)
    return page_url(w["file"]) if w else None


def video_ld(w):
    base = {"@context": "https://schema.org", "@type": "VideoObject", "name": w["name"], "description": w["desc"],
            "thumbnailUrl": [f"{SITE_URL}/{w['poster']}"], "uploadDate": ist(w["date"]),
            "url": SITE_URL + page_url(w["file"]), "inLanguage": "hi" if w["kind"] == "youtube" else "en"}
    if w["kind"] == "file":
        base.update({"contentUrl": f"{SITE_URL}/{w['src']}", "duration": w["dur"], "publisher": {"@id": SITE_URL + "/#organization"},
                     "creator": image_rights()["creator"],
                     "contentLocation": {"@type": "Place", "name": w.get("place", "Koomber Tea Estate, Cachar, Assam")}})
    elif w["kind"] == "youtube":
        base.update({"embedUrl": f"https://www.youtube-nocookie.com/embed/{w['yt']}", "sameAs": w["url"],
                     "publisher": {"@type": "Organization", "name": w["outlet"]}})
    else:
        base.pop("inLanguage")
        base.update({"embedUrl": fb_player(w["fb"]), "sameAs": w["url"], "publisher": {"@type": "Organization", "name": w["outlet"]},
                     "contentLocation": {"@type": "Place", "name": w["place"]}})
    return base


def fb_player(url):
    from urllib.parse import quote
    return "https://www.facebook.com/plugins/video.php?href=" + quote(url, safe="") + "&show_text=false&width=560"


def render_watch_page(w):
    case = w.get("case") or {"ne-reports-orangajuli": "project-orangajuli-tea-estate-450kw-solar.html", "sonari-live": "project-barpatra-tea-estate-230kw-solar.html",
            "news-axom": "project-barpatra-tea-estate-230kw-solar.html"}.get(w.get("cid"), "project-koomber-tea-estate-595kwp-solar-cm-inauguration.html")
    plant = next(p for p in PROJECTS if p["file"] == case)
    facts = "".join(f'<div class="spec"><span>{k}</span><b>{esc(plant[f])}</b></div>' for k, f in (
        ("Capacity", "capacity"), ("Plant type", "kind"), ("Location", "location"), ("Client", "client"), ("Partner / programme", "partner"), ("Our role", "role"), ("Year", "year")) if plant[f])
    others = "".join(f'<a class="btn btn--outline" href="{x["file"]}">{esc(x["h1"])}</a>' for x in WATCH if x is not w)
    if w["kind"] == "file":
        dims = image_size(os.path.join(ROOT, w["poster"])) or (16, 9)
        player = (f'<video class="watch-video watch-video--{w["orient"]}" controls playsinline preload="metadata" poster="{w["poster"]}" '
                  f'width="{dims[0]}" height="{dims[1]}" aria-label="{esc(w["name"])}"><source src="{w["src"][:-4]}.webm" type="video/webm" />'
                  f'<source src="{w["src"]}" type="video/mp4" /></video>')
        about = (f"<p>{esc(w['name'])}. On 1 October 2026 the Chief Minister of Assam, Dr Himanta Biswa Sarma, inaugurated the 595 kWp "
                 f"ground-mounted, on-grid solar power plant at Koomber Tea Estate in Cachar, Assam.{esc(VIDEO_DESC)}</p>"
                 f"<p>Filmed at the plant on 1 October 2026. Length: {int(w['dur'].strip('PTS'))} seconds, no sound needed.</p>")
        if w.get("about"):
            about = "".join(f"<p>{esc(x)}</p>" for x in w["about"])
    elif w["kind"] == "facebook":
        player = (f'<div class="watch-frame watch-frame--fb{" watch-frame--portrait" if "/reel/" in w["fb"] else ""}"><iframe src="{esc(fb_player(w["fb"]))}" title="{esc(w["h1"])}" '
                  f'allow="autoplay; clipboard-write; encrypted-media; picture-in-picture; web-share" allowfullscreen></iframe></div>')
        about = (f"<p>{esc(w['summary'])}</p><p>A news report by {esc(w['outlet'])}, shared on Facebook, about the event on {w['shown']}. "
                 f"<a href=\"{w['url']}\" target=\"_blank\" rel=\"noopener\">Watch on Facebook</a>.</p>")
    else:
        player = (f'<div class="watch-frame"><iframe src="https://www.youtube-nocookie.com/embed/{w["yt"]}?rel=0" title="{esc(w["name"])}" '
                  f'allow="accelerometer; encrypted-media; gyroscope; picture-in-picture; fullscreen" allowfullscreen></iframe></div>')
        about = (f"<p>{esc(w['summary'])}</p><p>Original title (Hindi): <span lang=\"hi\">{esc(w['name'])}</span>. Published by "
                 f"{esc(w['outlet'])} on YouTube on 1 October 2026. <a href=\"{w['url']}\" target=\"_blank\" rel=\"noopener\">Watch on YouTube</a>.</p>")
    body = f"""
<section class="section watch">
  <div class="container watch__in">
    <nav class="breadcrumb watch__crumb" aria-label="Breadcrumb"><a href="index.html">Home</a><span>/</span><a href="gallery.html">Photo &amp; Video Gallery</a><span>/</span>Video</nav>
    <h1 class="watch__title">{esc(w["h1"])}</h1>
    <div class="watch__player">{player}</div>
    <div class="watch__about">
      <p class="watch__meta"><time datetime="{w["date"]}">{w.get("shown", "1 Oct 2026")}</time> · {esc(w.get("place", "Koomber Tea Estate, Cachar, Assam"))}</p>
      {about}
      <h2 class="watch__more">The Plant in This Video</h2>
      <p>{esc(plant["intro"])}</p>
      <div class="watch__facts">{facts}</div>
      <div class="section-cta watch__cta"><a class="btn btn--outline" href="{case}">Read the Case Study</a><a class="btn btn--outline" href="gallery.html">Photo &amp; Video Gallery</a></div>
      <h2 class="watch__more">More Videos</h2>
      <div class="section-cta watch__cta">{others}</div>
    </div>
  </div>
</section>"""
    return page_shell("gallery", body, w["poster"], w["name"], [video_ld(w)])


# ------------------------------------------------------ industry pages ----
SMALL_WORDS = {"a", "an", "the", "and", "or", "of", "for", "to", "in", "on", "with", "at", "by", "is", "than", "it", "not"}
CHECKED = "2026-12-22"  # when the facts on the industry and state pages were last checked


def tcase(s):
    """Headings on the site use title style: 'Why solar suits a mine' -> 'Why Solar Suits a Mine'."""
    words = s.split(" ")
    return " ".join(w if (i and w.lower() in SMALL_WORDS) else w[:1].upper() + w[1:] for i, w in enumerate(words))


def two_tone(s):
    """Heading with its last two words in the brand gradient, like the hand-written pages."""
    w = tcase(s).split(" ")
    k = 2 if len(w) > 3 else 1
    return " ".join(w[:-k]) + ' <span class="text-grad">' + " ".join(w[-k:]) + "</span>"


def lakh(v, unit="units"):
    if v >= 1e7:
        return f"{v / 1e7:.1f} crore {unit}"
    if v >= 1e5:
        return f"{v / 1e5:.1f} lakh {unit}"
    return f"{round(v, -3):,.0f} {unit}"


def rs(v):
    """Rs 88 lakh, Rs 5.6 crore, Rs 82,000: two figures are plenty for a planning number."""
    if v < 1e5:
        return f"Rs {round(v, -3):,.0f}"
    x, unit = (v / 1e7, "crore") if v >= 1e7 else (v / 1e5, "lakh")
    return f"Rs {x:.0f} {unit}" if x >= 10 else f"Rs {round(x, 1):g} {unit}"


def half(v):
    """Payback to the nearest half year, as the sums are not better than that."""
    x = round(v * 2) / 2
    return f"{x:.0f}" if x == int(x) else f"{x:.1f}"


LIMITS = {"cap": "the state's net-metering cap", "load": "the sanctioned load", "area": "the space available",
          "daytime": "the daytime load", "units": "the units you use"}


NET_METER = ("With a Net Meter", "Surplus goes to the grid and earns credit")
BEHIND_METER = ("Behind the Meter", "No export: every unit is used on site")


def ex_card(title, sub, size, limit, share, output, cost, saving, payback, meter=0, priced=True):
    """One plant of a worked example. The questionnaire uses the same card, without cost and payback, as a template that its script fills in."""
    cost, payback = (f'\n        <div class="spec"><span>{k}</span><b>{v}</b></div>' if priced else "" for k, v in (("Estimated cost", cost), ("Simple payback", payback)))
    return f"""<div class="ex-card"><h3>{title}</h3><p class="ex-sub">{sub}</p>
        <p class="ex-size">{size} <span>kWp</span></p><p class="ex-limit">Limited by {limit}</p>
        <p class="ex-share"><b>{share}</b> of the year's units</p><div class="ex-meter" aria-hidden="true"><span style="width:{meter}%"></span></div>
        <div class="spec"><span>Yearly output</span><b>{output}</b></div>{cost}
        <div class="spec"><span>Saving in year one</span><b>{saving}</b></div>{payback}</div>"""


def example_cards(fit_args, labels=NET_METER):
    """The two-way worked example: with a net meter, and behind the meter without export. Sums in solar_data.fit()."""
    r = SD.fit(**fit_args)
    out = []
    for key, labels in (("nm", labels), ("btm", BEHIND_METER)):
        x = r[key]
        share = round(x["share"] * 100)
        out.append(ex_card(*labels, f'{x["size"]:,.0f}', LIMITS[x["limit"]], f"{share}%", lakh(x["gen"]), rs(x["cost"]), rs(x["saving"]),
                           f'About {half(x["payback"])} years', max(share, 1)))
    return '<div class="ex-grid reveal">' + "".join(out) + "</div>"


def example_note(sun_text="We used 4.3 sun hours a day at 80% performance, about 1,256 units per kWp a year.", priced=True):
    """How an example was worked out. priced=False: the questionnaire's version, which shows no cost."""
    money = ("The costs are lump-sum estimates. They leave out the extra cost of modules with listed Indian cells, which a net-metered plant and any plant for a "
             "public owner need. Upkeep is 1% of cost a year and output falls 0.7% a year. ") if priced else ""
    return (f"{sun_text} {money}"
            "The plant without export is sized so that its midday output stays within the average daytime load, and only working days are counted. "
            + ("Fixed charges, finance and tax benefits are left out." if priced else "Fixed charges are left out."))


# Under every worked example. The price per watt behind the lump sum is never shown (owner's decision, 23 December 2026).
PRICE_LINE = ('<p class="ex-price">The cost is a rough estimate before GST. The final price depends on rooftop or ground mount, location, distance and your site. '
              '<a href="solar-plant-cost-india.html">See what changes the price</a>.</p>')


def render_price_text():
    """The price in the running text of the service pages."""
    return ("<p>Every site is different, so we do not work from a price list. The price depends on rooftop or ground mount, location, distance and your site. "
            "We study your power bills and visit first, then send one written price for the whole job. "
            '<a href="solar-plant-cost-india.html">See what changes the price</a>.</p>')


def render_payback_text():
    """One sentence for the industries page, from the worked examples."""
    return (f"In our worked examples, a net-metered plant pays back in about {RETURNS[1]} to {RETURNS[2]} years before tax. "
            '<a href="solar-plant-cost-india.html">See what changes the price</a>.')


def src_list(keys):
    return [ST.SRC.get(k) or IND.SRC.get(k) or ART_SRC[k] for k in keys]


def source_block(keys, checked):
    """Numbered sources (each once) and the planning note at the foot of an industry or state page."""
    items = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{esc(n)}</a></li>' for n, u in src_list(list(dict.fromkeys(keys))))
    return (f'<div class="src-block"><h3 id="sources">Sources</h3><ol class="art-sources">{items}</ol>\n    <p class="art-disclaimer">For planning only. Rules, tariffs '
            "and prices change: confirm them with your DISCOM, the notifying authority and your tax adviser before you commit. "
            f"Checked {fmt_date(checked)}.</p></div>")


def link_list(files):
    return "".join(f'<li><a href="{f}">{esc(page_label(f))}</a></li>' for f in files if f in PAGES)


def more_block(cols):
    """Three short lists of links at the foot of an industry or state page."""
    return '<div class="more-grid">' + "".join(f"<div><h3>{h}</h3><ul>{links}</ul></div>" for h, links in cols if links) + "</div>"


def faq_ld(faq):
    plain = lambda t: html.unescape(re.sub(r"<[^>]+>", "", t))
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in faq]}


def faq_list(faq):
    return '<div class="faq-list reveal">' + "".join(
        f'<details class="faq"><summary>{esc(q)}</summary><div class="faq-a">{a}</div></details>' for q, a in faq) + "</div>"


def rule_list(rules):
    return '<dl class="rule-list reveal">' + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in rules) + "</dl>"


def industry_key(e):
    return e["file"][len("solar-for-"):-len(".html")]


def scene_file(e):
    return f"assets/scenes/{SCN.SCENES[industry_key(e)][0]}.svg"


def scene_section(e, jump):
    """The animated drawing of this industry with four numbered points. jump: (anchor, label) links to the parts of the page.
    The page loads the still version (#still); main.js swaps in the moving one."""
    x, (_, alt, _, pins) = IX.EXTRA[industry_key(e)], SCN.SCENES[industry_key(e)]
    assert len(pins) == len(x["points"]) == 4, industry_key(e)
    dots = "".join(f'<span class="scene__pin" style="left:{px / SCN.W:.2%};top:{py / SCN.H:.2%}" aria-hidden="true">{i}</span>'
                   for i, (px, py) in enumerate(pins, 1))
    points = "".join(f"<li><b>{h}</b><span>{p}</span></li>" for h, p in x["points"])
    nav = "".join(f'<a href="#{k}">{n}</a>' for k, n in jump)
    return f"""<section class="section section--soft scene-sec" id="layout">
  <div class="container">
    <nav class="sc-nav" aria-label="On this page">{nav}</nav>
    <div class="section-head center reveal"><span class="eyebrow">The Layout</span><h2>{named("Where solar goes " + at_words(e)[0], at_words(e)[1])}</h2><p>{x["intro"]}</p></div>
    <div class="scene reveal">
      <figure class="scene__art">
        <div class="scene__pic"><img class="scene__img" src="{scene_file(e)}#still" alt="Drawing: {esc(alt[:1].lower() + alt[1:])}" width="{SCN.W}" height="{SCN.H}" />{dots}</div>
        <figcaption>A drawing to explain the layout, not a photo of one of our plants.</figcaption>
      </figure>
      <ol class="scene__pts">{points}</ol>
    </div>
  </div>
</section>"""


def named(start, thing, end=""):
    """A heading that names the industry, with that name in the brand gradient: named("Where solar goes at a", "hospital")."""
    tail = tcase(thing)[:1].upper() + tcase(thing)[1:] + end
    return f'{tcase(start)} <span class="text-grad{" nobr" if len(tail) < 17 else ""}">{tail}</span>'


def at_words(e):
    """"on a tea estate" -> ("on a", "tea estate"); "at an office or mall" -> ("at an", "office or mall")."""
    prep, article, thing = IX.EXTRA[industry_key(e)]["at"].split(" ", 2)
    return f"{prep} {article}", thing


def units_text(v):
    return f"{v / 1e5:g} lakh" if v >= 1e5 else f"{v:,}"


def two_figures(v):
    """357 -> 360, 1,226 -> 1,200, 12 -> 12: sizes in the table are for planning."""
    step = 10 ** max(0, len(str(int(v))) - 2)
    return int(round(v / step) * step)


def space_text(kwp, surface):
    m2 = kwp * SD.M2_PER_KWP[surface]
    if surface == "ground":
        acres = m2 / 4047
        if acres < 0.5:
            return f"{two_figures(m2):,} sq m of land"
        return f"{acres:.0f} acres of land" if acres >= 10 else f"{acres:.1f} acres of land"
    return f"{two_figures(m2):,} sq m of " + ("flat roof" if surface == "rcc" else "sheet roof")


def size_section(e):
    """Plant sizes for a small, a middling and a large site of this kind: the worked example's tariff, shifts and sanctioned load, scaled."""
    x = IX.EXTRA[industry_key(e)]
    if "sizes" not in x:
        return ""
    base = e["example"]["fit"]
    surface = x.get("surface") or base.get("surface", "sheet")
    rows = []
    for name, units in x["sizes"]:
        r = SD.fit(units, base["tariff"], base["pattern"], base["days"], None, surface, base["load_kw"] * units / base["units_month"], base["cap_kw"])
        big = max(("nm", "btm"), key=lambda k: r[k]["size"])
        rows.append([name, units_text(units), f'{two_figures(r["nm"]["size"]):,} kWp', f'{two_figures(r["btm"]["size"]):,} kWp',
                     space_text(r[big]["size"], surface), rs(r[big]["saving"])])
    article, thing = at_words(e)[0].split(" ")[1], at_words(e)[1]
    return f"""
<section class="section section--soft" id="size">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Plant Size</span><h2>{named(f"How big a plant does {article}", thing, " Need?")}</h2><p>Find the row closest to your electricity bill. The bill sets the size first, then the space and the sanctioned load.</p></div>
    <div class="size-table reveal">{art_block(("table", f"Solar plant size for {x['many']}", ["Your site", "Units bought a month", "With a net meter", "Without export", "Space for the larger one", "Its saving a year"], rows))}
    <p class="table-note">Planning figures at Rs {base["tariff"]:.2f} a unit, with the shifts and working days of the example below. Net metering is limited to {base["cap_kw"]:,} kW here; your state may allow more or less. {x["note"] + " " if x.get("note") else ""}Your bills and a site visit give the real size.</p></div>
  </div>
</section>"""


def industry_jump(e, work="#work"):
    """The links at the top of the page. Google can show such anchors as "jump to" links."""
    out = [("layout", "Layout")] + ([("size", "Plant Size")] if "sizes" in IX.EXTRA[industry_key(e)] else []) + ([("example", "Worked Example")] if e.get("example") else [])
    return out + [("checks", "Site Checks"), ("rules", "Rules"), ("work", "Our Work"), ("faq", "Questions")]


def industry_site(e):
    heading = two_tone(e["site_heading"]) if e.get("site_heading") else named("What we check " + at_words(e)[0], at_words(e)[1])
    return f"""<section class="section" id="checks">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">On Site</span><h2>{heading}</h2></div>
    <div class="pd-grid">{"".join(f'<div class="pd-card reveal" data-d="{i % 3}"><h3>{h}</h3><p>{p}</p></div>' for i, (h, p) in enumerate(e["site"]))}</div>
  </div>
</section>"""


def industry_example(e):
    """The worked example. An entry may name a "city": the sums then use that city's yield, as on the state pages."""
    ex = e["example"]
    fit, note = (ST.example_args(e), state_example_note(e)) if ex.get("city") else (ex["fit"], example_note())
    return f"""
<section class="section" id="example">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Worked Example</span><h2>{two_tone(ex["who"])}</h2><p>{ex["text"]}</p></div>
    {example_cards(fit)}
    {PRICE_LINE}
    <div class="ex-notes reveal"><p class="ex-take"><b>What this shows.</b> {ex["take"]}</p>
    <details class="ex-how"><summary>How we worked it out</summary><p>{note}</p></details></div>
    <div class="section-cta reveal"><a class="btn btn--sun" href="/solar-questionnaire/#sector={industry_key(e)}">Check Your Own Site {ARROW_SVG}</a><a class="btn btn--outline" href="free-solar-quote.html">Get a Free Quote</a></div>
  </div>
</section>"""


def industry_rules(e, attrs=""):
    return f"""<section class="section section--soft"{attrs}>
  <div class="container narrow">
    <div class="section-head center reveal"><span class="eyebrow">Rules, December 2026</span><h2>{named("Solar rules for", IX.EXTRA[industry_key(e)]["many"])}</h2></div>
    {rule_list(e["rules"])}
  </div>
</section>"""


def industry_faq(e, soft, attrs=""):
    return f"""<section class="section{" section--soft" if soft else ""}"{attrs}>
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">FAQ</span><h2>{named("Questions from", IX.EXTRA[industry_key(e)]["many"])}</h2></div>
    {faq_list(e["faq"])}
  </div>
</section>"""


def industry_more(e, soft, checked=CHECKED):
    sources = list(e["sources"])
    return f"""<section class="section{" section--soft" if soft else ""}">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Read Next</span><h2>Guides, Industries <span class="text-grad">and States</span></h2></div>
    {more_block([("Guides", link_list(e["guides"])), ("Similar industries", link_list(e["related"]) + '<li><a href="industries.html">All industries</a></li>'),
                 ("State by state", link_list([state_page(s) for s in e["states"]]) + '<li><a href="where-we-work.html#states">Every state and union territory</a></li>')])}
    {source_block(sources, checked)}
  </div>
</section>"""


def render_tea_detail():
    """The practical half of the hand-written tea-estate page, from IND.TEA."""
    e = IND.TEA
    ld = json.dumps(faq_ld(e["faq"]), ensure_ascii=False, indent=2)
    return "\n\n".join([industry_site(e), render_team(), size_section(e).strip(), industry_example(e).strip(), industry_rules(e, ' id="rules"'), industry_faq(e, False, ' id="faq"'),
                        industry_more(e, True, STATES_CHECKED), f'<script type="application/ld+json">\n{ld}\n</script>'])


def render_industry_page(e):
    img, alt = IMG[e["hero"]]
    group = dict(IND.GROUPS)[e["group"]]
    spec = "".join(f'<div class="spec"><span>{k}</span><b>{v}</b></div>' for k, v in e["glance"] + [TEAM_ROW])
    why_h, paras = e["why"]
    quiz = f"/solar-questionnaire/#sector={industry_key(e)}"
    example = industry_example(e) if e.get("example") else ""
    for i, key in enumerate(("table", "table2")):
        if e.get(key):
            head, text, cols, rows = e[key]
            example += f"""
<section class="section">
  <div class="container narrow">
    <div class="section-head center reveal"><h2>{two_tone(head)}</h2><p>{text}</p></div>{art_block(("table", tcase(head), cols, rows))}
  </div>
</section>"""
    text, files = e["work"]
    own = not re.match(r"No |Our closest", text)
    cases = "".join(case_card(next(p for p in PROJECTS if p["file"] == f), i) for i, f in enumerate(files))
    published = ""
    if e["published"]:
        items = "".join(f'<li>{t} <a href="{src_list([k])[0][1]}" target="_blank" rel="noopener">Source</a></li>' for t, k in e["published"])
        published = f"""
<section class="section section--soft">
  <div class="container narrow">
    <div class="section-head center reveal"><span class="eyebrow">Published Examples</span><h2>What Others <span class="text-grad">Have Built</span></h2><p>These are other companies' projects, taken from published reports. We did not build them.</p></div>
    <ul class="pub-list reveal">{items}</ul>
  </div>
</section>"""
    body = page_hero(img, alt, f"Industries · {group}", e["h1"], e["lead"], [("Industries", "industries.html"), (e["short"], None)], team=True) + f"""
{scene_section(e, industry_jump(e))}

<section class="section">
  <div class="container detail-grid">
    <div class="detail-body reveal">
      <h2>{tcase(why_h)}</h2>
      {"".join(f"<p>{p}</p>" for p in paras)}
    </div>
    <aside class="detail-aside reveal" data-d="1">
      <div class="aside-card"><h3 class="aside-h">At a Glance</h3>{spec}</div>
      <div class="aside-card cta"><h3 class="aside-h">What Size Suits You?</h3><p>Answer a few questions about your site. You get a plant size and a list of papers at once.</p><a class="btn btn--sun" href="{quiz}">Start the Questionnaire</a></div>
    </aside>
  </div>
</section>

{industry_site(e)}

{render_team()}
{size_section(e)}
{example}

{industry_rules(e, ' id="rules"')}

<section class="section" id="work">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Our Work</span><h2>{'What We Have <span class="text-grad">Built Here</span>' if own else 'Our Closest <span class="text-grad">Work So Far</span>'}</h2><p>{text}</p></div>
    <div class="case-grid">{cases}</div>
    <div class="section-cta reveal"><a class="btn btn--outline" href="projects.html">All Projects {ARROW_SVG}</a></div>
  </div>
</section>
{published}

{industry_faq(e, not e["published"], ' id="faq"')}

{industry_more(e, bool(e["published"]))}"""
    name = html.unescape(re.sub(r"<[^>]+>", "", e["h1"]))
    ld = [{"@context": "https://schema.org", "@type": "Service", "name": name, "serviceType": "Solar EPC, installation and commissioning",
           "description": e["desc"], "url": SITE_URL + page_url(e["file"]), "image": [f"{SITE_URL}/{img}", f"{SITE_URL}/{scene_file(e)}"],
           "areaServed": {"@type": "Country", "name": "India"},
           "audience": {"@type": "BusinessAudience", "audienceType": e["short"]}},
          faq_ld(e["faq"])]
    return page_shell("industries", body, img, alt, ld)


def ind_card(e, text=None):
    icon = f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{IND.ICONS[e["icon"]]}</svg>'
    return f'<a class="ind-card" href="{e["file"]}"><span class="ic">{icon}</span><span><b>{esc(e["short"])}</b><span>{text or e["card"]}</span></span></a>'


def scene_card(e):
    """A card on the hub, with the drawing (still) in place of the icon."""
    return (f'<a class="scene-card" href="{e["file"]}"><img src="{scene_file(e)}#still" alt="Drawing: {esc(SCN.SCENES[industry_key(e)][1][:1].lower() + SCN.SCENES[industry_key(e)][1][1:])}" '
            f'width="{SCN.W}" height="{SCN.H}" /><span><b>{esc(e["short"])}</b><span>{e["card"]}</span></span></a>')


def explore_body(inds, states, more="All States"):
    """Linked industry cards, then a row of state links."""
    by_key = {industry_key(e): e for e in [IND.TEA] + IND.INDUSTRIES}
    cards = "".join(ind_card(by_key[k]) for k in inds)
    chips = "".join(f'<a href="{state_page(s)}">{esc(s)}</a>' for s in states)
    row = f'\n    <nav class="sc-nav state-links reveal" aria-label="Solar by state"><b>Solar by State</b>{chips}<a class="all" href="where-we-work.html#states">{more}</a></nav>' if states else ""
    return f'<div class="ind-grid reveal">{cards}</div>{row}'


def explore_section(head, text, inds, states, cls="section section--soft", eyebrow="Who We Serve"):
    return f"""<section class="{cls} explore">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">{eyebrow}</span><h2>{head}</h2><p>{text}</p></div>
    {explore_body(inds, states)}
    <div class="section-cta reveal"><a class="btn btn--outline" href="industries.html">All {len(IND.INDUSTRIES) + 1} Industries {ARROW_SVG}</a>{"" if states else '<a class="btn btn--outline" href="where-we-work.html#states">All States of India</a>'}</div>
  </div>
</section>"""


PAGE_TEXT = "Each page has a worked example and the rules as they stand in December 2026."


def render_explore(fname):
    """The block on the service pages and on the general pages (home, FAQ, how it works, about)."""
    if fname == "index.html":
        return explore_section('Industries <span class="text-grad">We Serve</span>', "We build solar plants for factories, tea estates, institutions and developers, anywhere in India. Pick your industry to see how.",
                               EX.HOME, [], "section explore--many", "Who We Build For")
    if fname in EX.SERVICES:
        name, inds, states = EX.SERVICES[fname]
        return explore_section(f'{name}, <span class="text-grad">by Industry</span>', PAGE_TEXT, inds, states)
    return explore_section('Find Your Industry <span class="text-grad">and State</span>', PAGE_TEXT, EX.GENERAL, [e["name"] for e in ST.STATES])


def guide_readers(fname):
    """Industries and states a guide matters to: from explore.py, or else those whose own pages name the guide."""
    if fname in EX.GUIDES:
        return EX.GUIDES[fname]
    rank = lambda e: e["guides"].index(fname)  # noqa: E731  the earlier an entry names the guide, the closer the fit
    inds = sorted((e for e in IND.INDUSTRIES if fname in e["guides"]), key=rank)
    states = sorted((e for e in ST.STATES if fname in e["guides"]), key=rank)
    return [industry_key(e) for e in inds][:6], [e["name"] for e in states][:8]


def check_explore():
    """Every industry and state must be reached from enough service, guide and project pages."""
    seen = {}
    for inds, states in [(i, s) for _, i, s in EX.SERVICES.values()] + [guide_readers(a["file"]) for a in ARTICLES] + [([i], [s]) for i, s in EX.PROJECTS.values()]:
        for x in list(inds) + list(states):
            seen[x] = seen.get(x, 0) + 1
    names = [industry_key(e) for e in [IND.TEA] + IND.INDUSTRIES] + [e["name"] for e in ST.STATES]
    return ([f"explore.py: {n} is reached from only {seen.get(n, 0)} pages" for n in names if seen.get(n, 0) < EX.MIN_LINKS]
            + [f"explore.py: no page for {n}" for n in seen if n not in names]
            + [f"explore.py: no entry for {p['file']}" for p in PROJECTS if p["file"] not in EX.PROJECTS])


def check_map():
    """The India map on Where We Work (statePage in main.js) must open an existing page for each state and territory, and miss no state page."""
    block = re.search(r"const statePage = \{(.*?)\};", open("assets/js/main.js", encoding="utf8").read(), re.S)
    linked = {f"solar-epc-{n}.html" for n in re.findall(r':\s*"([a-z-]+)"', block.group(1))} if block else set()
    pages = {state_page(e["name"]) for e in ST.STATES if not e.get("covers")}
    return [f"main.js: the India map does not open {f}" for f in sorted(pages - linked)] + [f"main.js: the India map opens a wrong page, {f}" for f in sorted(linked - pages)]


def markup_problems(name, data):
    """What Search Console has mailed about (October to December 2026): dates without a time zone, events, posts and photos with fields missing,
    and video markup on a page that is not about that one video."""
    out, watch_pages = [], {w["file"] for w in WATCH}

    def need(node, what, keys):
        out.extend(f"{name}: {what} without {k} in the structured data" for k in keys if not node.get(k))

    def walk(node):
        if isinstance(node, list):
            for x in node:
                walk(x)
        if not isinstance(node, dict):
            return
        kind = node.get("@type")
        for k in ("uploadDate", "datePublished", "dateModified"):
            if node.get(k) and not re.search(r"(Z|[+-]\d\d:\d\d)$", str(node[k])):
                out.append(f"{name}: {k} {node[k]} has no time zone")
        if kind == "VideoObject":
            need(node, "a video", ("name", "description", "thumbnailUrl", "uploadDate"))
            if name not in watch_pages:
                out.append(f"{name}: video markup belongs on the video's own page only (WATCH)")
        elif kind == "ImageObject" and node.get("contentUrl"):
            need(node, "a photo", ("creator", "creditText", "copyrightNotice", "license", "acquireLicensePage"))
        elif isinstance(kind, str) and kind.endswith("Event"):
            need(node, "an event", ("startDate", "endDate", "location", "organizer", "offers"))
        elif kind in ("SocialMediaPosting", "DiscussionForumPosting"):
            need(node, "a post", ("author", "datePublished", "url"))
        for x in node.values():
            walk(x)

    walk(data)
    return out


def render_industry_grid():
    """The hub on /industries/: every sector, grouped, each card a link."""
    out = ['<nav class="sc-nav" aria-label="Industry groups">' + "".join(f'<a href="#{k}">{esc(n)}</a>' for k, n in IND.GROUPS) + "</nav>"]
    for k, n in IND.GROUPS:
        items = ([IND.TEA] if k == "food" else []) + [e for e in IND.INDUSTRIES if e["group"] == k]
        out.append(f'<section class="ind-group" id="{k}"><h3>{esc(n)}</h3><div class="scene-cards">' + "".join(scene_card(e) for e in items) + "</div></section>")
    return "\n".join(out)


# --------------------------------------------------------- state pages ----
STATES_CHECKED = "2026-12-23"  # when the rules on the state pages were last checked; an entry checked later carries its own "checked"


def state_glance(e):
    """The "At a Glance" box: installed solar, metering limit, yield, wind and who to apply to."""
    row = SD.SOLAR_MW.get(e.get("mw_key", e["name"]))
    total = SD.mw(row[4]) if row and row[4] else f"At least {ST.ground_and_roof(e['name'])}" if row else e["mw_text"]
    rows = [("Solar installed", total)] + ([("On roofs", SD.mw(row[1]))] if row and row[1] is not None else [])
    rows.append(("Net metering", ST.NM_SHORT[e["name"]]))
    if e["city"]:
        rows.append(("Modelled yield", f'{SD.YIELD[e["city"]]:,} units per kWp ({e["city"]})'))
    if e["wind"]:
        rows.append(("Wind code", e["wind"]))
    rows += [("Supplier", e["discom"]), ("Regulator", e["regulator"]), ("Energy agency", e["agency"]), TEAM_ROW]
    return "".join(f'<div class="spec"><span>{k}</span><b>{v}</b></div>' for k, v in rows)


def state_sun_text(e):
    city = e["example"].get("city") or e["city"]
    if city:
        y = SD.YIELD[city]
        return (f"The yield model gives {city} {y:,} units a year for each kWp of a well-tilted plant with no shade. We used 85% of that, {y * 0.85:,.0f} units, "
                "because real roofs lose some to angle, dust and heat." + (" " + e["city_note"] if e.get("city_note") else ""))
    return f'{e["city_note"]} That is about {e["sun"] * 365 * SD.MODEL["PR"]:,.0f} units a year for each kWp.'


def state_example_note(e):
    return example_note(state_sun_text(e))


def record_list(record):
    return '<ul class="detail-list record-list reveal">' + "".join(
        f'<li><span class="tick"></span><span>{f"""<a href="{f}">{t}</a>""" if f else t}</span></li>' for t, f in record) + "</ul>"


def render_state_page(e):
    img, alt = IMG[e["hero"]]
    name = e["name"]
    of = {"North-East India": 'the <span class="nobr">North-East</span>', "Union Territories": "the Union Territories"}.get(name, name)
    quiz = f"/solar-questionnaire/#state={state_page(name)[len('solar-epc-'):-5]}"
    cases = "".join(case_card(next(p for p in PROJECTS if p["file"] == f), i) for i, f in enumerate(e["cases"]))
    if e.get("record"):
        work = f"""<div class="section-head center reveal"><span class="eyebrow">Our Work</span><h2>What We Have Done <span class="text-grad">in {of}</span></h2></div>
    {record_list(e["record"])}
    <div class="case-grid">{cases}</div>"""
    else:
        head, paras = e["serve"]
        work = f"""<div class="section-head center reveal"><span class="eyebrow">Our Work</span><h2>{two_tone(head)}</h2></div>
    <div class="serve-text reveal">{"".join(f"<p>{p}</p>" for p in paras)}</div>
    <div class="section-head center reveal"><h3>Closest Work So Far</h3></div>
    <div class="case-grid">{cases}</div>"""
    ex = e["example"]
    by_file = {x["file"]: x for x in [IND.TEA] + IND.INDUSTRIES}
    row = SD.SOLAR_MW.get(e.get("mw_key", name))
    sources = list(e["sources"]) + ["mnre_state_oct" if row and row[5] == "oct" else "mnre_state"] + (["yield"] if e["city"] else [])
    near = "".join(f'<li><a href="{state_page(s)}">Solar EPC in {esc(ST.IN_TEXT.get(s, s))}</a></li>' for s in e["near"])
    body = page_hero(img, alt, "Where We Work", e["h1"], e["lead"], [("Where We Work", "where-we-work.html"), (name, None)], ST.PHOTO[e["hero"]], team=True) + f"""
<section class="section">
  <div class="container detail-grid">
    <div class="detail-body reveal">
      <h2>Solar in {of} Today</h2>
      {"".join(f"<p>{p}</p>" for p in e["today"])}
    </div>
    <aside class="detail-aside reveal" data-d="1">
      <div class="aside-card"><h3 class="aside-h">At a Glance</h3>{state_glance(e)}</div>
      <div class="aside-card cta"><h3 class="aside-h">Is Your Site Ready?</h3><p>Answer a few questions. You get a plant size, the rules that apply and a list of papers at once.</p><a class="btn btn--sun" href="{quiz}">Start the Questionnaire</a></div>
    </aside>
  </div>
</section>

<section class="section section--soft">
  <div class="container">
    {work}
  </div>
</section>

<section class="section">
  <div class="container narrow">
    <div class="section-head center reveal"><span class="eyebrow">Checked December 2026</span><h2>Solar Rules <span class="text-grad">in {of}</span></h2></div>
    {rule_list(e["rules"])}
  </div>
</section>

<section class="section section--soft">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">On Site</span><h2>What We Plan For <span class="text-grad">in {of}</span></h2></div>
    <div class="pd-grid">{"".join(f'<div class="pd-card reveal" data-d="{i % 3}"><h3>{h}</h3><p>{p}</p></div>' for i, (h, p) in enumerate(e["site"]))}</div>
  </div>
</section>

{render_team()}

<section class="section" id="example">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Worked Example</span><h2>{two_tone(ex["who"])}</h2><p>{ex["text"]}</p></div>
    {example_cards(ST.example_args(e), *([ex["labels"]] if ex.get("labels") else []))}
    {PRICE_LINE}
    <div class="ex-notes reveal"><p class="ex-take"><b>What this shows.</b> {ex["take"]}</p>
    <details class="ex-how"><summary>How we worked it out</summary><p>{state_example_note(e)}</p></details></div>
    <div class="section-cta reveal"><a class="btn btn--sun" href="{quiz}">Check Your Own Site {ARROW_SVG}</a><a class="btn btn--outline" href="free-solar-quote.html">Get a Free Quote</a></div>
  </div>
</section>

<section class="section section--soft">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Industries</span><h2>Who Uses Solar <span class="text-grad">in {of}</span></h2></div>
    <div class="ind-grid reveal">{"".join(ind_card(by_file[f], line) for f, line in e["industries"])}</div>
    <div class="section-cta reveal"><a class="btn btn--outline" href="industries.html">All Industries {ARROW_SVG}</a></div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">FAQ</span><h2>Questions We <span class="text-grad">Are Asked</span></h2></div>
    {faq_list(e["faq"])}
  </div>
</section>

<section class="section section--soft">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Read Next</span><h2>Guides, States <span class="text-grad">and Services</span></h2></div>
    {more_block([("Guides", link_list(e["guides"])), ("Nearby states", near + '<li><a href="where-we-work.html#states">Every state and union territory</a></li>'),
                 ("What we do", link_list(["service-rooftop.html", "service-ground-mount.html", "service-piling.html", "solar-installation-commissioning.html"]))])}
    {source_block(sources, e.get("checked", STATES_CHECKED))}
  </div>
</section>"""
    title = html.unescape(re.sub(r"<[^>]+>", "", e["h1"]))
    parts = e.get("covers") or [n for n, _, p, *_ in ST.ALL_INDIA if p == name]  # a page for several states or territories names each of them
    area = ([{"@type": "AdministrativeArea", "name": n, "containedInPlace": {"@type": "Country", "name": "India"}} for n in parts] if len(parts) > 1
            else {"@type": "AdministrativeArea" if name == "Delhi NCR" else "State", "name": name, "containedInPlace": {"@type": "Country", "name": "India"}})
    ld = [{"@context": "https://schema.org", "@type": "Service", "name": title, "serviceType": "Solar EPC, installation and commissioning",
           "description": e["desc"], "url": SITE_URL + page_url(state_page(name)), "image": f"{SITE_URL}/{img}", "areaServed": area},
          faq_ld(e["faq"])]
    return page_shell("where", body, img, alt, ld)


def render_state_grid():
    """Where We Work: a card for each state with work on record, linked to its page. A regional page ("covers") would only repeat its states."""
    out = []
    for i, e in enumerate(x for x in ST.STATES if x.get("record") and not x.get("covers")):
        items = "".join(f'<li>{f"""<a href="{f}">{t}</a>""" if f else t}</li>' for t, f in e["record"][:6])
        out.append(f'<article class="state-card reveal" data-d="{i % 3}"><h3><a href="{state_page(e["name"])}">{esc(e["name"])}</a></h3><ul>{items}</ul>'
                   f'<a class="st-more" href="{state_page(e["name"])}">Rules and costs in {esc(ST.IN_TEXT.get(e["name"], e["name"]))} {ARROW_SVG}</a></article>')
    return '<div class="state-grid">' + "".join(out) + "</div>"


def render_state_table():
    """Every state and union territory: installed solar, supplier, regulator and agency, with links to the pages we have."""
    rows = []
    for name, key, page, discom, regulator, agency in ST.ALL_INDIA:
        row = SD.SOLAR_MW.get(key)
        total = SD.mw(row[4]).replace(" MW", "") if row and row[4] else SD.mw(row[0] + row[1]).replace(" MW", "") + "+" if row else "–"
        label = f'<a href="{state_page(page)}">{esc(name)}</a>' if page else esc(name)
        rows.append((label, total, discom, regulator, agency))
    table = art_block(("table", "Solar installed, suppliers and regulators, state by state", ["State or territory", "Solar, MW", "Who supplies you", "Regulator", "Energy agency"], rows, "wide num-2"))
    nov, octo = SD.MNRE_NOV, SD.MNRE_OCT
    return (f'{table}\n    <p class="table-note">Installed solar is from the renewable energy ministry\'s tables for <a href="{nov[1]}" target="_blank" rel="noopener">30 November 2026</a>, or '
            f'<a href="{octo[1]}" target="_blank" rel="noopener">31 October 2026</a> where that was the latest we could read. A plus sign means at least: off-grid solar was not in that table. A dash means we had no figure. The company that supplies you is named on your electricity bill. '
            f'For the size limits in each state, see <a href="net-metering-india.html">our net-metering guide</a>.</p>')


def write_generated_pages():
    for w in WATCH:
        write_page(w["file"], render_watch_page(w))
    for p in PROJECTS:
        write_page(p["file"], render_project_page(p))
    for a in ARTICLES:
        write_page(a["file"], render_article_page(a))
    for e in IND.INDUSTRIES:
        write_page(e["file"], render_industry_page(e))
    for e in ST.STATES:
        write_page(state_page(e["name"]), render_state_page(e))
    write_page(PROFILE.FILE, render_profile_page())
    for fname, render in (("free-solar-quote.html", render_quote_page), ("solar-questionnaire.html", render_questionnaire_page), ("solar-savings-calculator.html", render_calculator_page), ("faq.html", render_faq_page), ("solar-glossary.html", render_glossary_page), ("insights.html", render_insights_page),
                          ("clients.html", render_clients_page), ("services.html", render_services_page)):
        write_page(fname, render())


# -------------------------------------------------------------- gallery ----
GALLERY[:0] = [(src, "borpatra events projects" if ("modules" in src or "team" in src) else "borpatra events", alt, alt)
               for src, alt in BORPATRA_ALBUM] + [
    (c["img"], "borpatra media", f'{c["outlet"]}: {c["headline"]}', f'{c["outlet"]} report on the 230 kWp Borpatra Tea Estate solar plant by Arrays Ingenieria')
    for c in COVERAGE if c["kind"] == "print" and c.get("img") and "borpatra" in c["id"]] + [
    ("assets/photos/arrays-ingenieria-ex-servicemen-led-orangajuli-tea-estate-450kwp-solar-inauguration-team.jpg", "projects events",
     "Orangajuli Tea Garden, Udalguri: inauguration of the 450 kWp ground-mounted on-grid solar plant, Janmashtami, 4 Sep 2026",
     "Inauguration of the 450 kWp solar plant at Orangajuli Tea Garden, Panerihaat, Udalguri, Assam, 4 September 2026, Arrays Ingenieria (ex-servicemen-led MSME), installation partner")]
# Koilamari: the photos of the case study, with the same words
GALLERY[:0] = [(src, "koilamari events" if "inauguration" in src else "koilamari projects", alt, alt) for src, alt in KOILAMARI_ALBUM]
_in_gallery = {g[0] for g in GALLERY}
GALLERY += [(src, "borpatra media" if "borpatra" in src or "barpatra" in src else "media",
             f'{c["outlet"]}: {c["headline"]}' + (" (second image)" if src == c.get("extra") else ""), c["alt"] + (", second image" if src == c.get("extra") else ""))
            for c in COVERAGE if c["kind"] == "print" for src in (c.get("img"), c.get("extra")) if src and src not in _in_gallery]
GALLERY[:0] = [(src, "cm events projects" if "ground-mount" in src or "inaugurates" in src else "cm events", alt, alt)
               for src, alt in KOOMBER_ALBUM]


def media_rank(item):
    """CM inauguration, other inaugurations (newest plant first), plant photos, news clippings, certificates,
    work orders, and leadership photos last."""
    src, cats = item[0].lower(), item[1].split()
    plant = next((i for i, k in enumerate(("koomber", "koilamari", "harmutty", "borpatra", "orangajuli", "super-smelters")) if k in src), 9)
    if "leadership" in cats or any(k in src for k in ("ceo-", "founder", "lt-gen", "leadership-")):
        return (6, plant)
    if "orders" in cats:
        return (5, plant)
    if "certificates" in cats and "events" not in cats:
        return (4, plant)
    if "media" in cats:
        return (3, plant)
    if "cm" in cats:
        return (0, plant)
    if "events" in cats or "inauguration" in src or "ceremony" in src:
        return (1, plant)
    return (2, plant)


GALLERY.sort(key=media_rank)


def render_gallery_page():
    filters = '<button class="filter active" data-filter="all">All</button>' + "".join(
        f'<button class="filter" data-filter="{k}">{html.escape(v)}</button>' for k, v in GALLERY_CATS)
    items = "\n".join(
        f'      <figure class="g-item reveal" data-cat="{cats}" data-full="{src}" data-gallery="all" data-caption="{html.escape(cap)}">'
        f'<img src="{src}" alt="{html.escape(alt)}" /><figcaption>{html.escape(cap)}</figcaption></figure>'
        for src, cats, cap, alt in GALLERY)
    ld = {
        "@context": "https://schema.org", "@type": "ImageGallery",
        "name": "Arrays Ingenieria photo & video gallery",
        "url": SITE_URL + "/gallery.html",
        "description": PAGES["gallery.html"]["desc"],
        "publisher": {"@id": SITE_URL + "/#organization"},
        "associatedMedia": [{
            "@type": "ImageObject", "contentUrl": f"{SITE_URL}/{src}", "name": cap, "caption": alt, **image_rights(),
        } for src, cats, cap, alt in GALLERY if not set(cats.split()) & {"media", "leadership"}],
    }
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<meta name="theme-color" content="#0f7a57" />
<title>x</title>
<meta name="keywords" content="Arrays Ingenieria gallery, Ingenieria solar photos, solar plant photos India, Assam tea estate solar, Orangajuli solar plant, Barpatra solar plant, solar EPC projects" />
<meta property="og:image" content="{SITE_URL}/assets/photos/arrays-ingenieria-ex-servicemen-led-orangajuli-tea-estate-450kwp-solar-inauguration-ribbon.jpg" />
<meta property="og:image:alt" content="Orangajuli Tea Estate 450 kW solar plant inauguration, Assam, by Arrays Ingenieria" />
<link rel="icon" type="image/png" sizes="32x32" href="assets/img/favicon-32.png" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Poppins:wght@500;600;700;800&display=swap" rel="stylesheet" />
<link rel="stylesheet" href="assets/css/style.css?v={ASSET_VERSION}" />
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
</head>
<body data-page="gallery">
<!-- build:header --><!-- /build:header -->

<section class="page-hero">
  <div class="page-hero__bg"><img src="assets/photos/arrays-ingenieria-jayshree-tea-estate-1mw-ground-mount-solar-sonari-assam.jpg" alt="Jayshree Tea Estate 1 MW solar plant in Sonari, Assam by Arrays Ingenieria" /></div>
  <div class="container">
    <span class="eyebrow">Photo &amp; Video Gallery</span>
    <h1>Photo &amp; <span class="text-sun">Video Gallery</span></h1>
    <p>Solar plants we have built from Assam's tea gardens to Karnataka's solar parks, the ceremonies that switched them on, and the news coverage that followed.</p>
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span>Gallery</nav>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Photos</span><h2>{len(GALLERY)} Photos from <span class="text-grad">Our Projects &amp; Milestones</span></h2><p>Filter by category and tap any photo to view it full size.</p></div>
    <div class="filters reveal" data-filters=".gallery-grid .g-item">{filters}</div>
    <div class="gallery-grid captioned">
{items}
    </div>
  </div>
</section>

<section class="section section--soft" id="videos">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow">Videos</span><h2>Our Work <span class="text-grad">on Video</span></h2><p>Our plants in Assam from the air, on the day they opened and in the news.</p></div>
    <h3 class="kv-sub reveal">The new plant at Koilamari, from the air</h3>
    {render_film(KOILAMARI_FILM)}
    <h3 class="kv-sub reveal">The Chief Minister's inauguration at Koomber</h3>
    {render_koomber_videos()}
    <h3 class="kv-sub reveal">News channel reports</h3>
    <!-- build:videos --><!-- /build:videos -->
    <div class="section-cta reveal"><a class="btn btn--outline" href="recognition.html">All News &amp; Recognition {ARROW_SVG}</a></div>
  </div>
</section>

<!-- build:footer --><!-- /build:footer -->
<script src="assets/js/components.js?v={ASSET_VERSION}"></script>
<script src="assets/js/main.js?v={ASSET_VERSION}"></script>
</body>
</html>
"""


# ------------------------------------------------------------- helpers ----
def image_size(path):
    """(width, height) for JPEG/PNG/SVG without third-party libraries."""
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        i = 2
        while i < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    if path.endswith(".svg"):
        t = data.decode("utf8", "ignore")
        vb = re.search(r'viewBox="[\d.\s-]*?([\d.]+)\s+([\d.]+)"', t)
        if vb:
            return round(float(vb.group(1))), round(float(vb.group(2)))
    return None


def set_attr(tag, name, value):
    if re.search(rf'\s{name}="', tag):
        return re.sub(rf'\s{name}="[^"]*"', f' {name}="{value}"', tag)
    return re.sub(r"\s*/?>$", f' {name}="{value}" />', tag)


def del_attr(tag, name):
    return re.sub(rf'\s{name}="[^"]*"', "", tag)


PLANT_NAMES = [("koomber", "Koomber Tea Estate 595 kWp solar plant"), ("koilamari", "Koilamari Tea Estate 350 kWp solar plant"),
               ("borpatra", "Borpatra Tea Estate 230 kWp solar plant"),
               ("orangajuli", "Orangajuli Tea Estate 450 kWp solar plant")]


WORK_DIRS = ("assets/koomber/", "assets/borpatra/", "assets/photos/", "assets/harmutty/", "assets/koilamari/", "assets/video/")
# endings that earlier versions of this script added to every photo; search engines read them as keyword stuffing
OLD_SUFFIXES = ("; solar work by Arrays Ingenieria (Ingenieria), ex-servicemen-led MSME", ", by Arrays Ingenieria (Ingenieria), ex-servicemen-led MSME")


def brand_alt(tag, src):
    """An alt text says what the photo shows. Photos of our own work also name the plant and, once, the company."""
    for old in OLD_SUFFIXES:
        tag = tag.replace(old, "")
    src = src.lstrip("/")
    alt = re.search(r'\salt="([^"]*)"', tag)
    if not alt or not src.startswith(WORK_DIRS) or "Ingenieria" in alt.group(1) or not alt.group(1):
        return tag
    plant = next((n for k, n in PLANT_NAMES if k in src and k not in alt.group(1).lower()), "")
    extra = f", {plant}" if plant else ""
    return tag.replace(alt.group(0), f' alt="{alt.group(1).rstrip(".")}{extra}, Arrays Ingenieria"', 1)


def fix_heading_levels(body_html):
    """Headings never skip a level (h2 -> h4). A skipped heading is demoted to the next level and keeps
    its look through the .hs class, so the outline is correct without changing the design."""
    prev = [1]

    def fix(m):
        lvl, attrs = int(m.group(1)), m.group(2)
        if lvl > prev[0] + 1:
            new = prev[0] + 1
            attrs = re.sub(r'class="([^"]*)"', r'class="\1 hs"', attrs) if 'class="' in attrs else attrs + ' class="hs"'
            prev[0] = new
            return f"<h{new}{attrs}>", new, lvl
        prev[0] = lvl
        return m.group(0), lvl, lvl

    out, stack = [], []
    pos = 0
    for m in re.finditer(r"<h([1-6])(\s[^>]*)?>|</h([1-6])>", body_html):
        out.append(body_html[pos:m.start()])
        if m.group(1):
            tag, new, old = fix(re.match(r"<h([1-6])((?:\s[^>]*)?)>", m.group(0)))
            stack.append(new)
            out.append(tag)
        else:
            out.append(f"</h{stack.pop() if stack else m.group(3)}>")
        pos = m.end()
    out.append(body_html[pos:])
    return "".join(out)


def add_main(body_html):
    """Wrap the page content between the header and footer in <main>, with a skip link."""
    body_html = re.sub(r'<main id="main">\n?', "", body_html)
    body_html = re.sub(r"\n*</main>\n", "\n", body_html)
    body_html = body_html.replace('<a class="skip-link" href="#main">Skip to content</a>\n', "")
    body_html = body_html.replace("<!-- /build:header -->", '<!-- /build:header -->\n<main id="main">', 1)
    body_html = re.sub(r"(<main id=\"main\">)\n+", r"\1\n", body_html)
    body_html = re.sub(r"\n*<!-- build:footer -->", "\n</main>\n<!-- build:footer -->", body_html, count=1)
    return body_html.replace("<!-- build:header -->", '<a class="skip-link" href="#main">Skip to content</a>\n<!-- build:header -->', 1)


WEBP_DIRS = ("assets/photos/", "assets/koomber/", "assets/borpatra/", "assets/press/", "assets/news/", "assets/certs/",
             "assets/harmutty/", "assets/koilamari/", "assets/leaders/", "assets/video/")
WEBP_WIDTHS = (480, 800, 960, 1600)  # 800: phones (412 px at ~1.75x) get a right-sized hero
SIZES_FULL = "100vw"
SIZES_CARD = "(max-width: 700px) 100vw, (max-width: 1100px) 50vw, 33vw"


def webp_set(rel):
    """Responsive WebP copies of a photo under assets/opt/ (made once, refreshed when the source changes).
    Returns [(url, width)] or [] when the image is not a photo we optimise."""
    rel = rel.lstrip("/").split("?")[0]
    if not rel.startswith(WEBP_DIRS) or not rel.lower().endswith((".jpg", ".jpeg", ".png")):
        return []
    src = os.path.join(ROOT, rel)
    if not os.path.isfile(src):
        return []
    size = image_size(src)
    if not size:
        return []
    widths = [w for w in WEBP_WIDTHS if w < size[0]] + [min(size[0], WEBP_WIDTHS[-1])]
    out = []
    for w in sorted(set(widths)):
        dst_rel = "assets/opt/" + rel[len("assets/"):].rsplit(".", 1)[0] + f"-{w}.webp"
        dst = os.path.join(ROOT, dst_rel)
        if not os.path.isfile(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
            from PIL import Image, ImageOps
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
            if im.width > w:
                im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
            im.save(dst, "WEBP", quality=72, method=6)
        out.append(("/" + dst_rel, w))
    return out


def process_images(body_html):
    """Every local <img>: width/height (no layout shift), async decoding, lazy loading below the fold,
    and a WebP srcset in a <picture>. The first content image is the LCP: eager, high priority."""
    first = [True]
    body_html = re.sub(r'<picture class="rp">(?:<source[^>]*>)*(<img\b[^>]*>)</picture>', r"\1", body_html)

    def fix(m):
        tag = m.group(0)
        src = re.search(r'src="([^"]+)"', tag)
        if not src:
            return tag
        path = os.path.join(ROOT, re.split(r"[?#]", src.group(1).lstrip("/"))[0])
        in_chrome = "brand-mark" in tag or "brand-logo" in tag or "/footer-day.svg" in tag  # the same on every page: never the page's main image
        if os.path.isfile(path) and not re.search(r'\swidth="', tag):
            size = image_size(path)
            if size:
                tag = set_attr(tag, "width", size[0])
                tag = set_attr(tag, "height", size[1])
        if in_chrome:
            return tag
        tag = brand_alt(tag, src.group(1))
        tag = set_attr(tag, "decoding", "async")
        hero = first[0]
        if hero:
            first[0] = False
            tag = set_attr(tag, "loading", "eager")
            tag = set_attr(tag, "fetchpriority", "high")
        elif "data-eager" in tag:  # key photos further down (CM mosaic, video thumbnails): never left blank while lazy-loading
            low = 'data-eager="hero"' not in tag  # "hero": already on screen when the page opens (the card in the home hero)
            tag = del_attr(tag, "data-eager")
            tag = set_attr(tag, "loading", "eager")
            tag = set_attr(tag, "fetchpriority", "low") if low else del_attr(tag, "fetchpriority")  # low: early, but after the hero and fonts
        else:
            tag = del_attr(tag, "fetchpriority")
            tag = set_attr(tag, "loading", "lazy")
        variants = webp_set(src.group(1))
        if not variants:
            return tag
        full = hero or 'class="slide' in body_html[max(0, m.start() - 120):m.start()]
        srcset = ", ".join(f"{u} {w}w" for u, w in variants)
        sizes = SIZES_FULL if full else SIZES_CARD
        return f'<picture class="rp"><source type="image/webp" srcset="{srcset}" sizes="{sizes}" />{tag}</picture>'

    return re.sub(r"<img\b[^>]*>", fix, body_html)


def hero_preload(body_html):
    """<link rel=preload> for the LCP image, matching the srcset the browser will pick."""
    m = re.search(r'<picture class="rp"><source type="image/webp" srcset="([^"]+)" sizes="([^"]+)" /><img[^>]*fetchpriority="high"', body_html)
    if m:
        return f'<link rel="preload" as="image" type="image/webp" imagesrcset="{m.group(1)}" imagesizes="{m.group(2)}" fetchpriority="high" />'
    m = re.search(r'<img[^>]*fetchpriority="high"[^>]*>', body_html)
    if m:
        src = re.search(r'src="([^"]+)"', m.group(0)).group(1)
        return f'<link rel="preload" as="image" href="{src}" fetchpriority="high" />'
    return ""


FONT_PRELOADS = ('<link rel="preload" href="/assets/fonts/plus-jakarta-sans-var-latin.woff2" as="font" type="font/woff2" crossorigin />\n'
                 '<link rel="preload" href="/assets/fonts/poppins-700-latin.woff2" as="font" type="font/woff2" crossorigin />\n')


def optimise_head_and_scripts(text):
    """Self-hosted fonts and minified assets; every script deferred; LCP image and fonts preloaded."""
    head, body = text.split("</head>", 1)
    head = re.sub(r'<link rel="preconnect" href="https://fonts\.(?:googleapis|gstatic)\.com"[^>]*>\n', "", head)
    head = re.sub(r'<link href="https://fonts\.googleapis\.com/[^"]*" rel="stylesheet" />\n', "", head)
    head = re.sub(r'<link rel="preload"[^>]*>\n', "", head)
    head = re.sub(r'(<link rel="stylesheet" href="/?assets/css/style(?:\.min)?\.css[^"]*" />\n)',
                  lambda m: hero_preload(body) + "\n" + FONT_PRELOADS + m.group(1) if hero_preload(body) else FONT_PRELOADS + m.group(1), head, count=1)
    head = head.replace("\n\n<link rel=\"preload\"", "\n<link rel=\"preload\"")
    text = head + "</head>" + body
    text = re.sub(r"assets/css/style(?:\.min)?\.css", "assets/css/style.min.css", text)
    text = re.sub(r"assets/js/(" + "|".join(JS_SOURCES) + r")(?:\.min)?\.js", r"assets/js/\1.min.js", text)
    text = re.sub(r'<script src="(/assets/js/[^"]+)"(?![^>]*\bdefer)([^>]*)></script>', r'<script src="\1"\2 defer></script>', text)
    return text


def replace_block(text, name, content):
    pat = re.compile(rf"<!-- build:{name} -->.*?<!-- /build:{name} -->", re.S)
    block = f"<!-- build:{name} -->\n{content}\n<!-- /build:{name} -->"
    if pat.search(text):
        return pat.sub(lambda _: block, text)
    placeholder = f'<div id="site-{name}"></div>'
    return text.replace(placeholder, block)


def normalise_links(text):
    """Every internal link points at the clean URL (/about/#x); every asset path is root-absolute."""
    pages = {p[:-5] for p in PAGES if p not in ("404.html",)}
    def page_link(m):
        q, name, frag = m.group(1), m.group(2), m.group(3) or ""
        if name == "index":
            return f'href="/{frag}"'
        return f'href="/{name}/{frag}"' if name in pages else m.group(0)
    # about.html, /about.html, ./about.html, /about, /about/  (+ #fragment)
    text = re.sub(r'href=(["\'])(?:\./|/)?([a-z0-9-]+)(?:\.html|/)?(#[^"\']*)?\1',
                  lambda m: page_link(m) if (m.group(2) in pages or m.group(2) == "index") else m.group(0), text)
    # absolute site URLs in structured data and meta
    text = re.sub(re.escape(SITE_URL) + r'/([a-z0-9-]+)\.html', lambda m: f"{SITE_URL}/" if m.group(1) == "index" else (f"{SITE_URL}/{m.group(1)}/" if m.group(1) in pages else m.group(0)), text)
    # relative asset paths -> root-absolute, so they work from /about/
    text = re.sub(r'(\s(?:src|href|data-full|poster|data-poster|srcset)=")(assets/|site\.webmanifest|llms\.txt|sitemap\.xml)', r'\1/\2', text)
    text = re.sub(r"url\((['\"]?)assets/", r"url(\1/assets/", text)
    text = re.sub(r"href='([^']*)'", r'href="\1"', text)
    return text


def breadcrumb_ld(fname):
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL + "/"}]
    meta = PAGES[fname]
    if meta.get("parent"):
        name, path = PARENTS[meta["parent"]]
        if "#" not in path:  # a #section of another page is not a page of its own (Google drops the fragment)
            items.append({"@type": "ListItem", "position": 2, "name": name, "item": SITE_URL + path})
    if fname != "index.html":
        items.append({"@type": "ListItem", "position": len(items) + 1, "name": meta["crumb"], "item": SITE_URL + meta["path"]})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


# Google Search Console: paste the content="..." value of the google-site-verification meta tag here
# (or verify by DNS instead and leave it empty), then submit /sitemap.xml in Search Console.
GSC_VERIFICATION = ""   # Google Search Console HTML-tag token, once the property is verified
BING_VERIFICATION = ""  # Bing Webmaster Tools token (msvalidate.01); Bing also feeds Copilot and ChatGPT search
INDEXNOW_KEY = "7c3e9a41d2b84f06a5e1c8b9d3f27a60"  # served at /<key>.txt; tools/indexnow.py pings Bing, Yandex & co.


def md_url(fname):
    """The Markdown twin of a page: /about/ -> /about/index.md (home -> /index.md)."""
    path = PAGES[fname]["path"] or "/"
    return SITE_URL + path + "index.md"


def head_block(fname, og_image, og_alt):
    meta = PAGES[fname]
    e = lambda s: html.escape(s, quote=True)
    lines = [f"<title>{e(meta['title'])}</title>",
             f'<meta name="description" content="{e(meta["desc"])}" />']
    if meta["path"] is None:
        lines.append('<meta name="robots" content="noindex, follow" />')
        return "\n".join(lines)
    url = SITE_URL + meta["path"]
    lines += [
        '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1" />',
        *([f'<meta name="google-site-verification" content="{GSC_VERIFICATION}" />'] if GSC_VERIFICATION and fname == "index.html" else []),
        *([f'<meta name="msvalidate.01" content="{BING_VERIFICATION}" />'] if BING_VERIFICATION and fname == "index.html" else []),
        f'<link rel="canonical" href="{url}" />',
        f'<link rel="alternate" hreflang="en-IN" href="{url}" />',
        f'<link rel="alternate" hreflang="x-default" href="{url}" />',
        f'<link rel="alternate" type="text/markdown" href="{md_url(fname)}" title="This page as Markdown (for AI assistants)" />',
        f'<link rel="alternate" type="application/rss+xml" href="{SITE_URL}/feed.xml" title="{BRAND}: solar guides" />',
        '<meta property="og:type" content="article" />' if meta.get("kind") == "article" else '<meta property="og:type" content="website" />',
        *([f'<meta property="article:published_time" content="{meta["published"]}" />',
           f'<meta property="article:modified_time" content="{meta["modified"]}" />',
           f'<meta property="article:section" content="{e(meta["section"])}" />'] if meta.get("kind") == "article" else []),
        f'<meta property="og:site_name" content="{BRAND}" />',
        '<meta property="og:locale" content="en_IN" />',
        f'<meta property="og:url" content="{url}" />',
        f'<meta property="og:title" content="{e(meta["title"])}" />',
        f'<meta property="og:description" content="{e(meta["desc"])}" />',
        f'<meta property="og:image" content="{og_image}" />',
    ]
    size = image_size(os.path.join(ROOT, og_image.replace(SITE_URL + "/", "").lstrip("/")))
    if size:
        lines += [f'<meta property="og:image:width" content="{size[0]}" />',
                  f'<meta property="og:image:height" content="{size[1]}" />']
    lines += [
        f'<meta property="og:image:alt" content="{e(og_alt)}" />',
        '<meta name="twitter:card" content="summary_large_image" />',
        f'<meta name="twitter:title" content="{e(meta["title"])}" />',
        f'<meta name="twitter:description" content="{e(meta["desc"])}" />',
        f'<meta name="twitter:image" content="{og_image}" />',
        f'<meta name="twitter:image:alt" content="{e(og_alt)}" />',
    ]
    return "\n".join(lines)


HEAD_TAG_RE = re.compile(
    r'^[ \t]*(?:<title>.*?</title>|<meta (?:property|name)="(?:og:[^"]+|twitter:[^"]+|article:[^"]+|description|robots)"[^>]*>'
    r'|<meta name="google-site-verification"[^>]*>|<link rel="canonical"[^>]*>|<link rel="alternate" (?:hreflang|type)="[^"]*"[^>]*>|<meta name="msvalidate\.01"[^>]*>)[ \t]*\n', re.M | re.S)


OG_BRAND = "assets/img/arrays-ingenieria-olive-green-to-go-green-og.jpg"


def projects_ld():
    """Projects hub: a CollectionPage listing every case study, so search engines see the set as one collection."""
    order = [p for p in PROJECTS if p["file"] in PAGES]
    return {"@context": "https://schema.org", "@type": "CollectionPage", "@id": SITE_URL + "/projects/#page",
            "name": "Solar projects and case studies by Arrays Ingenieria", "url": SITE_URL + "/projects/",
            "isPartOf": {"@id": SITE_URL + "/#website"}, "about": {"@id": SITE_URL + "/#organization"},
            "mainEntity": {"@type": "ItemList", "numberOfItems": len(order), "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "url": SITE_URL + PAGES[p["file"]]["path"], "name": p["name"]}
                for i, p in enumerate(order)]}}


BARE_AMP = re.compile(r"&(?!#\d+;|#x[0-9a-fA-F]+;|[a-zA-Z][a-zA-Z0-9]*;)")


def escape_bare_amps(text):
    """Write a bare "&" as "&amp;" outside scripts and styles, so that "&reg=48" in a source link is never read as the (R) sign."""
    parts = re.split(r"(<(?:script|style)\b.*?</(?:script|style)>)", text, flags=re.S)
    return "".join(p if i % 2 else BARE_AMP.sub("&amp;", p) for i, p in enumerate(parts))


def keep_emails(text):
    """Cloudflare's email obfuscation turns mailto links into /cdn-cgi/ addresses that need a script and look like dead links to
    crawlers. These comments switch it off for the page; the address is public in llms.txt and the structured data anyway."""
    text = text.replace("<!--email_off-->\n", "").replace("<!--/email_off-->\n", "")
    text = re.sub(r"(<body\b[^>]*>\n?)", lambda m: m.group(1).rstrip("\n") + "\n<!--email_off-->\n", text, count=1)
    return text.replace("</body>", "<!--/email_off-->\n</body>", 1)


VOID_TAGS = {"area", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}


def keep_ex_army(body):
    """Keep "ex-army" on one line in running text: a browser may otherwise break the line after the hyphen.
    Only directly inside a paragraph, a main heading or an FAQ answer. In a button, a menu link or an FAQ question
    (flex boxes) the extra tag would become a box of its own and push the words apart."""
    body = re.sub(r'<span class="nobr">(ex-army)</span>', r"\1", body, flags=re.I)
    out, stack = [], []
    for part in re.split(r"(<!--.*?-->|<(?:script|style|svg)\b.*?</(?:script|style|svg)>|<[^>]+>)", body, flags=re.S | re.I):
        tag = re.match(r"<(/?)([a-zA-Z][\w-]*)", part)
        if part.startswith("<!--") or re.match(r"<(script|style|svg)\b", part, re.I):
            pass
        elif tag and tag.group(1):
            while stack and stack.pop()[0] != tag.group(2).lower():
                pass
        elif tag and tag.group(2).lower() not in VOID_TAGS and not part.endswith("/>"):
            stack.append((tag.group(2).lower(), part))
        elif not tag and stack and (stack[-1][0] in ("p", "h1", "h2") or 'class="faq-a"' in stack[-1][1]):
            part = re.sub(r"\bex-army\b", r'<span class="nobr">\g<0></span>', part, flags=re.I)
        out.append(part)
    return "".join(out)


def process_page(fname):
    path = page_path(fname)
    text = open(path, encoding="utf8").read()
    text = KNOWN_HOSTS.sub(SITE_URL, text)
    page_key = re.search(r'<body data-page="([^"]+)"', text).group(1)

    # header / footer / videos baked in
    text = replace_block(text, "header", render_header(page_key, fname))
    text = replace_block(text, "footer", FOOTER)
    text = re.sub(r"<!-- build:cases(?::([\w.-]+))? -->.*?<!-- /build:cases -->",
                  lambda m: f"<!-- build:cases{':' + m.group(1) if m.group(1) else ''} -->\n"
                            f"{render_case_cards(service=m.group(1))}\n<!-- /build:cases -->", text, flags=re.S)
    if "<!-- build:explore -->" in text:
        text = replace_block(text, "explore", render_explore(fname))
    for name, render in BLOCKS.items():
        if f"<!-- build:{name} -->" in text:
            text = replace_block(text, name, render())

    # head
    head, body = text.split("</head>", 1)
    og_img = re.search(r'<meta property="og:image" content="([^"]+)"', head)
    og_alt = re.search(r'<meta property="og:image:alt" content="([^"]*)"', head)
    hero = re.search(r'<img[^>]*src="([^"]+)"[^>]*alt="([^"]*)"', body.split("</header>", 1)[-1])
    og_image = og_img.group(1) if og_img else f"{SITE_URL}/{hero.group(1).lstrip('/')}"
    alt = html.unescape(og_alt.group(1)) if og_alt else ""
    if not alt or alt.startswith("Ingenieria, veteran-led solar EPC"):
        alt = html.unescape(hero.group(2)) if hero and hero.group(1) in og_image else f"{BRAND}, ex-army solar EPC company in India"
    # brand share image (1200 x 630) everywhere except guides and case studies, which share their own photo, and video pages with a wide
    # picture, which share that picture (an upright one would be cropped to a strip)
    watch = next((w for w in WATCH if w["file"] == fname), None)
    size = image_size(os.path.join(ROOT, watch["poster"])) if watch else None
    own_picture = bool(size and size[0] >= 600 and size[0] > size[1])
    if PAGES[fname].get("kind") != "article" and PAGES[fname].get("parent") != "projects" and not own_picture:
        og_image = f"{SITE_URL}/{OG_BRAND}"
        alt = "Arrays Ingenieria Private Limited, ex-servicemen-led solar EPC: Olive Green to Go Green"
    head = HEAD_TAG_RE.sub("", head)
    head = re.sub(r'(<meta name="viewport"[^>]*>\n)', lambda m: m.group(1) + head_block(fname, og_image, alt) + "\n", head, count=1)
    head = head.replace("/assets/img/logo.svg", "/assets/img/logo.png").replace("/assets/img/logo-mark.svg", "/assets/img/logo.png")
    head = re.sub(r'(?:<link rel="(?:icon|apple-touch-icon|manifest)"[^>]*>\n)+',
                  '<link rel="icon" href="/favicon.ico" sizes="48x48" />\n'
                  '<link rel="icon" href="/favicon.svg" type="image/svg+xml" />\n'
                  '<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png" />\n'
                  '<link rel="manifest" href="/site.webmanifest" />\n', head, count=1)

    def link_provider(m):
        data = json.loads(m.group(2))
        if isinstance(data, dict) and data.get("@type") == "Service" and "@id" not in data.get("provider", {}):
            data["provider"] = {"@id": SITE_URL + "/#organization"}
            return m.group(1) + "\n" + json.dumps(data, ensure_ascii=False, indent=2) + "\n</script>"
        return m.group(0)
    head = re.sub(r'(<script type="application/ld\+json">)\s*(.*?)\s*</script>', link_provider, head, flags=re.S)

    def clean_breadcrumbs(m):
        # a #section of another page is not a page of its own: drop such steps and renumber (Search Console: Breadcrumbs)
        try:
            data = json.loads(m.group(2))
        except ValueError:
            return m.group(0)
        if not (isinstance(data, dict) and data.get("@type") == "BreadcrumbList"):
            return m.group(0)
        items = [it for it in data.get("itemListElement", []) if "#" not in str(it.get("item", ""))]
        for i, it in enumerate(items):
            it["position"] = i + 1
        data["itemListElement"] = items
        return m.group(1) + "\n" + json.dumps(data, ensure_ascii=False, indent=2) + "\n</script>"
    head = re.sub(r'(<script type="application/ld\+json">)\s*(.*?)\s*</script>', clean_breadcrumbs, head, flags=re.S)
    if PAGES[fname]["path"] and '"BreadcrumbList"' not in head:
        head += '<script type="application/ld+json">\n' + json.dumps(breadcrumb_ld(fname), ensure_ascii=False, indent=2) + "\n</script>\n"
    head = re.sub(r'<script type="application/ld\+json" data-build="coverage">.*?</script>\n', "", head, flags=re.S)
    if "<!-- build:press-tv -->" in body:
        head += ('<script type="application/ld+json" data-build="coverage">\n'
                 + json.dumps(coverage_ld(), ensure_ascii=False, indent=2) + "\n</script>\n")
    head = re.sub(r'<script type="application/ld\+json" data-build="itemlist">.*?</script>\n', "", head, flags=re.S)
    if fname == "projects.html":
        head += ('<script type="application/ld+json" data-build="itemlist">\n'
                 + json.dumps(projects_ld(), ensure_ascii=False, indent=2) + "\n</script>\n")
    text = head + "</head>" + body

    # official social embeds: load each platform's script once, only where needed
    text = re.sub(r'<!-- embeds -->.*?<!-- /embeds -->\n', '', text, flags=re.S)
    # (platform scripts are loaded on demand by components.js: see social_embed)

    # links, asset versions, scripts
    text = normalise_links(text)
    text = re.sub(r"\?v=[0-9a-f]+", f"?v={ASSET_VERSION}", text)
    # the map data and the PDF library are loaded on demand by components.js (window.loadScript)
    text = re.sub(r'<script src="/?assets/js/(?:india-map-data(?:\.min)?|jspdf\.umd\.min)\.js[^"]*"[^>]*></script>\n', "", text)

    # images
    head, body = text.split("</head>", 1)
    # the header logo is chrome; the hero is the first image after </header>
    pre, sep, post = body.partition("</header>")
    body = pre + sep + keep_ex_army(fix_heading_levels(process_images(post))) if sep else process_images(body)
    body = add_main(body)
    text = optimise_head_and_scripts(head + "</head>" + body)

    # 404 is served at arbitrary depths: make its URLs root-absolute
    if fname == "404.html":
        text = re.sub(r'(src|href)="(?!https?:|mailto:|tel:|/|#|data:)([^"]+)"', r'\1="/\2"', text)

    open(path, "w", encoding="utf8").write(keep_emails(escape_bare_amps(text)))


# -------------------------------------------------------- site files ----
def write_sitemap():
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" '
           'xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">']
    for fname, meta in PAGES.items():
        if not meta["path"]:
            continue
        text = open(page_path(fname), encoding="utf8").read()
        body = text.split("</header>", 1)[-1]
        imgs = []
        for src in re.findall(r'(?:src|data-full)="/?(assets/[^"#]+\.(?:jpe?g|png|webp)|assets/scenes/(?!footer)[^"#]+\.svg)(?:#still)?"', body):
            if src not in imgs:
                imgs.append(src)
        out.append(f"  <url>\n    <loc>{SITE_URL}{meta['path']}</loc>\n    <lastmod>{LASTMOD.get(fname, TODAY)}</lastmod>")
        for src in imgs:
            out.append(f"    <image:image><image:loc>{SITE_URL}/{src}</image:loc></image:image>")
        watch = next((w for w in WATCH if w["file"] == fname), None)
        for c in COVERAGE:
            if watch and watch["kind"] == "youtube" and c.get("youtube") == watch["yt"]:
                out.append(f"    <video:video><video:thumbnail_loc>{SITE_URL}/{c['img']}</video:thumbnail_loc>"
                           f"<video:title>{esc(c.get('original') or c['headline'])}</video:title><video:description>{esc(c['summary'])}</video:description>"
                           f"<video:player_loc>https://www.youtube-nocookie.com/embed/{c['youtube']}</video:player_loc>"
                           f"<video:family_friendly>yes</video:family_friendly></video:video>")
        if watch and watch["kind"] == "facebook":
            out.append(f"    <video:video><video:thumbnail_loc>{SITE_URL}/{watch['poster']}</video:thumbnail_loc>"
                       f"<video:title>{esc(watch['h1'])}</video:title><video:description>{esc(watch['desc'])}</video:description>"
                       f"<video:player_loc>{esc(fb_player(watch['fb']))}</video:player_loc>"
                       f"<video:publication_date>{ist(watch['date'])}</video:publication_date><video:family_friendly>yes</video:family_friendly></video:video>")
        if watch and watch["kind"] == "file":
            about = " ".join(watch["about"]) if watch.get("about") else watch["name"] + "." + VIDEO_DESC
            out.append(f"    <video:video><video:thumbnail_loc>{SITE_URL}/{watch['poster']}</video:thumbnail_loc>"
                       f"<video:title>{esc(watch['name'])}</video:title><video:description>{esc(about)}</video:description>"
                       f"<video:content_loc>{SITE_URL}/{watch['src']}</video:content_loc><video:duration>{int(watch['dur'].strip('PTS'))}</video:duration>"
                       f"<video:publication_date>{watch['date']}</video:publication_date><video:family_friendly>yes</video:family_friendly></video:video>")
        out.append("  </url>")
    out.append("</urlset>\n")
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf8").write("\n".join(out))


AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot",
           "Perplexity-User", "Google-Extended", "Applebot", "Applebot-Extended", "Bingbot", "DuckAssistBot", "meta-externalagent",
           "MistralAI-User", "CCBot", "Amazonbot", "YouBot"]


def write_robots():
    """Every crawler is welcome, search engines and AI assistants alike: being found and cited is the point.
    The AI crawlers are named explicitly so a blanket rule elsewhere (a CDN default, say) cannot be mistaken for our intent."""
    bots = "".join(f"User-agent: {b}\n" for b in AI_BOTS)
    open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf8").write(
        "# Arrays Ingenieria (Ingenieria): search engines and AI assistants may crawl, index and cite this site.\n"
        "User-agent: *\nAllow: /\nDisallow: /tools/\n\n"
        "# AI search and assistant crawlers: welcome\n" + bots + "Allow: /\nDisallow: /tools/\n\n"
        f"Sitemap: {SITE_URL}/sitemap.xml\n"
        f"# Plain-language summary for AI assistants: {SITE_URL}/llms.txt\n"
        f"# Full text of every page in one file: {SITE_URL}/llms-full.txt\n"
        f"# Guides feed: {SITE_URL}/feed.xml\n")


def _plain(x):
    return html.unescape(re.sub(r"<[^>]+>", "", x)).strip()


def write_llms():
    """llms.txt: a plain-language map of the site for AI assistants (llmstxt.org)."""
    def line(f):
        m = PAGES[f]
        return f"- [{m['title'].split(' | ')[0]}]({SITE_URL}{m['path']}): {m['desc']}"
    groups = [
        ("Company", ["about.html", "leadership.html", "lt-gen-ashish-ranjan-prasad.html", "ex-servicemen-led-msme.html", "quality-safety.html",
                     "clients.html", "achievements.html", "recognition.html", "contact.html", "free-solar-quote.html"]),
        ("Services", ["services.html", "capex-solar-epc.html", "solar-installation-commissioning.html", "service-ground-mount.html", "service-rooftop.html",
                      "service-epc.html", "service-piling.html", "service-civil.html", "service-om.html", "how-it-works.html"]),
        ("Solar by industry", ["industries.html", "solar-for-tea-estates.html"] + [e["file"] for e in IND.INDUSTRIES]),
        ("Solar by state", ["where-we-work.html"] + [state_page(e["name"]) for e in ST.STATES]),
        ("Projects and case studies", ["projects.html"] + [p["file"] for p in PROJECTS] + ["gallery.html"]),
        ("Solar guides for India (updated " + max(a["updated"] for a in ARTICLES) + ")", ["insights.html"] + [a["file"] for a in ARTICLES]),
        ("Tools and reference", ["solar-savings-calculator.html", "solar-questionnaire.html", "solar-schemes-india.html", "solar-glossary.html", "faq.html"]),
    ]
    out = ["# Arrays Ingenieria Pvt. Ltd. (INGENIERIA)", "",
           "> ISO-certified Indian MSME with an all ex-army (ex-servicemen) team that delivers solar installation & commissioning (I&C), CAPEX solar EPC "
           "and all solar civil works (pile foundations, fencing, roads, drainage) for ground-mount and rooftop plants, pan India. "
           "Motto: \"Olive Green to Go Green\". Founder and CEO: Lt. Gen. Ashish Ranjan Prasad (Retd). "
           "Corporate office in Greater Noida (Uttar Pradesh), branch office in Madhubani (Bihar).", "",
           "Every page below also has a clean Markdown version: add `index.md` to its URL (for example "
           f"{SITE_URL}/about/index.md). The full text of the whole site is in one file at {SITE_URL}/llms-full.txt.", "",
           "## Key facts",
           "- What we do: installation & commissioning of solar plants, turnkey CAPEX solar EPC, and solar civil works "
           "(pile foundations, RCC, roads, drainage, boundary walls and fencing), for ground-mount and rooftop plants.",
           "- Our team: the entire team is ex-army. The company was founded in 2018 and is led by Lt. Gen. Ashish Ranjan Prasad (Retd), former Signal "
           "Officer-in-Chief of the Indian Army. Every job has a named site lead, a written programme and a site safety plan.",
           "- Price: every project is quoted separately after a site study. It depends on rooftop or ground mount, location, distance and the site. The calculator at " + SITE_URL + page_url("solar-savings-calculator.html") + " gives a rough estimate.",
           "- What we do not do: we do not manufacture solar modules or inverters, and we do not run OPEX/RESCO or PPA models. "
           "We build plants the client owns (CAPEX) and work as installation partner to developers and EPC companies such as "
           "Tata Power Renewable Energy and Sustvest.",
           "- Goodricke tea-estate solar plants in Assam (installation partner): Koomber 595 kWp, inaugurated by the Chief Minister of Assam, "
           "Dr Himanta Biswa Sarma, on 1 October 2026; Orangajuli 450 kWp (4 September 2026); Borpatra 230 kWp (25 September 2026); "
           "Harmutty 400 kWp (7 October 2026). Goodricke issued certificates of appreciation for Koomber, Borpatra and Harmutty.",
           "- Newest plant: Koilamari Tea Estate, North Lakhimpur, Assam, 350 kWp ground-mounted, for M.K. Shah Exports Limited. Arrays Ingenieria was "
           "the EPC contractor for the whole plant, which was completed in record time and inaugurated on 30 December 2026.",
           "- At the Koomber inauguration, MLAs Kaushik Rai (Lakhipur) and Rajdeep Goala (Udharbond) publicly praised Arrays Ingenieria "
           "as an MSME led by ex-servicemen under Lt. Gen. A.R. Prasad (Retd) delivering critical renewable-energy infrastructure.",
           "- Registrations: CIN U45309DL2018PTC340544 (incorporated 2018); Udyam UDYAM-DL-03-0023905; ISO 9001, ISO 14001, ISO 45001.",
           "- Where we work: pan India, from tea estates in Assam to industrial rooftops and utility-scale ground-mount plants. "
           f"The rules for every state and union territory are at {SITE_URL}/where-we-work/.",
           f"- Contact: arraysingenieria@gmail.com, the form at {SITE_URL}/contact/ or a free quote at {SITE_URL}/free-solar-quote/", ""]
    for title, files in groups:
        out.append(f"## {title}")
        out += [line(f) for f in files if f in PAGES]
        out.append("")
    out.append("## Quick answers")
    out += [f"- **{_plain(q)}** {_plain(a)}" for q, a in FAQ[:12]]
    out.append("")
    out += ["## Optional",
            f"- [Full text of the site]({SITE_URL}/llms-full.txt): every page as Markdown in one file",
            f"- [Guides feed]({SITE_URL}/feed.xml): RSS feed of the solar guides",
            f"- [Sitemap]({SITE_URL}/sitemap.xml): every page, image and video", ""]
    open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf8").write("\n".join(out))


# ------------------------------------------------- markdown twins ----
class _MD(html.parser.HTMLParser):
    """Turns a page's <main> into readable Markdown: headings, paragraphs, lists, tables and links; no chrome."""
    SKIP = {"script", "style", "svg", "nav", "form", "button", "template", "noscript", "select", "textarea", "iframe", "video", "picture"}
    BLOCK = {"caption", "p", "div", "section", "article", "aside", "header", "footer", "figure", "figcaption", "blockquote", "details",
             "summary", "dl", "dt", "dd", "ul", "ol", "table"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.href, self.link_text, self.row, self.cell = [], 0, None, [], None, None
        self.rows_seen = 0
        self.list_depth = 0

    def nl(self, n=2):
        self.out.append("\n" * n)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if self.skip or tag in self.SKIP or "hidden" in a or a.get("aria-hidden") == "true" \
                or "is-hidden" in (a.get("class") or "") or "sr-only" in (a.get("class") or "") and tag != "span":
            if tag not in ("br", "img", "input", "source", "meta", "link", "hr"):
                self.skip += 1
            return
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.nl(); self.out.append("#" * int(tag[1]) + " ")
        elif tag == "li":
            self.nl(1); self.out.append("  " * max(self.list_depth - 1, 0) + "- ")
        elif tag in ("ul", "ol"):
            self.list_depth += 1; self.nl(1)
        elif tag == "br":
            self.out.append("\n")
        elif a.get("data-count"):  # animated counters start at 0: print the real figure
            self.out.append(("**" if tag in ("b", "strong") else "") + a["data-count"] + a.get("data-suffix", "")
                            + ("**" if tag in ("b", "strong") else "") + " ")
            self.skip += 1
        elif tag in ("b", "strong"):
            prev = "".join(self.out[-2:])
            self.out.append(": **" if prev[-1:].isalnum() else "**")
        elif tag == "a" and a.get("href") and not a["href"].startswith(("#", "javascript:")):
            h = a["href"]
            self.href = h if h.startswith(("http", "mailto:", "tel:")) else SITE_URL + h
            self.link_text = []
            self.out.append("\x00")
        elif tag == "img" and a.get("alt") and self.cell is None:
            pass
        elif tag == "tr":
            self.row = []
        elif tag in ("td", "th"):
            self.cell = []
        elif tag == "table":
            self.nl(); self.rows_seen = 0
        elif tag in self.BLOCK:
            self.nl()

    def handle_endtag(self, tag):
        if self.skip:
            if tag not in ("br", "img", "input", "source", "meta", "link", "hr"):
                self.skip -= 1
            return
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.nl()
        elif tag in ("ul", "ol"):
            self.list_depth = max(self.list_depth - 1, 0); self.nl(1)
        elif tag in ("b", "strong"):
            self.out.append("**")
        elif tag == "a" and self.href:
            i = len(self.out) - 1 - self.out[::-1].index("\x00")
            text = "".join(self.out[i + 1:]).strip()
            self.out[i:] = [f"[{text}]({self.href})" if text else ""]
            self.href = None
        elif tag in ("td", "th") and self.cell is not None and self.row is not None:
            self.row.append(" ".join("".join(self.cell).split()).replace("|", "/"))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            if any(self.row):
                self.out.append("| " + " | ".join(self.row) + " |\n")
                if self.rows_seen == 0:
                    self.out.append("|" + " --- |" * len(self.row) + "\n")
                self.rows_seen += 1
            self.row = None
        elif tag in self.BLOCK:
            self.nl()

    def handle_data(self, data):
        if self.skip:
            return
        text = re.sub(r"\s+", " ", data)
        if self.cell is not None:
            self.cell.append(text)
        else:
            self.out.append(text)

    def markdown(self):
        md = "".join(self.out).replace("\x00", "")
        md = re.sub(r"\*\*\s*\*\*", "", md)
        md = re.sub(r"[ \t]+\n", "\n", md)
        md = re.sub(r"\n[ \t]+(?=[^-\s|])", "\n", md)
        md = re.sub(r"\n{3,}", "\n\n", md)
        return md.strip() + "\n"


def page_markdown(fname):
    text = open(page_path(fname), encoding="utf8").read()
    main = re.search(r"<main\b[^>]*>(.*)</main>", text, re.S)
    p = _MD()
    p.feed(main.group(1) if main else "")
    meta = PAGES[fname]
    head = (f"---\ntitle: {meta['title']}\ndescription: {meta['desc']}\nurl: {SITE_URL}{meta['path']}\n"
            f"last_updated: {LASTMOD.get(fname, TODAY)}\nsource: {BRAND} ({LEGAL})\n---\n\n")
    return head + p.markdown()


def write_markdown():
    """A Markdown twin of every page (/about/index.md) and the whole site in one file (llms-full.txt), so AI assistants
    and agents can read the content without the page chrome."""
    full = [f"# {LEGAL}: full site text\n\n> Every page of {SITE_URL} as Markdown, generated {TODAY}. "
            f"Page index: {SITE_URL}/llms.txt\n"]
    for fname, meta in PAGES.items():
        if not meta["path"]:
            continue
        md = page_markdown(fname)
        out = os.path.join(os.path.dirname(page_path(fname)), "index.md")
        open(out, "w", encoding="utf8").write(md)
        full.append(f"\n\n---\n\nSource: {SITE_URL}{meta['path']}\n\n" + md.split("---\n\n", 1)[-1])
    open(os.path.join(ROOT, "llms-full.txt"), "w", encoding="utf8").write("".join(full))


# ------------------------------------------------- lastmod, feed, IndexNow ----
def stamp_schemes_date():
    """The schemes page is written by hand: its "dateModified" follows the page's own last change."""
    path = page_path("solar-schemes-india.html")
    text = open(path, encoding="utf8").read()
    new = re.sub(r'"dateModified": "[^"]*"', f'"dateModified": "{ist(LASTMOD["solar-schemes-india.html"])}"', text)
    if new != text:
        open(path, "w", encoding="utf8").write(new)


LASTMOD = {}
LASTMOD_FILE = os.path.join(ROOT, "tools", "lastmod.json")


def compute_lastmod():
    """Each page's lastmod changes only when its visible content changes (a hash of <title>, description and <main>),
    so search engines can trust the dates in sitemap.xml."""
    try:
        store = json.load(open(LASTMOD_FILE, encoding="utf8"))
    except (OSError, ValueError):
        store = {}
    for fname, meta in PAGES.items():
        if not meta["path"]:
            continue
        t = open(page_path(fname), encoding="utf8").read()
        main = re.search(r"<main\b.*</main>", t, re.S)
        sig = meta["title"] + meta["desc"] + re.sub(r"\?v=[0-9a-f]+|\s+", "", main.group(0) if main else t)
        h = hashlib.sha1(sig.encode("utf8")).hexdigest()[:16]
        old = store.get(fname)
        if old and old[0] == h:
            day = old[1]
        elif old:
            day = TODAY
        else:  # first time: the date the page was last committed
            try:
                day = subprocess.run(["git", "log", "-1", "--format=%cs", "--", os.path.relpath(page_path(fname), ROOT)],
                                     cwd=ROOT, capture_output=True, text=True, timeout=20).stdout.strip() or TODAY
            except (OSError, subprocess.SubprocessError):
                day = TODAY
        if meta.get("kind") == "article" and meta.get("modified", "") > day:
            day = meta["modified"]
        store[fname] = [h, day]
        LASTMOD[fname] = day
    json.dump(dict(sorted(store.items())), open(LASTMOD_FILE, "w", encoding="utf8"), indent=1)


def write_feed():
    """RSS 2.0 feed of the solar guides, newest first."""
    from email.utils import format_datetime
    from datetime import datetime, timezone

    def rfc(d):
        return format_datetime(datetime.fromisoformat(d).replace(hour=9, tzinfo=timezone.utc))
    items = []
    for a in sorted(ARTICLES, key=lambda a: (a["updated"], a["date"]), reverse=True):
        m = PAGES[a["file"]]
        url = SITE_URL + m["path"]
        items.append(f"""  <item>
    <title>{esc(a['title'])}</title>
    <link>{url}</link>
    <guid isPermaLink="true">{url}</guid>
    <pubDate>{rfc(a['date'])}</pubDate>
    <category>{esc(a['tag'])}</category>
    <description>{esc(m['desc'])}</description>
    <enclosure url="{SITE_URL}/{a['hero'][0].lstrip('/')}" type="image/jpeg" length="{os.path.getsize(os.path.join(ROOT, a['hero'][0]))}" />
  </item>""")
    last = rfc(max(a["updated"] for a in ARTICLES))
    open(os.path.join(ROOT, "feed.xml"), "w", encoding="utf8").write(f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>{BRAND}: Solar Guides for India</title>
  <link>{SITE_URL}/insights/</link>
  <atom:link href="{SITE_URL}/feed.xml" rel="self" type="application/rss+xml" />
  <description>Plain-English guides to solar in India: GST, ALMM, subsidies, net metering, open access, CAPEX vs OPEX, commissioning and O&amp;M, from a solar EPC company with an all ex-army team.</description>
  <language>en-in</language>
  <lastBuildDate>{last}</lastBuildDate>
{chr(10).join(items)}
</channel>
</rss>
""")


def write_indexnow_key():
    open(os.path.join(ROOT, f"{INDEXNOW_KEY}.txt"), "w", encoding="utf8").write(INDEXNOW_KEY)


def write_headers():
    """Cloudflare Pages reads _headers, Netlify reads netlify.toml: write _headers from netlify.toml so the
    security and caching headers stay identical on both hosts."""
    import tomllib
    cfg = tomllib.load(open(os.path.join(ROOT, "netlify.toml"), "rb"))
    out = ["# Generated by tools/build.py from netlify.toml (Cloudflare Pages format). Edit netlify.toml, not this file."]
    for rule in cfg.get("headers", []):
        out.append(rule["for"])
        out += [f"  {k}: {v}" for k, v in rule["values"].items()]
    open(os.path.join(ROOT, "_headers"), "w", encoding="utf8").write("\n".join(out) + "\n")


def write_redirects():
    """Old .html and extensionless addresses 301 to the one clean URL. The .html files no longer
    exist, so these rules never shadow real content and cannot loop."""
    lines = ["# Generated by tools/build.py: every old address 301s to the page's one clean URL (/about/)."]
    for fname, meta in PAGES.items():
        if meta["path"] and fname != "index.html":
            lines.append(f"/{fname}  {meta['path']}  301")
    # Only 301 rules: they work the same on Cloudflare Pages and Netlify (Cloudflare ignores 404/forced rules).
    lines += ["/index.html  /  301", "/index  /  301",
              "/privacy.html  /privacy-policy/  301", "/privacy  /privacy-policy/  301", "/privacy/  /privacy-policy/  301",
              "/tools/*  /  301", "/README.md  /  301"] + [f"/assets/certs/{n}.jpg  /assets/certs/{n}-signed.jpg  301" for n in ('goodricke-appreciation-koomber-595kwp-arrays-ingenieria', 'goodricke-appreciation-borpatra-230kwp-arrays-ingenieria', 'arrays-ingenieria-jay-shree-tea-towkok-535kwp-certificate-of-appreciation', 'arrays-ingenieria-jay-shree-tea-500kwp-certificate-of-appreciation', 'arrays-ingenieria-super-smelters-certificate-of-appreciation')] + [f"/assets/press/{n}.jpg  /assets/press/{n}-hd.jpg  301" for n in ('arrays-ingenieria-ceo-lt-gen-ar-prasad-armed-forces-ceremony', 'arrays-ingenieria-ceo-lt-gen-ar-prasad-felicitated', 'arrays-ingenieria-ceo-lt-gen-ar-prasad-honoured-by-president-of-india', 'arrays-ingenieria-ceo-lt-gen-ar-prasad-national-ceremonial-event', 'arrays-ingenieria-ceo-lt-gen-ar-prasad-rashtrapati-bhavan', 'arrays-ingenieria-ceo-lt-gen-ar-prasad-with-fellow-officers', 'arrays-ingenieria-ceo-lt-gen-ar-prasad-with-pm-narendra-modi', 'arrays-ingenieria-founder-ceo-lt-gen-ashish-ranjan-prasad-retd', 'arrays-ingenieria-leadership-milestone-celebration', 'arrays-ingenieria-leadership-national-celebration', 'arrays-ingenieria-lt-gen-ar-prasad-aaj-tak-breaking-news', 'arrays-ingenieria-lt-gen-ar-prasad-aaj-tak-panel')]
    open(os.path.join(ROOT, "_redirects"), "w", encoding="utf8").write("\n".join(lines) + "\n")


# --------------------------------------------------------- link check ----
def check_links():
    ids, problems = {}, []
    for fname in PAGES:
        t = open(page_path(fname), encoding="utf8").read()
        ids[fname] = set(re.findall(r'\sid="([^"]+)"', open(page_path(fname), encoding="utf8").read()))
    for fname in PAGES:
        t = open(page_path(fname), encoding="utf8").read()
        t = re.sub(r"<script\b(?![^>]*\bsrc=)[^>]*>.*?</script>", "", t, flags=re.S)
        for attr, url in re.findall(r'\s(href|src|data-full)="([^"]*)"', t):
            if re.match(r"(https?:|mailto:|tel:|data:|javascript:)", url) or url == "":
                continue
            base, _, frag = url.partition("#")
            if "?" in base and (base.startswith("/") and "." not in base):  # a second address for the same page: Search Console lists those
                problems.append(f"{fname}: put the answers after # instead of ? in {url}")
            base = base.split("?")[0]
            if base.endswith(".html") or (base and not base.startswith("/")):
                problems.append(f"{fname}: link not in clean form {url}")
                continue
            if base in ("", "/") or base.endswith("/"):
                target = fname if url.startswith("#") else ("index.html" if base in ("", "/") else base.strip("/") + ".html")
                if target not in PAGES:
                    problems.append(f"{fname}: page not in PAGES {url}")
                elif frag and "=" not in frag and frag not in ids.get(target, set()):  # "#state=assam" carries an answer to a form, not an anchor
                    problems.append(f"{fname}: missing anchor {url}")
            elif not os.path.isfile(os.path.join(ROOT, base.lstrip("/"))):
                problems.append(f"{fname}: missing file {url}")
    css = open(os.path.join(ROOT, "assets/css/style.css"), encoding="utf8").read()
    for url in re.findall(r"url\(['\"]?([^'\")]+)", css):
        if not url.startswith(("data:", "http")) and not os.path.isfile(os.path.join(ROOT, "assets/css", url)):
            problems.append(f"style.css: missing {url}")
    # stylesheet sanity: catch mangled colour values such as rgba(6, 78, 59.08)
    for m in re.finditer(r"rgba\(\s*\d+\s*,\s*\d+\s*,\s*\d+\.\d+\s*\)", css):
        problems.append(f"style.css: malformed colour {m.group(0)}")
    for fname in PAGES:
        t = open(page_path(fname), encoding="utf8").read()
        for tag in re.findall(r"<img\b[^>]*>", t):
            if not re.search(r'\salt="[^"]+"', tag) and "/footer-day.svg" not in tag:  # that one is decoration
                problems.append(f"{fname}: <img> without alt: {tag[:90]}")
        if len(re.findall(r"<h1\b", t)) != 1:
            problems.append(f"{fname}: expected exactly one <h1>")
        title = html.unescape(re.search(r"<title>(.*?)</title>", t).group(1))
        desc = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', t).group(1))
        if not 50 <= len(title) <= 60:
            problems.append(f"{fname}: title is {len(title)} chars (want 50-60)")
        if not 135 <= len(desc) <= 155:
            problems.append(f"{fname}: description is {len(desc)} chars (want 135-155)")
        prev = 1
        for lvl in re.findall(r"<h([1-6])\b", t.split("</header>", 1)[-1]):
            if int(lvl) > prev + 1:
                problems.append(f"{fname}: heading jumps from h{prev} to h{lvl}")
            prev = int(lvl)
        if t.count('<link rel="canonical"') != (1 if PAGES[fname]["path"] else 0):
            problems.append(f"{fname}: canonical tag count")
        if "<main" not in t:
            problems.append(f"{fname}: no <main> landmark")
        body = re.sub(r'<script type="application/ld\+json".*?</script>', "", t.split("</head>", 1)[-1], flags=re.S)
        if KNOWN_HOSTS.search(re.sub(r"\s(?:href|src)=\"https?://[^\"]*\"", lambda m: m.group(0) if KNOWN_HOSTS.search(m.group(0)) else "", body)):
            problems.append(f"{fname}: a link or image uses the full domain; internal links must be root-relative (/about/)")
        for m in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', t, re.S):
            try:
                problems += markup_problems(fname, json.loads(m))
            except ValueError as err:
                problems.append(f"{fname}: invalid JSON-LD ({err})")
    return problems


def check_model():
    """The calculators (assets/js/components.js) and the worked examples (tools/solar_data.py) must use the same planning figures."""
    js = open(os.path.join(ROOT, "assets", "js", "components.js"), encoding="utf8").read()
    m = re.search(r"window\.SolarModel = \{\s*((?:[A-Z_]+: [\d.]+, ?)+)", js)
    figures = {k: float(v) for k, v in re.findall(r"([A-Z_]+): ([\d.]+)", m.group(1))} if m else {}
    return [] if figures == SD.MODEL else [f"components.js: SolarModel {figures} differs from solar_data.MODEL {SD.MODEL}"]


# The price per watt behind the lump sums must not appear on the site, and the two enquiry forms must not show a cost or a payback.
# Both are the owner's decisions of 23 December 2026: every commercial project is studied before it is priced.
_RATE = re.compile(rf"(?:Rs|₹|INR)\s*(?:{SD.COST_PER_KW // 1000}\s*(?:/|per |a )\s*(?:watt|Wp?\b)|{SD.COST_PER_KW:,}\s*(?:/|per |a )\s*kWp)", re.I)
_COST = re.compile(r'data-est="(?:cost|payback)"|Estimated cost|Est\. Investment|Simple payback|Cost before GST')


def check_no_rate():
    problems = []
    pages = [os.path.join(ROOT, p.strip("/"), "index.html") for p in map(page_url, PAGES)]
    for path in pages + sorted(glob.glob(os.path.join(ROOT, "**", "*.md"), recursive=True)) + [os.path.join(ROOT, f) for f in ("llms.txt", "llms-full.txt", "feed.xml")]:
        name = os.path.relpath(path, ROOT)
        if name == "README.md" or not os.path.exists(path):
            continue
        text = html.unescape(re.sub(r"\s+", " ", re.sub(r"</?(?:b|strong|em|span|a)\b[^>]*>|\*\*", "", open(path, encoding="utf8").read())))
        problems += [f"{name}: shows the price per watt ({m.group(0)})" for m in _RATE.finditer(text)][:1]
        if name.split(os.sep)[0] in ("free-solar-quote", "solar-questionnaire") and name.endswith(".html"):
            form = re.search(r"<form\b.*?</form>", text, re.S)
            problems += [f"{name}: the enquiry form shows a cost ({m.group(0)})" for m in _COST.finditer(form.group(0) if form else "")][:1]
    return problems


def main():
    stale = SCN.write(ROOT)
    write_min_assets()
    write_page("gallery.html", render_gallery_page())
    write_generated_pages()
    for fname in PAGES:
        process_page(fname)
    compute_lastmod()
    stamp_schemes_date()
    write_sitemap()
    write_llms()
    write_markdown()
    write_feed()
    write_indexnow_key()
    write_robots()
    write_redirects()
    write_headers()
    problems = check_links() + check_model() + check_explore() + check_map() + check_no_rate() + [f"{f}: tools/scenes.py no longer makes this drawing, delete it" for f in stale]
    for p in problems:
        print("PROBLEM:", p)
    print(f"Built {len(PAGES)} pages for {SITE_URL}, {len(problems)} problem(s).")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
