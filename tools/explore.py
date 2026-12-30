"""
Which industry and state pages the other pages send their readers to.

build.py uses these lists for the "by industry" block of the service pages, the "who this matters to" block of the guides, the
related links of the case studies and the block on the home page. Industries are named by the key in their address (solar-for-KEY.html),
states by the name in states.py. A guide without an entry in GUIDES uses the industries and states whose own pages name it.
The build stops if an industry or a state is reached from fewer than MIN_LINKS of these pages.
"""
MIN_LINKS = 2

# service or page: (what goes in front of "by industry", six industries, states)
SERVICES = {
    "service-rooftop.html": ("Rooftop Solar", ["steel-plants", "textile-mills", "warehouses-logistics", "food-beverage-fmcg", "schools-universities", "housing-societies"],
                             ["West Bengal", "Bihar", "Odisha", "Uttarakhand", "Maharashtra", "Delhi NCR", "Telangana", "Kerala", "Goa", "Union Territories", "Tripura", "Sikkim", "Nagaland", "Manipur"]),
    "service-ground-mount.html": ("Ground-Mount Solar", ["tea-estates", "mines-minerals", "cement-ceramics-glass", "farms-agriculture", "water-utilities", "rice-flour-oil-sugar-mills"],
                                  ["Assam", "North-East India", "Rajasthan", "Gujarat", "Madhya Pradesh", "Andhra Pradesh", "Uttarakhand", "Chhattisgarh", "Jammu, Kashmir and Ladakh", "Mizoram", "Arunachal Pradesh"]),
    "service-epc.html": ("Turnkey Solar EPC", ["msme-factories", "engineering-electronics", "pharma-chemicals", "cold-storage", "hospitals", "offices-malls-retail"],
                         ["Uttar Pradesh", "West Bengal", "Punjab", "Haryana", "Tamil Nadu", "Maharashtra", "Karnataka", "Telangana", "Himachal Pradesh", "Goa", "Meghalaya", "Sikkim", "Nagaland"]),
    "service-piling.html": ("Solar Piling", ["developers-utility-scale", "automotive-tyre-plants", "mines-minerals", "airports-railways-ports", "water-utilities", "cement-ceramics-glass"],
                            ["Karnataka", "Jharkhand", "Bihar", "Rajasthan", "Gujarat", "Andhra Pradesh", "Madhya Pradesh", "Uttarakhand"]),
    "service-civil.html": ("Solar Civil Works", ["developers-utility-scale", "airports-railways-ports", "government-psu-defence", "textile-mills", "data-centres-telecom", "warehouses-logistics"],
                           ["Uttar Pradesh", "Haryana", "Jharkhand", "Bihar", "Rajasthan", "Gujarat", "Karnataka", "Tamil Nadu"]),
    "service-om.html": ("Solar O&amp;M", ["plywood-wood-panels", "paper-printing-packaging", "dairies", "hotels-resorts", "temples-trusts", "petrol-pumps-ev-charging"],
                        ["Haryana", "Punjab", "Delhi NCR", "Rajasthan", "Chhattisgarh", "West Bengal", "Uttar Pradesh", "Assam", "Goa"]),
    "capex-solar-epc.html": ("CAPEX Solar", ["plastics-rubber", "textile-mills", "msme-factories", "rice-flour-oil-sugar-mills", "petrol-pumps-ev-charging", "hospitals"],
                             ["Maharashtra", "Gujarat", "Tamil Nadu", "Karnataka", "Uttar Pradesh", "West Bengal", "Haryana", "Assam", "Himachal Pradesh", "Union Territories"]),
    "solar-installation-commissioning.html": ("Solar I&amp;C", ["developers-utility-scale", "tea-estates", "steel-plants", "engineering-electronics", "government-psu-defence", "schools-universities"],
                                              ["Assam", "North-East India", "Odisha", "West Bengal", "Uttarakhand", "Rajasthan", "Gujarat", "Karnataka", "Himachal Pradesh", "Jammu, Kashmir and Ladakh",
                                               "Arunachal Pradesh", "Manipur", "Meghalaya", "Mizoram", "Tripura"]),
}

# the home page, and pages that serve every reader
HOME = ["tea-estates", "steel-plants", "textile-mills", "automotive-tyre-plants", "food-beverage-fmcg", "cold-storage",
        "warehouses-logistics", "hospitals", "schools-universities", "hotels-resorts", "housing-societies", "developers-utility-scale"]
GENERAL = ["tea-estates", "steel-plants", "food-beverage-fmcg", "warehouses-logistics", "hospitals", "housing-societies"]

# guides that few industry or state pages name, or where another choice is closer to the subject: (industries, states)
GUIDES = {
    "solar-policy-update-january-2027.html": (["housing-societies", "msme-factories", "textile-mills", "tea-estates", "farms-agriculture", "warehouses-logistics"],
                                              ["Uttar Pradesh", "Gujarat", "Maharashtra", "Assam", "Rajasthan", "Tamil Nadu"]),
    "solar-policy-update-december-2026.html": (["msme-factories", "textile-mills", "cold-storage", "warehouses-logistics", "housing-societies", "developers-utility-scale"],
                                               ["Karnataka", "Gujarat", "Chhattisgarh", "Punjab", "Assam", "Maharashtra"]),
    "india-solar-capacity-2026.html": (["steel-plants", "textile-mills", "warehouses-logistics", "tea-estates", "housing-societies", "developers-utility-scale"],
                                       ["Rajasthan", "Gujarat", "Maharashtra", "Tamil Nadu", "Karnataka", "Andhra Pradesh"]),
    "solar-plant-cost-india.html": (["msme-factories", "textile-mills", "cold-storage", "warehouses-logistics", "hospitals", "tea-estates"],
                                    ["Uttar Pradesh", "Maharashtra", "Gujarat", "Tamil Nadu", "Karnataka", "West Bengal", "Haryana", "Assam"]),
    "gst-on-solar-india.html": (["msme-factories", "plastics-rubber", "engineering-electronics", "hotels-resorts", "schools-universities", "temples-trusts"], []),
    "solar-import-duty-india.html": (["developers-utility-scale", "engineering-electronics", "msme-factories"], []),
    "pm-surya-ghar-subsidy.html": (["housing-societies"], ["Uttar Pradesh", "Bihar", "Assam", "Gujarat", "Maharashtra", "Kerala"]),
    "pm-kusum-scheme.html": (["farms-agriculture", "water-utilities", "rice-flour-oil-sugar-mills"], ["Rajasthan", "Maharashtra", "Haryana", "Madhya Pradesh", "Uttar Pradesh", "Punjab"]),
    "solar-for-assam-tea-estates-guide.html": (["tea-estates", "plywood-wood-panels", "farms-agriculture"], ["Assam", "North-East India", "West Bengal"]),
    "choose-solar-epc-partner.html": (["msme-factories", "housing-societies", "temples-trusts", "hospitals", "schools-universities", "government-psu-defence"],
                                      ["Delhi NCR", "Bihar", "Uttar Pradesh", "Maharashtra", "Tamil Nadu", "West Bengal"]),
}

# case study: (industry, state)
TEA = ("tea-estates", "Assam")
PROJECTS = {
    "project-koomber-tea-estate-595kwp-solar-cm-inauguration.html": TEA,
    "project-koilamari-tea-estate-350kwp-solar.html": TEA,
    "project-jayshree-tea-1mw-solar-assam.html": TEA,
    "project-dewan-group-tea-estates-1940kwp-solar-assam.html": TEA,
    "project-orangajuli-tea-estate-450kw-solar.html": TEA,
    "project-barpatra-tea-estate-230kw-solar.html": TEA,
    "project-harmutty-tea-estate-400kwp-solar.html": TEA,
    "project-amalgamated-plantations-assam-tea-estates-solar.html": TEA,
    "project-rossell-india-assam-tea-estates-solar.html": TEA,
    "project-assam-1711kwp-on-grid-solar.html": ("developers-utility-scale", "Assam"),
    "project-super-smelters-1980kwp-rooftop-solar.html": ("steel-plants", "West Bengal"),
    "project-srmb-steel-durgapur-rooftop-solar.html": ("steel-plants", "West Bengal"),
    "project-balaji-action-sitarganj-4mwp-solar.html": ("plywood-wood-panels", "Uttarakhand"),
    "project-apar-industries-jharsuguda-1-2mwp-rooftop-solar.html": ("engineering-electronics", "Odisha"),
    "project-tcpl-vaishali-319kwp-rooftop-solar.html": ("food-beverage-fmcg", "Bihar"),
    "project-tata-motors-jamshedpur-5-5mw-solar-piling.html": ("automotive-tyre-plants", "Jharkhand"),
    "project-dcm-hisar-10mw-solar-civil-works.html": ("textile-mills", "Haryana"),
    "project-yiapl-14-36mw-solar-civil-fencing.html": ("airports-railways-ports", "Uttar Pradesh"),
    "project-seci-300mw-koppal-pile-foundation.html": ("developers-utility-scale", "Karnataka"),
}
