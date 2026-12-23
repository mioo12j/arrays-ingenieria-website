/* Solar questionnaire (/solar-questionnaire/).
   Six short steps, then a result worked out here in the browser: two plant sizes, what limits them, what is ready, the rules
   that apply and the papers to collect. Nothing is sent unless the visitor fills in the form under the result and presses Send.
   Every planning figure, state limit and sector rule comes from the JSON block in the page (tools/questionnaire.py writes it).
   The sums are fit() in tools/solar_data.py, line for line. Without JavaScript every question shows and the form posts normally. */
(function () {
  "use strict";
  const form = document.getElementById("qzForm");
  const dataEl = document.getElementById("qzData");
  if (!form || !dataEl) return;
  const D = JSON.parse(dataEl.textContent);
  const $ = (s, el) => (el || form).querySelector(s);
  const $$ = (s, el) => [...(el || form).querySelectorAll(s)];
  const steps = $$(".q-step");
  const result = document.getElementById("qzResult");
  const send = document.getElementById("qzSend");
  const done = document.getElementById("qzDone");
  const status = document.getElementById("qzStatus");
  const slot = (name) => $('[data-r="' + name + '"]');
  let current = 0;
  let report = null; // the last result, for copying and sending
  let sending = false;

  /* ---- sums: keep in step with fit() in tools/solar_data.py ---- */
  function payback(cost, gen1, usedShare, unitsYear, tariff, om) {
    let cum = -cost;
    for (let y = 1; y <= D.model.YEARS; y++) {
      const save = Math.min(gen1 * Math.pow(1 - D.model.DEGRADATION, y - 1) * usedShare, unitsYear) * tariff - om;
      const before = cum;
      cum += save;
      if (cum >= 0) return y - 1 + (save > 0 ? -before / save : 0);
    }
    return null;
  }
  function fit(a) {
    const perKwp = a.sun * 365 * D.model.PR;
    const unitsYear = a.units * 12;
    const dayLoad = (a.units / a.days) * D.share[a.pattern] / D.hours;
    const byArea = a.area ? a.area / D.m2[a.surface] : null;
    const plant = (mode, limits) => {
      const known = limits.filter((l) => l[1]);
      const [limit, raw] = known.reduce((best, l) => (l[1] < best[1] ? l : best), known[0]);
      const size = Math.floor(raw);
      const gen = size * perKwp;
      const usedShare = mode === "nm" ? 1 : Math.min(1, (a.days * 12) / 365);
      const used = Math.min(gen * usedShare, unitsYear);
      const extra = mode === "nm" || a.isPublic ? D.dcr : [0, 0];
      const om = size * a.cost * D.model.OM_RATE;
      return { limit, size, gen, share: used / unitsYear, saving: used * a.tariff, cost: extra.map((x) => size * (a.cost + x)),
               payback: payback(size * a.cost + (size * (extra[0] + extra[1])) / 2, gen, usedShare, unitsYear, a.tariff, om) };
    };
    return {
      nm: plant("nm", [["units", (unitsYear * D.model.COVERAGE) / perKwp], ["area", byArea], ["load", a.loadCap], ["cap", a.cap]]),
      btm: plant("btm", [["daytime", dayLoad / D.noon], ["area", byArea]]),
    };
  }
  /* ---- end of sums ---- */

  /* ---- numbers in words, as on the industry and state pages ---- */
  const num = (n) => Math.round(n).toLocaleString("en-IN");
  const sig = (v) => (v >= 10 ? v.toFixed(0) : v.toFixed(1).replace(/\.0$/, ""));
  function rs(lo, hi) {
    const top = hi || lo;
    if (top < 1e5) return "Rs " + num(Math.round(lo / 1000) * 1000);
    const [div, unit] = top >= 1e7 ? [1e7, " crore"] : [1e5, " lakh"];
    const a = sig(lo / div), z = sig(top / div);
    return "Rs " + (a === z ? z : a + " to " + z) + unit;
  }
  function units(v) {
    if (v >= 1e7) return (v / 1e7).toFixed(1) + " crore units";
    if (v >= 1e5) return (v / 1e5).toFixed(1) + " lakh units";
    return num(v < 1000 ? v : Math.round(v / 1000) * 1000) + " units";
  }
  const years = (v) => (v === null ? "Over 25 years" : "About " + String(Math.round(v * 2) / 2) + " years");
  const power = (kw) => (kw >= 1000 ? (kw / 1000).toFixed(kw % 1000 ? 1 : 0) + " MW" : num(kw) + " kW");
  const LIMIT = { cap: "the state's net-metering cap", load: "the sanctioned load", area: "the space available", daytime: "the daytime load", units: "the units you use" };
  const STOPS = { cap: "The state's limit is what stops it growing.", load: "Your sanctioned load is what stops it growing.",
                  area: "Your space is what stops it growing.", units: "That is as many as it makes sense to cover." };

  /* ---- reading the form ---- */
  const field = (id) => document.getElementById("z-" + id);
  const number = (id) => { const v = parseFloat(field(id).value); return v > 0 ? v : null; };
  const chosen = (name) => { const r = $('input[name="' + name + '"]:checked:not(:disabled)'); return r ? r.dataset.key || "" : null; };
  const ticked = (name) => $$('input[name="' + name + '"]:checked:not(:disabled)').map((c) => c.dataset.key);
  const option = (id) => field(id).selectedOptions[0];
  const sectorKey = () => option("sector").dataset.key || "";
  const developer = () => sectorKey() === "developers-utility-scale"; // they sell power: no bill, no working hours

  function answers() {
    const key = sectorKey();
    const sector = D.sectors[key] || { cost: 48000 };
    const state = field("state").value;
    const st = D.states[state];
    const special = st.sector && st.sector[key];
    const cap = special ? special[0] : st.cap;
    const tariff = number("tariff") || 8;
    const bill = number("bill");
    const load = number("load") && number("load") * option("load-unit").dataset.kw;
    const space = number("area") && number("area") * option("area-unit").dataset.m2;
    return {
      key, sector, sectorName: field("sector").value, state, st, special, cap, tariff, load, area: space,
      owner: chosen("owner") || "private", isPublic: chosen("owner") === "public",
      surface: chosen("surface"), roofAge: chosen("roof_age"), defects: ticked("roof_condition"), land: chosen("land"), property: chosen("property"),
      units: number("units") || (bill ? (bill * D.model.ENERGY_SHARE) / tariff : null),
      pattern: chosen("hours"), days: (+chosen("days_a_week") || 26) * (sector.season || 1), // tea factories shut for part of the year
      cuts: chosen("power_cuts"), onSite: ticked("on_site"),
      goals: ticked("goals"), funding: chosen("funding"), start: chosen("start"), papers: ticked("papers"),
      loadCap: load && st.load ? load * st.load : null, sun: st.sun || D.sun, cost: st.hill ? Math.max(D.hill, sector.cost) : sector.cost,
      dev: developer(),
    };
  }

  /* ---- is the site ready? Each line: fix (first), check (next) or ok ---- */
  function checks(a, r) {
    const out = [];
    const add = (state, title, text, link) => out.push({ state, title, text, link });
    const roof = a.surface === "sheet" || a.surface === "rcc";
    const has = (k) => a.defects.includes(k);

    if (has("asbestos")) add("fix", "Asbestos sheets", "They break underfoot. Plan new sheets before the solar.");
    if (has("leaks")) add("fix", "Leaks", "Repair them first. The panels will cover the roof for 25 years.");
    if (has("weak")) add("fix", "Rust or sagging", "Have an engineer check the sheets and the frame before you order anything.");
    if (has("cracks")) add("fix", "Cracks or exposed steel", "Have a structural engineer look at the slab before you order anything.");
    if (roof) {
      if (a.roofAge === "new") add("ok", "Roof age", "Under ten years old, which is a good base. The design still starts with a structural check.");
      else if (a.roofAge === "mid") add("check", "Roof age", "At 10 to 20 years, ask for a structural check before you order.");
      else if (a.roofAge === "old") add("check", "Roof age", "The plant will run for 25 years. Ask an engineer whether the roof can too.");
      else add("check", "Roof age", "Find out how old it is. A structural check comes before the design.");
    }
    if (a.surface === "carport") add("check", "Car park", "Columns must clear the driving lanes. A survey sets the spans.");
    if (a.surface === "ground") {
      if (a.land === "clear") add("ok", "Land", "It is yours and cleared for this use.");
      else if (a.land === "farm") add("check", "Land", "Ask the revenue office whether solar needs a change of land use. States differ.");
      else if (a.land === "lease") add("check", "Land", "The lease should allow a solar plant and outlast it: 25 years or more.");
      else if (a.land === "open") add("fix", "Land", "Settle the land first. Slope, soil and the distance to the substation all change the price.");
      else add("check", "Land", "Settle who owns the land and what it is cleared for.");
    }
    if (a.surface !== "ground") {
      if (a.property === "own") add("ok", "Right to build", "You own the property, so no one else has to agree.");
      else if (a.property === "long") add("check", "Right to build", "Get the owner's written consent before you apply.");
      else if (a.property === "short") add("fix", "Right to build", "Agree with the owner what happens to the plant when the lease ends. It has to pay back before then.");
    }

    if (a.dev) {
      if (!a.area) add("check", "Space", "Measure the usable area, without drains, roads and shade.");
    } else {
      const big = Math.max(r.nm.size, r.btm.size);
      const need = Math.ceil((big * D.m2[a.surface]) / 10) * 10;
      if (!a.area) add("check", "Space", "Measure it. The larger plant needs about " + num(need) + " square metres.");
      else if (r.nm.limit === "area" || r.btm.limit === "area") add("check", "Space", "It fills up first. Another roof, a car park or open land could take more.");
      else add("ok", "Space", "Enough. The larger plant needs about " + num(need) + " of your " + num(a.area) + " square metres.");

      if (!a.st.load) add("ok", "Sanctioned load", a.state + " sets no ceiling at the sanctioned load.");
      else if (!a.load) add("check", "Sanctioned load", "Look it up on your bill. In most states a net-metered plant cannot be larger.");
      else if (r.nm.limit === "load") add("check", "Sanctioned load", "It holds the net-metered plant at " + num(r.nm.size) + " kWp. A higher load allows more but raises your fixed charges.");
      else add("ok", "Sanctioned load", "High enough for this plant.");

      if (!a.cap) add("check", "State limit", "No clear figure has been published. Get it in writing from your DISCOM before you plan the larger plant.", D.links.nm);
      else if (!a.st.nm) add("check", "State limit", "We used the national rule: 500 kW or your sanctioned load. Ask your DISCOM for the state's own.", D.links.nm);
      else if (r.nm.limit === "cap") add("check", "State limit", "It holds the net-metered plant at " + power(a.cap) + ". To go further, stay behind the meter or buy through open access.", D.links.open);
      else add("ok", "State limit", "The plant is inside the net-metering limit of " + power(a.cap) + ".");

      const share = Math.round(D.share[a.pattern] * 100);
      if (a.pattern === "evening") add("check", "Daytime use", "Most of your units are used after sunset, so a net meter or a battery matters more here.", D.links.battery);
      else add("ok", "Daytime use", "We count about " + share + "% of your units in the main solar hours.");

      if ((a.cuts && a.cuts !== "rare") || a.goals.includes("backup")) {
        if (a.onSite.includes("dg")) add("check", "Power cuts", "Solar stops when the grid does, unless it is linked to your generator. Ask for that link in the design.", D.links.battery);
        else add("check", "Power cuts", "Solar stops when the grid does. Price a battery or a generator link with the plant.", D.links.battery);
      } else if (a.cuts === "rare") add("ok", "Power cuts", "They are rare, so the plant can run almost every sunny hour.");
      if (a.onSite.includes("solar")) add("check", "Solar on site already", "New panels need a fresh approval, and the old plant counts towards your limit.");
      if (a.goals.includes("buyers")) add("check", "Proof for buyers", "Ask for a separate generation meter. Its readings show how much of your power was solar.");

      if (a.funding === "own") add("ok", "Funding", "Buying the plant usually costs least over its life.", D.links.capex);
      else if (a.funding === "loan") add("check", "Funding", "Banks usually ask for two years of accounts, twelve power bills and a quotation that names the makes.");
      else if (a.funding === "subsidy") {
        if (a.key === "housing-societies") add("check", "Funding", "Societies could get Rs 18,000 per kW, but new applications have been paused since 18 December 2026.", D.links.surya);
        else if (a.key === "farms-agriculture") add("check", "Funding", "PM-KUSUM covers farm pumps and feeders. Its current deadlines run out in March 2027.", D.links.kusum);
        else if (a.key === "cold-storage") add("check", "Funding", "The horticulture mission supports some new cold stores. Check the current guidelines.", [a.sector.p, "Solar for cold storage"]);
        else add("check", "Funding", "We know of no central subsidy for a site like this. Ask your state energy agency about local schemes.", D.links.schemes);
      } else if (a.funding === "opex") add("check", "Funding", "In that model a developer owns the plant and sells you its power. We build plants that you own.", D.links.capex);
      else add("check", "Funding", "Compare buying with paying per unit before you ask for prices.", D.links.capex);

      if (a.start === "soon") add("check", "Start date", "Net-metering approval often takes several weeks. Apply before you order.");
      else if (a.start === "late") add("check", "Start date", "A draft rule would ask for storage with larger rooftop plants from April 2027. Check it again before you sign.", D.links.nm);
    }
    const n = a.papers.length, all = papers(a).length;
    if (n === all) add("ok", "Papers", "You have them all.");
    else add("check", "Papers", (n ? "You have " + n + " of " + all + "." : "None ticked yet.") + " The list is below.");
    const order = { fix: 0, check: 1, ok: 2 };
    return out.sort((x, y) => order[x.state] - order[y.state]);
  }

  /* ---- the rules that apply: [title, text, link] ---- */
  function rules(a) {
    const out = [];
    const page = a.st.p ? [a.st.p, "Rules in " + a.state] : D.links.nm;
    if (!a.dev) {
      out.push(["Net metering in " + a.state, a.special ? a.special[1] : a.st.nm || "We have no state figure we can vouch for. The national rule is 500 kW or the sanctioned load, whichever is lower.", page]);
      out.push(["Modules and cells", a.isPublic
        ? "A government or PSU plant finished after 31 December 2026 needs listed modules with listed cells, even behind the meter."
        : "With a net meter, a plant finished after 31 December 2026 needs listed modules with listed cells. A private plant that exports nothing does not.", D.links.cells]);
    } else {
      out.push(["Modules and cells", "Net-metered and open-access plants finished after 31 December 2026 need listed modules with listed cells.", D.links.cells]);
    }
    const own = (a.sector.rules || []).filter((r) => !r[2] || r[2] === a.state);
    own.sort((x, y) => (y[2] ? 1 : 0) - (x[2] ? 1 : 0));
    own.slice(0, 3).forEach((r, i) => out.push([r[0], r[1], i ? null : [a.sector.p, "Solar for " + a.sector.n]]));
    if (!a.dev && a.owner === "private") out.push(["Tax", "A company that owns its plant can claim depreciation of 40% a year on the written-down value.", D.links.tax]);
    if (a.owner === "trust" && !own.slice(0, 3).some((r) => /depreciation/.test(r[1]))) out.push(["Tax", "A body with exempt income gains nothing from depreciation. Judge the plant on the bill alone.", D.links.tax]);
    if (a.surface === "ground" && a.st.border) out.push(["Land near a border", "No new solar project is allowed within 1 km of the international border. Up to 50 km it needs Home Ministry clearance.", a.st.p ? page : null]);
    if (a.goals.includes("carbon") && !own.slice(0, 3).some((r) => /carbon|renewable/i.test(r[0]))) out.push(["Renewable and carbon rules", "Users of captive or open-access power must meet a 35.95% renewable share for 2026-27. Your own solar counts.", D.links.carbon]);
    return out;
  }

  function takeaway(a, r) {
    const nm = r.nm, btm = r.btm, out = [];
    if (nm.size > btm.size) {
      out.push((a.state === "Tamil Nadu" ? "Net feed-in" : "A net meter") + " lets you build " + num(nm.size) + " kWp instead of " + (btm.size ? num(btm.size) : "under 1") + " kWp. It covers " + Math.round(nm.share * 100) + "% of your units instead of " + Math.round(btm.share * 100) + "%.");
      out.push(STOPS[nm.limit]);
      if (!a.cap) out.push("Settle the state's limit first, because it decides whether the larger plant is allowed.");
    } else if (nm.size < btm.size) {
      out.push("Behind the meter you could build " + num(btm.size) + " kWp, more than the " + num(nm.size) + " kWp that fits with a net meter. It covers " + Math.round(btm.share * 100) + "% of your units instead of " + Math.round(nm.share * 100) + "%.");
      out.push("Such a plant must never export, so ask your DISCOM for its procedure.");
    } else {
      out.push("Both plants come out the same size, so a net meter adds " + (a.days >= 30 ? "little here." : "only credit for the days you are closed."));
      const half = (p) => (p.payback === null ? Infinity : Math.round(p.payback * 2)); // half years, as the cards show them
      out.push("The plant behind the meter " + (half(btm) < half(nm) ? "pays back sooner and " : "") + "needs no export approval.");
    }
    if (a.state === "Meghalaya" && nm.size > 10) out.push("Meghalaya also asks for a battery with the larger plant. Its cost is not in these sums.");
    if (a.state === "Tamil Nadu") out.push("Tamil Nadu's network charge is not in these sums.");
    return out.join(" ");
  }

  const papers = (a) => D.papers[a.dev ? "developers" : "users"];

  function basis(a) {
    const place = { sheet: "Metal-sheet roof", rcc: "Concrete roof", ground: "Open land", carport: "Car park" }[a.surface];
    const out = [(a.key === "other" ? "" : a.sectorName + ", ") + a.state, place + (a.area ? ", " + num(number("area")) + " " + field("area-unit").value : ", space not given")];
    if (!a.dev) out.push(num(a.units) + " units a month at Rs " + (a.tariff % 1 ? a.tariff.toFixed(2) : a.tariff), a.load ? num(a.load) + " kW load" : "load not given");
    return out.join(" · ");
  }

  function work(a) {
    if (a.dev) {
      const kwp = a.area ? Math.floor(a.area / D.m2[a.surface]) : 0;
      const title = kwp ? "Room for about " + (kwp >= 1000 ? (kwp / 1000).toFixed(1) + " MWp" : num(kwp) + " kWp") : "Start with these checks";
      return { a, title, plants: null, checks: checks(a), rules: rules(a) };
    }
    const r = fit(a);
    const lo = Math.min(r.nm.size, r.btm.size), hi = Math.max(r.nm.size, r.btm.size);
    const title = !hi ? "Very little daytime use to cover" : "Your site could take " + (lo && lo !== hi ? num(lo) + " to " + num(hi) : num(hi)) + " kWp";
    return { a, title, plants: r, take: takeaway(a, r), checks: checks(a, r), rules: rules(a),
             how: D.how[a.isPublic ? "public" : "private"].replace("{SUN}", a.st.how || "We used " + a.sun + " sun hours a day at 80% performance, about " + num(a.sun * 365 * D.model.PR) + " units per kWp a year.")
               .replace("{COST}", num(a.cost)) + (option("load-unit").dataset.kw !== "1" && a.load ? " We took 1 kVA as 0.9 kW." : "") +
               (number("units") ? "" : " We took " + Math.round(D.model.ENERGY_SHARE * 100) + "% of the bill as units.") };
  }

  function links(a) {
    const out = [];
    const add = (l) => { if (l && !out.some((x) => x[0] === l[0])) out.push(l); };
    if (a.sector.p) add([a.sector.p, "Solar for " + a.sector.n]);
    if (a.st.p) add([a.st.p, a.st.p.includes("north-east") ? "Solar in the North-East" : "Solar in " + (a.state === "Delhi" ? "Delhi NCR" : a.state)]);
    if (a.key === "tea-estates") add(D.links.tea);
    if (a.key === "housing-societies") add(D.links.surya);
    if (a.key === "farms-agriculture") add(D.links.kusum);
    if (!a.dev) add(D.links.nm);
    add(D.links.cells);
    if (a.goals.includes("carbon")) add(D.links.carbon);
    if (a.surface === "ground" || a.dev) add(D.links.ground);
    if (a.funding !== "own" && !a.dev) add(D.links.capex);
    add(D.links.epc);
    return out.slice(0, 6);
  }

  /* ---- writing the result: text only, never HTML from the visitor ---- */
  const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text !== undefined) n.textContent = text; return n; };
  const anchor = (l) => { const n = el("a", "", l[1]); n.href = l[0]; return n; };
  const WORD = { fix: "Fix first", check: "Check", ok: "Ready" };
  const ICON = { fix: "M12 7v6M12 17h.01", check: "M5 12h13M13 7l5 5-5 5", ok: "M20 6L9 17l-5-5" };
  function icon(state) {
    const s = el("span", "qz-ic qz-" + state);
    s.setAttribute("aria-hidden", "true");
    s.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="' + ICON[state] + '"/></svg>';
    return s;
  }
  const PLANTS = [["nm", "With a Net Meter", "Surplus goes to the grid and earns credit"], ["btm", "Behind the Meter", "No export: every unit is used on site"]];
  function plantCard(p, title, sub, dayUnits) {
    const c = document.getElementById("qzCard").content.firstElementChild.cloneNode(true);
    const share = Math.round(p.share * 100);
    $("h3", c).textContent = title;
    $(".ex-sub", c).textContent = sub;
    $(".ex-size", c).firstChild.nodeValue = (p.size ? num(p.size) : "Under 1") + " ";
    $(".ex-limit", c).textContent = "Limited by " + LIMIT[p.limit];
    $(".ex-share b", c).textContent = share + "%";
    $(".ex-meter span", c).style.width = Math.max(share, 1) + "%";
    const none = "–";
    [units(p.gen), rs(p.cost[0], p.cost[1]), rs(p.saving), years(p.payback)].forEach((t, i) => { $$(".spec b", c)[i].textContent = p.size ? t : none; });
    return c;
  }

  function draw(rep) {
    const a = rep.a;
    document.getElementById("qzTitle").textContent = rep.title;
    slot("basis").textContent = basis(a);
    const count = (s) => rep.checks.filter((c) => c.state === s).length;
    slot("count").replaceChildren(...["fix", "check", "ok"].filter(count).map((s) => el("li", "qz-" + s, count(s) + " " + { fix: "to fix first", check: "to check", ok: "ready" }[s])));
    slot("plants").hidden = !rep.plants;
    if (rep.plants) {
      slot("cards").replaceChildren(...PLANTS.map(([k, t, s]) => plantCard(rep.plants[k], k === "nm" && a.state === "Tamil Nadu" ? "With Net Feed-In" : t, k === "nm" && a.state === "Tamil Nadu" ? "Exports are paid at a fixed rate" : s)));
      slot("take").textContent = rep.take;
      slot("how").textContent = rep.how;
    }
    slot("checks").replaceChildren(...rep.checks.map((c) => {
      const li = el("li"), box = el("div"), head = el("p", "qz-line");
      head.append(el("b", "", c.title), el("span", "qz-tag qz-" + c.state, WORD[c.state]));
      const text = el("p", "", c.text + (c.link ? " " : ""));
      if (c.link) text.append(anchor(c.link));
      box.append(head, text);
      li.append(icon(c.state), box);
      return li;
    }));
    slot("rules").replaceChildren(...rep.rules.map(([t, x, l]) => {
      const row = el("div"), dd = el("dd", "", x + (l ? " " : ""));
      if (l) dd.append(anchor(l));
      row.append(el("dt", "", t), dd);
      return row;
    }));
    slot("papers").replaceChildren(...papers(a).map(([k, name]) => {
      const have = a.papers.includes(k), li = el("li", have ? "is-have" : "");
      li.append(icon(have ? "ok" : "check"), el("span", "", name), el("small", "", have ? "In hand" : "To collect"));
      return li;
    }));
    slot("links").replaceChildren(...links(a).map((l) => { const li = el("li"); li.append(anchor(l)); return li; }));
  }

  /* the same result as plain text, for the Copy button and the email */
  function asText(rep) {
    const a = rep.a, out = ["Solar questionnaire, Arrays Ingenieria", rep.title, basis(a), ""];
    if (rep.plants) {
      PLANTS.forEach(([k, t]) => { const p = rep.plants[k]; out.push(t + ": " + (p.size ? num(p.size) : "under 1") + " kWp, limited by " + LIMIT[p.limit] + ". " + units(p.gen) + " a year, " + rs(p.cost[0], p.cost[1]) + " before GST, saving " + rs(p.saving) + " in year one, payback " + years(p.payback).toLowerCase() + "."); });
      out.push("", rep.take, "");
    }
    rep.checks.forEach((c) => out.push(WORD[c.state].toUpperCase() + " " + c.title + ": " + c.text));
    out.push("", "RULES");
    rep.rules.forEach(([t, x]) => out.push(t + ": " + x));
    const missing = papers(a).filter(([k]) => !a.papers.includes(k)).map((p) => p[1]);
    if (missing.length) out.push("", "PAPERS TO COLLECT", ...missing);
    out.push("", "For planning only. " + location.origin + location.pathname);
    return out.join("\n");
  }

  /* ---- steps ---- */
  form.classList.add("is-stepped", "is-live");
  const active = () => steps.filter((s) => !(s.hasAttribute("data-users-only") && developer()));

  /* questions that depend on an earlier answer; a hidden question is switched off, so it is never sent */
  function branch() {
    $$("[data-when]").forEach((box) => {
      const [name, keys] = box.dataset.when.split("=");
      const on = keys.split(",").includes(chosen(name) || "");
      box.hidden = !on;
      $$("input, select", box).forEach((i) => { i.disabled = !on; });
    });
    $$("[data-users-only], [data-developers-only]").forEach((box) => {
      const on = box.hasAttribute("data-developers-only") === developer();
      if (!steps.includes(box)) box.hidden = !on;
      $$("input, select", box).forEach((i) => { i.disabled = !on; });
    });
  }

  function show(i, move = true) {
    branch();
    current = i;
    steps.forEach((s, n) => { s.hidden = n !== i; });
    result.hidden = send.hidden = true;
    $(".q-top").hidden = false;
    setDone(false);
    const list = active(), pos = list.indexOf(steps[i]);
    $(".q-bar__fill").style.width = Math.round((pos / list.length) * 100) + "%";
    $(".q-steptxt").textContent = "Step " + (pos + 1) + " of " + list.length;
    if (!move) return;
    const legend = $("legend", steps[i]);
    legend.tabIndex = -1;
    legend.focus({ preventScroll: true });
    scrollTo(form);
  }
  function scrollTo(node) {
    const top = node.getBoundingClientRect().top + window.scrollY - 90;
    if (Math.abs(window.scrollY - top) > 40) window.scrollTo({ top, behavior: "smooth" });
  }
  function setDone(on) {
    document.getElementById("qzGrid").classList.toggle("is-done", on);
    document.body.classList.toggle("has-result", on);
  }
  const move = (dir) => { const list = active(); return list[list.indexOf(steps[current]) + dir]; };

  /* what a step still needs. Radios are checked here, not with "required" in the page, because some questions do not apply to everyone */
  function missing(step) {
    const need = (name, text) => { const r = $('input[name="' + name + '"]', step); if (!r) return; r.setCustomValidity(chosen(name) === null ? text : ""); };
    need("surface", "Please choose where the panels would go.");
    need("hours", "Please choose when the power is used.");
    need("days_a_week", "Please choose the days you work.");
    const u = field("units");
    if (step.contains(u)) u.setCustomValidity(number("units") || number("bill") ? "" : "Please give the units or the monthly bill.");
    return $$("input, select, textarea", step).find((i) => !i.disabled && !i.closest("[hidden]") && !i.checkValidity());
  }
  function next() {
    const bad = missing(steps[current]);
    if (bad) { bad.reportValidity(); bad.focus(); return; }
    const to = move(1);
    if (to) show(steps.indexOf(to)); else finish();
  }
  function finish() {
    report = work(answers());
    draw(report);
    steps.forEach((s) => { s.hidden = true; });
    $(".q-top").hidden = true;
    done.hidden = true;
    result.hidden = send.hidden = false;
    setDone(true);
    document.getElementById("qzTitle").focus({ preventScroll: true });
    scrollTo(form);
  }

  /* the working hours that are usual in a sector are filled in, until the visitor chooses their own */
  let ownHours = false;
  let ownOwner = false;
  function usual() {
    const s = D.sectors[sectorKey()] || {};
    if (!ownOwner) {
      const k = s.own || "private";
      $$('input[name="owner"]').forEach((r) => { r.checked = r.dataset.key === k; });
    }
    if (ownHours) return;
    $$('input[name="hours"]').forEach((r) => { r.checked = r.dataset.key === s.pat; });
    $$('input[name="days_a_week"]').forEach((r) => { r.checked = !!s.days && r.dataset.key === (s.days <= 22 ? "22" : s.days <= 27 ? "26" : "30"); });
    const hint = $("[data-usual]");
    hint.hidden = !s.pat;
    hint.textContent = "We have filled in what is usual for this kind of site. Change it if yours is different.";
  }
  field("sector").addEventListener("change", usual);
  $$('input[name="hours"], input[name="days_a_week"]').forEach((r) => r.addEventListener("change", () => { ownHours = true; }));
  $$('input[name="owner"]').forEach((r) => r.addEventListener("change", () => { ownOwner = true; }));

  form.addEventListener("change", branch);
  form.addEventListener("click", (e) => {
    if (e.target.closest("[data-next]")) next();
    if (e.target.closest("[data-back]")) show(steps.indexOf(move(-1)));
    if (e.target.closest("[data-edit]")) show(0);
    if (e.target.closest("[data-restart]")) {
      form.reset();
      ownHours = ownOwner = false;
      usual();
      show(0);
    }
    if (e.target.closest("[data-print]")) { $("details", result).open = true; window.print(); }
    const copy = e.target.closest("[data-copy]");
    if (copy) copyText(asText(report)).then((ok) => {
      copy.textContent = ok ? "Copied" : "Copy failed";
      setTimeout(() => { copy.textContent = "Copy as Text"; }, 2000);
    });
  });
  form.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && result.hidden && !/TEXTAREA|BUTTON/.test(e.target.tagName)) { e.preventDefault(); next(); }
  });
  async function copyText(text) {
    try { await navigator.clipboard.writeText(text); return true; } catch (err) { /* older browsers, or no permission */ }
    const t = el("textarea");
    t.value = text;
    t.style.position = "fixed";
    document.body.append(t);
    t.select();
    let ok = false;
    try { ok = document.execCommand("copy"); } catch (err) { ok = false; }
    t.remove();
    return ok;
  }

  /* links from the industry and state pages: ?sector=steel-plants, ?state=west-bengal */
  (function prefill() {
    const q = new URLSearchParams(location.search);
    const slug = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
    const sector = [...field("sector").options].find((o) => o.dataset.key && o.dataset.key === q.get("sector"));
    if (sector) sector.selected = true;
    const want = q.get("state") === "delhi-ncr" ? "delhi" : q.get("state");
    const state = want && [...field("state").options].find((o) => o.value && slug(o.value) === want);
    if (state) state.selected = true;
    const from = ["utm_source", "utm_medium", "utm_campaign"].map((k) => q.get(k) && k.slice(4) + "=" + q.get(k)).filter(Boolean);
    if (document.referrer) from.push(document.referrer.startsWith(location.origin) ? "from page=" + new URL(document.referrer).pathname : "referrer=" + document.referrer);
    $('input[name="source"]').value = from.join("; ") || "direct";
    usual();
  })();

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (sending || !report || $('[name="_honey"]').value) return;
    const bad = $$("input, textarea", send).find((i) => !i.checkValidity());
    if (bad) { bad.reportValidity(); bad.focus(); return; }
    $('input[name="result"]').value = asText(report);
    const who = field("company").value.trim() || field("name").value.trim();
    $('input[name="_subject"]').value = "Solar questionnaire: " + who + ", " + report.a.sectorName + ", " + report.a.state;
    const btn = $('button[type="submit"]');
    const label = btn.innerHTML;
    sending = true;
    btn.disabled = true;
    btn.classList.add("is-loading");
    btn.textContent = "Sending…";
    status.className = "form-status";
    try {
      const res = await fetch(form.dataset.endpoint, { method: "POST", body: new FormData(form), headers: { Accept: "application/json" } });
      const out = await formAccepted(res); // main.js: a form service can answer 200 and still refuse the message
      if (!out.ok) throw new Error(out.message || "send failed");
      $("[data-done-name]", done).textContent = ", " + field("name").value.trim().split(" ")[0];
      send.hidden = true;
      done.hidden = false;
      $("h2", done).focus({ preventScroll: true });
      done.scrollIntoView({ behavior: "smooth", block: "center" });
    } catch (err) {
      status.className = "form-status err";
      status.textContent = "Your answers were not sent. They are still here: please try again, or copy the result and email it to arraysingenieria@gmail.com.";
    } finally {
      sending = false;
      btn.disabled = false;
      btn.classList.remove("is-loading");
      btn.innerHTML = label;
    }
  });

  show(0, false);
})();
