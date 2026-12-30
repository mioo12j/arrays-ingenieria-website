/* ===========================================================
   INGENIERIA, Solar Savings Calculator + rich 2-page PDF
   =========================================================== */
(function () {
  "use strict";
  const $ = id => document.getElementById(id);
  if (!$("calcBtn")) return;

  // On-page (HTML) money formatting keeps the ₹ glyph
  const inr = n => "₹" + Math.round(n).toLocaleString("en-IN");
  const inrShort = n => {
    if (n >= 1e7) return "₹" + (n / 1e7).toFixed(2) + " Cr";
    if (n >= 1e5) return "₹" + (n / 1e5).toFixed(2) + " L";
    return "₹" + Math.round(n).toLocaleString("en-IN");
  };
  // PDF money formatting uses "Rs" (jsPDF core fonts can't render ₹)
  const rs = n => "Rs " + Math.round(n).toLocaleString("en-IN");
  const rsShort = n => {
    if (n >= 1e7) return "Rs " + (n / 1e7).toFixed(2) + " Cr";
    if (n >= 1e5) return "Rs " + (n / 1e5).toFixed(2) + " L";
    return "Rs " + Math.round(n).toLocaleString("en-IN");
  };

  let last = null;

  // Plain-language error under the button; results stay hidden until the inputs make sense.
  function calcError(msg) {
    let el = $("calcError");
    if (!el) {
      el = document.createElement("p");
      el.id = "calcError";
      el.className = "calc-error";
      el.setAttribute("role", "alert");
      $("calcBtn").insertAdjacentElement("afterend", el);
    }
    el.textContent = msg;
    el.hidden = !msg;
  }

  function compute() {
    const billRaw = $("calcBill").value.trim();
    const tariffRaw = $("calcTariff").value.trim();
    const bill = +billRaw;
    const tariff = tariffRaw === "" ? 8 : +tariffRaw;
    let problem = "";
    if (!billRaw || !isFinite(bill) || bill < 500) problem = "Enter your average monthly electricity bill (at least ₹500).";
    else if (bill > 1e8) problem = "That bill looks too high. Please check the amount.";
    else if (!isFinite(tariff) || tariff < 1 || tariff > 30) problem = "Enter a tariff between ₹1 and ₹30 per unit.";
    if (problem) {
      calcError(problem);
      $("calcResults").hidden = true;
      last = null;
      return false;
    }
    calcError("");
    const sun = +$("calcSun").value || 4.3;
    const typeEl = $("calcType");
    const isRes = typeEl.options[typeEl.selectedIndex].dataset.res === "1";
    const subsidyOn = $("calcSubsidy").checked;

    const r = window.SolarModel.estimate({ bill, tariff, sun });
    const size = r.size;
    const cost = r.cost;
    // The home subsidy for this size. It is shown, never taken off the price: places are limited, and its plants need
    // Indian-made cells, which our price per watt does not allow for.
    const subsidy = subsidyOn && isRes ? Math.min(size, 2) * 30000 + Math.min(Math.max(size - 2, 0), 1) * 18000 : 0;
    const annualGen = r.gen1;
    const annualSave = r.save1;
    const monthlySave = r.monthly;
    const payback = r.payback;
    const save25 = r.net25;
    const flows = r.flows;
    const co2 = r.co2;
    const trees = Math.round((annualGen * 0.82) / 21);

    last = { bill, tariff, sun, isRes, subsidyOn, size, cost, subsidy,
             annualGen, annualSave, monthlySave, payback, save25, flows, co2, trees, capped: r.capped,
             type: typeEl.options[typeEl.selectedIndex].text };

    $("rSize").textContent = size.toFixed(1) + " kWp";
    $("rCost").textContent = inrShort(cost);
    $("rSave").textContent = inr(monthlySave);
    $("rPayback").textContent = payback === null ? "over 25 yrs" : payback.toFixed(1) + " yrs";
    $("rGen").textContent = Math.round(annualGen).toLocaleString("en-IN") + " kWh";
    $("r25").textContent = inrShort(save25);
    $("rCo2").textContent = co2.toFixed(1) + " t";

    const quoteUrl = "/free-solar-quote/#bill=" + Math.round(bill) + "&tariff=" + tariff + (isRes ? "&segment=home" : "") + (subsidy > 0 ? "&scheme=pm-surya-ghar" : "");
    const subEl = $("rSubsidy");
    if (subsidy > 0) {
      subEl.hidden = false;
      subEl.innerHTML = "🏛️ PM Surya Ghar subsidy for this size: <b>" + inr(subsidy) + "</b>, not taken off above.<br>" +
        "The national portal takes new applications from 4 January 2027, for a limited number of places. <a href=\"" + quoteUrl + "\">Leave your details</a> and we will call you.";
    } else if (subsidyOn) {
      subEl.hidden = false; subEl.textContent = "Govt. subsidy (PM Surya Ghar) applies to residential rooftop only.";
    } else { subEl.hidden = true; }

    $("rEco").innerHTML = "🌱 Equivalent to planting <b>" + trees.toLocaleString("en-IN") +
      " trees</b> every year, your clean-energy contribution to the nation.";

    const note = $("rAssume");
    if (note) note.textContent = (r.capped ? "The smallest practical system is 1 kWp; output beyond your own use is not counted as savings. " : "") + window.SolarModel.assumptions;
    $("rPrice").textContent = window.SolarModel.priceNote;
    $("calcResults").hidden = false;
    const q = $("calcQuote");
    if (q) q.href = quoteUrl;
  }

  $("calcBtn").addEventListener("click", compute);
  ["calcBill", "calcTariff", "calcSun", "calcType", "calcSubsidy"].forEach(id =>
    $(id).addEventListener("change", () => { if (!$("calcResults").hidden || $("calcError")) compute(); }));
  ["calcBill", "calcTariff"].forEach(id =>
    $(id).addEventListener("keydown", e => { if (e.key === "Enter") compute(); }));

  /* ---------------- 2-page PDF report ---------------- */
  // the company's logo, as a PNG the PDF library can place; without it the name is written instead
  let logo = null;
  const loadLogo = () => logo ? Promise.resolve() : fetch("/assets/img/logo-pdf.png").then(r => r.ok ? r.blob() : Promise.reject()).then(b => new Promise((ok, no) => {
    const r = new FileReader(); r.onload = () => { logo = r.result; ok(); }; r.onerror = no; r.readAsDataURL(b);
  })).catch(() => {});

  function buildPdf() {
    if (!last && compute() === false) return null;
    if (!(window.jspdf && window.jspdf.jsPDF)) return null;
    const d = last;
    const doc = new window.jspdf.jsPDF({ unit: "pt", format: "a4" });
    const W = doc.internal.pageSize.getWidth(), H = doc.internal.pageSize.getHeight();
    const M = 42, CW = W - 2 * M;
    const dateStr = new Date().toLocaleDateString("en-IN", { day: "2-digit", month: "long", year: "numeric" });

    const C = { green: [15, 122, 87], gold: [201, 130, 8], ink: [18, 33, 26],
                mut: [120, 135, 126], line: [226, 236, 231], soft: [248, 251, 249], mint: [232, 247, 240], white: [255, 255, 255] };
    const f = c => doc.setFillColor(c[0], c[1], c[2]);
    const t = c => doc.setTextColor(c[0], c[1], c[2]);
    const dc = c => doc.setDrawColor(c[0], c[1], c[2]);
    const font = (s, w) => { doc.setFont("helvetica", w || "normal"); doc.setFontSize(s); };

    function header() {
      const lw = 214, lh = lw * 142 / 1365;
      if (logo) doc.addImage(logo, "PNG", M, 28, lw, lh, "logo", "FAST");
      else { t(C.ink); font(21, "bold"); doc.text("INGENIERIA", M, 46); }
      font(9); t(C.mut); doc.text("Arrays Ingenieria Pvt. Ltd.  |  Developing Green Energy for the Nation", M, 68);
      font(9, "bold"); t(C.green); doc.text("SOLAR SAVINGS ESTIMATE", W - M, 42, { align: "right" });
      font(8.5); t(C.mut); doc.text(dateStr, W - M, 57, { align: "right" });
      f(C.green); doc.rect(0, 84, W, 3, "F");
      f([251, 191, 36]); doc.rect(0, 87, W, 2, "F");
    }
    function footer(pg) {
      dc(C.line); doc.line(M, H - 40, W - M, H - 40);
      font(8); t(C.mut);
      doc.text("arraysingenieria@gmail.com", M, H - 26);
      doc.text("Ingenieria: Solar Savings Estimate", W / 2, H - 26, { align: "center" });
      doc.text("Page " + pg + " of 2", W - M, H - 26, { align: "right" });
    }

    /* ======== PAGE 1 ======== */
    header();
    let y = 118;
    font(18, "bold"); t(C.ink); doc.text("Your Solar Savings Estimate", M, y);
    font(10); t(C.mut);
    doc.text("A " + d.size.toFixed(1) + " kWp system tailored to your " + d.type.toLowerCase() + ", here's what it delivers.", M, y + 17);
    y += 42;

    // two panels
    const gap = 14, halfW = (CW - gap) / 2, pH = 134;
    f(C.soft); dc(C.line); doc.roundedRect(M, y, halfW, pH, 9, 9, "FD");
    font(10, "bold"); t(C.green); doc.text("YOUR INPUTS", M + 16, y + 24);
    const inputs = [
      ["Monthly bill", rs(d.bill)], ["Electricity tariff", "Rs " + d.tariff + " / unit"],
      ["Regional sunlight", d.sun + " kWh/kWp/day"], ["Property type", d.type],
      ["Govt. subsidy", d.subsidy > 0 ? "Shown, not deducted" : (d.subsidyOn ? "Not applicable" : "Not included")]
    ];
    let iy = y + 46;
    inputs.forEach(r => {
      font(9.5); t(C.mut); doc.text(r[0], M + 16, iy);
      font(9.5, "bold"); t(C.ink); doc.text(String(r[1]), M + halfW - 16, iy, { align: "right" });
      iy += 17.5;
    });

    const rx = M + halfW + gap;
    f(C.green); doc.roundedRect(rx, y, halfW, pH, 9, 9, "F");
    font(9.5); t([214, 240, 228]); doc.text("RECOMMENDED SYSTEM", rx + 16, y + 26);
    font(30, "bold"); t(C.white); doc.text(d.size.toFixed(1) + " kWp", rx + 16, y + 60);
    font(9); t([214, 240, 228]); doc.text("Estimated investment, before GST", rx + 16, y + 84);
    font(16, "bold"); t(C.white); doc.text(rsShort(d.cost), rx + 16, y + 103);
    font(9); t([214, 240, 228]); doc.text("Saves about " + rs(d.monthlySave) + " every month", rx + 16, y + 122);
    y += pH + 22;

    // 3 metric cards
    const mc = [["PAYBACK PERIOD", (d.payback === null ? "over 25 years" : d.payback.toFixed(1) + " years"), C.green],
                ["25-YEAR NET SAVINGS", rsShort(d.save25), C.gold],
                ["ANNUAL GENERATION", Math.round(d.annualGen).toLocaleString("en-IN") + " kWh", C.ink]];
    const mcw = (CW - 2 * 12) / 3, mch = 66;
    mc.forEach((c, i) => {
      const x = M + (mcw + 12) * i;
      f([249, 252, 251]); dc(C.line); doc.roundedRect(x, y, mcw, mch, 8, 8, "FD");
      font(8); t(C.mut); doc.text(c[0], x + 13, y + 23);
      font(16, "bold"); t(c[2]); doc.text(String(c[1]), x + 13, y + 47);
    });
    y += mch + 26;

    // breakdown table
    font(12, "bold"); t(C.ink); doc.text("Detailed Breakdown", M, y); y += 12;
    const rows = [["System size", d.size.toFixed(1) + " kWp", 0], ["Estimated investment, before GST", "About " + rsShort(d.cost), 0]];
    if (d.subsidy > 0) rows.push(["PM Surya Ghar subsidy (not deducted above)", rs(d.subsidy), 0]);
    rows.push(["Annual generation", Math.round(d.annualGen).toLocaleString("en-IN") + " kWh", 0],
              ["Monthly savings", rs(d.monthlySave), 0], ["Annual savings", rs(d.annualSave), 0],
              ["Payback period", (d.payback === null ? "over 25 years" : d.payback.toFixed(1) + " years"), 0],
              ["Net savings over 25 years", rs(d.save25), 1],
              ["CO2 offset per year", d.co2.toFixed(1) + " t  (~ " + d.trees.toLocaleString("en-IN") + " trees)", 0]);
    rows.forEach((r, i) => {
      if (i % 2 === 0) { f([249, 252, 251]); doc.rect(M, y, CW, 21, "F"); }
      font(10.5); t(C.ink); doc.text(r[0], M + 12, y + 14);
      font(10.5, "bold"); t(r[2] ? C.green : C.ink); doc.text(String(r[1]), W - M - 12, y + 14, { align: "right" });
      y += 21;
    });
    footer(1);

    /* ======== PAGE 2 ======== */
    doc.addPage(); header();
    y = 118;
    font(12, "bold"); t(C.ink); doc.text("Cumulative Net Savings Over 25 Years", M, y);
    font(9); t(C.mut); doc.text("Cumulative savings after O&M, minus the investment, with 0.7% yearly module degradation and a flat tariff.", M, y + 15);
    y += 34;

    const yrs = [5, 10, 15, 20, 25];
    const vals = yrs.map(yr => d.flows[yr - 1].cumulative);
    const maxV = Math.max.apply(null, vals.map(v => Math.max(v, 0)).concat([1]));
    const labelW = 58, valW = 92, x0 = M + labelW, availW = CW - labelW - valW, rowH = 27;
    yrs.forEach((yr, i) => {
      const cy = y + rowH * i, v = vals[i];
      font(10); t(C.ink); doc.text("Year " + yr, M, cy + 14);
      f([238, 244, 241]); doc.roundedRect(x0, cy + 4, availW, 15, 7, 7, "F");
      const bw = Math.max(8, (Math.max(v, 0) / maxV) * availW);
      f(v >= 0 ? C.green : C.gold); doc.roundedRect(x0, cy + 4, bw, 15, 7, 7, "F");
      font(10, "bold"); t(v >= 0 ? C.green : C.gold);
      doc.text(rsShort(v), x0 + availW + valW - 4, cy + 15, { align: "right" });
    });
    y += rowH * yrs.length + 16;

    // environmental impact panel
    f(C.mint); dc([182, 224, 203]); doc.roundedRect(M, y, CW, 72, 9, 9, "FD");
    f(C.green); doc.circle(M + 30, y + 36, 13, "F");
    t(C.white); font(13, "bold"); doc.text("CO", M + 22, y + 40);
    font(8); doc.text("2", M + 35, y + 43);
    font(11.5, "bold"); t(C.green); doc.text("Environmental Impact", M + 58, y + 28);
    font(10); t(C.ink);
    doc.text("Offsets " + d.co2.toFixed(1) + " tonnes of CO2 every year, equal to planting about", M + 58, y + 46);
    font(10, "bold"); t(C.green); doc.text(d.trees.toLocaleString("en-IN") + " trees annually.", M + 58, y + 61);
    y += 72 + 24;

    // what we deliver
    font(12, "bold"); t(C.ink); doc.text("What Ingenieria Delivers", M, y); y += 20;
    ["Site survey, shadow analysis & detailed engineering",
     "Tier-1 modules, inverters & robust mounting structures",
     "Civil, piling & electrical works to ISO 9001/14001/45001 standards",
     "Net-metering liaison, grid synchronisation & commissioning",
     "Operations & maintenance with live performance monitoring"].forEach(b => {
      f(C.green); doc.circle(M + 4, y - 3, 2.4, "F");
      font(10.5); t(C.ink); doc.text(b, M + 14, y); y += 18;
    });
    y += 10;

    // CTA
    f(C.green); doc.roundedRect(M, y, CW, 54, 9, 9, "F");
    t(C.white); font(13, "bold"); doc.text("Ready to go solar?", M + 18, y + 23);
    font(9.5); t([214, 240, 228]); doc.text("Talk to our ex-army team for a free site survey & exact quotation.", M + 18, y + 40);
    font(10, "bold"); t([253, 224, 71]); doc.text("arraysingenieria@gmail.com", W - M - 18, y + 33, { align: "right" });
    y += 70;

    font(7.5, "italic"); t(C.mut);
    const disc = window.SolarModel.priceNote + " " + window.SolarModel.assumptions + " Disclaimer: This is an indicative estimate based on the inputs provided and standard assumptions (generation, tariff, " +
      "component costs and PM Surya Ghar subsidy slabs). Actual system size, cost, subsidy and savings are subject to a detailed site " +
      "survey, shadow analysis, sanctioned load, net-metering policy and final component selection. This document is not a quotation." +
      (d.subsidy > 0 ? " Note on the subsidy: PM Surya Ghar takes new applications from 4 January 2027, for a limited number of places. Count on it only once your application is accepted, and have the plant on the national portal by 31 March 2027. Leave your details at arraysingenieria.com/free-solar-quote." : "");
    doc.text(doc.splitTextToSize(disc, CW), M, y);
    footer(2);
    return doc;
  }

  // the PDF library (~360 KB) loads only when someone asks for the report
  const loadPdfLib = () => (window.jspdf && window.jspdf.jsPDF) ? Promise.resolve()
    : (window.loadScript ? window.loadScript("jspdf.umd.min.js") : Promise.reject(new Error("no loader")));
  $("calcPdf").addEventListener("click", function () {
    const btn = this;
    if (!last && compute() === false) return; // the input error is already shown under the button
    btn.setAttribute("aria-busy", "true");
    Promise.all([loadPdfLib(), loadLogo()]).then(() => {
      const doc = buildPdf();
      if (doc) doc.save("Ingenieria-Solar-Estimate.pdf");
    }, () => alert("Sorry, the report could not be prepared. Please check your connection and try again."))
      .finally(() => btn.removeAttribute("aria-busy"));
  });
  window.__buildPdf = buildPdf;
})();
