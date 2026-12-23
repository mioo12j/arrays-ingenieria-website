"""
The solar questionnaire (/solar-questionnaire/): its papers, planning tables and questions, and the figures its script works with.
Imported by build.py, which holds the page template.

assets/js/questionnaire.js works out the result in the visitor's browser from the JSON block that data() puts in the page. Nothing
in it is typed twice: the planning figures come from solar_data.py, the net-metering limits from states.py and the sector rules
from industries.py. Change a figure there. The script itself holds only the sums (the same as solar_data.fit) and the wording of
the checks.
"""
import re

import industries as IND
import solar_data as SD
import states as ST

CHECKED = "2026-12-23"

# (key, name, why it is needed)
PAPERS = [
    ("bills", "Twelve months of electricity bills", "They show your units, your tariff and how both change through the year."),
    ("load", "Sanctioned-load letter or supply agreement", "In most states a net-metered plant cannot be larger than this load."),
    ("drawing", "Roof or site drawing with sizes", "It shows how many modules fit and where the cables run."),
    ("structure", "Structural drawing or stability certificate", "A roof plant adds about 15 to 20 kg on every square metre."),
    ("title", "Ownership papers, or the lease and the owner's consent", "Applications and loans both need proof of who owns the site."),
    ("sld", "Single-line diagram of your electrical system", "It shows where solar can connect and what protection is there now."),
    ("company", "GST, PAN and a letter naming who can sign", "The metering agreement and the invoice are made out from these."),
    ("udyam", "Udyam certificate, if you are an MSME", "Some state benefits need it. In Tamil Nadu it halves the network charge."),
]
# the same for developers and EPC companies, who sell power and have no bill to size from
PAPERS_DEV = [
    ("d-land", "Land papers: sale deed, lease or allotment", "They prove the right to build and fix the term."),
    ("d-survey", "Contour survey of the land", "Slope decides the grading, the drains and the pile heights."),
    ("d-soil", "Soil test report", "Pile length and corrosion protection come from it."),
    ("d-grid", "Connectivity approval or application", "It names the substation, the voltage and the date."),
    ("d-ppa", "Power purchase agreement or award letter", "It fixes the commissioning date you must meet."),
    ("d-layout", "Layout and single-line diagram", "With these, civil work and cabling can be priced properly."),
]

PATTERNS = [("day", "One day shift", "Most of the work is done between 8 am and 6 pm"),
            ("two", "Two shifts", "Early morning to late evening"),
            ("all", "Day and night", "The load hardly changes"),
            ("evening", "Mostly evenings", "Homes, hostels, street lights")]

FAQ = [
    ("Do I have to give my phone number to see the result?",
     "No. The result is worked out in your browser. We see nothing unless you fill in the form under the result and send it."),
    ("How accurate is the plant size?",
     "It is a planning figure. It rests on city sunshine data, 2026 price reports and your own answers. A site survey, shade and your DISCOM's feasibility check can all change it."),
    ("What if I do not know my sanctioned load?",
     "Leave it blank. The result will remind you to look it up. The figure is printed on your electricity bill, in kW or kVA."),
    ("Why does the result show two plants?",
     "Because the rules now differ. A net-metered plant can be larger but must stay inside your state's limits and use listed cells. A private plant that exports nothing avoids both, "
     "but it should be no bigger than your daytime load."),
    ("Can I use it for a house?",
     "It is made for businesses and institutions. For a house, the <a href=\"index.html#calculator\">savings calculator</a> on our home page is quicker. "
     "PM Surya Ghar has paused new applications, but <a href=\"/free-solar-quote/?segment=home&scheme=pm-surya-ghar\">you can still leave your details with us</a>."),
]

# Rules on the sector pages that the result covers in its own words, or that need a figure the questionnaire does not ask for
_SKIP = {"Cells and modules", "Approved modules and cells", "Land near a border", "Behind the meter", "Behind the meter above the cap", "Public or private owner",
         "Government hospitals", "Public ownership", "State caps decide the route", "Depreciation", "No central subsidy", "Storage proposal", "Storage rules",
         "Sanctioned load", "Papers a bank asks for", "PM Surya Ghar", "Many small meters", "Haryana", "Uttarakhand",
         "Assam: size and banking", "Assam: net metering"}  # already said in the state's own line
_OWNER = {"government-psu-defence": "public", "water-utilities": "public", "housing-societies": "trust", "temples-trusts": "trust", "schools-universities": "trust"}


def key(file):
    """'solar-for-steel-plants.html' -> 'steel-plants': the value of ?sector= in links to the questionnaire."""
    return file[len("solar-for-"):-len(".html")]


def _plain(text):
    """A rule without its trailing link to a guide, and without any other markup."""
    return re.sub(r"<[^>]+>", "", re.sub(r"\s*<a [^>]*>[^<]*</a>\.?", "", text)).strip()


def _sector(e, page_url):
    fit = (e.get("example") or {}).get("fit") or {}
    out = dict(n=e["short"], p=page_url(e["file"]), cost=fit.get("cost_per_kwp", 48000))
    if fit.get("pattern"):
        season = e.get("season", 1)  # below 1 where the factory shuts for part of the year; the example's days are averaged over the year
        out.update(pat=fit["pattern"], days=round(fit["days"] / season))
        if season < 1:
            out["season"] = season
    if key(e["file"]) in _OWNER:
        out["own"] = _OWNER[key(e["file"])]
    rules = []
    for title, text in e.get("rules", []):
        state = next((s for s in ST.NM_CAP if title.startswith(s)), "")
        if title not in _SKIP:
            rules.append([title, _plain(text)] + ([state] if state else []))
    if rules:
        out["rules"] = rules
    return out


def _state(name, page, page_url, sun_text):
    entry = next((e for e in ST.STATES if e["name"] == page), None)
    row = next((r for r in ST.NET_METERING if r[0] == name), None)
    cap, load = ST.NM_CAP.get(name, ST.NATIONAL_CAP)
    out = dict(cap=cap, load=load)
    if entry:
        out.update(p=page_url(ST.page(page)), sun=round(ST.example_args(entry)["sun"], 4), how=sun_text(entry))
    if row:
        out["nm"] = f"{row[2]}. {row[3]}"
    if name in ST.BORDER:
        out["border"] = 1
    if page in ("North-East India", "Jammu, Kashmir and Ladakh"):
        out["hill"] = 1  # hill transport and small plants cost more: the worked examples on these pages use Rs 60,000 per kWp
    return out


def data(page_url, page_label, sun_text, how):
    """Everything the script needs, as one JSON-ready dict. how: the note on the sums, for a private and for a public owner."""
    assert set(ST.NM_CAP) == {r[0] for r in ST.NET_METERING}, "states.py: NM_CAP and NET_METERING list different states"
    guides = dict(nm="net-metering-india.html", cells="almm-list-ii-solar-cells.html", battery="battery-storage-with-solar.html", capex="capex-vs-opex-solar.html",
                  surya="pm-surya-ghar-subsidy.html", kusum="pm-kusum-scheme.html", carbon="renewable-consumption-obligation-carbon-market.html",
                  tax="accelerated-depreciation-solar.html", ground="rooftop-vs-ground-mount-solar.html", open="green-energy-open-access.html",
                  tea="solar-for-assam-tea-estates-guide.html", epc="choose-solar-epc-partner.html", schemes="solar-schemes-india.html")
    states = {name: _state(name, page, page_url, sun_text) for name, _, page, *_ in ST.ALL_INDIA}
    states["Assam"]["sector"] = {"tea-estates": [1000, "The state's 2025 clean energy policy allows tea, coffee and rubber estates up to 1,000 kW AC at each location, "
                                                       "with surplus units banked for the year."]}
    return dict(
        model={k: SD.MODEL[k] for k in ("PR", "COVERAGE", "DEGRADATION", "OM_RATE", "YEARS", "ENERGY_SHARE")},
        m2=SD.M2_PER_KWP, share=SD.DAY_SHARE, noon=SD.NOON, hours=SD.SOLAR_HOURS, dcr=SD.DCR_EXTRA, sun=4.3, hill=60000,
        sectors={key(e["file"]): _sector(e, page_url) for e in IND.INDUSTRIES + [IND.TEA]}, states=states,
        papers=dict(users=[[k, name] for k, name, _ in PAPERS], developers=[[k, name] for k, name, _ in PAPERS_DEV]),
        links={k: [page_url(f), page_label(f)] for k, f in guides.items()}, how=how)
