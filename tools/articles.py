"""
Long-form solar guides: one page per article (Insights). Imported by build.py.

Every policy figure carries a source in the article's "sources" list. Guides whose facts were checked again on
22 December 2026 use updated=RECHECKED, those checked again on 30 December 2026 use NEWYEAR; the others were last checked on 11 October 2026 (UPDATED). Move a guide to
RECHECKED only after its figures have really been looked at again. Where only a draft or a secondary report exists, the text says so. Body blocks:
  "plain string"                      a paragraph (inline HTML allowed, internal links as page.html)
  ("h3", text)                        a sub-heading
  ("ul", [items]) / ("ol", [items])   lists
  ("table", caption, [head], [rows])  a responsive table (first cell of each row is the row header); a fifth item adds
                                      classes: none (from three columns on, rows become cards on a phone), "wide" for many columns, "fit" for one that fits a phone, "num" for short
                                      figures that must not break, "num-2" to right-align the second column
  ("note", title, text) / ("warn", title, text)   call-out boxes
  ("fig", src, alt, caption)          a photo (opens in the photo viewer)
  ("yt", coverage_id)                 a YouTube report from COVERAGE (click to play)
  ("stats", [(number, label)])        key-number tiles
  ("steps", [(title, text)])          a numbered process
  ("quote", text, cite)               a quotation
  ("cta", text)                       a call to action; ("cta", text, label, link) for another button
  ("examples", caption, [files])      the net-metered plant of the worked examples on these industry pages, as a table
"""

import industries as IND  # noqa: E402  the worked examples, for the cost guide
import solar_data as SD  # noqa: E402  the sizing sums
from solar_data import state_table  # noqa: E402  state-wise MNRE figures, shared with the state pages
import states as ST  # noqa: E402  net-metering limits by state, shared with the state pages

UPDATED = "2026-10-11"
RECHECKED = "2026-12-22"
REVISED = "2026-12-23"  # guides whose text changed again the day after
NEWYEAR = "2026-12-30"  # guides checked again, or written, for the rules that start in January 2027

# ---------------------------------------------------------------- images ----
K = "assets/koomber/arrays-ingenieria-ex-servicemen-led-koomber-tea-estate-595kwp-"
B = "assets/borpatra/arrays-ingenieria-ex-servicemen-led-borpatra-tea-estate-230kwp-solar-"
P = "assets/photos/arrays-ingenieria-"
IMG = {
    "utility": (P + "utility-scale-ground-mount-solar-power-plant.jpg", "Utility-scale ground-mount solar power plant built by Arrays Ingenieria"),
    "rooftop": (P + "rooftop-solar-installation-clean-power.jpg", "Rooftop solar installation by Arrays Ingenieria"),
    "industrial": (P + "industrial-rooftop-solar-array.jpg", "Industrial rooftop solar array installed by Arrays Ingenieria"),
    "cm_modules": (K + "solar-cm-inspects-solar-modules.jpg", "The Chief Minister of Assam inspects the solar modules at the 595 kWp Koomber Tea Estate plant installed by Arrays Ingenieria"),
    "koomber": (K + "ground-mount-solar-plant.jpg", "The 595 kWp ground-mounted on-grid solar plant at Koomber Tea Estate, Assam, installed by Arrays Ingenieria"),
    "koomber_tour": (K + "solar-cm-tours-plant-with-team.jpg", "Arrays Ingenieria takes the Chief Minister of Assam around the Koomber Tea Estate solar plant"),
    "koomber_ribbon": (K + "solar-cm-inaugurates-595kwp-solar-plant-ribbon-cutting.jpg", "Chief Minister Dr Himanta Biswa Sarma inaugurates the 595 kWp Koomber Tea Estate solar plant"),
    "bp_modules": (B + "modules.jpg", "Solar modules of the 230 kWp ground-mounted plant at Borpatra Tea Estate, Assam, installed by Arrays Ingenieria"),
    "bp_acdb": (B + "manager-acdb.jpg", "The AC distribution board of the 230 kWp Borpatra Tea Estate solar plant, Assam"),
    "bp_banner": (B + "banner-acdb.jpg", "Inauguration banner beside the AC distribution board of the 230 kWp Borpatra Tea Estate solar plant"),
    "bp_puja": (B + "inverter-puja.jpg", "Puja at an inverter of the 230 kWp Borpatra Tea Estate solar plant before the inauguration"),
    "supersmelters": (P + "super-smelters-1980kwp-solar-plant-asansol.jpg", "Super Smelters 1980.3 kWp industrial rooftop solar plant, West Bengal, installed by Arrays Ingenieria"),
    "jayshree": (P + "jayshree-tea-estate-1mw-ground-mount-solar-sonari-assam.jpg", "Jay Shree Tea 1 MW ground-mount solar plant at Sonari, Assam, installed by Arrays Ingenieria"),
    "towkok": (P + "towkok-tea-estate-535kwp-ground-mount-solar-assam.jpg", "Towkok Tea Estate 535 kWp ground-mount solar plant, Assam"),
    "manjushree": (P + "manjushree-tea-estate-500kwp-ground-mount-solar-assam.jpg", "Manjushree Tea Estate 500 kWp ground-mount solar plant, Assam"),
    "dcm": (P + "dcm-hisar-10mw-ground-mount-solar-civil-works.jpg", "Ground-mount solar plant civil works at DCM Textile, Hisar, by Arrays Ingenieria"),
    "assam_rooftop": (P + "assam-1711kwp-on-grid-rooftop-solar.jpg", "On-grid solar PV project in Assam by Arrays Ingenieria"),
    "ramnagar": (P + "ramnagar-uttarakhand-ground-mount-solar.jpg", "Ground-mount solar plant at Ramnagar, Uttarakhand"),
    "balaji": (P + "balaji-action-tesa-sitarganj-rooftop-solar.jpg", "Sheet-roof solar plant at Balaji Action Buildwell, Sitarganj, Uttarakhand"),
    "earthing": (P + "solar-plant-earthing-electrical-safety-works.jpg", "Earthing and electrical safety works on a solar plant by Arrays Ingenieria"),
    "piling": (P + "seci-300mw-koppal-karnataka-solar-pile-foundation.jpg", "Pile-foundation works for the 300 MW SECI solar project at Koppal, Karnataka"),
    "tml": (P + "tata-motors-jamshedpur-5-5mw-solar-piling.jpg", "Piling for the 5.5 MW solar plant at Tata Motors, Jamshedpur"),
    "fencing": (P + "yiapl-14-36mw-solar-civil-works-fencing-uttar-pradesh.jpg", "Civil works and chain-link fencing for a 14.36 MW solar project in Uttar Pradesh"),
    "appl": (P + "appl-kakajan-tea-estate-solar-assam.jpg", "Solar plant at Kakajan Tea Estate, Assam"),
    "orangajuli": (P + "ex-servicemen-led-orangajuli-tea-estate-450kwp-solar-inauguration-ribbon.jpg", "Ribbon-cutting at the 450 kW Orangajuli Tea Estate solar plant, Assam"),
    "koilamari": ("assets/koilamari/arrays-ingenieria-ex-servicemen-led-koilamari-tea-estate-350kwp-solar-aerial-view-plant-and-tea-factory.jpg", "350 kWp ground-mounted solar plant beside the tea factory at Koilamari Tea Estate, Assam, EPC by Arrays Ingenieria"),
    "harmutty": ("assets/harmutty/arrays-ingenieria-ex-servicemen-led-harmutty-tea-estate-400kwp-solar-acdb-inauguration-ribbon.jpg", "400 kWp ground-mounted solar plant at Harmutty Tea Estate, Assam, by Arrays Ingenieria"),
    "groundbreaking": ("assets/press/arrays-ingenieria-solar-project-ground-breaking-ceremony.jpg", "Ground-breaking ceremony at a solar project site, Arrays Ingenieria"),
    "noamundi": (P + "tata-steel-noamundi-jharkhand-solar.jpg", "Tata Steel solar project at Noamundi, Jharkhand, by Arrays Ingenieria"),
    "carport": (P + "tata-motors-pantnagar-solar-carport.jpg", "Solar carport at Tata Motors, Pantnagar, by Arrays Ingenieria"),
    "madhepura": (P + "madhepura-bihar-solar-pile-foundation-fencing.jpg", "Solar pile foundations and chain-link fencing at Madhepura, Bihar, by Arrays Ingenieria"),
    "boundary": (P + "tata-motors-jamshedpur-precast-boundary-wall.jpg", "Pre-cast boundary wall at the Tata Motors solar plant, Jamshedpur, by Arrays Ingenieria"),
    "commissioning": ("assets/press/arrays-ingenieria-solar-plant-commissioning-ceremony.jpg", "Commissioning ceremony at a solar plant built by Arrays Ingenieria"),
}

# --------------------------------------------------------------- sources ----
S = {
    "mnre_progress": ("MNRE: Physical progress (updated every month)", "https://mnre.gov.in/en/physical-progress/"),
    "mnre_nov": ("SolarQuarter, 15 Dec 2026, citing MNRE data: solar capacity crosses 180 GW", "https://solarquarter.com/2026/12/15/indias-solar-capacity-crosses-180-gw-in-november-2026-adding-around-44-gw-during-january-november/"),
    "re_nov": ("Saur Energy via now.solar, 11 Dec 2026: 30 GW of solar added in eight months of FY27", "https://now.solar/2026/12/11/india-adds-30-gw-solar-capacity-in-8-months-of-fy27-re-additions-reach-35-gw-saur-energy/"),
    "mnre_state": ("MNRE: State-wise installed renewable capacity as on 30 November 2026 (PDF)", "https://mnre.gov.in/static/uploads/2026/12/fb5e394bea3603090c0ab0d098e5d670.pdf"),
    "mnre_state_oct": ("MNRE: State-wise installed renewable capacity as on 31 October 2026 (PDF)", "https://mnre.gov.in/static/uploads/2026/11/4519bf2a3faca1ef18d71b8a267812a6.pdf"),
    "mnre_jan": ("MNRE on X: solar capacity 140.6 GW as of January 2026", "https://x.com/mnreindia/status/2024823382630687102"),
    "pib_re": ("PIB: India ranks third globally in renewable energy installed capacity", "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2250039"),
    "mnre_jul": ("SolarQuarter, 12 Aug 2026, citing MNRE data", "https://solarquarter.com/2026/08/12/indias-solar-capacity-surpasses-164-gw-as-2026-installations-approach-29-gw-by-july-end/"),
    "cop26": ("PIB: PM's national statement at COP26, 1 Nov 2021", "https://pib.gov.in/PressReleasePage.aspx?PRID=1768712"),
    "gst": ("pv magazine India, 4 Sep 2025: GST on solar cells, modules cut to 5%", "https://www.pv-magazine-india.com/2025/09/04/gst-on-solar-cells-modules-cut-to-5/"),
    "gst_hsn": ("Tally Solutions: Solar HSN codes and GST rates 2026", "https://tallysolutions.com/gst/solar-hsn-code-gst-rate/"),
    "gst_hc": ("Taxscan: GST on solar EPC contracts at 8.9% under the 70:30 formula (Andhra Pradesh High Court)", "https://www.taxscan.in/top-stories/gst-on-solar-epc-contracts-to-be-levied-at-under-formula-andhra-pradesh-hc-sets-aside-assessment-1440012"),
    "almm": ("PIB: MNRE amends the ALMM Order 2019 (List-II for solar cells)", "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2082901"),
    "almm_dec": ("MNRE Office Memorandum No. 283/80/2026-GRID SOLAR, 16 December 2026 (PDF)", "https://mnre.gov.in/static/uploads/2026/12/73b53fd0821e88221b88f0d1e32eb0e8.pdf"),
    "almm_dec_pvt": ("PV Tech: MNRE presses ahead with the ALMM List-II start date, offers only limited exemptions", "https://www.pv-tech.org/india-almm-ii-solar-cells-no-extension-beyond-end-2026/"),
    "almm_dec_ktv": ("Kalinga TV: India enforces domestic solar cell rules from 1 January 2027", "https://kalingatv.com/business/india-enforces-domestic-solar-cell-rules-from-jan-1-2027/"),
    "almm_jul": ("SolarQuarter, 20 Jul 2026: ALMM List-II relief for net-metering and open-access projects until 31 December 2026", "https://solarquarter.com/2026/07/20/mnre-extends-almm-list-ii-relief-for-net-metering-and-open-access-solar-projects-until-december-31-2026/"),
    "almm_iii": ("PIB, March 2026: ALMM List-III for ingots and wafers", "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2241551&reg=48&lang=2"),
    "almm_45": ("Mercom India: Cell manufacturing capacity under ALMM List-II grows to 45 GW", "https://www.mercomindia.com/solar-cell-manufacturing-capacity-under-almm-ii-grows-to-45-gw"),
    "add_dgtr": ("Outlook Business: Commerce Ministry recommends anti-dumping duty on solar cells from China for three years", "https://www.outlookbusiness.com/news/comm-min-recommends-anti-dumping-duty-on-solar-cells-from-china-for-3-yrs"),
    "budget25": ("Energetica India: Union Budget 2025-26 cuts duty on solar cells and modules to 20%", "https://www.energetica-india.net/news/union-budget-2025-26-solar-cells-and-modules-duty-cut-to-20-percent"),
    "budget26": ("pv magazine India, 2 Feb 2026: Union Budget 2026-27 and solar inputs", "https://www.pv-magazine-india.com/2026/02/02/indias-union-budget-2026-27-removes-import-duties-on-solar-glass-inputs-lithium-battery-cell-machinery-and-critical-minerals-processing-equipment/"),
    "china_brief": ("China Briefing: An investor's guide to solar manufacturing in India", "https://www.china-briefing.com/china-outbound-news/an-investors-guide-to-solar-manufacturing-in-india"),
    "dep_s33": ("Income Tax Department: Income-tax Act, 2025, section 33, deduction for depreciation", "https://www.incometaxindia.gov.in/w/section-33-187"),
    "dep_rates": ("Income Tax Department: Appendix I, Income-tax Rules, 2026, depreciation rates", "https://www.incometaxindia.gov.in/w/new-appendix-i"),
    "dep_2025": ("Taxguru: Depreciation under the Income-tax Act, 2025", "https://taxguru.in/income-tax/depreciation-income-tax-act-2025-section-34-rates-provisions.html"),
    "netmeter_2021": ("Mercom India: Net metering approved for rooftop solar up to 500 kW", "https://www.mercomindia.com/government-approves-net-metering-rooftop-solar"),
    "draft_nov": ("SolarQuarter, 24 Nov 2026: Ministry of Power proposes major changes to the electricity consumer rules", "https://solarquarter.com/2026/11/24/ministry-of-power-proposes-major-changes-to-electricity-consumer-rules-with-new-solar-storage-and-billing-provisions/"),
    "draft_nov_bess": ("Energetica India: Power Ministry proposes 20 percent BESS for rooftop solar systems above 10 kW", "https://www.energetica-india.net/news/power-ministry-proposes-20-percent-bess-mandate-for-rooftop-solar-systems-above-10-kw"),
    "draft_nov_pdf": ("Ministry of Power: revised draft amendment to the consumer rules, November 2026 (PDF)", "https://www.powermin.gov.in/static/uploads/2026/11/91cbea9d2d77a3f233f8cfce17c3329a.pdf"),
    "draft_nov_2028": ("TaiyangNews: India proposes battery storage for rooftop solar above 10 kW, from April 2028", "https://taiyangnews.info/storage/india-proposes-battery-storage-rooftop-solar-above-10-kw"),
    "draft_nov_lex": ("Lexology: The revised draft consumer rules, November 2026", "https://www.lexology.com/library/detail.aspx?g=4e57dadf-c0d2-47ff-872d-fb43c0b2ee3a"),
    "draft_rules_2026": ("Mercom India: Government proposes amendments to Electricity (Rights of Consumers) Rules, March 2026", "https://www.mercomindia.com/government-proposes-amendments-to-electricity-consumer-rights-rules"),
    "draft_rules_resi": ("RESI India: Draft Electricity (Rights of Consumers) Amendment Rules, 2026", "https://www.resiindia.org/post/draft-electricity-rights-of-consumers-amendment-rules-2026-enabling-mandated-bess-for-500-kw-so"),
    "goar": ("Green Energy Open Access Registry (GOAR) portal", "https://greenopenaccess.in/"),
    "geoa_ieefa": ("IEEFA: Impact of the Green Energy Open Access Rules, 2022", "https://ieefa.org/resources/impact-green-energy-open-access-rules-2022"),
    "geoa_amend": ("Eco-Business: Amendment to India's electricity rules brings green energy to smaller consumers", "https://www.eco-business.com/news/amendment-to-indias-electricity-rules-seen-to-bring-green-energy-to-more-small-consumers/"),
    "ists": ("T&D India: Waiver of ISTS charges on renewable energy to be phased out", "https://www.tndindia.com/waiver-of-ists-charges-on-renewable-energy-to-be-phased-out/"),
    "ists_2026": ("India Transmission Portal: ISTS charges waiver", "https://indiatransmission.org/document_details/Policy/ISTS%20Waiver?doc_id=1193"),
    "ists_step": ("Power Industry Report, 8 Nov 2026: the ISTS waiver phase-out, 2025 to 2028", "https://power.industry-report.net/2026/11/08/insight-ists-charges-waiver-phase-out-2025-2028-renewables/"),
    "captive_pib": ("PIB: Ministry of Power notifies the Electricity (Amendment) Rules, 2026", "https://pib.gov.in/PressReleasePage.aspx?PRID=2240205"),
    "captive_pv": ("pv magazine India, 31 Mar 2026: Reforming captive power in India", "https://www.pv-magazine-india.com/2026/03/31/reforming-captive-power-in-india-key-changes-under-the-electricity-amendment-rules-2026"),
    "nm_ka": ("Karnataka finalises rooftop solar regulations: 1 MW net metering, no storage mandate (Vyqon)", "https://vyqon.in/karnataka-finalizes-rooftop-solar-regulations-1-mw-net-metering-limit-and-storage-mandate-removal/"),
    "nm_gj": ("Gujarat rooftop solar rules 2026 for factories (SustVest)", "https://sustvest.com/blog/gujarat-rooftop-solar-rules-2026-factories"),
    "nm_uk": ("SolarQuarter, 9 Jul 2025: Uttarakhand regulator keeps the 1 MW net-metering limit", "https://solarquarter.com/2025/07/09/uttarakhand-regulator-denies-request-to-exceed-1-mw-rooftop-solar-net-metering-limit/"),
    "nm_br": ("BREDA: Bihar Renewable Energy Policy, 2025 (PDF)", "https://breda.co.in/Uploads/Policies%20_Act%20_%20Regulations/RE%20Policy%202025.pdf"),
    "nm_hr": ("Mercom India: Haryana regulator rejects plea to raise the net-metering limit", "https://www.mercomindia.com/haryana-regulator-rejects-plea-to-raise-net-metering-limit-for-solar-project"),
    "nm_tg": ("Saur Energy: Telangana rooftop solar regulation 2025", "https://www.saurenergy.com/solar-energy-news/telangana-unveils-rooftop-solar-regulation-2025-with-flexible-net-metering-models-10791245"),
    "nm_pb": ("PEDA: Rooftop solar power projects in Punjab", "https://www.peda.gov.in/roof-top-solar-power-projects.php"),
    "nm_mh": ("MSEDCL: Tariff order, Case No. 75 of 2025, 25 March 2026 (PDF)", "https://www.mahadiscom.in/wp-content/uploads/2026/07/Tariff-Order_Case-No.-75-of-2025-dated-25th-March-2026.pdf"),
    "cg_bess": ("SolarQuarter, 16 Dec 2026: CSERC introduces a 20% storage mandate and a 30% banking cap", "https://solarquarter.com/2026/12/16/cserc-introduces-20-bess-mandate-30-banking-cap-and-revised-tariffs-under-third-amendment-regulations-2026-in-chhattisgarh/"),
    "nm_dl": ("Delhi Solar Portal: Delhi Solar Policy, for more information (PDF)", "https://solar.delhi.gov.in/public/assets/solar/for-more-information.pdf"),
    "merc_draft": ("SolarQuarter, 22 Sep 2026: MERC proposes new rooftop rules with storage and a 70% grid-capacity cap", "https://solarquarter.com/2026/09/22/merc-proposes-new-rooftop-renewable-rules-with-mandatory-ess-and-70-grid-capacity-cap-in-maharashtra/"),
    "nm_mh5": ("Mercom India: Maharashtra raises the net-metering cap for rooftop solar to 5 MW", "https://mercomindia.com/maharashtra-net-metering-cap-rooftop-5-mw"),
    "dcr_gap": ("Heaven Green Energy: DCR and non-DCR modules, the price gap in 2026", "https://www.heavengreenenergy.com/blog/dcr-vs-non-dcr-solar-panels"),
    "dcr_gap2": ("Powermore: ALMM List-II and solar cost", "https://powermore.in/blog/almm-list-2-impact-on-solar-cost-timelines"),
    "rco_eq": ("EQ: Revised gazette notification on RCO, 27 September 2025", "https://www.eqmagpro.com/revised-gazette-notification-on-rco-under-the-energy-conservation-act-2001-notified-on-27th-september-2025-eq/"),
    "rco_pl": ("Powerline, 3 Oct 2025: Ministry of Power issues the revised RCO framework", "https://powerline.net.in/2025/10/03/mop-issues-revised-rco-framework-under-electricity-amendment-rules-2025/"),
    "rco_ksk": ("King Stubb & Kasiva: Revised Renewable Consumption Obligation guidelines, 2025", "https://ksandk.com/newsletter/revised-renewable-consumption-obligation-rco-guidelines-2025/"),
    "ccts_bee": ("Bureau of Energy Efficiency: Detailed procedure for the compliance mechanism under CCTS (PDF)", "https://beeindia.gov.in/sites/default/files/Detailed%20Procedure%20for%20Compliance%20Mechanism.pdf"),
    "ccts_490": ("India's carbon credit trading scheme: 490 industrial entities", "https://indianmasterminds.com/news/india-carbon-credit-trading-scheme-490-industrial-entities-260278/"),
    "ccts_spg": ("S&P Global, 12 Nov 2026: Uneven carbon-market readiness, first trading by March-April 2027", "https://www.spglobal.com/energy/en/news-research/latest-news/energy-transition/111226-interview-indian-industries-show-uneven-carbon-market-readiness-first-trading-by-march-april-2027"),
    "ccts_steel": ("Down To Earth: India's iron and steel sector moves closer to CCTS compliance", "https://www.downtoearth.org.in/economy/indias-iron-and-steel-sector-moves-closer-to-ccts-compliance-will-larger-decarbonisation-follow"),
    "cbam_ec": ("European Commission: Carbon Border Adjustment Mechanism", "https://taxation-customs.ec.europa.eu/carbon-border-adjustment-mechanism_en"),
    "cbam_indirect": ("Renew Intel: Do indirect emissions count for steel and aluminium under CBAM?", "https://renew-intel.com/insights/cbam-indirect-emissions-steel-aluminium"),
    "cbam_dates": ("Sourcesquid: CBAM dates and compliance", "https://sourcesquid.co/compliance/cbam/"),
    "green_steel": ("PIB, 12 Dec 2024: Taxonomy of green steel", "https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=2083839&reg=48&lang=2"),
    "mha_border": ("Ministry of Home Affairs: border guidelines for renewable projects, as uploaded in August 2026 (PDF)", "https://www.mha.gov.in/sites/default/files/2026-08/IS1Borderguidelines_20082026.pdf"),
    "surya_pause": ("PIB, 18 Dec 2026: PM Surya Ghar, new applications paused as active applications reach one crore", "https://www.pib.gov.in/PressReleseDetailm.aspx?PRID=2351419&reg=48&lang=2"),
    "surya_pause_sq": ("SolarQuarter, 18 Dec 2026: MNRE pauses new PM Surya Ghar applications", "https://solarquarter.com/2026/12/18/mnre-pauses-new-pm-surya-ghar-applications-as-1-crore-household-target-reached/"),
    "surya_pause_ani": ("ANI, 18 Dec 2026: Government pauses new applications under PM Surya Ghar", "https://www.aninews.in/news/business/govt-pauses-new-applications-under-pm-surya-ghar-scheme20261218171228/"),
    "surya_reopen": ("Energetica India: MNRE to reopen the PM Surya Ghar portal for fresh applications on 4 January", "https://www.energetica-india.net/news/mnre-to-reopen-pm-surya-ghar-portal-for-fresh-applications-on-jan-4"),
    "surya_time_mc": ("Mercom India: PM Surya Ghar timelines revised, portal to reopen on 4 January 2027", "https://mercomindia.com/pm-surya-ghar-revises-timelines-portal-to-reopen-on-january-4-2027"),
    "surya_time_sq": ("SolarQuarter, 22 Dec 2026: MNRE tightens PM Surya Ghar timelines and stops new vendor registrations", "https://solarquarter.com/2026/12/22/mnre-tightens-pm-surya-ghar-timelines-halts-new-vendor-registrations-portal-to-reopen-on-january-4/"),
    "surya_time_sq2": ("SolarQuarter, 23 Dec 2026: Weekly archiving of late PM Surya Ghar applications", "https://solarquarter.com/2026/12/23/mnre-tightens-pm-surya-ghar-deadlines-introduces-weekly-application-archiving-ahead-of-2027-target/"),
    "surya_time_rw": ("Renewable Watch: MNRE revises application timelines under PM Surya Ghar", "https://renewablewatch.in/news/mnre-revises-application-timelines-under-pm-surya-ghar-12939253"),
    "surya_time_dc": ("Deccan Chronicle: MNRE fixes timelines for PM Surya Ghar applications", "https://deccanchronicle.com/southern-states/andhra-pradesh/mnre-fixes-timelines-for-pm-surya-ghar-applications-2017226"),
    "surya_split": ("PSU Watch: PM Surya Ghar pauses fresh applications as the active pipeline reaches one crore", "https://psuwatch.com/newsupdates/pm-surya-ghar-scheme-pauses-fresh-applications-as-1-crore-household-target-reaches-active-pipeline"),
    "surya_75": ("Business Standard, 23 Dec 2026: PM Surya Ghar covers 7.5 million homes with 6.4 million installations", "https://www.business-standard.com/economy/news/pm-surya-ghar-scheme-covers-7-5-mn-households-with-6-4-mn-installations-126122301089_1.html"),
    "surya_next": ("SolarQuarter, 29 Dec 2026: India considers storage and higher targets for a second phase of PM Surya Ghar", "https://solarquarter.com/2026/12/29/india-considers-energy-storage-integration-under-pm-surya-ghar-2-0-eyes-higher-targets-and-financial-outlay/"),
    "almm_claims": ("Energetica India: ALMM List-II exemption claims go through the DCR portal by 15 January", "https://energetica-india.net/news/mnre-directs-developers-to-submit-almm-ii-exemption-claims-through-dcr-portal-by-jan-15"),
    "almm_case": ("Powerline: MNRE allows case-specific List-II exemptions for net-metering and open-access projects", "https://powerline.net.in/news/mnre-allows-case-specific-almm-list-ii-exemption-for-net-metering-and-open-access-projects-12932144"),
    "almm_give": ("TaiyangNews: MNRE clarifies the List-II exemption for PM Surya Ghar users who give up the subsidy", "https://taiyangnews.info/markets/mnre-clarifies-almm-list-ii-exemption-pm-surya-ghar-users"),
    "almm_eff": ("Energetica India: MNRE raises solar module efficiency thresholds for ALMM enlistment", "https://energetica-india.net/news/mnre-raises-solar-module-efficiency-thresholds-for-almm-enlistment"),
    "almm_eff2": ("Saur Energy: MNRE's new module efficiency norms", "https://www.saurenergy.com/solar-energy-news/mnres-new-solar-module-efficiency-norms-target-phased-transition-two-years-behind-china-norms-12920036"),
    "almm_inv": ("PV Tech: India's MNRE proposes an ALMM regime for solar inverters", "https://www.pv-tech.org/indias-mnre-proposes-almm-regime-solar-inverters/"),
    "almm_inv2": ("Renewable Watch: MNRE releases the draft ALMM order for solar inverters", "https://renewablewatch.in/news/mnre-releases-draft-almm-order-for-solar-inverters-12921324"),
    "surya": ("PIB: 75 lakh households targeted for rooftop solar by December 2026", "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2268992"),
    "surya_cab": ("PIB, 29 Feb 2024: Cabinet approves PM Surya Ghar: Muft Bijli Yojana", "https://pib.gov.in/PressReleasePage.aspx?PRID=2010133"),
    "surya_portal": ("PM Surya Ghar national portal", "https://pmsuryaghar.gov.in/"),
    "kusum_pib": ("PIB, 6 Aug 2024: PM-KUSUM", "https://pib.gov.in/PressReleasePage.aspx?PRID=2042069"),
    "kusum_fc": ("SolarQuarter, 28 Nov 2026: PM-KUSUM financial closure extended to 31 December 2026", "https://solarquarter.com/2026/11/28/mnre-extends-pm-kusum-financial-closure-deadline-to-december-31-2026-sets-final-project-completion-date-for-march-2027/"),
    "kusum_fc2": ("Energetica India: MNRE extends PM-KUSUM financial closure deadline to December 31", "https://www.energetica-india.net/news/mnre-extends-pm-kusum-financial-closure-deadline-to-december-31"),
    "kusum_mar": ("Renewable Watch, 31 Mar 2026: MNRE extends timelines for projects under PM-KUSUM", "https://renewablewatch.in/2026/03/31/mnre-extends-timelines-for-projects-under-pm-kusum-scheme/"),
    "cm_assam": ("Himanta Biswa Sarma, Rewriting Assam's Energy Future, 22 Sep 2026", "https://himantabiswa.substack.com/p/rewriting-assams-energy-future"),
    "assam_icep": ("APDCL: Assam Integrated Clean Energy Policy, 2025 (PDF)", "https://www.apdcl.org/website/docs/acts_and_rules/Assam_%20ICEP_2025.pdf"),
    "assam_aerc": ("SolarQuarter, 11 Aug 2026: AERC directs APDCL to continue rooftop applications under existing net-metering rules", "https://solarquarter.com/2026/08/11/aerc-directs-apdcl-to-continue-rooftop-solar-applications-under-existing-net-metering-rules-in-assam/"),
    "assam_dte": ("Down To Earth: Assam targets 3,500 MW solar surge", "https://www.downtoearth.org.in/renewable-energy/assam-targets-3500-mw-solar-surge-with-strong-push-for-rooftop-and-agri-voltaics"),
    "ap_tariff": ("APDCL: schedule of tariff from 1 April 2026 (PDF)", "https://www.apdcl.org/website/docs/acts_and_rules/TariffnoticeforFY2026-27.pdf"),
    "as_tea_bill": ("The Sentinel: Assam introduces bill to allow tea estates to lease 5% of garden land", "https://www.sentinelassam.com/topheadlines/assam-introduces-bill-to-allow-tea-estates-to-lease-5-of-garden-land"),
    "tea_tax": ("CSM & Co LLP: agricultural income and Rule 271 of the Income-tax Rules, 2026", "https://csmllp.in/agricultural-income-exemption-partial-integration-and-tax-calculation/"),
    "assam_tea": ("The Statesman: Use of solar power in Assam's tea gardens", "https://www.thestatesman.com/supplements/north/use-of-solar-power-in-assams-tea-gardens-1503403895.html"),
    "hub_orangajuli": ("Hub Network: Assam tea garden gets 450 kWp solar plant", "https://hubnetwork.in/assam-tea-garden-gets-450-kwp-solar-plant-as-clean-energy-push-gathers-pace/"),
    "sentinel_koomber": ("The Sentinel: Himanta Biswa Sarma inaugurates 595 kWp solar plant at Koomber Tea Estate", "https://www.sentinelassam.com/breakingnews/assam-himanta-biswa-sarma-inaugurates-595-kwp-solar-plant-at-koomber-tea-estate"),
    "qco": ("PIB: MNRE notifies the revised Quality Control Order for solar photovoltaic products", "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2097219"),
    "qco_inv": ("Saur Energy: MNRE extends self-certification for solar inverters above 200 kW", "https://www.saurenergy.com/solar-energy-news/mnre-extends-self-certification-for-200-kw-with-solar-inverters-till-dec-31-2026-12151390"),
    "qco_inv2": ("Energetica India: BIS certification deadline for solar inverters above 200 kW extended to December 31", "https://www.energetica-india.net/news/mnre-extends-bis-certification-deadline-for-above-200-kw-solar-inverters-till-december-31"),
    "ess_mop": ("Mercom India: Government mandates two-hour energy storage in solar tenders", "https://www.mercomindia.com/government-mandates-two-hour-energy-storage-integration-in-solar-tenders"),
    "ess_pv": ("pv magazine India, 20 Feb 2025: Power ministry mandates co-located storage with solar", "https://www.pv-magazine-india.com/2025/02/20/power-ministry-mandates-co-locating-energy-storage-with-solar-projects/"),
    "ess_market": ("Energy-Storage.News: India's energy storage market in 2025", "https://www.energy-storage.news/indias-energy-storage-market-in-2025-from-tenders-to-scaled-deployment/"),
    "ess_vgf": ("Prime Minister's Office: Cabinet approves the Rs 14,500 crore scheme for 92 GWh of grid storage", "https://www.pmindia.gov.in/en/news_updates/cabinet-approves-rs-14500-crore-viability-gap-funding-scheme-for-development-of-92-gwh-grid-scale-energy-storage-systems/"),
    "ess_cea": ("PV Tech: CEA proposes mandatory storage for new solar and wind projects from 2027", "https://www.pv-tech.org/indias-cea-proposes-mandatory-storage-for-new-solar-wind-projects-from-2027/"),
    "ess_cea2": ("Mercom India: CEA proposes mandatory co-located storage for solar and wind projects", "https://www.mercomindia.com/cea-proposes-mandatory-co-located-energy-storage-for-solar-wind-projects"),
    "bess_2025": ("Mercom India: Top policies that shaped India's BESS market in 2025", "https://www.mercomindia.com/top-policies-that-shaped-the-indian-bess-market-in-2025"),
}


def src(*keys):
    return [S[k] for k in keys]


def _ref(*keys):
    """Link or links to a source from inside a table."""
    urls = [(ST.SRC.get(k) or S[k])[1] for k in keys]
    word = lambda i: "Source" if len(urls) == 1 else f"Source {i}"
    return ", ".join(f'<a href="{u}" target="_blank" rel="noopener">{word(i)}</a>' for i, u in enumerate(urls, 1))


def _nm_rows():
    return [[f'<a href="{ST.page(page)}">{state}</a>' if page else state, limit, f"{note} {_ref(*keys)}"] for state, page, limit, note, keys in ST.NET_METERING]


ARTICLES = []
A = ARTICLES.append

# ======================================================================== January 2027 policy guide (first, so it leads the Insights page)
ENTRY = "/free-solar-quote/#segment=home&scheme=pm-surya-ghar"
A(dict(
    file="solar-policy-update-january-2027.html", short="Policy update, January 2027", tag="Policy", date=NEWYEAR, updated=NEWYEAR,
    title="Solar Policy Update, January 2027: PM Surya Ghar Reopens, and Every Date Until June",
    seo_title="Solar Policy Update January 2027 | Arrays Ingenieria",
    desc="Solar rules in India for January 2027: PM Surya Ghar takes new applications from 4 January, ALMM List-II is in force, and each date to plan for.",
    summary="PM Surya Ghar takes new applications again from 4 pm on 4 January 2027, with shorter deadlines. Net-metered and open-access plants now need modules with Indian cells. Here is every date until June, who it affects, and what to do.",
    hero=IMG["koilamari"], keywords=["solar policy January 2027", "PM Surya Ghar 4 January 2027", "PM Surya Ghar reopen", "ALMM List-II 2027", "solar rules India 2027", "solar module efficiency April 2027"],
    takeaways=["<strong>PM Surya Ghar</strong> takes new applications from <strong>4 pm on 4 January 2027</strong>. Places are limited, and every step now has a deadline",
               "Net-metered and open-access plants commissioned after 31 December 2026 need <strong>List-II cells</strong>. Claims for an exemption close on <strong>15 January 2027</strong>, online only",
               "The home subsidy needs the finished plant on the portal by <strong>31 March 2027</strong>. New loan applications stop on 28 February",
               "From <strong>1 April 2027</strong> a module must be more efficient to enter ALMM List-I: 20.5% for rooftops, 21% for large plants",
               "A list of approved <strong>inverters</strong> is proposed. It is a draft, not a rule"],
    sections=[
        dict(h="Every date until June 2027", blocks=[
            ("table", "Solar dates in India, January to June 2027",
             ["Date", "What happens", "Who it affects", "What to do"],
             [["31 December 2026", "The free pass on List-II cells ends for net-metering and open-access plants. Self-certification of inverters above 200 kW ends. PM-KUSUM financial closure is due (Components A and C)", "Factories, developers, farmers", "Keep your commissioning certificate safe. Its date decides which rule applies"],
              ["4 January, 4 pm", "PM Surya Ghar takes new applications", "Homes, housing societies", "Have your papers and two or three quotations ready first"],
              ["15 January", "Last day to claim a List-II exemption", "Owners of unfinished net-metering and open-access plants", "Apply on the NISE portal. Paper is not accepted"],
              ["28 February", "PM Surya Ghar stops taking new loan applications", "Homes that need a loan", "Apply for the loan as soon as you have chosen a vendor"],
              ["31 March", "PM Surya Ghar plants must be on the portal. PM-KUSUM plants must be complete. List-II exemptions for net-metering plants run out", "Homes, farmers, factories", "Aim to finish by the middle of March"],
              ["1 April", "Higher efficiency for new entries in ALMM List-I", "Anyone buying modules after March", "Ask until when the model's listing is valid"],
              ["30 June", "The 50% step of the ISTS charges waiver ends", "Open-access projects across state lines", "Check the charges for your commissioning date"]]),
        ]),
        dict(h="PM Surya Ghar: what is new from 4 January", blocks=[
            "The portal stopped taking new applications on 18 December 2026, when active applications reached one crore. The Ministry is now removing applications that stand still, "
            "and gives their places to new ones. The subsidy has not changed: up to <strong>Rs 78,000</strong> a home, and up to Rs 85,800 in the North-East and the other special-category states. "
            "The time you have has changed.",
            ("table", "PM Surya Ghar time limits from 22 December 2026",
             ["Step", "Time you have"],
             [["Choose a registered vendor", "7 days from applying (it was 15)"],
              ["The vendor uploads the signed agreement", "7 days from being chosen"],
              ["Paying yourself: install and enter the details", "30 days from choosing the vendor (it was 45)"],
              ["With a loan: apply through JanSamarth", "7 days; the bank has 15 days to decide"],
              ["With a loan: install", "30 days from the bank's first payment"]], "fit"),
            "Late applications are removed every week, without a warning. You may then apply again as a new applicant, if places are left. A change of vendor does not restart the clock.",
            "The full guide has the papers to keep ready, the rates and the steps: <a href=\"pm-surya-ghar-subsidy.html\">PM Surya Ghar subsidy</a>.",
            ("cta", "Planning to apply? Leave your details. We will call you about your roof, the right size and your papers.", "Leave Your Details", ENTRY),
        ]),
        dict(h="Factories and businesses: Indian cells are now the rule", blocks=[
            "From 1 January 2027 a new plant on net metering, net billing or open access needs List-I modules made with List-II cells. The Ministry gave no general extension.",
            ("steps", [("Commissioned by 31 December 2026", "Nothing changes. The rule goes by the commissioning date."),
                       ("Modules bought, plant not finished", "Claim an exemption on NISE's DCR portal by 15 January 2027. For net-metering plants it runs until 31 March 2027 or your commissioning date, whichever comes first. Press reports say that a plant waiting for the decision may be commissioned with List-I modules for two months after 31 December."),
                       ("Not yet ordered", "Ask for two designs: a net-metered plant with List-II cells, and a plant behind the meter that uses all its power on site. A private plant behind the meter is outside both lists.")]),
            "The <a href=\"almm-list-ii-solar-cells.html\">ALMM guide</a> has the full table, plant by plant. The choice between the two designs is worked out in our <a href=\"solar-policy-update-december-2026.html\">December update</a>.",
        ]),
        dict(h="From 1 April 2027: a higher bar for modules", blocks=[
            "In December 2026 the Ministry raised the lowest efficiency a crystalline-silicon module needs to enter ALMM List-I.",
            ("table", "Lowest module efficiency for ALMM List-I",
             ["Use", "Now", "From 1 April 2027", "From 1 January 2029"],
             [["Rooftops and solar pumps", "19.5%", "20.5%", "22.5%"],
              ["Large and grid-scale plants", "20%", "21%", "23%"]]),
            "Modules below 20% that are already on the list come off it on 1 April 2028, or when their listing runs out if that is sooner. "
            "The rule is about which models you can buy. It does not ask you to change the modules of a plant that is already running.",
            ("note", "What this means for you",
             "Buying after March? Ask the supplier for the ALMM listing and the date until which it is valid. A cheap offer in early 2027 can be old stock whose listing is about to end."),
        ]),
        dict(h="Proposals to watch, not rules yet", blocks=[
            ("table", "Drafts and plans, checked on 30 December 2026",
             ["Proposal", "What it says", "Where it stands"],
             [["Approved list for solar inverters", "String, central, hybrid and grid-forming inverters would need to be on an ALMM list, with local requirements from 31 December 2027", "Draft of 17 December 2026; comments were due by 31 December"],
              ["New electricity consumer rules", "State charges on net metering from 1 April 2027, and storage with rooftop plants above a threshold from 1 April 2028", "Revised draft of 23 November 2026; comments closed on 23 December. We found no final version"],
              ["Storage at new solar plants", "Ground-mounted solar and onshore wind plants commissioned after 1 July 2027 would need storage of at least 10% of their capacity, for two hours", "Central Electricity Authority draft of 3 September 2026; comments closed on 4 October. We found no final version, and the reports give no lower size limit"],
              ["A second phase of PM Surya Ghar", "Batteries may be part of it, and the target may go up", "Being assessed by the Ministry. Nothing is notified"],
              ["PM-KUSUM 2.0", "About 10 GW of solar above crops", "Announced. We found no Cabinet approval"],
              ["Net metering in Assam", "APDCL has asked to limit it to homes of up to 10 kW", "The present rules continue under AERC's interim order of 5 August 2026"]]),
            "Do not wait for a proposal, and do not pay for one. A design with space and cable routes for a battery is enough for now. "
            "The storage draft for ground-mounted plants counts from the commissioning date. That is one more reason to finish a plant you have already decided on.",
        ]),
        dict(h="What has not changed", blocks=[
            ("ul", ["<strong>GST:</strong> 5% on solar equipment, about 8.9% on a full EPC contract (<a href=\"gst-on-solar-india.html\">GST on solar</a>).",
                    "<strong>Depreciation:</strong> 40% a year on the written-down value for a business that owns its plant (<a href=\"accelerated-depreciation-solar.html\">depreciation</a>).",
                    "<strong>Factory subsidy:</strong> there is still no central capital subsidy for a factory's plant. Depreciation, GST credit and bank finance are the tools.",
                    "<strong>Green power obligation:</strong> 35.95% of the power used in 2026-27, rising each year to 43.33% by 2029-30 (<a href=\"renewable-consumption-obligation-carbon-market.html\">RCO and the carbon market</a>).",
                    "<strong>State rules:</strong> your state decides the metering limit and the charges (<a href=\"where-we-work.html#states\">solar by state</a>)."]),
        ]),
        dict(h="What to do in January", blocks=[
            ("steps", [("A home", "Collect your power bill, bank details and proof that the roof is yours. Speak to registered vendors now, because you will have only 7 days to choose one. <a href=\"" + ENTRY + "\">Leave your details with us</a> if you want a call."),
                       ("A housing society", "Pass the resolution and measure the common load. The subsidy is Rs 18,000 per kW for common facilities, and the plant must be on the portal by 31 March."),
                       ("A factory with a plant under construction", "Check whether you need an exemption. If you do, apply before 15 January."),
                       ("A factory or tea estate planning a plant", "Send us your last twelve bills. March to May are the sunniest months in most of India, so an early start pays."),
                       ("A farmer or developer under PM-KUSUM", "Finish by 31 March 2027. The Ministry has said it will not extend this date again (<a href=\"pm-kusum-scheme.html\">PM-KUSUM</a>).")]),
            "Our <a href=\"solar-questionnaire.html\">solar questionnaire</a> tells you which of these rules touch your sector and state.",
            ("cta", "Want to know what your site can take, and under which rules? Send us your last 12 power bills."),
        ]),
    ],
    faq=[("Is PM Surya Ghar open for new applications?",
          "The national portal takes new applications from 4 pm on 4 January 2027. It had stopped on 18 December 2026, when active applications reached one crore. Support goes to the first one crore applications, so places are limited."),
         ("What is the last date for the PM Surya Ghar subsidy?",
          "The details of the finished plant must be on the national portal by 31 March 2027. New loan applications stop on 28 February 2027."),
         ("Can my factory still use modules with imported cells in 2027?",
          "In a private plant behind the meter that uses all its power on site, yes. In a net-metered or open-access plant commissioned after 31 December 2026, only with an exemption certificate. Claims close on 15 January 2027."),
         ("Is a battery compulsory with rooftop solar in 2027?",
          "No national rule asks for it. A draft proposes storage with rooftop plants above a threshold from 1 April 2028. Some states have rules of their own for larger plants."),
         ("Does a business get a subsidy for solar in 2027?",
          "There is no central capital subsidy for a factory's plant. A business that owns its plant can claim 40% depreciation a year on the written-down value, and pays 5% GST on solar equipment.")],
    sources=src("surya_reopen", "surya_time_mc", "surya_time_sq", "surya_time_sq2", "surya_time_dc", "surya_next", "almm_dec", "almm_claims", "almm_case", "almm_eff", "almm_eff2", "almm_inv", "almm_inv2", "draft_nov", "draft_nov_2028", "ess_cea", "ess_cea2", "kusum_fc", "qco_inv2", "assam_aerc", "ists_2026", "rco_eq"),
    related=["pm-surya-ghar-subsidy.html", "almm-list-ii-solar-cells.html", "solar-policy-update-december-2026.html"],
    cases=["project-koilamari-tea-estate-350kwp-solar.html", "project-koomber-tea-estate-595kwp-solar-cm-inauguration.html", "project-super-smelters-1980kwp-rooftop-solar.html"],
    services=["capex-solar-epc.html", "service-rooftop.html", "solar-installation-commissioning.html", "solar-schemes-india.html"],
))

# ======================================================================== December 2026 policy round-up
A(dict(
    file="solar-policy-update-december-2026.html", short="Policy update, December 2026", tag="Policy", date=RECHECKED, updated=NEWYEAR,
    title="Solar Policy Update, December 2026: What Changed and What to Do Before 1 January 2027",
    seo_title="Solar Policy Update December 2026 | Arrays Ingenieria",
    desc="India's solar rules in December 2026: ALMM List-II from 1 January, the short PM Surya Ghar pause, draft storage rules, and net metering or not.",
    summary="ALMM List-II now binds net-metered and open-access plants, PM Surya Ghar stopped taking new applications for two weeks, and a revised draft would ask for batteries with rooftop solar. What changed in December 2026, who it affects, and what to do at each stage of a project.",
    hero=IMG["industrial"], keywords=["solar policy December 2026", "ALMM List-II 1 January 2027", "solar rules India 2027", "behind the meter solar India", "rooftop solar storage rule"],
    takeaways=["Net-metering and open-access plants commissioned after <strong>31 December 2026</strong> need modules made with ALMM List-II cells. There is no blanket extension",
               "Private <strong>behind-the-meter</strong> plants that use all their power on site are outside the ALMM lists, per the same memorandum",
               "<strong>PM Surya Ghar</strong> stopped taking new applications on 18 December 2026 after active applications reached one crore. It opens again on 4 January 2027",
               "The <strong>revised draft consumer rules</strong> of 23 November 2026 propose storage with rooftop systems above a threshold. They are not law",
               "GST at 5% and 40% depreciation for business owners have not changed"],
    sections=[
        dict(h="The changes at a glance", blocks=[
            ("note", "There is a newer page",
             "This page covers December 2026. PM Surya Ghar takes new applications again from 4 January 2027, and more dates follow: read the <a href=\"solar-policy-update-january-2027.html\">January 2027 update</a>."),
            "Five things moved between late November and mid-December 2026. Most businesses only need to act on the first two.",
            ("table", "Solar policy changes, November and December 2026",
             ["What changed", "Date", "Who it affects", "What to do"],
             [["ALMM List-II for net-metering and open-access plants, with no blanket extension", "MNRE memorandum, 16 December 2026", "Plants commissioned after 31 December 2026", "Specify List-II cells, or apply for protection by 15 January 2027"],
              ["Private behind-the-meter captive plants confirmed outside ALMM", "Same memorandum", "Sites that use all their solar themselves", "Compare a zero-export design with net metering"],
              ["PM Surya Ghar: new applications paused", "18 December 2026", "Homes and housing societies", "Finish pending installations. Not applied yet? The portal opens again on <a href=\"pm-surya-ghar-subsidy.html\">4 January 2027</a>"],
              ["Revised draft consumer rules: storage with rooftop solar", "Draft of 23 November 2026; the storage part is proposed from 1 April 2028", "Rooftop systems above a threshold", "Do not treat it as law; ask for a storage-ready design"],
              ["PM-KUSUM: last date for financial closure moved", "MNRE notification, 25 November 2026", "Components A and C", "Close finance by 31 December 2026; complete by 31 March 2027"]]),
        ]),
        dict(h="Three windows that close on 31 December 2026", blocks=[
            ("ol", ["<strong>The List-II exemption</strong> for net-metering and open-access plants. The date that counts is the commissioning date, not the purchase order (see <a href=\"almm-list-ii-solar-cells.html\">our ALMM guide</a>).",
                    "<strong>Financial closure under PM-KUSUM</strong> for Components A and C (see <a href=\"pm-kusum-scheme.html\">PM-KUSUM in 2026</a>).",
                    "<strong>Self-certification of inverters above 200 kW.</strong> From January, ask for the BIS licence of the exact model (see <a href=\"solar-quality-standards-bis-cea.html\">BIS and CEA standards</a>)."]),
        ]),
        dict(h="Net metering or behind the meter? The choice matters more in 2027", blocks=[
            "Until now most factory owners took net metering without a second thought. From January the two routes differ in what the plant costs, not only in the paperwork.",
            ("table", "Two ways to connect a factory roof from 1 January 2027",
             ["", "Net-metered plant", "Behind-the-meter plant"],
             [["Modules", "ALMM List-I modules with List-II cells", "ALMM not required for a private owner; BIS certification still is"],
              ["Surplus on Sundays and holidays", "Exported and credited under your state's rules", "Not exported: the inverters cut back and the surplus is lost"],
              ["Size", "Up to the state's cap, often 500 kW or the sanctioned load", "Set by your daytime load"],
              ["Approvals", "DISCOM feasibility, agreement, inspection, bidirectional meter", "Electrical Inspector where voltage or capacity requires it; tell your DISCOM, because state rules differ"],
              ["Suits", "Sites with a weekly off or a seasonal load", "Sites that run every day with a steady daytime load"]]),
            "The price gap is real. Reports through 2026 put modules with Indian cells about Rs 8 to 11 per watt above others. On a 500 kWp plant that is Rs 40 lakh to Rs 55 lakh. "
            "Against it, weigh what you would lose by not exporting: a factory that is shut on Sundays gives up about a seventh of its output, or roughly 1 lakh units a year on 500 kWp.",
            ("note", "The right answer is site by site",
             "A rolling mill that runs all week can often use every unit it makes. A school or a five-day office cannot. We size both options from your load data and show the difference."),
        ]),
        dict(h="State rules that moved in 2026", blocks=[
            ("table", "Recent state decisions on rooftop and captive solar",
             ["State", "What changed", "Status"],
             [["Karnataka", "Net metering up to 1 MW or the sanctioned load; the proposed storage mandate was dropped", "KERC regulations, August 2026"],
              ["Gujarat", "Five metering options; a 1 MW cap for net metering and net billing", "GERC regulations, 2026"],
              ["Chhattisgarh", "20% storage for larger projects, a 30% banking cap, monthly banking from 2027", "CSERC Third Amendment; effective once gazetted"],
              ["Punjab", "Net billing, group, virtual and gross metering and behind-the-meter plants allowed", "Amendments, April 2026"],
              ["Assam", "APDCL has asked to limit net metering to homes of up to 10 kW; existing rules continue meanwhile", "AERC interim order, 5 August 2026"],
              ["Maharashtra", "A new framework with storage, and total rooftop capacity capped at 70% of the transformer or feeder rating", "MERC draft, September 2026; we found no final version"]]),
            "Land near a border has a rule of its own. Under the Home Ministry's 2026 guidelines, no new renewable project may stand within 1 km of the international border, "
            "and one within 50 km needs the ministry's security clearance. The guidelines as reported do not say how this applies to rooftops, so ask first.",
            "Every state's DISCOMs, regulator and installed capacity are on <a href=\"where-we-work.html#states\">solar by state</a>.",
        ]),
        dict(h="What has not changed", blocks=[
            ("ul", ["<strong>GST:</strong> 5% on solar equipment since 22 September 2025, about 8.9% on a full EPC contract (<a href=\"gst-on-solar-india.html\">GST on solar</a>).",
                    "<strong>Depreciation:</strong> 40% a year on the written-down value for a business that owns its plant, now under section 33 of the Income-tax Act, 2025 (<a href=\"accelerated-depreciation-solar.html\">depreciation</a>).",
                    "<strong>Open access:</strong> from 100 kW of load. The ISTS charges waiver is at its 50% step until 30 June 2027 (<a href=\"green-energy-open-access.html\">open access</a>).",
                    "<strong>Green power obligations:</strong> 35.95% renewable consumption for 2026-27 (<a href=\"renewable-consumption-obligation-carbon-market.html\">RCO, the carbon market and CBAM</a>)."]),
        ]),
        dict(h="What to do now, by project stage", blocks=[
            ("steps", [("Plant almost ready", "Aim for a commissioning certificate dated on or before 31 December 2026. Line up the DISCOM inspection now."),
                       ("Modules on site, plant not finished", "Apply for protection on the NISE portal by 15 January 2027. Keep invoices, delivery papers and the metering application together."),
                       ("At the quotation stage", "Ask for two prices: a net-metered plant with List-II cells, and a behind-the-meter plant sized to your daytime load."),
                       ("Planning for 2027 and later", "Ask for space, cable routes and an inverter that can take a battery later, so that a storage rule would not mean rebuilding."),
                       ("Home or housing society", "If you have applied under PM Surya Ghar, finish the installation. If not, get your papers ready for 4 January 2027, and <a href=\"/free-solar-quote/#segment=home&scheme=pm-surya-ghar\">leave your details with us</a> if you want a call.")]),
            "Our <a href=\"solar-questionnaire.html\">solar questionnaire</a> flags which of these rules apply to your sector and state, and gives an indicative plant size.",
            ("cta", "Want both options priced for your site? Send us your last 12 power bills."),
        ]),
    ],
    faq=[("What changes for solar in India on 1 January 2027?",
          "Net-metering and open-access plants commissioned from that date must use ALMM List-I modules made with List-II cells, unless they hold a protection certificate. Self-certification of inverters above 200 kW also ends on 31 December 2026."),
         ("Can I still use modules with imported cells after 31 December 2026?",
          "In a private behind-the-meter plant used only for your own consumption, yes: MNRE's memorandum keeps such plants outside the lists. In a net-metered or open-access plant commissioned after that date, no, unless you hold a protection certificate."),
         ("Is battery storage compulsory with rooftop solar now?",
          "No national rule requires it. The revised draft consumer rules of 23 November 2026 propose it above a threshold, from 1 April 2028 if they are finalised. Some states act on their own: Chhattisgarh's regulator has set 20% storage for larger projects."),
         ("Did GST or depreciation on solar change in December 2026?",
          "No. GST stays at 5% on solar equipment and a business that owns its plant can still claim 40% depreciation on the written-down value.")],
    sources=src("almm_dec", "almm_dec_pvt", "almm_dec_ktv", "surya_pause", "surya_pause_sq", "surya_reopen", "draft_nov", "draft_nov_bess", "draft_nov_2028", "kusum_fc", "qco_inv2", "dcr_gap", "dcr_gap2", "nm_ka", "nm_gj", "cg_bess", "nm_pb", "assam_aerc", "merc_draft", "mha_border"),
    related=["solar-policy-update-january-2027.html", "almm-list-ii-solar-cells.html", "net-metering-india.html"],
    cases=["project-super-smelters-1980kwp-rooftop-solar.html", "project-koomber-tea-estate-595kwp-solar-cm-inauguration.html", "project-apar-industries-jharsuguda-1-2mwp-rooftop-solar.html"],
    services=["capex-solar-epc.html", "service-rooftop.html", "solar-installation-commissioning.html", "solar-schemes-india.html"],
))

# ======================================================================== cost: no price per watt and no price list here (owner's decision, 23 December 2026)
def _returns():
    """The net-metered plant of every worked example: how many there are, and the shortest and longest payback to the half year."""
    fits = [ST.example_args(e) if e["example"].get("city") else e["example"]["fit"] for e in [IND.TEA] + IND.INDUSTRIES if e.get("example")]
    years = [SD.fit(**f)["nm"]["payback"] for f in fits + [ST.example_args(e) for e in ST.STATES]]
    return len(years), f"{round(min(years) * 2) / 2:g}", f"{round(max(years) * 2) / 2:g}"


RETURNS = _COUNT, _FAST, _SLOW = _returns()

A(dict(
    file="solar-plant-cost-india.html", short="Solar plant cost in India", tag="Cost", date=REVISED, updated=REVISED,
    title="Solar Plant Cost in India: What Decides the Price",
    seo_title="Solar Plant Cost in India, Explained | Arrays Ingenieria",
    desc="What decides the cost of a solar plant in India: roof or ground, location, distance, soil, modules and grid connection, and what a quotation should list.",
    summary="No two solar plants cost the same. What moves the price, what a written quotation should list, how GST and tax work, and what plants earn back.",
    hero=IMG["supersmelters"], keywords=["solar plant cost in India", "solar project cost factors", "solar EPC price", "solar quotation checklist"],
    takeaways=["The price depends on <strong>rooftop or ground mount, location, distance and your site</strong>. We fix it after a survey",
               "Modules with listed Indian cells cost more. Net-metered plants and public sites need them",
               "GST adds about 8.9% on a full contract, and a business can usually claim it back",
               f"In our {_COUNT} worked examples, a net-metered plant pays back in about {_FAST} to {_SLOW} years",
               "Ask every company for the same list of items. Then you are comparing the same plant"],
    sections=[
        dict(h="Why there is no single price", blocks=[
            "Two plants of the same size rarely cost the same. One stands on a strong metal roof next to the main panel. Another needs piling, a long cable and a fence. "
            "A price given without seeing the site is only a guess.",
            "So we study your power bills, your roof or land and your grid connection first. Then we send one written price for the whole job.",
            ("cta", "Want a rough figure first? Our calculator works out a plant size, an investment and the savings from your bill.", "Open the Calculator", "solar-savings-calculator.html"),
        ]),
        dict(h="What changes the price", blocks=[
            "These are the things we look at before we give a firm price.",
            ("table", "What moves the price of a solar plant", ["What", "How it changes the price"],
             [["Rooftop or ground mount", "Usually dearer on the ground. A roof needs no land, fence or piling. On the ground you also pay for levelling, foundations, roads, drains and fencing."],
              ["Location", "Dearer in the hills, on the coast and in cyclone areas. Strong wind needs heavier steel, salt air needs better coating, and hill roads slow every delivery."],
              ["Distance", "Dearer when the road or the cable is long. Modules, steel and crews have to reach you, and the power has to reach your main panel."],
              ["Size", "A small plant costs more for its size. The survey, the drawings and the approvals are nearly as much work as for a large one."],
              ["Type of roof", "Dearer on a flat roof. A metal sheet takes panels on short rails. A flat roof needs tilted frames, and a raised frame that keeps the terrace free needs more steel."],
              ["Soil", "Known only after a soil test. Rock has to be drilled, black cotton soil needs deeper foundations and flood land needs taller ones."],
              ["Modules", "Dearer with listed Indian cells. Net-metered plants and public sites need them."],
              ["Grid connection", "Dearer at high voltage. A small plant joins your own panel. A large one can need a transformer, switchgear and an inspection."],
              ["Battery", "Priced separately. Some states ask for one above a certain size."]], "fit"),
            "Our guides go deeper: <a href=\"rooftop-vs-ground-mount-solar.html\">rooftop or ground mount</a>, <a href=\"almm-list-ii-solar-cells.html\">which plants need listed cells</a> "
            "and <a href=\"battery-storage-with-solar.html\">when a battery pays</a>.",
            ("fig",) + IMG["jayshree"] + ("Ground mount at Jay Shree Tea, Assam: the foundations, the earthwork and the cable route are part of the price.",),
        ]),
        dict(h="What a firm quotation should list", blocks=[
            "Ask every company for the same list. Then you are comparing the same plant.",
            ("ul", ["Modules: make, wattage, number, and whether the cells are on the approved list",
                    "Inverters: make, rating and number",
                    "Structure: steel grade, coating and the wind speed it is designed for",
                    "Cables, combiner boxes, earthing and lightning protection",
                    "Foundations, roof walkways, skylight mesh and fencing, where the site needs them",
                    "Transport, unloading and insurance",
                    "Approvals, inspection fees and the net meter",
                    "Testing, commissioning and handover papers",
                    "Expected units in the first year, and the warranties",
                    "GST, shown on its own line"]),
            ("warn", "If a price looks too low", "Ask what is missing. Thin cable, light steel, no lightning protection or missing approvals make a quotation look cheap, and cost you more later."),
            "Our <a href=\"choose-solar-epc-partner.html\">12 questions for a solar company</a> cover the rest.",
        ]),
        dict(h="What the plant earns back", blocks=[
            "The price is half the answer. The other half is the power you stop buying. These sites come from our industry pages.",
            ("examples", "Worked examples with a net meter, before tax",
             ["solar-for-textile-mills.html", "solar-for-automotive-tyre-plants.html", "solar-for-plastics-rubber.html", "solar-for-paper-printing-packaging.html", "solar-for-tea-estates.html",
              "solar-for-cold-storage.html", "solar-for-offices-malls-retail.html", "solar-for-hospitals.html", "solar-for-hotels-resorts.html", "solar-for-warehouses-logistics.html",
              "solar-for-schools-universities.html", "solar-for-msme-factories.html"]),
            "Your tariff, your working days and your daytime load decide the result. <a href=\"industries.html\">Find your industry</a> or <a href=\"where-we-work.html\">your state</a> to see the full sums.",
        ]),
        dict(h="GST and tax", blocks=[
            ("ul", ["<strong>GST:</strong> 5% on solar equipment and 18% on services, which comes to about 8.9% on a full contract. A business can usually claim it back. <a href=\"gst-on-solar-india.html\">How GST on solar works</a>.",
                    "<strong>Depreciation:</strong> a business that owns the plant can write off 40% a year, which cuts its income tax. <a href=\"accelerated-depreciation-solar.html\">See the depreciation guide</a>.",
                    "<strong>Paying per unit instead:</strong> under OPEX a developer pays for the plant and sells you the power. We build plants that you own. <a href=\"capex-vs-opex-solar.html\">Compare the two</a>."]),
            "None of this is in the payback figures above.",
        ]),
        dict(h="Solar for a house", blocks=[
            "A home plant is small, so it costs more for its size. We look at your roof and your bill before we give you a price.",
            "The central subsidy for homes, PM Surya Ghar, takes new applications again from 4 January 2027. Leave your details and we will call you. "
            "<a href=\"pm-surya-ghar-subsidy.html\">Read how the subsidy works</a>.",
            ("cta", "Planning solar for your home? Leave your details and we will call you.", "Leave Your Details", "/free-solar-quote/#segment=home&amp;scheme=pm-surya-ghar"),
        ]),
    ],
    faq=[("How much does a solar plant cost in India?",
          "It depends on rooftop or ground mount, the location, the distance, the soil and the grid connection. Our <a href=\"solar-savings-calculator.html\">savings calculator</a> gives a rough "
          "figure from your bill. For a firm price we study the site first, then quote in writing."),
         ("Is ground mount dearer than rooftop?",
          "Usually, at the same size, because you also pay for levelling, foundations, roads, drains and fencing. On large plants the scale can close the gap."),
         ("Why does the final price need a survey?",
          "Because the roof, the soil, the cable route, the distance and the wind all change it. We visit and measure first, then quote in writing."),
         ("Do the estimates on this site include GST, land or a battery?",
          "No. The calculator and the worked examples are before GST. They leave out land, batteries, finance and tax benefits."),
         ("Does a solar plant for a house cost more for its size?",
          "Usually, because the plant is small. Leave your details and we will look at your roof.")],
    sources=src("dcr_gap", "almm_dec", "gst", "gst_hc"),
    related=["capex-vs-opex-solar.html", "gst-on-solar-india.html", "rooftop-vs-ground-mount-solar.html"],
    cases=["project-super-smelters-1980kwp-rooftop-solar.html", "project-jayshree-tea-1mw-solar-assam.html", "project-tcpl-vaishali-319kwp-rooftop-solar.html"],
    services=["capex-solar-epc.html", "service-epc.html", "solar-questionnaire.html"],
))

# ======================================================================== 1
A(dict(
    file="india-solar-capacity-2026.html", short="India solar capacity 2026", tag="Market Update", date="2026-10-02", updated=RECHECKED,
    old_ids=["india-solar-2026"],
    title="India's Solar Capacity in 2026: 180 GW and What It Means for Your Business",
    seo_title="India Solar Capacity 2026: 180 GW | Arrays Ingenieria",
    desc="India reached 180.54 GW of solar by 30 November 2026. State-wise figures, the rooftop boom, and what the growth means for a business planning solar.",
    summary="MNRE data put India's solar fleet at 180.54 GW on 30 November 2026. Where the growth is, which states lead, why rooftop and C&I solar are surging, and how to plan a plant in a crowded market.",
    hero=IMG["utility"], keywords=["India solar capacity 2026", "MNRE solar data", "rooftop solar India", "500 GW target", "solar EPC India"],
    takeaways=["India had <strong>180.54 GW</strong> of solar on 30 November 2026, per MNRE's physical-progress data",
               "About 44.7 GW was added in the first eleven months of 2026, and 30.28 GW between April and November",
               "Grid-connected rooftop solar has reached 38.50 GW; ground-mounted plants make up 129.64 GW",
               "Rajasthan, Gujarat and Maharashtra hold more than half of the total; eastern states have the most room to grow",
               "Renewables including large hydro total about 310 GW, on the road to 500 GW of non-fossil capacity by 2030",
               "The scarce resource is now skilled installation and commissioning: book your EPC partner and approvals early"],
    sections=[
        dict(h="The numbers in one place", blocks=[
            "India's solar build-out keeps setting records. The Ministry of New and Renewable Energy (MNRE) publishes cumulative installed "
            "capacity every month, and its table for <strong>30 November 2026</strong> shows <strong>180.54 GW</strong> of solar. "
            "That is up from 150.26 GW on 31 March 2026 and 171.05 GW on 30 September 2026. November alone added about 6 GW, and about "
            "44.7 GW was added in the first eleven months of the calendar year.",
            ("stats", [("180.54 GW", "Solar installed, 30 Nov 2026"), ("129.64 GW", "Ground-mounted plants"), ("38.50 GW", "Grid-connected rooftop"),
                       ("~310 GW", "Renewable capacity incl. large hydro (MNRE)")]),
            ("table", "India's solar capacity by segment, cumulative as on 30 November 2026 (MNRE)",
             ["Segment", "Installed capacity", "What it covers"],
             [["Ground-mounted solar", "129.64 GW", "Utility-scale parks and open-access or captive plants on land"],
              ["Grid-connected rooftop", "38.50 GW", "Homes, factories, warehouses, institutions and commercial buildings"],
              ["Hybrid projects (solar part)", "5.77 GW", "Solar in wind-solar hybrid projects"],
              ["Off-grid solar", "6.63 GW", "Solar pumps, mini-grids and standalone systems"],
              ["<strong>Total solar</strong>", "<strong>180.54 GW</strong>", "All of the above"]]),
            "Two trends stand out. Rooftop solar, long the laggard, has accelerated sharply thanks to PM Surya Ghar for homes and to "
            "factories and commercial buildings cutting their power bills. And ground-mounted plants keep growing through utility tenders "
            "and through companies building captive and open-access plants for their own use.",
        ]),
        dict(h="Solar capacity by state", blocks=[
            "MNRE's state-wise table shows how uneven the build-out still is. Three states hold more than half of the national total. West Bengal, "
            "Bihar, Jharkhand and Odisha together have about 3 GW, under 2% of it, although they are home to much of India's heavy industry.",
            state_table(["Rajasthan", "Gujarat", "Maharashtra", "Tamil Nadu", "Karnataka", "Andhra Pradesh", "Uttar Pradesh", "Madhya Pradesh", "Telangana",
                         "Kerala", "Haryana", "Chhattisgarh", "Punjab", "Odisha", "Uttarakhand", "Assam", "Bihar", "Delhi", "West Bengal", "Jharkhand"]),
            "For every state's DISCOMs, regulator and rules, see <a href=\"where-we-work.html#states\">solar by state</a>.",
        ]),
        dict(h="Why India is building so fast", blocks=[
            "The direction is set at the highest level. At COP26 in Glasgow in 2021 the Prime Minister announced the <strong>Panchamrit</strong> "
            "commitments, the first of which is <strong>500 GW of non-fossil electricity capacity by 2030</strong>. Non-fossil sources passed "
            "half of India's installed power capacity in June 2025, five years ahead of the original goal.",
            "Policy then makes solar cheaper and easier to adopt:",
            ("ul", ["<strong>GST on solar equipment fell from 12% to 5%</strong> from 22 September 2025, lowering the upfront cost of every plant (see <a href=\"gst-on-solar-india.html\">our GST guide</a>).",
                    "<strong>Accelerated depreciation</strong> lets a business that owns its plant write off the cost quickly (see <a href=\"accelerated-depreciation-solar.html\">depreciation explained</a>).",
                    "<strong>PM Surya Ghar</strong> subsidises rooftop solar for homes and <strong>PM-KUSUM</strong> solarises farms and feeders.",
                    "<strong>Green Energy Open Access</strong> rules let consumers with as little as 100 kW of load buy green power from plants elsewhere.",
                    "<strong>ALMM</strong> and import duties steer buyers towards Indian-made modules and, since 1 June 2026, Indian-made cells."]),
            "For a business the economics are now simple: a well-built plant on your own roof or land produces power for 25 years at a cost "
            "per unit well below most commercial and industrial grid tariffs, and the cost of the plant is recovered in a few years.",
        ]),
        dict(h="Where the growth is coming from", blocks=[
            ("h3", "Utility-scale parks and tenders"),
            "Large solar parks, such as the 300 MW SECI project at Koppal in Karnataka where Arrays Ingenieria has done pile foundations and DC "
            "installation, still account for most new megawatts. New tenders increasingly ask for co-located battery storage (see "
            "<a href=\"battery-storage-with-solar.html\">storage with solar</a>).",
            ("h3", "Commercial and industrial (C&I) rooftops"),
            "Factories with large sheet roofs are among the best sites in the country: the roof already exists, consumption is during the day "
            "and tariffs are high. Our rooftop work runs from small commercial roofs to multi-megawatt industrial sheds, at "
            "smelters, steel and textile plants, consumer-goods units and retail warehouses.",
            ("fig",) + IMG["supersmelters"] + ("The 1980.3 kWp sheet-roof plant at Super Smelters, Jamuria, West Bengal, installed and commissioned by Arrays Ingenieria with Tata Power Solar.",),
            ("h3", "Tea estates and agro-industry"),
            "Assam's tea gardens have become a solar story of their own: estates with steady daytime factory load, diesel-generator back-up and "
            "spare land are building ground-mount plants. The Chief Minister of Assam inaugurated our 595 kWp plant at Koomber Tea Estate on "
            "1 October 2026 (see <a href=\"solar-for-assam-tea-estates-guide.html\">solar for Assam's tea estates</a>).",
        ]),
        dict(h="What this means if you are planning a plant", blocks=[
            "Record volumes are good news for prices and choice, but they create bottlenecks in three places:",
            ("ol", ["<strong>Skilled installation crews.</strong> Experienced installation & commissioning teams, piling rigs and supervisors are booked months ahead in the peak season.",
                    "<strong>Approvals.</strong> DISCOM feasibility, net-metering or open-access approval and the Electrical Inspector's (CEIG) inspection all take time, and queues grow when everyone builds at once.",
                    "<strong>Compliant equipment.</strong> ALMM-listed modules (with List-II cells for covered projects) and BIS-certified inverters must be specified and documented from the start."]),
            "The practical answer is to start early and choose a partner who has done the work before, at scale and with documents to show "
            "for it. Ask for case studies, client certificates and references; our checklist of <a href=\"choose-solar-epc-partner.html\">12 questions "
            "to ask a solar EPC</a> is a good place to start.",
            ("cta", "Planning a rooftop or ground-mount plant for 2026-27? Our engineers will size it, cost it and map the approvals for you."),
        ]),
        dict(h="How Arrays Ingenieria fits in", blocks=[
            "Arrays Ingenieria is a solar EPC and installation & commissioning (I&C) company, and our entire team is ex-army. We build on the CAPEX model, "
            "where you own the plant, and we work as the installation partner for EPC majors and developers. Our work runs Pan-India: tea-estate "
            "ground-mount plants in Assam, industrial rooftops in West Bengal, Odisha, Bihar, Haryana and Uttarakhand, and piling, fencing "
            "and civil works on utility-scale projects.",
            ("fig",) + IMG["koomber_ribbon"] + ("The Chief Minister of Assam inaugurates the 595 kWp Koomber Tea Estate plant on 1 October 2026, installed by Arrays Ingenieria under the Goodricke programme with Tata Power Renewable Energy and Sustvest.",),
        ]),
    ],
    faq=[("How much solar capacity does India have in 2026?",
          "MNRE's physical-progress data show 180.54 GW of solar installed as on 30 November 2026: 129.64 GW ground-mounted, 38.50 GW grid-connected rooftop, 5.77 GW in hybrid projects and 6.63 GW off-grid."),
         ("Which state has the most solar in India?",
          "Rajasthan, with 46.39 GW on 30 November 2026, followed by Gujarat with 37.11 GW. Maharashtra had 20.65 GW on 31 October 2026. Gujarat leads in grid-connected rooftop solar with 8.95 GW."),
         ("What is India's renewable energy target for 2030?",
          "500 GW of non-fossil fuel electricity capacity by 2030, the first of the Panchamrit commitments the Prime Minister announced at COP26 in 2021."),
         ("Is it a good time for a business to install solar?",
          "For most commercial and industrial consumers, yes: GST on solar equipment is 5%, a business owner can claim accelerated depreciation, and a well-built plant generates for 25 years at a cost per unit below typical C&I tariffs. Book installation crews and approvals early because demand is high."),
         ("Where can I check the latest official solar figures?",
          "MNRE publishes cumulative installed capacity every month on its physical-progress page (mnre.gov.in). PIB press releases summarise the milestones.")],
    sources=src("mnre_progress", "mnre_nov", "re_nov", "mnre_state", "mnre_state_oct", "pib_re", "cop26"),
    related=["gst-on-solar-india.html", "capex-vs-opex-solar.html", "choose-solar-epc-partner.html"],
    cases=["project-koomber-tea-estate-595kwp-solar-cm-inauguration.html", "project-super-smelters-1980kwp-rooftop-solar.html", "project-seci-300mw-koppal-pile-foundation.html"],
    services=["capex-solar-epc.html", "solar-installation-commissioning.html", "service-ground-mount.html", "service-rooftop.html"],
))

# ======================================================================== 2
A(dict(
    file="gst-on-solar-india.html", short="GST on solar 2026", tag="Tax", date="2026-10-02", updated=RECHECKED,
    old_ids=["gst-on-solar-5-percent"],
    title="GST on Solar in India (2027): 5% on Equipment, About 8.9% on EPC Contracts",
    seo_title="GST on Solar in India 2027: 5% Rate | Arrays Ingenieria",
    desc="GST on solar modules is 5% since 22 September 2025. How the 70:30 rule puts EPC contracts near 8.9%, input tax credit and a worked example.",
    summary="The GST Council cut GST on solar devices from 12% to 5% from 22 September 2025. How it applies to modules, inverters and full EPC contracts, what the 70:30 rule means, and how much a plant saves.",
    hero=IMG["rooftop"], keywords=["GST on solar panels", "GST on solar EPC", "70:30 GST solar", "solar HSN code", "GST rate solar 2026"],
    takeaways=["GST on solar cells, modules and specified renewable-energy devices is <strong>5%</strong>, cut from 12% with effect from <strong>22 September 2025</strong>",
               "For a solar plant supplied with installation services, a deemed <strong>70% goods : 30% services</strong> split applies, which works out to about <strong>8.9%</strong> overall",
               "The Andhra Pradesh High Court (December 2025) upheld the 70:30 method for a solar EPC contract and set aside an 18% assessment",
               "A business using the plant for taxable supplies can usually claim input tax credit: confirm with your tax adviser",
               "On a Rs 1 crore plant the cut is worth roughly Rs 2.5 lakh to Rs 4.9 lakh, depending on how the contract is structured"],
    sections=[
        dict(h="What changed and when", blocks=[
            "At its <strong>56th meeting on 3 September 2025</strong>, the GST Council cut the rate on solar cells, solar modules and other "
            "renewable-energy devices from <strong>12% to 5%</strong>, effective <strong>22 September 2025</strong>. It was part of a wider "
            "rate rationalisation, and for solar it reversed the increase from 5% to 12% made in 2021.",
            "Because equipment is the largest part of what a solar plant costs, the cut flows almost directly into a lower project price and "
            "a shorter payback.",
            ("table", "GST on common solar items after 22 September 2025",
             ["Item", "Typical HSN", "GST rate"],
             [["Solar PV cells and modules", "8541", "5%"],
              ["Solar power generators and specified parts (as listed in the rate notification), such as grid-tie inverters for solar systems", "8501 / 8504", "5% where covered by the solar-devices entry"],
              ["Installation, civil and electrical services supplied on their own", "9954 / 9987", "18%"],
              ["Solar plant supplied with services (EPC), deemed split", "Mixed", "70% at 5% + 30% at 18% = about 8.9%"]]),
            ("warn", "Check the exact entry",
             "Whether a particular component (structures, cables, batteries, monitoring hardware) falls under the 5% solar-devices entry depends on the "
             "wording of the rate notification and how the item is supplied. Your supplier's invoice and your tax adviser should agree on the HSN."),
        ]),
        dict(h="How GST works on a full EPC contract: the 70:30 rule", blocks=[
            "Most plants are bought as a package: modules, inverters, structures and cables plus the design, installation and commissioning. "
            "Since 2019 the GST rules have deemed such a supply of a solar power generating system with services to be <strong>70% goods and "
            "30% services</strong>. The goods part is taxed at the solar rate and the services part at 18%.",
            ("table", "Effective GST on a solar EPC contract under the 70:30 rule",
             ["Period", "Goods (70%)", "Services (30%)", "Effective rate"],
             [["Before 1 Oct 2021", "5%", "18%", "8.9%"],
              ["1 Oct 2021 to 21 Sep 2025", "12%", "18%", "13.8%"],
              ["From 22 Sep 2025", "5%", "18%", "<strong>8.9%</strong>"]]),
            "Tax officers have sometimes argued that a solar EPC contract is a works contract for immovable property taxable at 18% in full. "
            "In <strong>December 2025 the Andhra Pradesh High Court</strong>, in a case brought by a module maker and EPC company, held that the "
            "70:30 formula applies to such a contract and directed the tax to be recomputed at about 8.9%. The judgment is binding only in that "
            "state, but it is persuasive elsewhere.",
            ("note", "Our practice",
             "We set out supply and services clearly in every CAPEX contract and invoice them in line with the applicable rule, so the tax treatment "
             "is transparent from the quotation onwards."),
        ]),
        dict(h="Input tax credit: can your business claim the GST back?", blocks=[
            "A registered business that uses the solar plant in the course of making taxable supplies (a factory, a warehouse, a tea factory "
            "selling made tea) can generally claim input tax credit on the GST paid on the plant, treating it as a capital good. That makes the "
            "GST itself largely a cash-flow item rather than a cost.",
            "Credit can be restricted where the power is used for exempt supplies, where the plant is treated as immovable property under your "
            "facts, or where the books treat it in a particular way. The rules are nuanced, so confirm the position for your business with your "
            "chartered accountant before you budget the project.",
        ]),
        dict(h="Worked example: what the cut saves on a Rs 1 crore plant", blocks=[
            "Take a commercial plant whose pre-tax contract value is <strong>Rs 1 crore</strong>.",
            ("table", "GST payable on a Rs 1 crore solar EPC contract (illustrative)",
             ["Scenario", "Rate applied", "GST before the cut", "GST after the cut", "Saving"],
             [["EPC contract, 70:30 rule", "13.8% to 8.9%", "Rs 13.8 lakh", "Rs 8.9 lakh", "<strong>Rs 4.9 lakh</strong>"],
              ["Equipment only (installation billed separately)", "12% to 5% on Rs 70 lakh", "Rs 8.4 lakh", "Rs 3.5 lakh", "<strong>Rs 4.9 lakh</strong>"],
              ["Modules only (about 35-40% of cost)", "12% to 5% on Rs 37.5 lakh", "Rs 4.5 lakh", "Rs 1.9 lakh", "Rs 2.6 lakh"]]),
            "For a business that cannot claim input tax credit, the saving is a straight reduction in project cost. For one that can, it reduces "
            "the cash locked up until the credit is used. Either way, payback improves.",
            ("cta", "Want a quotation with the 5% rate and the 70:30 split shown line by line? Tell us about your site."),
        ]),
        dict(h="Other taxes that affect a solar project", blocks=[
            ("ul", ["<strong>Customs duty</strong> on imported cells and modules (see <a href=\"solar-import-duty-india.html\">solar import duty in 2027</a>).",
                    "<strong>Accelerated depreciation</strong> on the plant for a business owner (see <a href=\"accelerated-depreciation-solar.html\">our depreciation guide</a>).",
                    "<strong>Electricity duty</strong> on self-consumed power, which some states levy or waive for captive solar under their solar policies.",
                    "<strong>Open-access charges</strong> if the plant is off-site (see <a href=\"green-energy-open-access.html\">Green Energy Open Access</a>)."]),
        ]),
    ],
    faq=[("What is the GST rate on solar panels in 2027?",
          "5%. The GST Council cut the rate on solar cells, modules and other specified renewable-energy devices from 12% to 5% with effect from 22 September 2025."),
         ("What is the GST on a solar EPC contract?",
          "Where a solar power generating system is supplied with installation services, 70% of the value is treated as goods (5%) and 30% as services (18%), an effective rate of about 8.9%."),
         ("Is the 70:30 rule upheld by the courts?",
          "In December 2025 the Andhra Pradesh High Court held that the 70:30 formula applies to a solar EPC contract and set aside an 18% assessment. It is binding in Andhra Pradesh and persuasive elsewhere."),
         ("Can my company claim input tax credit on a solar plant?",
          "Usually yes, if the plant is used in making taxable supplies and is treated as a capital good in your books. Restrictions can apply, so confirm with your chartered accountant."),
         ("Does GST apply to O&M and module cleaning services?",
          "Yes. Standalone services such as operation and maintenance or module cleaning are generally taxed at 18%.")],
    sources=src("gst", "gst_hsn", "gst_hc"),
    related=["accelerated-depreciation-solar.html", "solar-import-duty-india.html", "capex-vs-opex-solar.html"],
    cases=["project-super-smelters-1980kwp-rooftop-solar.html", "project-jayshree-tea-1mw-solar-assam.html"],
    services=["capex-solar-epc.html", "service-epc.html"],
))

# ======================================================================== 3
A(dict(
    file="almm-list-ii-solar-cells.html", short="ALMM List-II (cells)", tag="Policy", date="2026-10-02", updated=NEWYEAR,
    old_ids=["almm-list-ii-solar-cells"],
    title="ALMM List-I and List-II Explained: The Made-in-India Rule for Solar Modules and Cells",
    seo_title="ALMM List-II for Solar Cells 2027 | Arrays Ingenieria",
    desc="ALMM List-II binds net-metering and open-access solar plants commissioned after 31 December 2026. Exemptions, new efficiency limits, how to comply.",
    summary="MNRE's Approved List of Models and Manufacturers now covers solar cells as well as modules. What applies from 1 January 2027 to net-metering and open-access plants, why behind-the-meter captive plants are outside the lists, the new efficiency limits from April, and how to stay compliant.",
    hero=IMG["cm_modules"], keywords=["ALMM List-II", "ALMM solar cells", "ALMM 31 December 2026", "ALMM module efficiency 2027", "behind the meter solar ALMM", "DCR solar modules", "ALMM solar inverters draft"],
    takeaways=["ALMM List-I covers solar <strong>modules</strong>; List-II, for solar <strong>cells</strong>, applies from <strong>1 June 2026</strong>",
               "Covered projects must use List-I modules that are themselves made with List-II cells",
               "Net-metering and open-access plants commissioned by <strong>31 December 2026</strong> may use modules with other cells; plants commissioned later need List-II cells. MNRE's memorandum of <strong>16 December 2026</strong> gives no blanket extension",
               "Investments already made can be protected case by case: claims close on <strong>15 January 2027</strong>, on NISE's DCR portal only",
               "From <strong>1 April 2027</strong> a module needs at least 20.5% efficiency for rooftops, or 21% for large plants, to enter List-I",
               "Private <strong>behind-the-meter</strong> plants used only for captive consumption are outside both lists",
               "A third list, for ingots and wafers, applies from 1 June 2028",
               "Ask for the ALMM listing, the model number and the cell source in writing before you order modules"],
    sections=[
        dict(h="What ALMM is and why it exists", blocks=[
            "The <strong>Approved List of Models and Manufacturers (ALMM)</strong> is a register kept by the Ministry of New and Renewable "
            "Energy. Only the module models and manufacturers on it may be used in the projects the ALMM Order covers. MNRE issued the order "
            "in 2019 to make sure that solar plants built with public support or for public utilities use reliable equipment from verified "
            "factories, and to build up manufacturing in India.",
            "Until 2026 the order had one list, <strong>List-I for solar PV modules</strong>. MNRE then amended the ALMM Order 2019 to add "
            "<strong>List-II for solar PV cells</strong>, with effect from <strong>1 June 2026</strong>.",
        ]),
        dict(h="List-I and List-II side by side", blocks=[
            ("table", "The ALMM lists in 2026",
             ["List", "Covers", "In force from", "What a covered project must do"],
             [["List-I", "Solar PV modules (model and factory)", "2021 (original order of 2019)", "Use only modules from List-I"],
              ["List-II", "Solar PV cells (manufacturer and factory)", "1 June 2026", "Use List-I modules made with List-II cells"],
              ["List-III", "Ingots and wafers", "1 June 2028, per MNRE's March 2026 amendment", "Plan for it in projects due for commissioning from mid-2028"]]),
            "In practice List-II means that a covered project needs modules whose <strong>cells were also made in an ALMM-listed Indian "
            "factory</strong>. A module assembled in India from imported cells stays on List-I but no longer satisfies a project that needs "
            "List-II cells.",
        ]),
        dict(h="Does List-II apply to your plant?", blocks=[
            "MNRE's office memorandum of <strong>16 December 2026</strong> settled the position for the plants most businesses build. The test is the "
            "date of <strong>commissioning</strong>, not the date of the order.",
            ("table", "ALMM lists by type of plant, after the December 2026 memorandum",
             ["Your plant", "List-I modules", "List-II cells"],
             [["Net-metering or open-access plant commissioned on or before 31 December 2026", "Yes", "No"],
              ["Net-metering or open-access plant commissioned after 31 December 2026", "Yes", "Yes, unless you hold a protection certificate (see below)"],
              ["Behind-the-meter plant used only for captive consumption, private owner", "No", "No"],
              ["Behind-the-meter plant of a government body or public sector enterprise, commissioned after 31 December 2026", "Yes", "Yes"],
              ["PM Surya Ghar and PM-KUSUM systems", "Yes", "Yes: these schemes ask for Indian cells (DCR)"],
              ["A home that gives up the PM Surya Ghar subsidy (\"Give It Up\")", "Yes", "Not until 31 March 2027. The choice is made on the PM Surya Ghar portal, and no separate claim is needed"],
              ["Projects bid out by government agencies, last bid date on or before 31 August 2025", "Yes", "No"]]),
            ("note", "\"Net metering\" is read widely",
             "In the memorandum the term includes gross metering, net billing, net feed-in, group net metering and virtual net metering. It does not "
             "include behind-the-meter plants, which send nothing to the grid."),
        ]),
        dict(h="If your plant was not commissioned by 31 December 2026", blocks=[
            "There is no general extension. MNRE has opened a limited, case-by-case route for owners who had already committed money:",
            ("ul", ["Projects with <strong>all modules installed</strong> by 31 December 2026 can seek protection.",
                    "Other <strong>open-access</strong> projects need all modules at the site and two of these three: possession of the land, financial closure, connectivity.",
                    "Other <strong>net-metering</strong> projects need a metering application on record, with the modules procured and paid for.",
                    "Claims go through <strong>NISE's DCR portal by 15 January 2027</strong>, with documents. Applications on paper are not accepted.",
                    "An approved plant gets its own exemption certificate. For net-metering projects it runs until <strong>31 March 2027</strong> or the commissioning date, whichever comes first.",
                    "While a claim is being decided, press reports say the plant may be commissioned with List-I modules for two months after 31 December 2026."]),
            ("warn", "Read the memorandum before you order",
             "This is our summary of the memorandum and press reports on it, checked on 30 December 2026. The memorandum itself, linked under Sources, decides. If your plant "
             "will be commissioned in 2027 on net metering or open access, specify List-II cells now."),
        ]),
        dict(h="From 1 April 2027: higher efficiency for List-I", blocks=[
            "In December 2026 MNRE also raised the lowest efficiency that a crystalline-silicon module needs to enter List-I.",
            ("table", "Lowest module efficiency for ALMM List-I",
             ["Use", "Now", "From 1 April 2027", "From 1 January 2029"],
             [["Rooftops and solar pumps", "19.5%", "20.5%", "22.5%"],
              ["Large and grid-scale plants", "20%", "21%", "23%"]]),
            "Models below 20% that are already listed come off the list on 1 April 2028, or when their listing runs out if that is sooner. "
            "So when you buy, ask two things: is the model on List-I today, and until when is its listing valid?",
        ]),
        dict(h="Next in line: a list for inverters", blocks=[
            "On 17 December 2026 MNRE published a <strong>draft</strong> order that would bring solar inverters under ALMM. It covers string, central, hybrid and grid-forming inverters, "
            "in two bands: up to 100 kW and above. Standalone inverters are left out. Local requirements would start on 31 December 2027. Comments were due by 31 December 2026.",
            "It is not a rule yet, so it changes nothing for a plant ordered today. It is a reason to buy inverters from makers with a factory and service in India.",
        ]),
        dict(h="What it means for price and supply", blocks=[
            "Cell capacity on List-II has grown to about 45 GW, but it is still smaller than module capacity, so modules with domestic cells (often "
            "called DCR modules) carry a premium over modules with imported cells. Lead times can also be longer in peak months.",
            "Plan for it: fix the module specification at the design stage, get written confirmation of the ALMM listing and cell source from "
            "the supplier, and lock delivery dates into the project schedule.",
        ]),
        dict(h="How to check compliance before you order", blocks=[
            ("steps", [("Find the list", "Download the current List-I and List-II from MNRE's ALMM pages; the lists are updated regularly."),
                       ("Match the model", "Check the exact module model number, wattage and factory address against List-I."),
                       ("Trace the cells", "Ask the module maker for the cell manufacturer and factory, and check it against List-II."),
                       ("Keep the paper trail", "Keep invoices, the ALMM extract and the maker's declaration. DISCOMs, scheme portals and inspectors can ask for them."),
                       ("Inspect on delivery", "Match nameplates and serial numbers on site with the documents before installation starts.")]),
            ("fig",) + IMG["bp_modules"] + ("Modules on a ground-mount tea-estate plant in Assam. On every project we match nameplates and documents to the specification before installation.",),
            "Arrays Ingenieria does not manufacture modules or inverters. On CAPEX projects we specify ALMM-listed or client-approved makes, and on "
            "installation contracts we check and record what arrives on site, so the documents are ready when the DISCOM or inspector asks.",
        ]),
    ],
    faq=[("What is ALMM List-II?",
          "The list of approved solar cell manufacturers, added to MNRE's ALMM Order 2019. From 1 June 2026 covered projects must use List-I modules that are made with List-II cells. Net-metering and open-access plants commissioned on or before 31 December 2026 are exempt from the cell requirement."),
         ("Is ALMM mandatory for rooftop solar?",
          "Yes, if the plant is on net metering, net billing or gross metering, or was built under a scheme such as PM Surya Ghar. A private behind-the-meter plant that uses all its power on site is outside the lists, though many owners choose ALMM equipment anyway."),
         ("Has the ALMM List-II deadline been extended beyond 31 December 2026?",
          "No. MNRE's memorandum of 16 December 2026 gives no blanket extension. Owners who had already committed money can apply for case-by-case protection on the NISE portal by 15 January 2027."),
         ("Does ALMM apply to a captive solar plant in a factory?",
          "Not if the plant is behind the meter, privately owned and used only for the factory's own consumption. If it is connected under net metering or open access, both lists apply once it is commissioned after 31 December 2026."),
         ("What are DCR modules?",
          "Domestic Content Requirement modules: modules made with Indian cells. Schemes such as PM Surya Ghar and PM-KUSUM require them."),
         ("Will there be an ALMM list for wafers?",
          "Yes. MNRE's March 2026 amendment adds List-III for ingots and wafers, with effect from 1 June 2028."),
         ("What module efficiency does ALMM ask for in 2027?",
          "From 1 April 2027 a crystalline-silicon module needs at least 20.5% for rooftops and solar pumps, and 21% for large plants, to enter List-I. Until then the limits are 19.5% and 20%."),
         ("Are solar inverters under ALMM?",
          "Not yet. MNRE published a draft on 17 December 2026 that would add a list for inverters, with local requirements from 31 December 2027.")],
    sources=src("almm_dec", "almm_claims", "almm_case", "almm_give", "almm_eff", "almm_eff2", "almm_inv", "almm_inv2", "almm_dec_pvt", "almm_dec_ktv", "almm_jul", "almm", "almm_iii", "almm_45"),
    related=["solar-policy-update-january-2027.html", "solar-import-duty-india.html", "net-metering-india.html"],
    cases=["project-koomber-tea-estate-595kwp-solar-cm-inauguration.html", "project-barpatra-tea-estate-230kw-solar.html"],
    services=["capex-solar-epc.html", "service-epc.html"],
))

# ======================================================================== 4
A(dict(
    file="solar-import-duty-india.html", short="Solar import duty 2026", tag="Policy", date=UPDATED, updated=RECHECKED,
    title="Solar Import Duty in India (2027): Customs on Modules and Cells, and What Budget 2026-27 Changed",
    seo_title="Solar Import Duty in India 2027 | Arrays Ingenieria",
    desc="Customs duty on imported solar modules and cells in 2026: BCD at 20% plus AIDC, Budget 2026-27 changes, anti-dumping and what buyers should do.",
    summary="Customs duty on imported solar equipment was restructured in Budget 2025-26 and adjusted again in Budget 2026-27. The rates, the reasoning, and how they shape module prices and your choice of supplier.",
    hero=IMG["bp_modules"], keywords=["solar import duty India", "BCD solar modules", "AIDC solar", "customs duty solar cells 2026", "Budget 2026-27 solar"],
    takeaways=["Budget 2025-26 cut Basic Customs Duty (BCD) on modules from 40% to 20% and on cells from 25% to 20%, and added an Agriculture Infrastructure and Development Cess (AIDC)",
               "With AIDC, the combined duty on imported modules stays around 40% and on cells around 27.5%, so domestic equipment keeps its edge",
               "Budget 2026-27 removed duty on an input for solar glass and let certain wafer-input exemptions lapse from 1 April 2026",
               "Anti-dumping duty on Chinese-origin cells was recommended in September 2025; we had found no notification imposing it when we checked on 22 December 2026",
               "Together with ALMM, the duty structure means most C&I and scheme projects now use Indian-made modules"],
    sections=[
        dict(h="Why import duty matters for a solar plant", blocks=[
            "Modules are the single biggest equipment cost in a solar plant, and much of the world's module and cell supply is made in China. "
            "India uses customs duty, together with the <a href=\"almm-list-ii-solar-cells.html\">ALMM lists</a> and production-linked incentives, "
            "to make Indian manufacturing competitive. For a buyer, duty decides whether an imported module is cheaper than an Indian one once it "
            "lands, and therefore what your plant costs.",
        ]),
        dict(h="The rates after Budget 2025-26", blocks=[
            "The Union Budget presented on 1 February 2025 reorganised the duty on solar cells and modules. The headline BCD rate came down, but "
            "a cess was added so that the total protection stayed broadly the same.",
            ("table", "Customs duty on imported solar cells and modules (after Budget 2025-26)",
             ["Item", "BCD before", "BCD after", "AIDC added", "Combined, approximately"],
             [["Solar PV modules", "40%", "20%", "20%", "About 40% (plus social welfare surcharge where applicable)"],
              ["Solar PV cells", "25%", "20%", "7.5%", "About 27.5%"]]),
            ("note", "Why restructure at all?",
             "Moving part of the duty into a cess changes how revenue is shared between the Centre and the states and how some exemptions apply, "
             "while keeping the price signal for importers roughly where it was."),
        ]),
        dict(h="What Budget 2026-27 changed", blocks=[
            "The Budget presented on 1 February 2026 did not change the headline rates on modules and cells. It focused on the supply chain:",
            ("ul", ["It removed the basic customs duty on <strong>sodium antimonate</strong>, an input used to make solar glass in India.",
                    "Commentary on the Budget notes that BCD exemptions on <strong>silicon for un-diffused wafers</strong> and related inputs were allowed to lapse from 1 April 2026, as India builds its own wafer capacity.",
                    "It extended relief on equipment for lithium-ion battery cell manufacturing and critical-mineral processing, which matters for storage."]),
        ]),
        dict(h="Anti-dumping and other trade remedies", blocks=[
            "Beyond customs duty, India can impose anti-dumping duty when imports are sold below fair value. On 30 September 2025 the Directorate "
            "General of Trade Remedies (DGTR) recommended anti-dumping duty on solar cells of Chinese origin for three years, at <strong>0%, 23% or "
            "30%</strong> depending on the producer. The duty applies only once the Finance Ministry notifies it. When we checked on 22 December 2026 we "
            "had not found such a notification, so confirm the current status with your customs broker before you place an import order.",
        ]),
        dict(h="What this means for buyers", blocks=[
            ("table", "Imported versus Indian modules for common project types, from January 2027",
             ["Project type", "Domestic (ALMM / DCR) modules required?", "Practical choice"],
             [["PM Surya Ghar, PM-KUSUM", "Yes, DCR", "Indian modules with Indian cells"],
              ["Government and DISCOM-linked projects", "Yes, ALMM List-I with List-II cells", "Indian modules with Indian cells"],
              ["Net-metering and open-access C&I plants", "Yes, ALMM List-I; List-II cells too if commissioned after 31 December 2026", "Indian modules with Indian cells"],
              ["Private behind-the-meter captive plants", "No, per MNRE's December 2026 memorandum", "Compare landed cost, warranty and documentation"]]),
            "For most commercial and industrial buyers the decision has shifted firmly towards Indian modules: duty and cess close much of the "
            "price gap, ALMM makes them mandatory for many connections, and service and warranty claims are simpler with a manufacturer in India.",
            ("cta", "Not sure which module route suits your project? We will compare options and paperwork before you commit."),
        ]),
    ],
    faq=[("What is the customs duty on solar panels in India in 2027?",
          "After Budget 2025-26, BCD on modules is 20% with a 20% AIDC added, a combined level of about 40%. Budget 2026-27 did not change these headline rates."),
         ("What is the duty on imported solar cells?",
          "BCD of 20% plus 7.5% AIDC, about 27.5% combined, after Budget 2025-26."),
         ("Is there anti-dumping duty on Chinese solar modules?",
          "DGTR recommended anti-dumping duty on Chinese-origin cells on 30 September 2025, at 0%, 23% or 30% by producer. We had found no Finance Ministry notification imposing it when we checked on 22 December 2026. Confirm the status before importing."),
         ("Do I have to use Indian modules?",
          "For scheme-backed and government-linked projects, and for net-metering and open-access plants commissioned after 31 December 2026, yes: List-I modules with List-II cells. A private behind-the-meter captive plant is outside the lists; compare landed cost, warranty and documentation.")],
    sources=src("budget25", "budget26", "china_brief", "add_dgtr", "almm_dec", "almm"),
    related=["almm-list-ii-solar-cells.html", "gst-on-solar-india.html", "india-solar-capacity-2026.html"],
    cases=["project-super-smelters-1980kwp-rooftop-solar.html"],
    services=["capex-solar-epc.html", "service-epc.html"],
))

# ======================================================================== 5
A(dict(
    file="accelerated-depreciation-solar.html", short="Accelerated depreciation", tag="Tax", date=UPDATED, updated=REVISED,
    title="Accelerated Depreciation on Solar in India: How a Business Recovers the Cost Faster",
    seo_title="Accelerated Depreciation on Solar 2027 | Arrays Ingenieria",
    desc="A business that owns its solar plant can claim 40% depreciation on written-down value. How it works under the Income-tax Act, 2025, with an example.",
    summary="Owning your solar plant lets you write it off at 40% a year on the written-down value. How accelerated depreciation works from April 2026 under the new Income-tax Act, the half-year rule, and a worked example.",
    hero=IMG["supersmelters"], keywords=["accelerated depreciation solar", "40% depreciation solar India", "Income-tax Act 2025 depreciation", "solar tax benefit business", "CAPEX solar tax"],
    takeaways=["Solar power generating systems sit in the renewable-energy block of the depreciation schedule at <strong>40% on the written-down value (WDV)</strong>",
               "The <strong>Income-tax Act, 2025</strong> applies from <strong>1 April 2026</strong>; the 40% rate for qualifying solar assets continues under section 33 and Appendix I of the Income-tax Rules, 2026",
               "Only the <strong>owner</strong> of the plant claims it, which is why it matters for the CAPEX model and not for OPEX or PPA deals",
               "An asset used for less than 180 days in its first year gets half the year's depreciation",
               "On a Rs 1 crore plant, about Rs 78 lakh is written off in the first three full years"],
    sections=[
        dict(h="What accelerated depreciation means", blocks=[
            "Depreciation is the deduction a business takes each year for the wear of an asset it owns. Ordinary plant and machinery is written "
            "off at 15% a year on the written-down value. Renewable-energy devices, including <strong>solar power generating systems</strong>, "
            "are allowed a much higher rate: <strong>40% a year on WDV</strong>. Because the deduction lowers taxable profit, the plant pays "
            "back part of its own cost through tax savings in the first few years.",
        ]),
        dict(h="What changed in April 2026: the Income-tax Act, 2025", blocks=[
            "India's new <strong>Income-tax Act, 2025</strong> replaced the 1961 Act from <strong>1 April 2026</strong>. It uses the idea of a "
            "\"tax year\" and renumbers the sections: the depreciation provision that was Section 32 is now <strong>section 33</strong>, and the rates sit in "
            "<strong>Appendix I of the Income-tax Rules, 2026</strong>. Renewable-energy devices, including the 40% rate for qualifying solar assets, "
            "carry over.",
            ("warn", "Confirm with your chartered accountant",
             "The new Act, its rules and transition provisions decide the exact block, rate and conditions for your assets. Commentators differ on how the "
             "concessional tax regimes and additional depreciation interact with it. Matters for "
             "years before 1 April 2026 stay under the 1961 Act. Check your position before you rely on the figures in this guide."),
        ]),
        dict(h="Who can claim it", blocks=[
            ("ul", ["The <strong>owner</strong> of the plant, using it for business: a factory, warehouse, hospital, school run as a business, tea estate or commercial building.",
                    "Not the consumer in an OPEX, RESCO or PPA arrangement, where the developer owns the plant and claims the depreciation itself.",
                    "Not households, which do not compute business income on their homes; for them PM Surya Ghar's subsidy is the support."]),
            "That is the single biggest financial difference between owning a plant (CAPEX) and buying its power (OPEX). See <a href=\"capex-vs-opex-solar.html\">CAPEX vs OPEX solar</a>.",
        ]),
        dict(h="Worked example: a Rs 1 crore plant", blocks=[
            "Assume a company installs a plant costing <strong>Rs 1 crore</strong> (net of any input tax credit), puts it to use early in the year "
            "(more than 180 days), and pays tax at an effective <strong>25.17%</strong> (the 22% concessional corporate rate plus surcharge and cess).",
            ("table", "Depreciation at 40% WDV on a Rs 1 crore solar plant (illustrative)",
             ["Year", "Opening WDV", "Depreciation at 40%", "Tax saved at 25.17%", "Cumulative tax saved"],
             [["Year 1", "Rs 100.0 lakh", "Rs 40.0 lakh", "Rs 10.1 lakh", "Rs 10.1 lakh"],
              ["Year 2", "Rs 60.0 lakh", "Rs 24.0 lakh", "Rs 6.0 lakh", "Rs 16.1 lakh"],
              ["Year 3", "Rs 36.0 lakh", "Rs 14.4 lakh", "Rs 3.6 lakh", "Rs 19.7 lakh"],
              ["Year 4", "Rs 21.6 lakh", "Rs 8.6 lakh", "Rs 2.2 lakh", "Rs 21.9 lakh"],
              ["Year 5", "Rs 13.0 lakh", "Rs 5.2 lakh", "Rs 1.3 lakh", "Rs 23.2 lakh"]]),
            "Roughly a fifth of the plant's cost comes back as tax saved within five years, on top of the savings on the power bill. If the "
            "plant is commissioned late in the year and used for less than 180 days, year one's deduction halves to Rs 20 lakh and the rest "
            "carries forward in the WDV.",
            ("note", "Timing tip",
             "Because of the 180-day rule, commissioning in the first half of the financial year (before early October) can double the first-year "
             "deduction compared with commissioning in the last quarter. Plan the project schedule with your finance team."),
        ]),
        dict(h="Putting it together with GST and power savings", blocks=[
            "For a business owner, the full picture of a solar plant's return has three parts:",
            ("ol", ["<strong>Power savings:</strong> every unit generated replaces a unit bought from the grid at your commercial or industrial tariff.",
                    "<strong>Tax savings:</strong> 40% WDV depreciation reduces tax in the early years.",
                    "<strong>Lower upfront cost:</strong> GST on solar equipment is 5% and, for most businesses, recoverable as input tax credit (see <a href=\"gst-on-solar-india.html\">GST on solar</a>)."]),
            "With all three, payback for a well-sited C&I plant is often in the range of three to five years, after which the plant keeps "
            "generating for two decades more.",
            ("cta", "Want a payback estimate with depreciation built in? Send us your last 12 power bills."),
        ]),
    ],
    faq=[("What is the depreciation rate on solar panels in India?",
          "Solar power generating systems are in the renewable-energy block at 40% on the written-down value, for business owners."),
         ("Does accelerated depreciation continue under the Income-tax Act, 2025?",
          "Yes. The new Act applies from 1 April 2026: section 33 allows depreciation, and Appendix I of the Income-tax Rules, 2026 lists renewable-energy devices. Confirm the conditions for your company, especially under a concessional tax regime, with your chartered accountant."),
         ("Can I claim depreciation on a solar plant under a PPA?",
          "No. Under a PPA or OPEX model the developer owns the plant and claims the depreciation. You claim it only if you own the plant (CAPEX)."),
         ("Does a tea company get the full tax benefit?",
          "No. When a company grows and makes its own tea, 40% of that income is taxed as business income and 60% counts as farm income. Each rupee of depreciation therefore saves less central tax. "
          "Coffee and rubber have shares of their own. Ask your tax adviser for the sum."),
         ("What is the 180-day rule?",
          "An asset put to use for less than 180 days in the year of acquisition gets only half of that year's depreciation. The remainder is claimed in later years.")],
    sources=src("dep_s33", "dep_rates", "dep_2025", "gst", "tea_tax"),
    related=["capex-vs-opex-solar.html", "gst-on-solar-india.html", "choose-solar-epc-partner.html"],
    cases=["project-super-smelters-1980kwp-rooftop-solar.html", "project-apar-industries-jharsuguda-1-2mwp-rooftop-solar.html", "project-srmb-steel-durgapur-rooftop-solar.html"],
    services=["capex-solar-epc.html"],
))

# ======================================================================== 6
A(dict(
    file="capex-vs-opex-solar.html", short="CAPEX vs OPEX solar", tag="Business Models", date="2026-10-02", updated=UPDATED,
    old_ids=["capex-vs-opex-solar"],
    title="CAPEX vs OPEX (RESCO) Solar: Which Model Suits Your Business?",
    seo_title="CAPEX vs OPEX Solar: Which Pays? | Arrays Ingenieria",
    desc="Own the plant (CAPEX) or pay per unit (OPEX, RESCO, PPA)? Cost, savings, depreciation, risk and contracts compared for Indian businesses in 2027.",
    summary="Own your solar plant and keep every unit, or pay a developer per unit with no upfront cost? A side-by-side comparison of CAPEX and OPEX solar, with the numbers that decide it.",
    hero=IMG["jayshree"], keywords=["CAPEX vs OPEX solar", "RESCO solar India", "solar PPA India", "own vs lease solar", "CAPEX solar EPC"],
    takeaways=["<strong>CAPEX:</strong> you pay for the plant, own it, keep all the savings and claim 40% depreciation",
               "<strong>OPEX / RESCO:</strong> a developer builds and owns the plant and sells you power per unit, usually for 15 to 25 years",
               "CAPEX gives the highest lifetime savings; OPEX preserves cash and moves performance risk to the developer",
               "Contract length, exit clauses, roof or land rights and tariff escalation decide whether an OPEX deal is good",
               "Arrays Ingenieria builds on the CAPEX model and installs for developers who run OPEX projects"],
    sections=[
        dict(h="The two models in one minute", blocks=[
            "Under <strong>CAPEX</strong> (capital expenditure) you buy the plant. An EPC contractor designs, supplies, builds and commissions it; "
            "you own it from day one, and every unit it generates is power you do not buy from the grid.",
            "Under <strong>OPEX</strong>, also called RESCO (renewable energy service company) or a PPA (power purchase agreement), a developer "
            "builds and owns the plant on your roof or land and sells you its power at an agreed tariff per unit for a long term. You pay nothing "
            "upfront, but you share the savings with the developer.",
        ]),
        dict(h="Side-by-side comparison", blocks=[
            ("table", "CAPEX and OPEX solar compared",
             ["Factor", "CAPEX (you own)", "OPEX / RESCO / PPA (developer owns)"],
             [["Upfront cost", "Full plant cost", "None or minimal"],
              ["Who owns the plant", "You", "The developer, for the contract term"],
              ["Savings on power bill", "Highest: every unit is yours", "Lower: you pay the PPA tariff per unit"],
              ["Depreciation (40% WDV)", "You claim it", "Developer claims it"],
              ["Operation and maintenance", "Your responsibility (or an O&M contract)", "Developer's responsibility"],
              ["Performance risk", "Yours (protected by warranties)", "Developer's (you pay only for units delivered)"],
              ["Contract term", "EPC contract plus warranties", "Typically 15 to 25 years"],
              ["Balance sheet", "Asset on your books", "Usually an operating expense"],
              ["Typical payback", "About 3 to 5 years for C&I", "Not applicable; savings from day one"]]),
        ]),
        dict(h="The numbers that decide it", blocks=[
            ("h3", "Your tariff and your tax position"),
            "The higher your grid tariff and the more of the day your site consumes power, the faster a CAPEX plant pays back. A business paying "
            "corporate tax gains more from depreciation (see <a href=\"accelerated-depreciation-solar.html\">our depreciation guide</a>).",
            ("h3", "Your cost of capital"),
            "If cash is tight or reserved for core expansion, OPEX lets you start saving without spending. Some businesses fund CAPEX plants with "
            "term loans; banks lend readily against solar because the savings are predictable.",
            ("h3", "Your horizon on the site"),
            "If you own the building or land and will be there for 25 years, CAPEX usually wins. If your lease is short, an OPEX contract that "
            "matches the lease, or a CAPEX plant designed to be relocated, may suit better.",
        ]),
        dict(h="What to check in an OPEX or PPA contract", blocks=[
            ("ul", ["<strong>Tariff and escalation:</strong> a fixed tariff or a small escalation; compare it with your grid tariff path.",
                    "<strong>Term and early exit:</strong> the buy-out price if you sell the building or want to own the plant early.",
                    "<strong>Minimum offtake:</strong> whether you must pay for units you cannot use (for example on holidays).",
                    "<strong>Roof and land rights:</strong> access, roof repairs and what happens if you need to re-roof.",
                    "<strong>Performance guarantee:</strong> a generation guarantee and compensation for shortfall.",
                    "<strong>End of term:</strong> whether the plant transfers to you, and in what condition."]),
        ]),
        dict(h="Which model for which business", blocks=[
            ("table", "A quick guide",
             ["Your situation", "Usually better"],
             [["Profitable business, owns the site, wants the highest lifetime savings", "CAPEX"],
              ["Tea estate with land and steady factory load in the season", "CAPEX (ground-mount)"],
              ["Cash-constrained, or capital reserved for core expansion", "OPEX / PPA"],
              ["Short lease on the premises", "OPEX matched to the lease, or a relocatable CAPEX plant"],
              ["Developer or EPC major needing site crews", "Hire an I&C partner"]]),
            "We build on the CAPEX model for owners, and we are the <a href=\"solar-installation-commissioning.html\">installation & commissioning</a> "
            "partner for EPC companies and developers who run OPEX and utility projects, so we see both sides.",
            ("fig",) + IMG["jayshree"] + ("Jay Shree Tea's 1035 kWp across Towkok and Manjushree Tea Estates: a CAPEX ground-mount project built under Tata Power's EPC, with DG synchronisation at each estate.",),
            ("cta", "Tell us your bills, roof or land, and plans; we will show you CAPEX numbers you can compare with any PPA offer."),
        ]),
    ],
    faq=[("What is the difference between CAPEX and OPEX solar?",
          "Under CAPEX you pay for and own the plant and keep all its savings. Under OPEX (RESCO or PPA) a developer owns the plant and sells you its power per unit with no upfront cost."),
         ("Which is cheaper over 25 years?",
          "CAPEX, because you do not pay the developer's margin on every unit and you claim depreciation. OPEX trades some of that saving for no upfront cost and less performance risk."),
         ("Can I switch from OPEX to owning the plant later?",
          "Many PPAs include a buy-out option at set points in the term. Check the buy-out schedule before you sign."),
         ("Does Arrays Ingenieria offer OPEX or PPA?",
          "No. We build CAPEX plants that you own, and we install and commission plants for developers and EPC companies that offer OPEX.")],
    sources=src("dep_2025", "gst"),
    related=["accelerated-depreciation-solar.html", "gst-on-solar-india.html", "choose-solar-epc-partner.html"],
    cases=["project-jayshree-tea-1mw-solar-assam.html", "project-super-smelters-1980kwp-rooftop-solar.html", "project-balaji-action-sitarganj-4mwp-solar.html"],
    services=["capex-solar-epc.html", "solar-installation-commissioning.html"],
))

# ======================================================================== 7
A(dict(
    file="net-metering-india.html", short="Net metering in India", tag="Grid & Regulation", date="2026-10-02", updated=REVISED,
    old_ids=["net-metering"],
    title="Net Metering in India (2027): Limits by State, Net Billing, ToD Tariffs and the New Draft Rules",
    seo_title="Net Metering in India 2027: Rules | Arrays Ingenieria",
    desc="Net-metering limits state by state, checked December 2026, with net billing, time-of-day tariffs, what a surplus earns and the November 2026 draft.",
    summary="How your solar plant connects to the DISCOM and how exported units are paid for: net metering, net billing and gross metering, the 500 kW rule, time-of-day tariffs, the revised draft rules of November 2026, and the step-by-step approval process.",
    hero=IMG["bp_acdb"], keywords=["net metering India", "net metering 500 kW", "net billing gross metering", "ToD tariff solar", "Electricity Rights of Consumers Rules 2026"],
    takeaways=["Under the Electricity (Rights of Consumers) Rules as amended in 2021, net metering is allowed up to <strong>500 kW or the sanctioned load</strong>, whichever is lower; above that, net billing or gross metering applies",
               "Your <strong>state regulator</strong> sets the detailed rules: settlement period, rate for surplus units, banking and charges",
               "Time-of-day tariffs make daytime solar hours cheaper and evening peaks dearer, which favours self-consumption",
               "A <strong>revised draft of 23 November 2026</strong> proposes storage for rooftop systems above a threshold (10 kW where the state sets none) and lets states levy net-metering charges. The rules would start on 1 April 2027 and the storage part a year later; none of it is final",
               "Approvals typically run: application, technical feasibility, agreement, installation, inspection, meter, synchronisation"],
    sections=[
        dict(h="Three ways a solar plant can connect", blocks=[
            ("table", "Net metering, net billing and gross metering",
             ["Arrangement", "How it works", "Best for"],
             [["Net metering", "One bidirectional meter. Exports offset imports unit for unit within the settlement period; surplus is paid at a rate set by the regulator or carried forward.", "Homes and small to mid C&I plants that consume most of their output"],
              ["Net billing (net feed-in)", "Imports are billed at your tariff; exports are credited at a separate, usually lower, feed-in rate.", "Larger plants where the regulator prefers to price exports separately"],
              ["Gross metering", "All generation is exported and paid at a feed-in tariff; all consumption is billed separately.", "Plants built mainly to sell power"]]),
            "Behind-the-meter self-consumption, with no export at all, is a fourth option. Where the plant is sized below your daytime load, "
            "almost every unit is used on site and the export arrangement matters less.",
        ]),
        dict(h="The national framework: the 500 kW rule", blocks=[
            "The <strong>Electricity (Rights of Consumers) Rules, 2020</strong>, as amended in 2021, made net metering available to prosumers for "
            "systems up to <strong>500 kW or the sanctioned load, whichever is lower</strong>. Systems above that can be connected under net billing "
            "or gross metering. The rules also set timelines for DISCOMs to process connections, and later amendments simplified the process for "
            "small rooftop systems.",
            "Within that framework each <strong>State Electricity Regulatory Commission</strong> writes its own regulations: the settlement period "
            "(monthly or annual), the rate paid for surplus units, banking, the charges payable and the paperwork. Always read your own state's "
            "current regulations; in Assam that is the Assam Electricity Regulatory Commission and APDCL's procedures.",
        ]),
        dict(h="Time-of-day tariffs: why daytime solar is worth more", blocks=[
            "The 2023 amendment to the consumer rules introduced <strong>time-of-day (ToD) tariffs</strong>, first for commercial and industrial "
            "consumers and then for most others as smart meters roll out. During the solar hours the tariff is lower than normal; during the "
            "evening peak it is higher. For a solar owner that means:",
            ("ul", ["Units you <strong>self-consume</strong> during the day still save money, though the saving per unit depends on your daytime rate.",
                    "Shifting flexible loads (pumping, chilling, batch processes, charging) into the solar hours increases savings.",
                    "Storage becomes more attractive where evening peak rates are high (see <a href=\"battery-storage-with-solar.html\">battery storage with solar</a>)."]),
        ]),
        dict(h="How the limit differs by state", blocks=[
            "The national rule is a starting point. State commissions have moved in different directions, and a plant that qualifies for net metering in one "
            "state may have to use net billing in the next:",
            ("table", "Net-metering limits for commercial and industrial plants, state by state, December 2026",
             ["State", "Limit", "What to know"], _nm_rows()),
            "Where we write that reports differ, published sources disagree and we could not read the regulation itself. "
            "See <a href=\"where-we-work.html#states\">solar by state</a> for each state's DISCOMs and regulator. Limits change, so confirm yours with the DISCOM before you fix the plant size.",
            ("h3", "What a surplus earns"),
            "Whatever is left at the end of the settlement period is paid at a fixed rate, far below what a business pays for power. That is the best reason to size a plant for your own use:",
            ("table", "Reported rates for surplus rooftop units, 2026-27", ["State", "Rate per unit", "Source"],
             [["Maharashtra", "Rs 2.82", _ref("mh_282")],
              ["Bihar", "Rs 2.71, proposed", _ref("br_fit")],
              ["Karnataka", "Rs 2.34 for plants without listed Indian cells", _ref("ka_tariff")],
              ["Uttar Pradesh", "Rs 2", _ref("up_2mw")],
              ["Uttarakhand", "Rs 2", _ref("uk_tariff")]]),
        ]),
        dict(h="The revised draft of November 2026: what is proposed", blocks=[
            "On <strong>23 November 2026</strong> the Ministry of Power published a revised draft amendment to the consumer rules. It replaces the draft of March "
            "2026. Comments were invited until 23 December 2026 and the proposed start is <strong>1 April 2027</strong>, with a later date for storage. Among the proposals reported:",
            ("ul", ["Rooftop systems <strong>larger than the sanctioned load</strong> could be allowed.",
                    "From <strong>1 April 2028</strong>, systems above a threshold would need <strong>storage of at least 20% of the plant's daily generation</strong>, or another proportion the state commission sets. Where a state sets no threshold, it would be <strong>10 kW</strong>.",
                    "State commissions could levy <strong>net-metering charges</strong> above a threshold they fix, with small systems spared."]),
            ("note", "What 20% would mean for a factory",
             "Our arithmetic, for scale: a 500 kWp roof makes about 2,000 units on an average day, so 20% is a battery of about 400 kWh. That changes the cost of a "
             "plant, which is why the final wording matters."),
            ("warn", "Draft, not final",
             "When we checked on 23 December 2026 these were proposals. The final rules, and your state's regulations under them, decide what applies and whether plants "
             "already connected are spared. A plant that sends nothing to the grid is a separate case: ask us to size both options."),
        ]),
        dict(h="Step by step: getting a net-metered connection", blocks=[
            ("steps", [("Application", "Apply to your DISCOM (online in most states) with the plant capacity, sanctioned load and site details."),
                       ("Technical feasibility", "The DISCOM checks the transformer and feeder can take the plant; limits on the share of transformer capacity apply."),
                       ("Agreement", "Sign the net-metering or connection agreement and pay the fees."),
                       ("Installation", "Your EPC installs the plant to the approved design, with the protections the DISCOM requires (anti-islanding inverter, isolators, earthing)."),
                       ("Inspection", "The DISCOM, and the Electrical Inspector (CEIG) where the voltage or capacity requires it, inspects the installation."),
                       ("Meter and synchronisation", "The bidirectional or generation meter is fixed and tested, and the plant is synchronised with the grid.")]),
            ("fig",) + IMG["bp_acdb"] + ("The AC distribution board at the 230 kWp Borpatra Tea Estate plant. We obtained the net-metering and statutory approvals from APDCL for this plant.",),
            ("cta", "We handle net-metering and CEIG paperwork as part of every CAPEX project. Ask us what your state requires."),
        ]),
    ],
    faq=[("What is the net-metering limit in India?",
          "Under the national consumer rules as amended in 2021, net metering is available up to 500 kW or the sanctioned load, whichever is lower. States set the details."),
         ("Which state allows the largest net-metered plant?",
          "Maharashtra, at up to 5 MW or the contract demand, by the rules we checked in December 2026. Rajasthan, Karnataka, Gujarat and Uttarakhand stop at 1 MW. Haryana, Punjab, Telangana and Andhra Pradesh stop at 500 kW."),
         ("What is the difference between net metering and net billing?",
          "Net metering offsets exported units against imported units one for one. Net billing bills imports at your tariff and credits exports at a separate, usually lower, rate."),
         ("Are there new net-metering rules in 2027?",
          "Not yet. The Ministry of Power published a revised draft on 23 November 2026, with a proposed start of 1 April 2027. From 1 April 2028 it would ask for storage of at least 20% of daily generation above a threshold (10 kW where the state sets none). It also lets state commissions levy net-metering charges on larger systems."),
         ("Do modules for a net-metered plant have to be ALMM-listed?",
          "Yes. A net-metered plant needs ALMM List-I modules, and if it is commissioned after 31 December 2026 the cells must be on List-II as well."),
         ("How long does net-metering approval take?",
          "It depends on the state and capacity. The national rules set maximum timelines for DISCOMs; in practice allow several weeks, longer where the Electrical Inspector must inspect.")],
    sources=src("netmeter_2021", "draft_nov_pdf", "draft_nov", "draft_nov_bess", "draft_nov_2028", "draft_nov_lex", "nm_mh", "nm_gj", "nm_ka", "nm_hr", "nm_dl"),
    related=["green-energy-open-access.html", "battery-storage-with-solar.html", "solar-plant-commissioning-checklist.html"],
    cases=["project-barpatra-tea-estate-230kw-solar.html", "project-tcpl-vaishali-319kwp-rooftop-solar.html"],
    services=["capex-solar-epc.html", "service-rooftop.html"],
))

# ======================================================================== 8
A(dict(
    file="green-energy-open-access.html", short="Green Energy Open Access", tag="Grid & Regulation", date=UPDATED, updated=RECHECKED,
    title="Green Energy Open Access in India: Buy Solar Power from Off-Site Plants from 100 kW",
    seo_title="Green Energy Open Access India 2027 | Arrays Ingenieria",
    desc="Green Energy Open Access lets consumers from 100 kW buy solar from off-site plants. Eligibility, charges, banking, GOAR and the ISTS waiver phase-out.",
    summary="Can't fit enough solar on your roof? Green Energy Open Access lets consumers from 100 kW buy power from a solar plant elsewhere. Eligibility, approvals, charges, banking, and the ISTS waiver phase-out.",
    hero=IMG["dcm"], keywords=["green energy open access", "open access solar 100 kW", "GOAR portal", "ISTS waiver solar", "captive solar open access"],
    takeaways=["The <strong>Green Energy Open Access Rules, 2022</strong> cut the eligibility threshold from 1 MW to <strong>100 kW</strong>; captive consumers have no minimum",
               "A 2023 amendment lets consumers <strong>aggregate connections</strong> in the same electricity division to reach 100 kW",
               "Applications go through the national <strong>GOAR</strong> portal, with deemed approval if not decided in time",
               "Charges (wheeling, transmission, cross-subsidy and other surcharges) are set by state regulators and decide the economics",
               "The <strong>ISTS charges waiver</strong> is phasing out: 50% for projects commissioned between 1 July 2026 and 30 June 2027, 25% in the next year, none after 30 June 2028",
               "Open-access plants commissioned after <strong>31 December 2026</strong> need modules with ALMM List-II cells"],
    sections=[
        dict(h="What open access is", blocks=[
            "Open access lets an electricity consumer buy power from a generator of its choice and have it delivered through the transmission and "
            "distribution network, paying charges for using the wires. With <strong>green energy open access</strong> the generator is a "
            "renewable plant, typically a ground-mount solar plant on cheaper land elsewhere in the state, owned by you (captive) or by a developer "
            "(third-party).",
            "It suits businesses whose roof or land cannot host a plant big enough for their consumption: textile mills, cement and steel units, "
            "data centres, hospitals and large commercial campuses.",
        ]),
        dict(h="The 2022 rules and the 2023 amendment", blocks=[
            ("table", "Key features of the Green Energy Open Access Rules",
             ["Feature", "What the rules provide"],
             [["Eligibility", "Consumers with contracted demand or sanctioned load of 100 kW or more (down from 1 MW); captive consumers have no load limit"],
              ["Aggregation (2023 amendment)", "Several connections of the same consumer within the same electricity division can be pooled to reach 100 kW"],
              ["Single window", "Applications through the national Green Energy Open Access Registry (GOAR) portal"],
              ["Timelines", "Applications to be decided within a fixed period, otherwise deemed approved"],
              ["Banking", "Surplus green power can be banked, at least on a monthly basis, subject to charges set by the regulator"],
              ["Charges", "Transmission, wheeling, cross-subsidy and other surcharges as fixed by the state commission, with limits on how fast some can rise"],
              ["Green certificates", "Consumers can obtain green energy certificates for the power they buy"]]),
            ("warn", "State rules differ",
             "Each state's regulator has to adopt and implement the rules, and some states apply their own thresholds or charges. Check your state's "
             "current open-access regulations and charges before modelling a project."),
        ]),
        dict(h="Captive or third-party?", blocks=[
            ("table", "Two ways to use open access",
             ["Model", "Who owns the plant", "Key condition", "Charges"],
             [["Captive", "You (or a group captive company you hold at least 26% of)", "You consume at least 51% of the plant's output", "Cross-subsidy and additional surcharges generally not payable"],
              ["Third-party", "A developer", "PPA at an agreed tariff", "All applicable open-access charges"]]),
            "The <strong>Electricity (Amendment) Rules, 2026</strong>, notified on 13 March 2026, keep the 26% ownership and 51% consumption tests but apply them to the "
            "captive users <strong>taken together</strong>. Each user's captive benefit is capped at its proportionate share, except for a user holding 26% or more.",
            "Captive projects usually give the lowest landed cost because surcharges fall away, but they need equity or a group-captive structure. "
            "The plant itself is an ordinary ground-mount solar plant: piling, structures, modules, inverters, a substation and a transmission line "
            "to the grid.",
            ("fig",) + IMG["dcm"] + ("Civil works for the 10 MW ground-mount solar plant at DCM Textile, Hisar: the kind of plant that open-access and captive projects are built around.",),
        ]),
        dict(h="ISTS charges: the waiver is phasing out", blocks=[
            "Inter-state transmission (ISTS) charges were fully waived for solar and wind projects commissioned up to <strong>30 June 2025</strong>, "
            "for 25 years. For projects commissioned after that, the waiver phases out in steps:",
            ("table", "ISTS charges waiver for solar and wind projects, by commissioning date",
             ["Commissioned", "Waiver", "Share of ISTS charges payable"],
             [["Up to 30 June 2025", "100%", "None"],
              ["1 July 2025 to 30 June 2026", "75%", "25%"],
              ["1 July 2026 to 30 June 2027 (now)", "50%", "50%"],
              ["1 July 2027 to 30 June 2028", "25%", "75%"],
              ["After 30 June 2028", "Nil", "100%"]]),
            "Co-located battery storage projects have separate, more generous terms.",
            "For an inter-state open-access deal, this makes commissioning dates matter: a project commissioned earlier keeps a larger waiver for its "
            "whole life.",
        ]),
        dict(h="How to evaluate an open-access project", blocks=[
            ("steps", [("Map your demand", "Contracted demand, consumption profile and tariff over 12 months."),
                       ("Check eligibility and state charges", "Threshold, aggregation, banking and the full list of charges in your state."),
                       ("Choose the model", "Captive, group captive or third-party PPA."),
                       ("Find the site", "Land, irrigation-free terrain, evacuation to a nearby substation, soil for piling."),
                       ("Model the landed cost", "Generation cost plus all charges and losses, compared with your grid tariff."),
                       ("Apply on GOAR", "With the plant and consumer details; track approvals and connectivity.")]),
            ("cta", "Building a captive ground-mount plant? We do the piling, civil works, fencing and installation & commissioning."),
        ]),
    ],
    faq=[("Who is eligible for green energy open access?",
          "Consumers with contracted demand or sanctioned load of 100 kW or more, and captive consumers with no minimum. Several connections in the same electricity division can be aggregated."),
         ("Where do I apply for green open access?",
          "Through the national Green Energy Open Access Registry (GOAR) portal, greenopenaccess.in, and your state's nodal agency."),
         ("Is the ISTS charge waiver still available?",
          "In part. Projects commissioned between 1 July 2026 and 30 June 2027 get a 50% waiver, those commissioned in the following year 25%, and those commissioned after 30 June 2028 none. The full waiver applied up to 30 June 2025."),
         ("Did the rules for captive solar plants change in 2026?",
          "Yes. The Electricity (Amendment) Rules, 2026, notified on 13 March 2026, keep the 26% ownership and 51% consumption tests but measure them for all captive users together, and cap each user's captive benefit at its proportionate share unless it holds 26% or more."),
         ("Is open access cheaper than rooftop solar?",
          "Not always. Rooftop solar avoids network charges entirely. Open access makes sense when you need more green power than your roof can host; the state's charges decide the economics.")],
    sources=src("goar", "geoa_ieefa", "geoa_amend", "captive_pib", "captive_pv", "ists_2026", "ists_step", "ists", "almm_dec"),
    related=["net-metering-india.html", "capex-vs-opex-solar.html", "rooftop-vs-ground-mount-solar.html"],
    cases=["project-dcm-hisar-10mw-solar-civil-works.html", "project-yiapl-14-36mw-solar-civil-fencing.html", "project-seci-300mw-koppal-pile-foundation.html"],
    services=["service-ground-mount.html", "service-piling.html", "service-civil.html"],
))

# ======================================================================== 9
A(dict(
    file="pm-surya-ghar-subsidy.html", short="PM Surya Ghar", tag="Schemes", date="2026-10-02", updated=NEWYEAR,
    old_ids=["pm-surya-ghar-subsidy"],
    title="PM Surya Ghar Muft Bijli Yojana: Subsidy, New Deadlines and How to Apply From 4 January 2027",
    seo_title="PM Surya Ghar 2027: Subsidy & Dates | Arrays Ingenieria",
    desc="PM Surya Ghar takes new applications from 4 pm on 4 January 2027. The subsidy of up to Rs 78,000, the new deadlines, the papers and the steps.",
    summary="India's rooftop solar scheme for homes pays up to Rs 78,000. The national portal takes new applications again from 4 pm on 4 January 2027, and each step now has a shorter deadline. What you get, what to keep ready, and how not to lose your place.",
    hero=IMG["assam_rooftop"], keywords=["PM Surya Ghar subsidy", "PM Surya Ghar 4 January 2027", "Muft Bijli Yojana 2027", "PM Surya Ghar apply", "PM Surya Ghar last date", "rooftop solar subsidy India", "solar subsidy 3 kW"],
    takeaways=["The national portal takes new applications from <strong>4 pm on 4 January 2027</strong>. Places are limited",
               "Subsidy: <strong>Rs 30,000 for 1 kW, Rs 60,000 for 2 kW, Rs 78,000 for 3 kW or more</strong>. The amounts have not changed",
               "In the North-Eastern and other special-category states a home gets up to <strong>Rs 85,800</strong>",
               "You have <strong>7 days</strong> to choose a registered vendor, and <strong>30 days</strong> from then to finish if you pay yourself",
               "New loan applications stop on <strong>28 February 2027</strong>. The finished plant must be on the portal by <strong>31 March 2027</strong>",
               "Housing societies and RWAs get <strong>Rs 18,000 per kW</strong> for common facilities, up to 500 kW",
               "<a href=\"" + ENTRY + "\">Leave your details with us</a> and we will call you about your roof, the right size and your papers"],
    sections=[
        dict(h="The portal opens again on 4 January 2027", blocks=[
            "On 18 December 2026 active applications reached the scheme's target of <strong>one crore</strong>, and the Ministry of New and Renewable Energy stopped taking new ones. "
            "On 21 December it set new time limits for every step, in force from the next day, and a date for opening again: <strong>4 January 2027 at 4 pm</strong>.",
            ("ul", ["The opening is for people who apply themselves on the portal and choose their own vendor. About 72 lakh of the one crore places are for them. The other 28 lakh go through state-led programmes, which did not stop.",
                    "The free places come from applications that stood still and were removed. We found no figure for how many there will be, so apply early.",
                    "Support goes to the first one crore applications, both groups together.",
                    "By 23 December 2026 the scheme had reached about 75 lakh homes through about 64 lakh installations."]),
            ("note", "If the places are gone",
             "You can still put solar on your roof and ask your DISCOM for net metering, at your own cost. Only the subsidy needs a place. Nobody can sell you one."),
        ]),
        dict(h="The new time limits, step by step", blocks=[
            ("table", "PM Surya Ghar time limits in force since 22 December 2026",
             ["Step", "Time you have", "Before"],
             [["Choose a registered vendor", "7 days from applying", "15 days"],
              ["The vendor uploads the signed agreement", "7 days from being chosen", ""],
              ["Paying yourself: install, and enter the details on the portal", "30 days from choosing the vendor", "45 days"],
              ["With a loan: apply through JanSamarth", "7 days", ""],
              ["With a loan: the bank decides", "15 days", ""],
              ["With a loan: install, and enter the details", "30 days from the bank's first payment", ""]]),
            "<strong>An example.</strong> You apply on 4 January. Choose the vendor by 11 January. The agreement is on the portal by 18 January. If you chose on 11 January and pay yourself, the plant is up and entered by 10 February.",
            ("ul", ["Late applications are removed automatically every week, without a warning.",
                    "You may apply again after that, as a new applicant, if places are left.",
                    "A change of vendor does not restart the clock.",
                    "The last date of all is <strong>31 March 2027</strong>. A plant whose details are not on the portal by then gets no subsidy."]),
        ]),
        dict(h="Keep these ready before you apply", blocks=[
            ("ul", ["A recent electricity bill, with your consumer number. The connection should be in the name of the person who applies",
                    "A mobile number and an email address that you use yourself",
                    "Proof of identity, and papers that show the house and its roof are yours",
                    "Bank details in the same name, for the subsidy",
                    "Photos of the roof, with its size and anything that throws a shadow",
                    "The names of two or three registered vendors, with their quotations"]),
            ("warn", "Choose the vendor before you apply, not after",
             "Seven days go fast. Registration of new vendors has been closed since 22 December 2026, and a vendor may take new applications only up to 25% of the plants it has already completed under the scheme. "
             "So ask two questions: are you registered on the national portal, and can you take a new application this week?"),
            ("cta", "Not sure about your roof or the size? Leave your details. We will call you and go through your papers with you.", "Leave Your Details", ENTRY),
        ]),
        dict(h="How much you get", blocks=[
            "The Prime Minister launched <strong>PM Surya Ghar: Muft Bijli Yojana</strong> on 13 February 2024. The Cabinet approved it on 29 February 2024 with an outlay of "
            "<strong>Rs 75,021 crore</strong>. It aims to give one crore homes up to about 300 units a month from their own roof.",
            ("table", "Central subsidy under PM Surya Ghar",
             ["Who", "Support", "Notes"],
             [["Homes, 1 kW", "Rs 30,000", "60% of the benchmark cost for the first 2 kW"],
              ["Homes, 2 kW", "Rs 60,000", ""],
              ["Homes, 3 kW or more", "Rs 78,000", "40% of the added cost between 2 and 3 kW. Nothing more above 3 kW"],
              ["Homes in special-category states and UTs", "Rs 33,000 for 1 kW, Rs 66,000 for 2 kW, Rs 85,800 for 3 kW or more", "North-Eastern states, Uttarakhand, Himachal Pradesh, Jammu & Kashmir, Ladakh, Andaman & Nicobar and Lakshadweep"],
              ["Housing societies and RWAs", "Rs 18,000 per kW", "Common facilities and EV charging, up to 500 kW at 3 kW per house. Rs 19,800 per kW in special-category states"]]),
            ("table", "Which size suits your home",
             ["Units you use in a month", "Plant size", "Central subsidy"],
             [["Up to 150", "1 to 2 kW", "Rs 30,000 to Rs 60,000"],
              ["150 to 300", "2 to 3 kW", "Rs 60,000 to Rs 78,000"],
              ["More than 300", "More than 3 kW", "Rs 78,000"]], "fit"),
            "Some states add money of their own. Ask your DISCOM, or look up <a href=\"where-we-work.html#states\">your state</a>.",
        ]),
        dict(h="Who can apply", blocks=[
            ("ul", ["A household in India with its own roof that suits solar panels",
                    "With a valid electricity connection",
                    "That has not had a central subsidy for rooftop solar before",
                    "A housing society or RWA, for its common loads"]),
            "A business cannot. Its tools are <a href=\"accelerated-depreciation-solar.html\">depreciation</a>, <a href=\"gst-on-solar-india.html\">5% GST</a> and <a href=\"net-metering-india.html\">net metering</a>.",
        ]),
        dict(h="How to apply", blocks=[
            ("steps", [("Register", "On the national portal, pmsuryaghar.gov.in, with your state, DISCOM, consumer number and mobile number."),
                       ("Apply", "Fill in the rooftop solar form. The DISCOM checks that the grid can take your plant."),
                       ("Choose a vendor, within 7 days", "Pick a vendor registered on the portal. Agree the size, the makes, the price and the date, in writing."),
                       ("Install, within 30 days", "The modules must be made in India with Indian cells (DCR). Ask for the DCR certificate and the inverter's BIS certificate."),
                       ("Enter the details and get the net meter", "Your vendor enters the plant on the portal, with serial numbers and photos. The DISCOM inspects it and fits the meter."),
                       ("Get the subsidy", "When the commissioning certificate is on the portal, enter your bank details. The money goes to your account.")]),
            "Public-sector banks give loans without collateral at around 7% for home plants of up to 3 kW. The portal links to JanSamarth for this. No new loan applications are taken from 28 February 2027.",
        ]),
        dict(h="Housing societies and RWAs", blocks=[
            "A society can use the subsidy for lifts, pumps, lights in common areas and EV charging. The connection must serve common facilities only. "
            "Societies do not have to meet the 7-day vendor limit or the 30-day limit for plants without a loan. The last date is the same: the finished plant must be on the portal by 31 March 2027.",
            "A society plant is larger than a home plant, and it needs a resolution, a load study and often a structural check. January is late to begin, so begin with the resolution. "
            "Our page on <a href=\"solar-for-housing-societies.html\">solar for housing societies</a> has a worked example.",
        ]),
        dict(h="Getting the most from a home plant", blocks=[
            ("ul", ["Size it to what you use. A 3 kW plant makes about 12 units a day in most of India.",
                    "Choose a part of the roof that faces south and has no shade from tanks and parapets.",
                    "Make sure you can see your plant's output on your phone. Under the new rules the vendor must give you access to the generation data.",
                    "Keep the panels clean. Dust cuts output in the dry months (<a href=\"solar-om-module-cleaning.html\">cleaning and care</a>)."]),
        ]),
        dict(h="What comes after March 2027", blocks=[
            "The scheme period ends on 31 March 2027. The Ministry is looking at a second phase, and batteries may be part of it. Nothing has been approved or notified, so we would not wait for it. "
            "If your roof is ready and a place is open, use this phase.",
        ]),
        dict(h="Where Arrays Ingenieria fits", blocks=[
            "<strong>We take entries for PM Surya Ghar.</strong> <a href=\"" + ENTRY + "\">Leave your details</a> and we will call you about your roof, the size that suits your bill and the papers to keep ready. "
            "An entry with us is not an application to the government and holds no place: you apply on the national portal yourself, and a vendor registered there must install the plant.",
            "Most of our work is for factories, tea estates and developers. If you run a business, a school, a hospital or a housing society with a large roof, we can design and build the plant for you.",
            ("cta", "Running a business or an institution with a large roof? We design a plant around the power you use in the day."),
        ]),
    ],
    faq=[("Is PM Surya Ghar open for new applications?",
          "The national portal takes new applications from 4 pm on 4 January 2027. It had stopped on 18 December 2026, when active applications reached one crore. Places are limited, because support goes to the first one crore applications."),
         ("What is the last date for PM Surya Ghar?",
          "The details of the finished plant must be on the national portal by 31 March 2027. New loan applications stop on 28 February 2027."),
         ("How much subsidy do I get under PM Surya Ghar?",
          "Rs 30,000 for 1 kW, Rs 60,000 for 2 kW and Rs 78,000 for 3 kW or more. In special-category states the most is Rs 85,800. Housing societies get Rs 18,000 per kW for common facilities, up to 500 kW."),
         ("How long do I have to install after I apply?",
          "Choose a registered vendor within 7 days. If you pay yourself, the plant must be installed and entered on the portal within 30 days of choosing the vendor. With a loan, it is 30 days from the bank's first payment."),
         ("My application was removed. Can I apply again?",
          "Yes, as a new applicant, if places are left on the portal. The time you had used before does not count for you or against you: the clock starts with the new application."),
         ("Can I still give my name to Arrays Ingenieria for PM Surya Ghar?",
          "Yes. Fill in our short form and choose Home, and we will call you about your roof, the right size and your papers. It is not a government application and holds no place on the national portal."),
         ("Can I install rooftop solar without the subsidy?",
          "Yes. You can install a plant and ask your DISCOM for net metering at your own cost. Do not count on claiming the subsidy later."),
         ("Can a business get the PM Surya Ghar subsidy?",
          "No. It is for homes and housing societies. A business can use 40% depreciation, 5% GST on equipment, and net metering or open access."),
         ("Do I need Indian-made panels?",
          "Yes. Plants under the scheme need modules made in India with Indian cells (DCR), installed by a registered vendor.")],
    sources=src("surya_reopen", "surya_time_mc", "surya_time_sq", "surya_time_sq2", "surya_time_rw", "surya_time_dc", "surya_split", "surya_75", "surya_next", "surya_pause", "surya_cab", "surya_portal"),
    related=["solar-policy-update-january-2027.html", "net-metering-india.html", "almm-list-ii-solar-cells.html"],
    cases=["project-assam-1711kwp-on-grid-solar.html"],
    services=["service-rooftop.html", "capex-solar-epc.html"],
))

# ======================================================================= 10
A(dict(
    file="pm-kusum-scheme.html", short="PM-KUSUM", tag="Schemes", date="2026-10-02", updated=NEWYEAR,
    old_ids=["pm-kusum-2026"],
    title="PM-KUSUM: Components A, B and C, the March 2027 Deadline and What Comes Next",
    seo_title="PM-KUSUM Scheme 2027: Deadlines | Arrays Ingenieria",
    desc="PM-KUSUM in 2027: solar plants on farmland, solar pumps and feeder solarisation, the support on offer, the extended deadlines and the proposed 2.0.",
    summary="India's farm solar scheme: up to 2 MW plants on farmers' land, standalone solar pumps and solarised feeders. What each component offers, why 31 March 2027 is the date that counts, and the proposed PM-KUSUM 2.0.",
    hero=IMG["ramnagar"], keywords=["PM-KUSUM 2026", "PM KUSUM component A", "solar pump subsidy", "feeder level solarisation", "PM KUSUM 2.0"],
    takeaways=["<strong>Component A:</strong> grid-connected solar plants of 500 kW to 2 MW on farmers' land, with the power bought by the DISCOM",
               "<strong>Component B:</strong> standalone solar pumps for farms off the grid, with central and state support",
               "<strong>Component C:</strong> solarising existing grid-connected pumps, individually or by whole agricultural feeders",
               "Plants under Components A and C must be complete by <strong>31 March 2027</strong>. Financial closure was due by 31 December 2026, the latest extension",
               "A <strong>PM-KUSUM 2.0</strong> with a dedicated agri-PV component has been announced but not yet launched"],
    sections=[
        dict(h="What PM-KUSUM is", blocks=[
            "<strong>Pradhan Mantri Kisan Urja Suraksha evam Utthaan Mahabhiyan (PM-KUSUM)</strong> was launched in March 2019 to give farmers "
            "energy security and an extra income from solar, while cutting the diesel and subsidised grid power used for irrigation. It was "
            "scaled up and extended in the years since, and is now in its final months.",
        ]),
        dict(h="The three components", blocks=[
            ("table", "PM-KUSUM at a glance",
             ["Component", "What gets built", "Who benefits", "Support (typical)"],
             [["A", "Grid-connected ground- or stilt-mounted solar plants of 500 kW to 2 MW on barren, fallow or farm land, usually within 5 km of a substation", "Farmers, groups, cooperatives, panchayats, FPOs, and developers on their land", "DISCOM buys the power at a pre-fixed tariff; DISCOMs receive a performance-based incentive"],
              ["B", "Standalone off-grid solar pumps", "Individual farmers", "Central support of 30% of benchmark cost (50% in the North-East, hill states and islands), plus state support"],
              ["C", "Solarisation of existing grid-connected pumps (individual) or of whole agricultural feeders (feeder-level solarisation)", "Farmers on grid-connected pumps; DISCOMs for feeders", "Central support of 30% (50% in special-category states) for individual pumps; central support for feeder-level plants"]]),
            ("note", "Why feeder-level solarisation matters",
             "Instead of panels on every farm, a ground-mount solar plant of a few megawatts feeds an entire agricultural feeder. Farmers get daytime "
             "power for irrigation, and the plant is an ordinary utility-style build: land, piling, structures, modules, inverters and a substation connection."),
        ]),
        dict(h="The deadlines", blocks=[
            ("table", "PM-KUSUM timelines as revised in 2026",
             ["Milestone", "Applies to", "Date"],
             [["Financial closure", "Components A and C", "<strong>31 December 2026</strong> (extended from 30 November by MNRE on 25 November 2026)"],
              ["Completion (commissioning)", "Projects with PPA signed or NTP issued on or before 31 December 2025", "<strong>31 March 2027</strong>; no further extension, per MNRE"],
              ["Commissioning, individual pumps", "Component B and Component C (individual pump solarisation)", "30 September 2026 under the March 2026 revision; check for later updates"]]),
            "The date has moved more than once in 2026 because developers had trouble getting loans appraised and sanctioned in time. The completion "
            "date has not moved: 31 March 2027. A project that is not yet under construction in January 2027 is at real risk. The November notification also "
            "changed how central support is released for feeder-level projects, so read it with your lender.",
        ]),
        dict(h="What is next: PM-KUSUM 2.0", blocks=[
            "The Union Minister for New and Renewable Energy has said a <strong>PM-KUSUM 2.0</strong> will follow, with a dedicated component of about "
            "<strong>10 GW for agri-photovoltaics</strong> (solar panels raised above crops so that farming and generation share the same land). "
            "When we checked on 30 December 2026 we had found no Cabinet approval or notification, so its support levels and eligibility are not yet known.",
        ]),
        dict(h="Building a Component A or feeder plant: what matters on site", blocks=[
            ("ul", ["<strong>Land and soil:</strong> a soil test decides the pile design; farmland often needs deeper piles than hard ground.",
                    "<strong>Evacuation:</strong> the distance to the substation and the line route drive cost and approvals.",
                    "<strong>Security:</strong> chain-link fencing and lighting protect modules on open farmland.",
                    "<strong>Domestic content:</strong> scheme plants must use DCR modules (see <a href=\"almm-list-ii-solar-cells.html\">ALMM explained</a>).",
                    "<strong>Schedule:</strong> with the March 2027 cut-off, piling and structures must start early enough to leave time for commissioning and inspection."]),
            ("fig",) + IMG["fencing"] + ("Civil works and chain-link fencing for a 14.36 MW solar project in Uttar Pradesh: the same site works a Component A or feeder-level plant needs.",),
            ("cta", "Developing a PM-KUSUM Component A or feeder-level plant? We do piling, fencing, civil works and installation & commissioning."),
        ]),
    ],
    faq=[("What is PM-KUSUM Component A?",
          "Grid-connected solar plants of 500 kW to 2 MW on farmers' land, with the power bought by the DISCOM at a pre-fixed tariff."),
         ("What is the last date for PM-KUSUM projects?",
          "Completion is due by 31 March 2027 for projects with a PPA or NTP by 31 December 2025, and MNRE has said it will not extend it again. Financial closure for Components A and C was due by 31 December 2026."),
         ("How much subsidy is there on a solar pump?",
          "Central support is 30% of the benchmark cost (50% in the North-East, hill states and islands), with state support on top; the farmer's share varies by state."),
         ("Has PM-KUSUM 2.0 been launched?",
          "It has been announced, with about 10 GW for agri-photovoltaics, but we had found no Cabinet approval or notification when we checked on 30 December 2026.")],
    sources=src("kusum_pib", "kusum_mar", "kusum_fc", "kusum_fc2"),
    related=["pm-surya-ghar-subsidy.html", "rooftop-vs-ground-mount-solar.html", "almm-list-ii-solar-cells.html"],
    cases=["project-yiapl-14-36mw-solar-civil-fencing.html", "project-seci-300mw-koppal-pile-foundation.html", "project-dcm-hisar-10mw-solar-civil-works.html"],
    services=["service-ground-mount.html", "service-piling.html", "service-civil.html"],
))

# ======================================================================= 11
A(dict(
    file="solar-for-assam-tea-estates-guide.html", short="Solar for Assam tea estates", tag="Tea Estates", date="2026-10-02", updated=REVISED,
    old_ids=["solar-for-assam-tea-estates"],
    title="Solar for Assam's Tea Estates: Policy, Design and Lessons from Our Plants",
    seo_title="Solar for Assam Tea Estates: 2027 Guide | Arrays Ingenieria",
    desc="Why Assam's tea estates are going solar: the 2026 policy, the 5% land rule, DG synchronisation, APDCL approvals and lessons from our tea plants.",
    summary="Tea estates are among the best solar sites in India: daytime factory load, diesel back-up to cut and land to spare. Assam's policy, how to design for the plucking season, and what we have learnt building plants from Koomber to Koilamari.",
    hero=IMG["koomber"], keywords=["solar for tea estates", "Assam tea garden solar", "Assam solar policy 2026", "APDCL net metering", "DG synchronisation solar"],
    takeaways=["Assam's Chief Minister has announced that tea garden owners may use up to <strong>5% of their land</strong> for solar generation",
               "Assam's targets: about <strong>3,500 MW of solar</strong> by 2030 under its solar policy and <strong>6,000 MW of green energy</strong> overall",
               "Tea factories run hard from about March to November, in daylight, which is exactly when solar generates",
               "Synchronising solar with the estate's diesel generators cuts diesel use when the grid fails",
               "The Chief Minister inaugurated our 595 kWp Koomber plant on 1 October 2026; our newest, a complete EPC of 350 kWp at Koilamari, followed on 30 December"],
    sections=[
        dict(h="Why tea estates suit solar so well", blocks=[
            ("ul", ["<strong>Daytime load.</strong> Withering, rolling, fermenting and drying run through the day in the plucking season.",
                    "<strong>Diesel back-up.</strong> Grid interruptions in rural Assam mean estates run DG sets; every solar unit that replaces diesel saves far more than a grid unit.",
                    "<strong>Land.</strong> Many estates have strips of non-plantation land near the factory, ideal for ground-mount plants.",
                    "<strong>Long horizon.</strong> Estates are run for generations, so a 25-year asset fits naturally."]),
            ("stats", [("5%", "Of tea-garden land allowed for solar"), ("3,500 MW", "Assam solar target by 2030"), ("6,000 MW", "Assam green-energy goal, 2030"), ("595 kWp", "Koomber, inaugurated by the CM")]),
        ]),
        dict(h="Assam's policy in 2026", blocks=[
            "In September 2026 the Chief Minister, Dr Himanta Biswa Sarma, wrote that tea garden owners may use up to <strong>5% of their land</strong> "
            "for solar generation, as part of the state's goal of <strong>6,000 MW of installed green energy capacity by 2030</strong>. The state's "
            "solar promotion policy targets about <strong>3,500 MW of solar by 2030</strong>, with a push for rooftop plants and agri-voltaics, and "
            "caps solar on tea-garden land at 5% of the landholding.",
            "A bill brought to the Assembly on 27 July 2026 would also let estates <strong>lease that land to others</strong>, so that a developer could build and run the plant. We could not confirm "
            "that it is in force. Ask the Revenue Department before you sign a lease.",
            "The <strong>Assam Integrated Clean Energy Policy, 2025</strong> gives tea, coffee and rubber consumers of APDCL two useful terms: grid-connected "
            "rooftop plants of up to <strong>1,000 kW (AC) per location</strong>, and <strong>annual energy banking</strong>, so that surplus solar from the lean "
            "months can be drawn in the busy season.",
            "Tea, coffee and rubber also have their own high-tension tariff: <strong>Rs 8.04 a unit</strong> and Rs 310 a month for each kVA from 1 April 2026, the same as the year before. "
            "See <a href='solar-for-tea-estates.html#example'>what a plant saves an average tea factory</a> at that rate.",
            ("warn", "Net metering in Assam is under review",
             "APDCL has asked the Assam Electricity Regulatory Commission to limit net metering to homes of up to 10 kW. While that petition is pending, the Commission's "
             "interim order of 5 August 2026 tells APDCL to keep processing rooftop applications under the existing net-metering rules. Confirm the position with APDCL "
             "before fixing a design, and size the plant so that it still pays if exports earn less."),
        ]),
        dict(h="Designing for the plucking season", blocks=[
            ("table", "Design choices for a tea-estate plant",
             ["Question", "What we look at", "Typical answer"],
             [["How big?", "Factory load in season, off-season load, sanctioned load, transformer capacity", "Sized to daytime factory load in season, within net-metering and transformer limits"],
              ["Rooftop or ground?", "Factory roof condition and orientation; available non-plantation land", "Ground-mount on spare land is common; it avoids old roofs"],
              ["Diesel?", "Number and size of DG sets, how often the grid fails", "Synchronise solar with the DG sets so solar runs during outages"],
              ["Export?", "Off-season and Sunday surplus", "Net metering or banking with APDCL"],
              ["Foundations?", "Soil, water table, flooding history", "Pile foundations sized to the soil test; raised structures in low-lying land"]]),
            "At Jay Shree Tea's Towkok and Manjushree estates, the scope included synchronising each plant with two DG sets per site, letting the "
            "estates run solar alongside their generators instead of shutting it down when the grid fails.",
        ]),
        dict(h="The Koomber inauguration", blocks=[
            "On <strong>1 October 2026</strong> the Chief Minister of Assam inaugurated the <strong>595 kWp</strong> ground-mounted on-grid plant at "
            "Koomber Tea Estate in Cachar, part of the 3.11 MW Goodricke Tea Estates Solar Programme with Tata Power Renewable Energy and Sustvest, "
            "with Arrays Ingenieria as installation partner.",
            ("yt", "prerana-bharati-koomber-video"),
            ("fig",) + IMG["koomber_tour"] + ("The Arrays Ingenieria team takes the Chief Minister around the Koomber plant after the inauguration.",),
        ]),
        dict(h="Lessons from our tea-estate plants", blocks=[
            ("ol", ["<strong>Plan around the season.</strong> Build in the lean months so the plant is ready before plucking peaks. At <a href='project-koilamari-tea-estate-350kwp-solar.html'>Koilamari</a> we used the winter window: the plant was completed in record time and inaugurated on 30 December 2026.",
                    "<strong>Respect the estate.</strong> Work around labour lines, nurseries and drainage; keep the site clean and safe.",
                    "<strong>Get the approvals moving early.</strong> APDCL feasibility, net metering and inspection take time.",
                    "<strong>Engineer for rain.</strong> Assam's monsoon demands good drainage, raised equipment pads and proper earthing and lightning protection.",
                    "<strong>Hand over properly.</strong> Train the estate electrician, leave drawings and test reports, and set a cleaning routine."]),
            ("table", "Some of our tea-estate plants in Assam",
             ["Estate", "Capacity", "Our role"],
             [["Koomber Tea Estate (Goodricke), Cachar", "595 kWp", "Installation partner; inaugurated by the CM, 1 Oct 2026"],
              ["Koilamari Tea Estate (M.K. Shah Exports), North Lakhimpur", "350 kWp", "Complete EPC; inaugurated 30 Dec 2026"],
              ["Towkok and Manjushree (Jay Shree Tea), Sonari", "1035 kWp", "Supply, installation & commissioning, DG synchronisation"],
              ["Orangajuli Tea Estate (Goodricke), Udalguri", "450 kW", "Installation partner; commissioned on Janmashtami 2026"],
              ["Harmutty Tea Estate (Goodricke), North Lakhimpur", "400 kWp", "Installation & commissioning; inaugurated 7 Oct 2026"],
              ["Borpatra Tea Estate (Goodricke), Sivasagar", "230 kWp", "Turnkey implementation, APDCL approvals"],
              ["Rossell India estates", "170 kWp to 493 kWp", "Piling, installation & commissioning"],
              ["Amalgamated Plantations estates", "About 5 MW across estates", "Piling, BOS, installation & commissioning"]]),
            ("fig",) + IMG["koilamari"] + ("Koilamari Tea Estate, North Lakhimpur: 350 kWp across the road from the tea factory, photographed on 30 December 2026.",),
            ("cta", "Running a tea estate in Assam or the Dooars? Let us look at your factory load and your land."),
        ]),
    ],
    faq=[("Can tea gardens in Assam use their land for solar?",
          "Yes. The Chief Minister has announced that tea garden owners may use up to 5% of their land for solar generation, and the state's solar policy caps solar on tea-garden land at 5% of the landholding. A bill of July 2026 would also allow that land to be leased to others; check whether it is in force."),
         ("Can solar work with a tea estate's diesel generators?",
          "Yes. With a DG synchronisation controller the solar plant keeps running during grid outages alongside the generators, cutting diesel use."),
         ("Rooftop or ground-mount for a tea factory?",
          "Ground-mount on spare non-plantation land is often better: it avoids old factory roofs and can be sized to the load. Rooftop works where the roof is sound and well oriented."),
         ("What size of plant suits a tea estate?",
          "Most estates we work with install between about 200 kWp and 600 kWp, sized to the factory's daytime load in the plucking season and to grid limits.")],
    sources=src("cm_assam", "assam_icep", "assam_aerc", "assam_dte", "as_tea_bill", "ap_tariff", "assam_tea", "sentinel_koomber", "hub_orangajuli"),
    related=["net-metering-india.html", "rooftop-vs-ground-mount-solar.html", "capex-vs-opex-solar.html"],
    cases=["project-koomber-tea-estate-595kwp-solar-cm-inauguration.html", "project-koilamari-tea-estate-350kwp-solar.html", "project-jayshree-tea-1mw-solar-assam.html"],
    services=["solar-for-tea-estates.html", "service-ground-mount.html", "solar-installation-commissioning.html"],
))

# ======================================================================= 12
A(dict(
    file="choose-solar-epc-partner.html", short="Choosing a solar EPC", tag="Buyer's Guide", date="2026-10-02", updated=UPDATED,
    old_ids=["choose-solar-epc-partner"],
    title="How to Choose a Solar EPC and Installation Partner in India: 12 Questions to Ask",
    seo_title="How to Choose a Solar EPC in India | Arrays Ingenieria",
    desc="12 questions to ask before hiring a solar EPC or installation partner in India: track record, documents, equipment, safety, approvals and warranties.",
    summary="The partner you choose decides how your plant performs for 25 years. Twelve questions to ask any solar EPC or installation contractor, what good answers look like, and the red flags to walk away from.",
    hero=IMG["koomber_tour"], keywords=["solar EPC company India", "choose solar installer", "solar EPC checklist", "solar contractor questions", "best solar EPC"],
    takeaways=["Ask for <strong>documented</strong> projects: purchase orders, client certificates and site visits, not just photos",
               "Check who will actually be on site: in-house crews and supervisors, or labour subcontracted at the last minute",
               "Insist on ALMM-listed modules and BIS-certified inverters named in the contract",
               "Ask how the contractor handles safety, approvals (DISCOM, CEIG) and testing at handover",
               "Compare quotations on the same specification; the cheapest bid often hides thinner cables, weaker structures or missing items"],
    sections=[
        dict(h="Why the partner matters more than the panel", blocks=[
            "Two plants built with identical modules can perform very differently. Structure design, cable sizing, earthing, string layout, "
            "workmanship at every connector and the quality of commissioning tests decide how much power the plant makes and how safely it runs "
            "for 25 years. That is the contractor's work.",
        ]),
        dict(h="The 12 questions", blocks=[
            ("table", "Questions to ask a solar EPC or installation partner",
             ["#", "Question", "A good answer looks like"],
             [["1", "Which comparable plants have you built?", "Named projects of similar size and type, with locations and dates"],
              ["2", "Can I see purchase orders, completion or appreciation certificates?", "Documents from clients and EPC majors, and references you can call"],
              ["3", "Who will be on site?", "Named project manager and site engineer; in-house crews for critical work"],
              ["4", "Which modules and inverters, exactly?", "Make, model and ALMM / BIS status written into the contract"],
              ["5", "How is the structure designed?", "Wind-load design for your location, galvanising spec, roof or pile calculations"],
              ["6", "How are cables sized and routed?", "Voltage-drop calculation, UV-resistant DC cable, proper trays and glands"],
              ["7", "How do you earth and protect the plant?", "Separate DC and AC earthing, lightning protection, surge devices, tested earth resistance"],
              ["8", "Who handles approvals?", "The contractor files DISCOM, net-metering and CEIG paperwork"],
              ["9", "What tests will you hand over?", "Insulation resistance, polarity, string Voc/Isc, earth resistance, inverter settings, as-built drawings"],
              ["10", "What is your safety system?", "Permits, PPE, work-at-height and electrical isolation procedures, toolbox talks, ISO 45001"],
              ["11", "What warranties and guarantees?", "Manufacturer warranties passed on, workmanship warranty, performance commitment"],
              ["12", "What happens after handover?", "O&M or module-cleaning options, a contact for faults, response times"]]),
        ]),
        dict(h="Red flags", blocks=[
            ("ul", ["\"Tier-1 equivalent\" modules or unnamed inverters in the quotation",
                    "No earthing or lightning-protection design, or a lump sum for \"BOS\" with no detail",
                    "A price far below others on the same specification",
                    "No site visit before quoting",
                    "Reluctance to put approvals, testing or handover documents in the contract"]),
        ]),
        dict(h="How to compare quotations fairly", blocks=[
            ("steps", [("Fix the specification", "Capacity (kWp DC and kW AC), module and inverter class, structure type, cable sizes."),
                       ("Ask for a bill of quantities", "Line items for modules, inverters, structures, cables, earthing, LA, ACDB/DCDB, civil works, approvals."),
                       ("Compare like with like", "Normalise each quote to the same scope; add the missing items to the cheaper ones."),
                       ("Check the generation estimate", "The same location and assumptions should give similar yields; an outlier needs explaining."),
                       ("Read the contract", "Payment milestones tied to progress, delay and performance clauses, warranty start dates.")]),
        ]),
        dict(h="Our answers", blocks=[
            "Our entire team is <a href=\"ex-servicemen-led-msme.html\">ex-army</a>, and we are certified to ISO 9001, ISO 14001 and ISO 45001. Our <a href=\"projects.html\">projects "
            "page</a> lists our work, and our case studies carry the client certificates and press coverage behind them. We do not manufacture "
            "modules or inverters, so we specify and document the makes your project requires.",
            ("fig",) + IMG["koomber_tour"] + ("Our team with the Chief Minister of Assam at the Koomber Tea Estate plant, 1 October 2026.",),
            ("cta", "Put our answers to the test: ask us all 12 questions about your project."),
        ]),
    ],
    faq=[("How do I check a solar EPC company's track record?",
          "Ask for named projects of similar size, client purchase orders or certificates, and references you can call. Visit a working plant if you can."),
         ("Should the EPC contract name the module and inverter brands?",
          "Yes. The make, model and certification (ALMM for modules, BIS for inverters) should be written into the contract and the bill of quantities."),
         ("What documents should I get at handover?",
          "As-built drawings, test reports (insulation, polarity, string voltages and currents, earth resistance), inverter settings, warranty certificates, approvals and an O&M manual."),
         ("Is the cheapest solar quote a bad idea?",
          "Not always, but compare quotations on the same specification and bill of quantities. Large price gaps usually come from thinner cables, lighter structures or missing items.")],
    sources=src("qco", "almm"),
    related=["solar-plant-commissioning-checklist.html", "solar-quality-standards-bis-cea.html", "capex-vs-opex-solar.html"],
    cases=["project-koomber-tea-estate-595kwp-solar-cm-inauguration.html", "project-super-smelters-1980kwp-rooftop-solar.html", "project-amalgamated-plantations-assam-tea-estates-solar.html"],
    services=["capex-solar-epc.html", "solar-installation-commissioning.html", "quality-safety.html"],
))

# ======================================================================= 13
A(dict(
    file="rooftop-vs-ground-mount-solar.html", short="Rooftop vs ground-mount", tag="System Design", date="2026-10-02", updated=UPDATED,
    old_ids=["rooftop-vs-ground-mount"],
    title="Rooftop vs Ground-Mount Solar: Which Is Right for Your Site?",
    seo_title="Rooftop vs Ground-Mount Solar Guide | Arrays Ingenieria",
    desc="Rooftop or ground-mount solar? Cost, space, structure, roof safety, piling, fencing, approvals and maintenance compared, with lessons from our sites.",
    summary="Use the roof you already have, or build on land? A practical comparison of rooftop and ground-mount solar: cost, space, structure, safety, foundations, approvals and maintenance.",
    hero=IMG["balaji"], keywords=["rooftop vs ground mount solar", "ground mounted solar plant", "industrial rooftop solar", "sheet roof solar", "solar pile foundation"],
    takeaways=["Rooftop uses space you already have and avoids land, fencing and piling costs",
               "Ground-mount gives freedom to size, orient and maintain the plant, and avoids old or weak roofs",
               "Industrial sheet roofs need a structural check, purlin-mounted structures and skylight safety mesh",
               "Ground-mount needs a soil test, pile foundations sized to it, fencing and drainage",
               "Many sites combine both: rooftop on the sound sheds, ground-mount on spare land"],
    sections=[
        dict(h="The short answer", blocks=[
            ("table", "Rooftop and ground-mount solar compared",
             ["Factor", "Rooftop", "Ground-mount"],
             [["Space", "Uses existing roofs", "Needs land (roughly 4 to 5 acres per MW for fixed-tilt)"],
              ["Cost per kWp", "Usually lower: no land, fencing or piling", "Higher civil cost, but scale can offset it"],
              ["Size", "Limited by roof area and strength", "Sized to need (and land available)"],
              ["Orientation and tilt", "Follows the roof", "Optimised for yield"],
              ["Structure", "Purlin clamps or ballast; roof-load check essential", "Piles or foundations to the soil test"],
              ["Safety", "Work at height; skylight mesh, lifelines, walkways", "Ground-level work; fencing and security"],
              ["Maintenance", "Access via walkways; roof-wash systems", "Easy access; vegetation control"],
              ["Best for", "Factories, warehouses, commercial buildings", "Tea estates, open-access and captive plants, farms"]]),
        ]),
        dict(h="Rooftop: what makes a good roof", blocks=[
            ("ul", ["<strong>Strength:</strong> a structural engineer confirms the roof and purlins can carry the added load and wind uplift.",
                    "<strong>Remaining life:</strong> re-roof first if the sheets have only a few years left; removing a plant to re-roof is costly.",
                    "<strong>Shade-free area:</strong> watch for parapets, tanks, chimneys and neighbouring buildings.",
                    "<strong>Safety for life:</strong> skylight safety mesh over translucent sheets, lifelines and walkways for cleaning crews."]),
            ("fig",) + IMG["balaji"] + ("A sheet-roof plant at Sitarganj, Uttarakhand. On industrial roofs we install skylight safety mesh so nobody falls through translucent sheets during installation or cleaning.",),
        ]),
        dict(h="Ground-mount: what makes a good site", blocks=[
            ("ul", ["<strong>Soil test first:</strong> it decides pile depth and diameter, and whether augered or driven piles suit.",
                    "<strong>Drainage and flooding:</strong> low-lying land needs raised structures and drains.",
                    "<strong>Evacuation:</strong> the distance to your meter or the grid connection point.",
                    "<strong>Security:</strong> chain-link fencing, gates and lighting.",
                    "<strong>Land rules:</strong> in Assam, tea gardens may use up to 5% of their land for solar (see <a href=\"solar-for-assam-tea-estates-guide.html\">our tea-estate guide</a>)."]),
            ("fig",) + IMG["piling"] + ("Pile foundations on a utility-scale project. Depth, alignment and levels set the quality of everything built on top.",),
        ]),
        dict(h="When to combine both", blocks=[
            "Plenty of sites use both: rooftop on sound sheds near the main load, ground-mount on spare land for the rest. The two can feed the same "
            "distribution board or separate meters, depending on your connection and state rules.",
            ("cta", "Not sure which suits your site? Send us a roof photo or a land sketch and your bills."),
        ]),
    ],
    faq=[("Is rooftop solar cheaper than ground-mount?",
          "Usually per kWp, because there is no land, fencing or piling. Ground-mount can be competitive at larger scale and gives more freedom in size and orientation."),
         ("How much land does a 1 MW ground-mount solar plant need?",
          "Roughly 4 to 5 acres for a fixed-tilt plant, depending on module efficiency, row spacing and the shape of the land."),
         ("Can any factory roof take solar panels?",
          "Not always. A structural check of the sheets, purlins and trusses is essential, and old roofs should be replaced before installation."),
         ("Why do sheet roofs need skylight mesh?",
          "Translucent skylight sheets cannot take a person's weight. Safety mesh under or over them protects installers and cleaning crews.")],
    sources=src("cm_assam", "qco"),
    related=["solar-for-assam-tea-estates-guide.html", "green-energy-open-access.html", "solar-om-module-cleaning.html"],
    cases=["project-balaji-action-sitarganj-4mwp-solar.html", "project-apar-industries-jharsuguda-1-2mwp-rooftop-solar.html", "project-rossell-india-assam-tea-estates-solar.html"],
    services=["service-rooftop.html", "service-ground-mount.html", "service-piling.html"],
))

# ======================================================================= 14
A(dict(
    file="solar-om-module-cleaning.html", short="Solar O&M and cleaning", tag="O&M", date="2026-10-02", updated=UPDATED,
    old_ids=["solar-om-roi"],
    title="Solar O&M and Module Cleaning: Protecting 25 Years of Returns",
    seo_title="Solar O&M and Module Cleaning Guide | Arrays Ingenieria",
    desc="Why operation and maintenance decides a solar plant's return: module cleaning systems, inspections, thermography, earthing checks and a schedule.",
    summary="A solar plant has no moving parts, but it still needs care. Module cleaning, inspections, thermography, inverter and earthing checks, and a practical maintenance schedule that keeps generation where it should be.",
    hero=IMG["towkok"], keywords=["solar O&M India", "solar module cleaning system", "solar plant maintenance", "performance ratio solar", "solar thermography"],
    takeaways=["Dust and bird droppings can cut output noticeably between cleanings, especially in dry, dusty months",
               "A fixed <strong>module cleaning system</strong> (pipes, valves and nozzles) makes regular washing quick and safe",
               "Track the <strong>performance ratio</strong> monthly; a falling ratio is the first sign of a problem",
               "Thermography and string-current checks find hot spots, failed bypass diodes and loose connectors early",
               "Earthing resistance and lightning protection should be tested every year, before the monsoon"],
    sections=[
        dict(h="Why O&M decides your return", blocks=[
            "A solar plant's return comes from the units it generates over 25 years. Losing even a few per cent of output every year to dirt, "
            "tripping inverters or failed strings adds up to years of lost payback. Good operation and maintenance (O&M) protects that output, "
            "and keeps the plant safe.",
        ]),
        dict(h="Module cleaning: how, how often and with what", blocks=[
            ("table", "Cleaning options compared",
             ["Method", "How it works", "Suits"],
             [["Manual with hose and brush", "Crews wash with water and soft brushes", "Small plants; sites with easy, safe access"],
              ["Fixed module cleaning system (MCS)", "A permanent HDPE or uPVC pipe network with valves and hose points across the array", "Rooftop and ground plants of any size; fast and safe"],
              ["Robotic cleaning", "Waterless or low-water robots run along the rows", "Large, uniform utility plants"]]),
            "Cleaning frequency depends on dust, rain and bird activity: often every one to two weeks in dry, dusty months and less in the monsoon. "
            "Use soft or demineralised water where possible, never abrasive tools, and clean in the early morning or late afternoon so cold water "
            "does not hit hot glass.",
            ("note", "What we install",
             "Most of our plants include a module cleaning system: an HDPE or uPVC pipe network from the water tapping point to hose points across "
             "the array, so the estate or factory team can wash the modules safely without walking on them."),
        ]),
        dict(h="The maintenance schedule", blocks=[
            ("table", "A practical O&M schedule",
             ["Frequency", "Task"],
             [["Daily / remote", "Check inverter status and generation on the monitoring portal; investigate alarms"],
              ["Weekly to fortnightly", "Module cleaning (more often in dusty months); visual check for damage and shading"],
              ["Monthly", "Compare generation with expected; calculate performance ratio; check string currents"],
              ["Quarterly", "Inspect DC and AC connections, cable trays, glands and labels; clean inverter filters and vents"],
              ["Half-yearly", "Thermographic (infrared) scan of modules and boards; torque check on terminations"],
              ["Yearly, before monsoon", "Test earth-pit resistance, lightning arrestors and surge protection; check structure bolts and corrosion"]]),
        ]),
        dict(h="Reading the numbers: performance ratio", blocks=[
            "The <strong>performance ratio (PR)</strong> compares what the plant actually generated with what it should have generated for the "
            "sunlight it received. It strips out the weather, so a falling PR points to a plant problem: dirt, a failed string, an inverter "
            "derating, or shading from new growth. Track it monthly and act when it drops.",
        ]),
        dict(h="Common faults and what causes them", blocks=[
            ("ul", ["<strong>Hot spots</strong> on modules: cracked cells, failed bypass diodes or persistent shading; found by thermography.",
                    "<strong>Low string current:</strong> a loose MC4 connector, a damaged cable or a dirty or shaded row.",
                    "<strong>Inverter trips:</strong> grid voltage excursions, insulation faults (often moisture in junction boxes) or overheating.",
                    "<strong>Earth faults after rain:</strong> damaged DC cable insulation or water ingress; test insulation resistance."]),
            ("cta", "Want a module cleaning system or an O&M plan for an existing plant? We install and service both."),
        ]),
    ],
    faq=[("How often should solar panels be cleaned in India?",
          "Typically every one to two weeks in dry, dusty months and less often in the monsoon. Watch generation: a drop after dry spells shows when cleaning is due."),
         ("What is a module cleaning system?",
          "A permanent network of pipes, valves and hose points across a solar array that lets crews wash modules quickly and safely without walking on them."),
         ("What is a good performance ratio?",
          "Well-built and well-maintained plants commonly run at about 75% to 85%, depending on climate and design. The trend matters more than the figure."),
         ("Do solar plants need maintenance during the monsoon?",
          "Less cleaning, but more electrical attention: check earthing, lightning protection and insulation before and after heavy rain.")],
    sources=src("qco"),
    related=["solar-plant-commissioning-checklist.html", "solar-quality-standards-bis-cea.html", "rooftop-vs-ground-mount-solar.html"],
    cases=["project-super-smelters-1980kwp-rooftop-solar.html", "project-tata-motors-jamshedpur-5-5mw-solar-piling.html", "project-jayshree-tea-1mw-solar-assam.html"],
    services=["service-om.html", "solar-installation-commissioning.html"],
))

# ======================================================================= 15
A(dict(
    file="solar-quality-standards-bis-cea.html", short="Solar quality standards", tag="Standards & Safety", date=UPDATED, updated=RECHECKED,
    title="Solar Quality and Safety Norms in India (2027): BIS, the Quality Control Order, CEA and CEIG",
    seo_title="Solar Standards in India: BIS, CEIG | Arrays Ingenieria",
    desc="Quality and safety norms for solar plants in India in 2026: the BIS Quality Control Order, key IS/IEC standards for each part and CEIG approval.",
    summary="What makes a solar plant compliant in 2026: the BIS Quality Control Order for modules, inverters and batteries, the standards each component should meet, the Electrical Inspector's approval, and site safety.",
    hero=IMG["earthing"], keywords=["solar quality control order", "BIS solar inverter", "IS 16221", "CEIG approval solar", "solar safety standards India"],
    takeaways=["The revised <strong>Solar Systems, Devices and Components Goods Order, 2025</strong> (notified 27 January 2025) requires BIS certification for modules, solar inverters and storage batteries",
               "Inverters above 200 kW can be supplied on self-certification only until <strong>31 December 2026</strong>; we found no further extension",
               "Modules must also meet ALMM where it applies (see our ALMM guide)",
               "Plants above the voltage and capacity thresholds need the <strong>Electrical Inspector's (CEIG) approval</strong> before energisation under the CEA safety regulations",
               "Earthing, lightning protection, surge protection and documented commissioning tests are what keep a plant safe for 25 years"],
    sections=[
        dict(h="Three layers of compliance", blocks=[
            ("ol", ["<strong>Product certification:</strong> each component meets its Indian Standard and carries the BIS mark (and, for modules, ALMM where applicable).",
                    "<strong>Design and installation:</strong> the plant is designed and built to the electrical safety regulations and good practice.",
                    "<strong>Inspection and approval:</strong> the DISCOM and, where required, the Electrical Inspector approve the plant before it is energised."]),
        ]),
        dict(h="The BIS Quality Control Order", blocks=[
            "MNRE notified the revised <strong>Solar Systems, Devices and Components Goods (Requirement for Compulsory Registration) Order, 2025</strong> "
            "in the Gazette on <strong>27 January 2025</strong>, effective after a 180-day transition. It covers <strong>solar PV modules, inverters for "
            "solar PV applications and storage batteries</strong>. These must conform to the notified Indian Standards and carry the BIS Standard Mark "
            "under a BIS licence; products made only for export are exempt.",
            "Inverters above 200 kW were allowed extra time. MNRE's order of 3 July 2026 (S.O. 3706(E)) lets makers self-certify them until "
            "<strong>31 December 2026</strong>, backed by valid IEC certificates matching the Indian Standards. When we checked on 22 December 2026 we had found no "
            "further extension, so for a plant due in 2027 ask for the BIS licence of the exact inverter model.",
        ]),
        dict(h="The standards each component should meet", blocks=[
            ("table", "Common standards for solar plant components",
             ["Component", "Standards to ask for", "What they cover"],
             [["Crystalline PV modules", "IS 14286 / IEC 61215; IS/IEC 61730", "Design qualification and type approval; safety"],
              ["Grid-tied inverters", "IS 16221 (Parts 1 and 2) / IEC 62109; IS 16169", "Safety of power converters; islanding-prevention test"],
              ["DC cables", "IS 17293 / EN 50618 type solar cables", "UV-resistant, double-insulated cables for PV"],
              ["AC power cables", "IS 7098 (XLPE)", "Armoured LT cables to the distribution board"],
              ["Earthing", "IS 3043", "Code of practice for earthing"],
              ["Lightning protection", "IS/IEC 62305", "Lightning protection of structures"],
              ["Commissioning and documentation", "IEC 62446-1", "System documentation, commissioning tests and inspection"],
              ["Storage batteries", "Notified IS for the battery type", "Covered by the 2025 Quality Control Order"]]),
            ("warn", "Standards are revised",
             "BIS revises standards and adds parts over time, and sources differ on which part covers what. Ask the supplier for the BIS licence and "
             "test reports for the exact model supplied, and keep them in the project file."),
        ]),
        dict(h="CEA safety regulations and CEIG approval", blocks=[
            "The Central Electricity Authority's <strong>safety and electric supply regulations</strong> set the rules for electrical installations, "
            "including clearances, earthing, protection and inspection. Installations above the specified voltage, and in many states above a set "
            "capacity, must be inspected and approved by the <strong>Electrical Inspector</strong> (the Chief Electrical Inspector to Government, "
            "CEIG, in many states) before they are energised.",
            ("steps", [("Drawing approval", "Submit single-line diagram, layout and equipment details for approval where the state requires it."),
                       ("Build to the approved design", "Install with the specified protection, earthing and clearances."),
                       ("Test", "Insulation resistance, earth resistance, protection settings and relay tests, recorded on the prescribed formats."),
                       ("Inspection", "The Electrical Inspector inspects the installation and the test records."),
                       ("Approval to energise", "With approval, the DISCOM completes metering and synchronisation.")]),
            ("note", "Our practice",
             "We handle CEIG approvals and liaison as part of our scope on many projects, from rooftop plants on industrial sheds to ground-mount plants, "
             "and keep the test records the inspector expects."),
        ]),
        dict(h="Safety on site", blocks=[
            ("ul", ["Permit-to-work and electrical isolation (lock-out, tag-out) before any work on live DC or AC circuits",
                    "Work-at-height controls on roofs: lifelines, harnesses, edge protection and skylight safety mesh",
                    "PPE suited to the task: helmets, insulated gloves, safety shoes, eye protection",
                    "Daily toolbox talks and supervision by trained engineers",
                    "A safety management system certified to ISO 45001"]),
            ("fig",) + IMG["earthing"] + ("Earthing and electrical safety works on a solar plant: a 25-year plant is only as safe as its earthing and protection.",),
            ("cta", "Need a plant that passes inspection first time? Our ex-army team builds to the standards and documents every test."),
        ]),
    ],
    faq=[("Do solar inverters need BIS certification?",
          "Yes. Under the 2025 Quality Control Order, inverters for solar PV applications must carry the BIS Standard Mark. Inverters above 200 kW were given extra time, reportedly to the end of 2026."),
         ("Which standards should solar modules meet?",
          "IS 14286 / IEC 61215 for design qualification and IS/IEC 61730 for safety, and ALMM listing where the project falls under the ALMM order."),
         ("What is CEIG approval for solar?",
          "Approval by the Electrical Inspector that the installation meets the CEA safety regulations, required before energising plants above the specified voltage or, in many states, above a set capacity."),
         ("What tests should be done at commissioning?",
          "Insulation resistance, polarity, string open-circuit voltage and short-circuit current, earth resistance, protection settings and functional checks, documented to IEC 62446-1.")],
    sources=src("qco", "qco_inv", "qco_inv2", "almm"),
    related=["solar-plant-commissioning-checklist.html", "almm-list-ii-solar-cells.html", "choose-solar-epc-partner.html"],
    cases=["project-apar-industries-jharsuguda-1-2mwp-rooftop-solar.html", "project-balaji-action-sitarganj-4mwp-solar.html", "project-dcm-hisar-10mw-solar-civil-works.html"],
    services=["quality-safety.html", "solar-installation-commissioning.html"],
))

# ======================================================================= 16
A(dict(
    file="battery-storage-with-solar.html", short="Battery storage with solar", tag="Storage", date=UPDATED, updated=NEWYEAR,
    title="Battery Storage with Solar in India: The Rules, the Drafts for 2027 and When It Pays",
    seo_title="Battery Storage with Solar in India | Arrays Ingenieria",
    desc="Battery storage with solar in India: the drafts for 2027 and 2028, the Rs 14,500 crore scheme, tender rules, and when a battery pays for a business.",
    summary="Storage is becoming part of India's solar story. What is in force, what is only a draft for 2027 and 2028, what the government pays for, and when a battery makes sense for a business.",
    hero=IMG["manjushree"], keywords=["battery storage solar India", "BESS VGF", "co-located storage solar tender", "solar plus storage", "energy storage India 2027", "CEA storage draft"],
    takeaways=["A February 2025 Power Ministry advisory asks for <strong>two-hour co-located storage equal to 10% of solar capacity</strong> in future solar tenders",
               "A draft of September 2026 would ask new <strong>ground-mounted</strong> solar plants for storage of at least 10% of their capacity, for two hours, from <strong>1 July 2027</strong>. It is not final",
               "The Cabinet approved a <strong>Rs 14,500 crore</strong> scheme for 92 GWh of grid storage on 4 November 2026. It is for grid projects, not for a factory's own battery",
               "Co-located battery projects commissioned by <strong>30 June 2028</strong> keep an ISTS charges waiver under the 2025 amendment",
               "The <strong>revised draft consumer rules of November 2026</strong> propose storage of at least 20% of daily generation for rooftop systems above a threshold, 10 kW where the state sets none, from <strong>1 April 2028</strong>",
               "For C&I owners, storage pays where evening tariffs are high, diesel back-up is costly or export is restricted"],
    sections=[
        dict(h="Why storage is arriving now", blocks=[
            "Solar generates in the middle of the day; demand peaks in the evening. As solar grows past 180 GW, grids need to move cheap daytime "
            "energy into the evening. Battery prices have fallen sharply, so policy is now nudging storage into new solar projects.",
        ]),
        dict(h="The policy picture", blocks=[
            ("table", "Storage policy in India, checked on 30 December 2026",
             ["Measure", "What it does", "Status"],
             [["Co-located storage in solar tenders", "Two-hour storage equal to 10% of the solar capacity in future tenders by implementing agencies and states", "Ministry of Power advisory, February 2025; applies to future tenders, not existing projects or PM Surya Ghar"],
              ["Storage at new ground-mounted plants", "Storage of at least 10% of the plant's capacity, for two hours; four hours for plants commissioned from July 2029", "Draft of the Central Electricity Authority, 3 September 2026, for solar on the ground and onshore wind commissioned after 1 July 2027. Comments closed on 4 October; we found no final version"],
              ["Viability gap funding (VGF)", "Central support to make grid storage viable: 30 GWh of batteries, 60 GWh of pumped hydro and 2 GWh of other technologies", "Rs 14,500 crore scheme approved by the Cabinet on 4 November 2026, for 2026-27 to 2030-31. It follows an earlier round of about Rs 5,400 crore in 2025"],
              ["ISTS charges waiver", "Waiver for co-located BESS commissioned by 30 June 2028 (where power is consumed outside the host state), and for pumped storage awarded by that date", "Amended in June 2025"],
              ["Storage with rooftop solar", "Storage of at least 20% of daily generation, or a proportion the state commission sets, above a threshold (10 kW by default)", "Proposed in the revised draft consumer rules of 23 November 2026; this part would start on 1 April 2028; not final"],
              ["Chhattisgarh", "20% storage for larger projects and a 30% cap on banking", "CSERC's Third Amendment, 2026; takes effect when published in the gazette"]]),
            ("warn", "Advisory, draft and final",
             "Some of these are advisories or drafts. Tender documents and final notifications decide what is binding for a given project."),
        ]),
        dict(h="When a battery pays for a business", blocks=[
            ("ul", ["<strong>Evening peak tariffs:</strong> with time-of-day tariffs, shifting solar into the peak is worth more (see <a href=\"net-metering-india.html\">net metering and ToD</a>).",
                    "<strong>Diesel back-up:</strong> estates and factories that run DG sets during outages can cut diesel use.",
                    "<strong>Export limits:</strong> where exports are capped or poorly paid, storing surplus beats spilling it.",
                    "<strong>Demand charges:</strong> trimming peaks can lower contract demand."]),
            "Where none of these apply, a solar plant sized to daytime load, without storage, usually gives the fastest payback.",
        ]),
        dict(h="Designing solar-plus-storage", blocks=[
            ("ul", ["Decide the job: peak shifting, back-up, or both. That sets kW and kWh.",
                    "Choose the coupling: AC-coupled batteries are simpler to add to an existing plant; DC-coupled suit new builds.",
                    "Specify certified batteries and a battery management system; storage batteries fall under the BIS Quality Control Order.",
                    "Plan fire safety, ventilation and space, and get the approvals the DISCOM and Electrical Inspector require."]),
            ("cta", "Thinking about adding storage to an existing plant? We can review your load and tariff first."),
        ]),
    ],
    faq=[("Is battery storage mandatory with solar in India?",
          "Not for most existing or private projects. A February 2025 advisory asks for two-hour storage equal to 10% of capacity in future solar tenders, and two drafts go further: one for new ground-mounted plants from 1 July 2027, and one for rooftop systems above a threshold from 1 April 2028. Neither is final."),
         ("How big a battery would the draft 20% rule need?",
          "As a rough guide, a 100 kWp plant makes about 400 units on an average day, so 20% is about 80 kWh of storage. The final rules and your state commission would fix the exact figure."),
         ("What is VGF for battery storage?",
          "Viability gap funding: central support that covers part of the cost of grid battery projects to make them viable. The Cabinet approved a Rs 14,500 crore scheme for 92 GWh of storage on 4 November 2026. It is meant for grid projects chosen by bidding, not for a battery at a factory."),
         ("Does a factory need a battery with rooftop solar?",
          "Usually not. A plant sized to daytime load gives the fastest payback. Storage pays where evening tariffs are high, diesel back-up is costly or exports are restricted.")],
    sources=src("ess_pv", "ess_mop", "ess_vgf", "ess_cea", "ess_cea2", "ess_market", "bess_2025", "draft_nov_pdf", "draft_nov", "draft_nov_bess", "draft_nov_2028", "cg_bess", "qco"),
    related=["solar-policy-update-january-2027.html", "net-metering-india.html", "green-energy-open-access.html"],
    cases=["project-jayshree-tea-1mw-solar-assam.html"],
    services=["capex-solar-epc.html", "service-ground-mount.html"],
))

# ======================================================================= 17
A(dict(
    file="solar-plant-commissioning-checklist.html", short="Commissioning checklist", tag="Installation & Commissioning", date=UPDATED, updated=UPDATED,
    title="Solar Plant Installation and Commissioning: The Complete Step-by-Step Checklist",
    seo_title="Solar Installation & Commissioning Steps | Arrays Ingenieria",
    desc="Step by step through installing and commissioning a solar plant in India: civil works, structures, modules, cabling, earthing, tests and handover.",
    summary="What actually happens between the purchase order and the day a solar plant goes live. Every stage of installation and commissioning, the tests that prove the plant is safe, and the documents you should receive at handover.",
    hero=IMG["bp_puja"], keywords=["solar installation and commissioning", "solar commissioning checklist", "solar I&C process", "solar plant testing", "solar handover documents"],
    takeaways=["Installation runs in a fixed order: civil works, structures, modules, DC cabling, inverters, AC side, earthing and protection",
               "Every connection is a potential fault: torque, crimping, gland sealing and labelling matter",
               "Commissioning proves the plant: insulation resistance, polarity, string voltages and currents, earth resistance, protection and grid tests",
               "Inspection and approvals (DISCOM, CEIG) come before energisation",
               "At handover you should receive as-built drawings, test reports, warranties, approvals and an O&M manual"],
    sections=[
        dict(h="Before anyone picks up a tool", blocks=[
            ("ul", ["Approved layout and single-line diagram; structure and foundation design",
                    "Safety plan, permits and inductions for every worker; the client's site rules signed off",
                    "Material receipt checks: module and inverter models, serial numbers and certificates matched to the specification",
                    "A storage area that keeps modules flat, dry and secure"]),
        ]),
        dict(h="Stage by stage: installation", blocks=[
            ("steps", [("Civil works", "Earth-pit chambers and covers, equipment foundations for inverters, ACDB and ITB, cable trenches, and for ground-mount plants the piles or foundations, drainage and fencing."),
                       ("Module mounting structures", "Erect and align the structures to the design tilt and levels; torque every bolt; on sheet roofs, fix to purlins with the right clamps and seal every penetration."),
                       ("Module installation", "Mount modules with the specified clamps and torque; keep gaps for expansion; do not stand on modules."),
                       ("DC cabling and stringing", "Connect module to module and run string cables in UV-protected conduit or trays to the combiner boxes or inverters; crimp MC4 connectors with the right tool; label every string."),
                       ("Inverters", "Mount inverters on their stands or foundations with ventilation clearance; terminate DC and AC cables; configure grid settings."),
                       ("AC side", "Lay armoured AC cables to the ACDB and the point of connection; terminate with proper glands and lugs."),
                       ("Earthing and protection", "Separate DC and AC earthing with tested earth pits; lightning arrestors; surge protection devices; equipotential bonding of structures."),
                       ("Ancillaries", "Module cleaning system, walkways or lifelines, safety signage, fire extinguishers and monitoring.")]),
            ("fig",) + IMG["bp_banner"] + ("The AC distribution board and inauguration banner at the 230 kWp Borpatra Tea Estate plant, Assam: the point where the solar plant meets the estate's supply.",),
        ]),
        dict(h="Commissioning: the tests that prove the plant", blocks=[
            ("table", "Commissioning tests and what they show",
             ["Test", "What it checks", "Typical acceptance"],
             [["Visual inspection", "Damage, mounting, cable routing, labels, clearances", "No defects; matches drawings"],
              ["Polarity and continuity", "Every string wired correctly", "Correct polarity on every string"],
              ["String open-circuit voltage (Voc)", "Correct number of modules and no faulty ones", "Within a few per cent of expected for the conditions"],
              ["String short-circuit or operating current", "Strings performing alike", "Strings matched within tolerance for the irradiance"],
              ["Insulation resistance", "No leakage from DC conductors to earth", "Above the minimum for the system voltage"],
              ["Earth resistance", "Earthing system effective", "Within the design value"],
              ["Inverter functional tests", "Start-up, grid synchronisation, anti-islanding and protection settings", "Operates and trips as specified"],
              ["Performance check", "Output against irradiance", "Consistent with the design yield"]]),
            "Tests are recorded on formats that follow IEC 62446-1 and the DISCOM's and Electrical Inspector's requirements, so the same records "
            "serve the client, the approvals and future O&M.",
        ]),
        dict(h="Inspection, approvals and going live", blocks=[
            ("ol", ["DISCOM inspection and, where required, the Electrical Inspector's (CEIG) inspection",
                    "Installation of the bidirectional or generation meter",
                    "Synchronisation with the grid and, at tea estates and factories with diesel back-up, with the DG sets",
                    "Commissioning certificate and, for scheme projects, portal updates"]),
        ]),
        dict(h="What you should receive at handover", blocks=[
            ("ul", ["As-built layout and single-line diagram",
                    "Test reports for every string and every test above",
                    "Equipment list with serial numbers, warranty certificates and BIS / ALMM documents",
                    "Approvals: DISCOM, net-metering or open-access, CEIG",
                    "O&M manual, cleaning procedure and a contact for faults",
                    "Training for the site electrician or estate team"]),
            "On many of our projects the installation & commissioning scope also includes collecting the warranty certificates and the client's "
            "I&C-cum-handover certificate, so the plant owner and the EPC both close the project with a complete file.",
            ("cta", "Need an installation & commissioning partner for a rooftop or ground-mount plant? Our ex-army team works Pan-India."),
        ]),
    ],
    faq=[("What does installation and commissioning (I&C) of a solar plant include?",
          "Civil works for equipment, mounting structures, module installation, DC and AC cabling, inverters, earthing and protection, then testing, inspection, grid synchronisation and handover."),
         ("How long does it take to install a 1 MW solar plant?",
          "With materials on site and approvals moving, installation of a 1 MW rooftop or ground-mount plant typically takes several weeks; approvals can add more. Weather and site access matter."),
         ("What tests are done when a solar plant is commissioned?",
          "Visual inspection, polarity and continuity, string Voc and current, insulation resistance, earth resistance, inverter functional and protection tests, and a performance check."),
         ("What documents should I get after solar installation?",
          "As-built drawings, test reports, equipment and warranty documents, approvals, an O&M manual and training for your team.")],
    sources=src("qco", "netmeter_2021"),
    related=["solar-quality-standards-bis-cea.html", "solar-om-module-cleaning.html", "choose-solar-epc-partner.html"],
    cases=["project-amalgamated-plantations-assam-tea-estates-solar.html", "project-rossell-india-assam-tea-estates-solar.html", "project-srmb-steel-durgapur-rooftop-solar.html"],
    services=["solar-installation-commissioning.html", "service-rooftop.html", "service-ground-mount.html"],
))

# ======================================================================= 19
A(dict(
    file="renewable-consumption-obligation-carbon-market.html", short="RCO, carbon market and CBAM", tag="Carbon & Compliance", date=RECHECKED, updated=RECHECKED,
    title="RCO, the Carbon Market and CBAM: What Green Power Rules Mean for Indian Industry",
    seo_title="RCO, CCTS and CBAM for Industry 2027 | Arrays Ingenieria",
    desc="Renewable Consumption Obligation, India's carbon market, the green steel rating and EU CBAM: who each rule binds, and where your own solar plant helps.",
    summary="Four sets of rules now ask Indian industry about the power it uses. What the Renewable Consumption Obligation, the carbon market, the green steel rating and the EU's CBAM each measure, and where a solar plant helps and where it does not.",
    hero=IMG["supersmelters"], keywords=["Renewable Consumption Obligation 2026-27", "RCO captive power plant", "CCTS India", "CBAM steel India", "green steel taxonomy", "solar for industry compliance"],
    takeaways=["The <strong>Renewable Consumption Obligation (RCO)</strong> is 35.95% for 2026-27. It covers DISCOMs, open-access consumers and industries with captive plants",
               "The <strong>carbon market (CCTS)</strong> sets emission-intensity targets for about 490 large plants; first trading is expected around March to April 2027",
               "CCTS counts the emissions of purchased electricity, so units from your own solar plant help. Renewable energy certificates do not count",
               "Under the EU's <strong>CBAM</strong>, iron, steel and aluminium are charged on <strong>direct</strong> emissions only. Solar does not cut that charge today",
               "India's <strong>green steel</strong> rating does count purchased power, so solar can help a mill move up a star"],
    sections=[
        dict(h="Four rules at a glance", blocks=[
            ("table", "Green power and carbon rules for Indian industry, December 2026",
             ["Rule", "Who it binds", "What it measures", "Does your own solar help?", "Status"],
             [["Renewable Consumption Obligation (RCO)", "DISCOMs, open-access consumers, captive power users", "Share of renewable energy in the electricity used", "Yes, directly", "In force; 35.95% for 2026-27"],
              ["Carbon Credit Trading Scheme (CCTS)", "About 490 notified plants in aluminium, cement, chlor-alkali, pulp and paper, petrochemicals, refining and textiles", "Greenhouse gas emitted per unit of product, including purchased power", "Yes, by lowering purchased-power emissions", "Targets set; first trading expected March to April 2027"],
              ["Green steel taxonomy", "Steel makers who want a rating", "Tonnes of CO2 per tonne of finished steel", "Yes, purchased power is counted", "Voluntary; certified by NISST"],
              ["EU CBAM", "EU importers, and through them their Indian suppliers", "Emissions built into iron, steel, aluminium, cement, fertiliser and other listed goods", "Only for cement and fertiliser at present", "Charged on imports from 1 January 2026; certificates on sale from February 2027"]]),
        ]),
        dict(h="RCO: a minimum share of green power", blocks=[
            "The Ministry of Power's notification of <strong>27 September 2025</strong>, under the Energy Conservation Act, sets the share of renewable energy that DISCOMs, "
            "open-access consumers and captive users must consume each year. It replaced the notification of October 2023 and folds the states' separate purchase obligations into one framework.",
            ("stats", [("33.01%", "2025-26"), ("35.95%", "2026-27"), ("43.33%", "2029-30")]),
            ("table", "What makes up the 35.95% for 2026-27",
             ["Component", "Share of electricity used"],
             [["Wind", "1.97%"], ["Hydro", "1.34%"], ["Distributed renewable energy (plants of up to 10 MW)", "2.70%"], ["Other renewable energy, including larger solar", "29.94%"], ["<strong>Total</strong>", "<strong>35.95%</strong>"]]),
            "There are three ways to comply: <strong>use renewable electricity</strong>, directly or through storage; <strong>buy or generate renewable energy certificates</strong>, "
            "including through virtual power purchase agreements; or pay the <strong>buyout price</strong> that the central regulator (CERC) notifies.",
            ("note", "Worked example",
             "A plant draws 3 crore units a year from its own coal-based captive unit. At 35.95% it needs about 1.08 crore renewable units. A 1 MWp solar plant makes about 13 to 15 lakh "
             "units a year in most of India, so each megawatt covers about 12% to 14% of that obligation. The rest can come from open access or certificates."),
        ]),
        dict(h="The carbon market: units count, certificates do not", blocks=[
            "The <strong>Carbon Credit Trading Scheme</strong> gives each notified plant a target for greenhouse gas per unit of product. A plant that does better earns certificates it can sell; "
            "one that falls short must buy them. The boundary is the factory gate, and it includes the emissions of <strong>purchased electricity and heat</strong>.",
            ("ul", ["Every unit your own solar plant makes replaces a purchased or coal-fired unit, so it lowers your measured intensity.",
                    "Renewable energy certificates are <strong>not accepted</strong> as a claim under the compliance procedure. Real units are.",
                    "Final targets cover sectors such as aluminium, cement, chlor-alkali, pulp and paper, petrochemicals, refining and textiles. For <strong>iron and steel</strong>, targets for about 255 units were still at the draft stage in the reports we found.",
                    "The market portal opened in March 2026. S&amp;P Global reported in November 2026 that first trading is expected by March to April 2027."]),
        ]),
        dict(h="CBAM: where solar helps, and where it does not", blocks=[
            "The EU's Carbon Border Adjustment Mechanism has applied in full since <strong>1 January 2026</strong>. EU importers pay for the emissions built into iron and steel, aluminium, cement, "
            "fertiliser, hydrogen and electricity. Certificates go on sale in February 2027, and the first declaration is due by 30 September 2027.",
            ("warn", "A point many solar brochures get wrong",
             "For iron, steel and aluminium the charge is based on <strong>direct</strong> emissions only: fuel burnt and process gases. The emissions of the electricity used, from the grid or "
             "from a captive plant, are not charged. So a solar plant does not reduce today's CBAM bill for steel or aluminium. For cement and fertiliser, electricity is counted."),
            "There are still good reasons to act. The European Commission has studied extending the charge to electricity in more sectors, and buyers increasingly ask for power data in their "
            "supplier questionnaires. Metered solar units give you a clean answer. Treat solar as preparation, not as a saving on this year's CBAM bill.",
        ]),
        dict(h="Green steel: how the star rating works", blocks=[
            "India's <strong>Taxonomy of Green Steel</strong>, released in December 2024, rates steel by its emission intensity. Purchased power is included, so a mill that replaces grid units with its own "
            "solar lowers the number that decides its rating.",
            ("table", "Green steel ratings in India",
             ["Rating", "Emission intensity, tonnes of CO2 equivalent per tonne of finished steel"],
             [["Five star", "Below 1.6"], ["Four star", "1.6 to 2.0"], ["Three star", "2.0 to 2.2"], ["Not green steel", "2.2 and above"]]),
            "The rating matters most for rolling mills and induction-furnace units, where electricity is a large part of the total. See <a href=\"solar-for-steel-plants.html\">solar for steel plants and foundries</a>.",
        ]),
        dict(h="How to use solar for compliance: a practical order", blocks=[
            ("steps", [("Find out which rules name you", "Captive or open-access power brings RCO. A notified plant number brings CCTS. Exports to the EU bring CBAM questions."),
                       ("Use your own roof and land first", "Behind-the-meter units carry no network charges and count under RCO."),
                       ("Meter it properly", "Fit a separate generation meter and keep monthly records. Every scheme asks for metered units, not estimates."),
                       ("Add off-site power", "For the rest of the obligation, look at captive or group-captive <a href=\"green-energy-open-access.html\">open access</a>."),
                       ("Keep the paper trail", "Commissioning certificate, inverter and meter logs, module documents and yearly energy statements.")]),
            ("cta", "We build the plant and hand over the meter records and commissioning papers an auditor will ask for."),
        ]),
    ],
    faq=[("What is the RCO percentage for 2026-27?",
          "35.95% of electricity consumption: 1.97% wind, 1.34% hydro, 2.70% distributed renewable energy and 29.94% other renewable energy. It rises to 43.33% by 2029-30."),
         ("Does rooftop solar count towards RCO?",
          "Yes. Using renewable electricity directly is one of the three ways to comply, and plants of up to 10 MW fall under the distributed renewable energy component."),
         ("Does solar reduce the CBAM charge on steel exports?",
          "Not at present. For iron, steel and aluminium, CBAM charges direct emissions only, and the electricity used is not counted. For cement and fertiliser it is counted. The EU has studied widening the scope."),
         ("Can I use renewable energy certificates for the carbon market?",
          "No. The compliance procedure of the Carbon Credit Trading Scheme does not accept renewable energy certificates as a claim. Electricity you actually generate and use does lower your measured intensity."),
         ("When does carbon trading start in India?",
          "S&P Global reported on 12 November 2026 that first trading is expected by March to April 2027. The market portal was launched in March 2026.")],
    sources=src("rco_eq", "rco_pl", "rco_ksk", "ccts_bee", "ccts_490", "ccts_spg", "ccts_steel", "cbam_ec", "cbam_indirect", "cbam_dates", "green_steel"),
    related=["green-energy-open-access.html", "solar-policy-update-december-2026.html", "capex-vs-opex-solar.html"],
    cases=["project-super-smelters-1980kwp-rooftop-solar.html", "project-srmb-steel-durgapur-rooftop-solar.html", "project-dcm-hisar-10mw-solar-civil-works.html"],
    services=["capex-solar-epc.html", "service-ground-mount.html", "industries.html"],
))
