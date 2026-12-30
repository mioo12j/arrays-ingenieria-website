# -*- coding: utf-8 -*-
"""The services page (/services/): what we do, which service suits whom, and who does what on a job.
render_services_page() in build.py lays it out. The jobs named here are project records in content.py."""

# file, name, icon, one line, what is included, (what we built, project page)
SERVICES = [
    dict(file="capex-solar-epc.html", name="CAPEX Solar EPC",
         icon='<path d="M3 21h18M5 21V10l7-5 7 5v11"/><path d="M9 21v-6h6v6"/>',
         text="You pay for the plant and own it. We design it, supply it, build it and switch it on.",
         points=["Site visit, load study and design", "Modules, inverters and structures from established makers", "Approvals, testing and handover papers"],
         proof=("350 kWp at Koilamari Tea Estate, Assam", "project-koilamari-tea-estate-350kwp-solar.html")),
    dict(file="solar-installation-commissioning.html", name="Installation & Commissioning",
         icon='<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z"/>',
         text="You have the design and the equipment. Our crew builds the plant and commissions it.",
         points=["Structures, modules, cables and inverters", "Earthing, lightning protection and generator sync", "Your drawings, your approved makes, your quality plan"],
         proof=("595 kWp at Koomber Tea Estate, inaugurated by the Chief Minister of Assam", "project-koomber-tea-estate-595kwp-solar-cm-inauguration.html")),
    dict(file="service-epc.html", name="EPC Turnkey",
         icon='<path d="M12 2v20M5 8l7-6 7 6M5 8v8l7 6 7-6V8"/>',
         text="One contract for engineering, procurement and construction, and one name to call.",
         points=["Detailed engineering and drawings", "Purchase, transport and storage", "Civil, structural and electrical work"],
         proof=("230 kWp at Borpatra Tea Estate, Assam", "project-barpatra-tea-estate-230kw-solar.html")),
    dict(file="service-ground-mount.html", name="Ground-Mount Solar",
         icon='<rect x="2" y="4" width="20" height="12" rx="1"/><path d="M2 10h20M8 4v12M16 4v12M2 20h20"/>',
         text="Plants on open land, from 100 kWp beside a factory to utility-scale solar parks.",
         points=["Survey, soil tests and row layout", "Galvanised structures on piles or pre-cast blocks", "Drainage, fencing and access roads"],
         proof=("1,940 kWp across the Dewan Group gardens, Cachar", "project-dewan-group-tea-estates-1940kwp-solar-assam.html")),
    dict(file="service-rooftop.html", name="Rooftop Solar",
         icon='<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M9 21v-6h6v6"/>',
         text="Plants on concrete roofs and metal sheds, from about 10 kWp to 2 MWp.",
         points=["Roof strength and shadow checks", "Leak-proof mounting, walkways and lifelines", "Net-metering papers with your DISCOM"],
         proof=("1,980 kWp at Super Smelters, West Bengal", "project-super-smelters-1980kwp-rooftop-solar.html")),
    dict(file="service-piling.html", name="Pile Foundations",
         icon='<path d="M12 2v8M9 6h6M6 22l6-12 6 12M4 22h16"/>',
         text="Driven, bored and pre-cast piles for module structures, tested before the structures go up.",
         points=["Soil investigation and pile design", "Hydraulic rigs for large sites", "Pull-out and load tests"],
         proof=("Piling at the 300 MW SECI park, Koppal, Karnataka", "project-seci-300mw-koppal-pile-foundation.html")),
    dict(file="service-civil.html", name="Civil Works & Fencing",
         icon='<path d="M3 21V8l9-5 9 5v13M3 13h18M8 21V8M16 21V8"/>',
         text="Everything around the modules: walls, fencing, foundations, drains and roads.",
         points=["Pre-cast and RCC boundary walls", "Chain-link fencing, supplied and erected", "Grading, drains and internal roads"],
         proof=("Fencing and civil works on the 14.36 MW YIAPL project, Uttar Pradesh", "project-yiapl-14-36mw-solar-civil-fencing.html")),
    dict(file="service-om.html", name="O&M & Support",
         icon='<path d="M14 7l-2-2-9 9v2h2zM12 5l3 3"/><path d="M16 3l5 5-3 3-5-5z"/>',
         text="Care for a plant that is already running, whoever built it.",
         points=["Cleaning, checks and repairs", "Inverter and electrical upkeep", "Generation reports and safety papers"],
         proof=("Module cleaning systems at Amalgamated Plantations estates, Assam", "project-amalgamated-plantations-assam-tea-estates-solar.html")),
]

# your situation, service page, link text, what to send us first
WHICH = [
    ("You want solar and will own the plant", "capex-solar-epc.html", "CAPEX solar EPC", "Your last twelve power bills and a map pin of the site"),
    ("You want one contractor from first drawing to switch-on", "service-epc.html", "EPC turnkey", "The capacity you need and the date it must run"),
    ("You have the design and the equipment, and need a crew", "solar-installation-commissioning.html", "Installation & commissioning", "The layout, the bill of quantities and your schedule"),
    ("You have open land beside the load", "service-ground-mount.html", "Ground-mount solar", "A site plan and any soil report"),
    ("You have a factory shed, a warehouse or a concrete roof", "service-rooftop.html", "Rooftop solar", "Roof drawings, or photos and the roof's age"),
    ("You are building a solar park and need foundations", "service-piling.html", "Pile foundations", "The pile schedule, soil report and pull-out loads"),
    ("Your site needs a wall, a fence, drains or roads", "service-civil.html", "Civil works & fencing", "The boundary drawing and its length"),
    ("Your plant makes less than it should", "service-om.html", "O&M & support", "A year of generation readings"),
]

# task, CAPEX or turnkey EPC, installation & commissioning, piling and civil only
WHO_DOES_WHAT = [
    ("Site survey and design", "We do", "You, or your EPC", "You; we can design the piles"),
    ("Modules and inverters", "We supply", "You supply", "Not included"),
    ("Structures, cables and boards", "We supply", "You supply, or we do if you ask", "Not included"),
    ("Foundations and civil works", "We do", "We do, when in scope", "We do"),
    ("Installation and cabling", "We do", "We do", "Not included"),
    ("Net metering and inspections", "We handle, as the contract sets out", "When you need it", "Not included"),
    ("Testing and switch-on", "We do", "We do", "Pile load and pull-out tests"),
    ("Upkeep after handover", "If you want it", "If you want it", "Not included"),
]

FAQ = [
    ("What is the difference between solar EPC and installation & commissioning?",
     "In an EPC job we design the plant, buy the equipment and build it. In an installation & commissioning (I&C) job the design and the equipment are yours, "
     "and our crew builds and commissions the plant. Factories and tea estates usually want EPC. EPC companies and developers usually want I&C."),
    ("Can we hire you for one part of a project?",
     "Yes. Many of our jobs are one part of a larger plant: pile foundations at the 300 MW SECI park in Koppal, fencing and civil works on the 14.36 MW YIAPL project, "
     "and installation at Super Smelters. We join at the step you need."),
    ("What size of plant do you build?",
     "Rooftop plants from about 10 kWp to 2 MWp, and ground-mount plants from about 100 kWp. On foundations and civil works we have worked on sites up to 300 MW."),
    ("Do you make solar modules, or sell power by the unit?",
     "No to both. We buy modules and inverters from established makers, or use the makes you have approved. We build plants that our clients own. "
     "If a developer will own yours, they can hire us to build it."),
    ("Which states do you work in?",
     "All of India. Most of our recent plants are in Assam, and we have worked from Karnataka to Uttarakhand. "
     "<a href=\"where-we-work.html\">See the rules and our work, state by state</a>."),
    ("How do you price a job?",
     "Every site gets its own written price after we have studied the bills and visited. "
     "The <a href=\"solar-plant-cost-india.html\">cost guide</a> explains what moves the price up or down."),
]


# ---------------------------------------------------------------- quality and safety page ----
# stage, what is checked, what goes on file. The tests are those of the commissioning checklist guide (articles.py).
CHECKS = [
    ("Material arrives", "Models and serial numbers against the order, and any damage from transport", "Receipt record with serial numbers"),
    ("Foundations", "Position, depth and level; pull-out tests on piles where the design asks for them", "Pile or foundation record"),
    ("Structures", "Tilt, line and level; every bolt tightened to its set torque", "Alignment and torque record"),
    ("Modules and DC cables", "Clamps, gaps, connectors, cable routes and string labels", "String list and as-built layout"),
    ("Earthing and lightning protection", "Every joint, and the resistance of the earth pits", "Earth resistance readings"),
    ("Before switch-on", "Insulation, polarity, string voltage and current, and the inverter's protection settings", "Test reports, on formats that follow IEC 62446-1"),
    ("Handover", "The plant against its drawings, with your engineer", "As-built drawings, warranties, approvals and operating guidance"),
]
QUALITY_FAQ = [
    ("Is Arrays Ingenieria ISO certified?",
     "Yes, to three standards: ISO 9001:2015 for quality, ISO 14001:2015 for the environment, and ISO 45001:2018 for health and safety at work. All three certificates are on this page, full size."),
    ("Can we use our own inspection plan?",
     "Yes. When you or your EPC company have a quality plan, approved makes and inspection formats, we work to them. When you have none, we use ours."),
    ("Which tests are done before a plant is switched on?",
     "A visual check, polarity and continuity of every string, string voltage and current, insulation resistance, earth resistance, and the inverter's start-up and protection. "
     "The <a href=\"solar-plant-commissioning-checklist.html\">commissioning checklist</a> explains each one."),
    ("What papers do we get at the end?",
     "As-built drawings and the final bill of quantities, test and commissioning reports, the makers' warranty papers, net-metering approvals where they apply, and guidance for the people who will run the plant."),
]

# ---------------------------------------------------------------- achievements page ----
# client, plant, kWp, place, project page ("" when there is none)
CERTIFICATES = [
    ("Goodricke", "Koomber Tea Garden", 595, "Silchar, Assam", "project-koomber-tea-estate-595kwp-solar-cm-inauguration.html"),
    ("Goodricke", "Harmutty Tea Estate", 400, "Laluk, North Lakhimpur, Assam", "project-harmutty-tea-estate-400kwp-solar.html"),
    ("Goodricke", "Borpatra Tea Garden", 230, "Borhat, Sivasagar, Assam", "project-barpatra-tea-estate-230kw-solar.html"),
    ("Jay Shree Tea", "Manjushree Tea Estate", 500, "Assam", "project-jayshree-tea-1mw-solar-assam.html"),
    ("Jay Shree Tea", "Towkok Tea Estate", 535, "Assam", "project-jayshree-tea-1mw-solar-assam.html"),
    ("Jay Shree Tea", "Dewan Tea Estate", 735, "Cachar, Assam", "project-dewan-group-tea-estates-1940kwp-solar-assam.html"),
    ("Jay Shree Tea", "Burtoll Tea Estate", 620, "Cachar, Assam", "project-dewan-group-tea-estates-1940kwp-solar-assam.html"),
    ("Jay Shree Tea", "Labac Tea Estate", 585, "Cachar, Assam", "project-dewan-group-tea-estates-1940kwp-solar-assam.html"),
    ("Super Smelters", "Rooftop solar plant", 1980.3, "Asansol, West Bengal", "project-super-smelters-1980kwp-rooftop-solar.html"),
    ("Bharat Petroleum", "RCC rooftop solar plant", 10, "Gurugram, Haryana", ""),
]

# ---------------------------------------------------------------- contact page ----
# what you want, what helps us answer, where to read more
WRITE_US = [
    ("A new solar plant", "Your last twelve power bills, a map pin, and photos of the roof or land", "capex-solar-epc.html", "CAPEX solar EPC"),
    ("A crew for your project", "The layout, bill of quantities, approved makes and start date", "solar-installation-commissioning.html", "Installation & commissioning"),
    ("Piling, a wall or fencing", "The drawings, the quantities and any soil report", "service-piling.html", "Pile foundations"),
    ("Care for a running plant", "Its size, its age and a year of generation readings", "service-om.html", "O&M & support"),
    ("Solar for your home", "One recent bill, your roof size and your city", "pm-surya-ghar-subsidy.html", "PM Surya Ghar guide"),
    ("Vendor registration or press", "The form or the question. Our registration numbers are on this page", "achievements.html", "Certificates"),
]
NEXT_STEPS = [
    ("We call you", "An engineer talks with you the same week about your site and what you want built."),
    ("We visit", "We see the roof or land, study your power use, and check your grid connection and generators."),
    ("You get a written offer", "A recommended plant size, a clear quotation, and a list of what we supply and what you supply."),
]
