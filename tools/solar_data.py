"""
Figures shared by the guides, the state pages and the industry pages, so that a number is only ever updated here.

SOLAR_MW   installed solar by state from MNRE's state-wise tables, in MW: ground-mounted, grid-connected rooftop, hybrid
           (solar part), off-grid, total. Rows marked "oct" were only available as on 31 October 2026; the others are as on
           30 November 2026. None = the figure was not in the table we could read.
YIELD      modelled annual yield of a fixed-tilt, unshaded plant in kWh per kWp (PVGIS, as listed by Rayvo by city).
MODEL      the planning figures, the cost behind the lump sums among them: the same as at the top of SolarModel in assets/js/components.js
           (tools/build.py checks the two).
fit()      how big a plant fits a site, what it costs and what it saves.
"""

MNRE_NOV = ("MNRE: State-wise installed renewable capacity as on 30 November 2026 (PDF)", "https://mnre.gov.in/static/uploads/2026/12/fb5e394bea3603090c0ab0d098e5d670.pdf")
MNRE_OCT = ("MNRE: State-wise installed renewable capacity as on 31 October 2026 (PDF)", "https://mnre.gov.in/static/uploads/2026/11/4519bf2a3faca1ef18d71b8a267812a6.pdf")
YIELD_SRC = ("Rayvo: Rooftop solar yield by Indian city (PVGIS model, best fixed tilt, unshaded)", "https://rayvo.in/data/rooftop-solar-yield-india")

INDIA_GW = dict(total=180.54, ground=129.64, rooftop=38.50, hybrid=5.77, offgrid=6.63, asof="30 November 2026")

SOLAR_MW = {
    #                    ground    rooftop   hybrid   off-grid  total
    "Rajasthan":        (40384.62, 2434.53, 2700.04, 874.44, 46393.63, "nov"),
    "Gujarat":          (26244.39, 8951.00, 1711.78, 200.53, 37107.69, "nov"),
    "Maharashtra":      (12196.30, 6202.16, 0, 2249.93, 20648.39, "oct"),
    "Tamil Nadu":       (13264.32, 1990.80, 0, 75.91, 15331.04, "nov"),
    "Karnataka":        (11103.94, 966.80, 675.55, 231.65, 12977.93, "nov"),
    "Andhra Pradesh":   (7666.84, 1489.90, 679.76, 88.82, 9925.32, "nov"),
    "Uttar Pradesh":    (3200.58, 3751.70, 0, 380.63, 7332.91, "nov"),
    "Madhya Pradesh":   (5497.27, 1453.10, 0, 197.77, 7148.13, "nov"),
    "Telangana":        (4360.49, 818.76, 0, 8.75, 5188.00, "nov"),
    "Kerala":           (345.77, 2863.30, 0, 25.07, 3234.14, "nov"),
    "Haryana":          (269.32, 1512.20, 0, 1214.20, 2995.72, "nov"),
    "Chhattisgarh":     (1599.36, 471.10, 0, 391.07, 2461.53, "nov"),
    "Punjab":           (886.77, 702.86, 0, 117.02, 1706.65, "oct"),
    "Odisha":           (727.96, 640.70, 0, 84.67, 1453.33, "nov"),
    "Uttarakhand":      (541.05, 453.00, 0, 32.68, 1026.73, "nov"),
    "Assam":            (220.96, 701.90, 0, 12.64, 935.50, "nov"),
    "Bihar":            (315.74, 276.53, 0, 21.28, 613.55, "nov"),
    "Delhi":            (9.84, 480.90, 0, 1.46, 492.20, "nov"),
    "West Bengal":      (281.23, 161.10, 0, 13.14, 455.47, "nov"),
    "Jharkhand":        (121.00, 98.66, 0, 227.74, 447.40, "nov"),
    "Himachal Pradesh": (284.00, 71.50, 0, 34.58, 390.09, "oct"),
    "Jammu & Kashmir":  (2.49, 242.60, None, None, None, "oct"),
    "Goa":              (8.52, 94.80, None, None, None, "oct"),
    "Chandigarh":       (6.34, 94.70, 0, 0.81, 101.85, "nov"),
    "Puducherry":       (1.03, 93.52, 0, 0.18, 94.73, "nov"),
    "Tripura":          (7.97, 30.60, 0, 23.64, 62.21, "nov"),
    "Mizoram":          (22.00, 7.30, 0, 7.12, 36.42, "nov"),
    "Ladakh":           (6.00, 12.26, 0, 1.35, 19.61, "nov"),
    "Manipur":          (0.60, 11.46, 0, 6.39, 18.45, "oct"),
    "Lakshadweep":      (2.45, 4.70, 0, 2.52, 9.67, "nov"),
    "Arunachal Pradesh": (1.27, 6.68, 0, 9.17, 17.12, "nov"),
    "Sikkim":           (0.52, 5.12, 0, 1.92, 7.56, "oct"),
    "Nagaland":         (None, None, None, None, 5.08, "nov"),
    "Meghalaya":        (None, None, None, None, 4.28, "oct"),
}

YIELD = {
    "Guwahati": 1329, "Kolkata": 1417, "Bhubaneswar": 1436, "Coimbatore": 1463, "Chennai": 1494, "Nagpur": 1504, "Ranchi": 1508,
    "Hyderabad": 1508, "Pune": 1514, "Bengaluru": 1519, "Mumbai": 1525, "Patna": 1531, "Bhopal": 1538, "Indore": 1553, "Dehradun": 1561,
    "Ahmedabad": 1580, "Lucknow": 1581, "Chandigarh": 1610, "Ludhiana": 1612, "Delhi": 1623, "Jaipur": 1640, "Srinagar": 1680,
}
YIELD_INDIA = 1533  # average of the 39 cities in the same table


def mw(v):
    """1234.5 -> '1,235 MW'; small values keep one decimal."""
    return "–" if v is None else f"{v:,.0f} MW" if v >= 100 else f"{v:,.1f} MW"


def state_total(name):
    """(text, note) for a state's installed solar, with the date it applies to."""
    g, r, h, o, t, asof = SOLAR_MW[name]
    date = "30 November 2026" if asof == "nov" else "31 October 2026"
    return (mw(t), date) if t is not None else (mw((g or 0) + (r or 0)), date + ", ground-mounted and rooftop only")


def state_table(names):
    """An article "table" block: solar by state, largest first. Rows as on 31 October carry an asterisk."""
    rows = [[n + ("*" if SOLAR_MW[n][5] == "oct" else ""), mw(SOLAR_MW[n][0]), mw(SOLAR_MW[n][1]), "<strong>" + mw(SOLAR_MW[n][4]) + "</strong>"] for n in names]
    return ("table", "Solar capacity by state, cumulative as on 30 November 2026 (MNRE); * as on 31 October 2026. Totals include hybrid and off-grid solar",
            ["State", "Ground-mounted", "Grid-connected rooftop", "Total solar"], rows)


# ---- the planning figures, the same as in assets/js/components.js
# COST_PER_KW is the company's own planning price: Rs 30 per watt before GST, set by the owner on 23 December 2026. It only works out lump
# sums: in the calculator, in the worked examples and in the enquiry emails to the company. The rate itself is never shown, and visitors who
# send an enquiry see no cost at all (build.py, check_no_rate). To change it, change it here and in components.js, build, and read the
# conclusions ("take") under the examples again.
MODEL = dict(ENERGY_SHARE=0.9, COVERAGE=0.9, PR=0.8, DEGRADATION=0.007, OM_RATE=0.01, MIN_KWP=1, YEARS=25, COST_PER_KW=30000)
COST_PER_KW = MODEL["COST_PER_KW"]


def inr(v):
    """Rs 1.86 crore, Rs 32.7 lakh, Rs 3 lakh, Rs 8,500: three figures."""
    if v < 1e5:
        return f"Rs {v:,.0f}"
    x, unit = (v / 1e7, "crore") if v >= 1e7 else (v / 1e5, "lakh")
    return f"Rs {float(format(x, '.3g')):g} {unit}"


def estimate(bill, tariff=8, sun=4.3):
    """The calculator's sums for one monthly bill, line for line as in SolarModel.estimate() in assets/js/components.js."""
    units = bill * MODEL["ENERGY_SHARE"] / tariff * 12
    size = max(MODEL["MIN_KWP"], round(units * MODEL["COVERAGE"] / (sun * 365 * MODEL["PR"]), 1))
    gen = size * sun * 365 * MODEL["PR"]
    return dict(size=size, gen=gen, monthly=min(gen, units) * tariff / 12)


# ---- how big a plant fits a site: used by the industry pages, the state pages and, line for line, by assets/js/questionnaire.js
# Two answers, because the rules now differ (MNRE memorandum of 16 December 2026):
#   nm   net-metered: sized to 90% of the yearly units, but never above the roof or land, the sanctioned load or the state cap
#   btm  behind the meter, no export: sized so that midday output (about 80% of kWp) does not exceed the average daytime load,
#        and only the output of working days is counted
M2_PER_KWP = dict(sheet=6, rcc=10, ground=18, carport=6)   # planning figures: metal-sheet roof, flat RCC roof, land (about 4.5 acres per MW), carport
DAY_SHARE = dict(day=0.85, two=0.55, all=0.34, evening=0.25)  # share of a working day's units used in the eight main solar hours
NOON = 0.8
SOLAR_HOURS = 8


def _payback(net_cost, gen1, used_share, units_year, tariff, om):
    cum = -net_cost
    for y in range(1, MODEL["YEARS"] + 1):
        save = min(gen1 * (1 - MODEL["DEGRADATION"]) ** (y - 1) * used_share, units_year) * tariff - om
        before = cum
        cum += save
        if cum >= 0:
            return y - 1 + (-before / save if save > 0 else 0)
    return None


def fit(units_month, tariff, pattern="day", days=26, area_m2=None, surface="sheet", load_kw=None, cap_kw=None, sun=4.3):
    """units_month: units bought a month; days: working days a month; area_m2: usable shade-free area; load_kw: sanctioned load."""
    y = sun * 365 * MODEL["PR"]
    units_year = units_month * 12
    day_load = units_month / days * DAY_SHARE[pattern] / SOLAR_HOURS
    by_area = area_m2 / M2_PER_KWP[surface] if area_m2 else None
    out = {}
    for mode, limits in (("nm", [("units", units_year * MODEL["COVERAGE"] / y), ("area", by_area), ("load", load_kw), ("cap", cap_kw)]),
                         ("btm", [("daytime", day_load / NOON), ("area", by_area)])):
        limit, size = min(((k, v) for k, v in limits if v), key=lambda t: t[1])
        size = int(size)
        gen1 = size * y
        used_share = 1.0 if mode == "nm" else min(1.0, days * 12 / 365)
        used = min(gen1 * used_share, units_year)
        cost = size * COST_PER_KW
        om = cost * MODEL["OM_RATE"]
        out[mode] = dict(limit=limit, size=size, gen=gen1, used=used, share=used / units_year, saving=used * tariff,
                         cost=cost, om=om, payback=_payback(cost, gen1, used_share, units_year, tariff, om), limits={k: v for k, v in limits if v})
    out["day_load"] = day_load
    out["yield"] = y
    return out
