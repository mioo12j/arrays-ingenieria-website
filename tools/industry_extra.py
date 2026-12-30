"""
What an industry page says around its drawing (tools/scenes.py), and the plant size for three typical sites.

EXTRA[key] = dict(
    at     = where, with its preposition: "on a tea estate". Used in "Where Solar Goes on a Tea Estate" and "How Big a Plant Does a Tea Estate Need?"
    many   = the readers, in the plural: "Solar Rules for Tea Estates", "Questions Tea Estates Ask"
    intro  = one or two lines under the heading of the drawing
    points = four (title, text), in the order of the pins in scenes.SCENES
    sizes  = three (site, units bought a month), smallest first. solar_data.fit() works out the plants with the tariff, shifts and
             sanctioned load of the page's worked example, scaled to the site. Without "sizes" the page has no table.
    surface, note = optional: where the plant stands, if not as in the example, and one more line under the table
)

Keep a point to two short sentences, and in line with the page's own site notes and questions (industries.py). No prices per watt.
"""

EXTRA = {
    "tea-estates": dict(
        at="on a tea estate", many="tea estates",
        intro="The factory needs power and the garden needs its shade. This is how the two share one estate.",
        points=[
            ("Rows on open ground", "The plant stands on spare ground near the factory. The cable stays short and no bush is lost."),
            ("The factory uses it first", "Fans, rollers, sorting machines, pumps and lights take the solar units as they are made."),
            ("The bushes keep their shade", "Tea needs its shade trees. We map their shadows and leave the sections as they are."),
            ("Beside the generator", "In a power cut the plant runs with the generator and saves diesel by day."),
        ],
        sizes=[("A small garden factory", 20000), ("An average factory", 41500), ("A large factory", 80000)]),
    "steel-plants": dict(
        at="at a steel plant", many="steel plants and foundries",
        intro="Long sheds give the space. Heat, dust and cranes decide which part of the roof to use.",
        points=[
            ("Long shed roof", "Rolling and storage bays give the most space. Sheets and purlins are checked first."),
            ("Furnace bay left free", "The roof over a furnace runs hot, and hot modules give less. We leave it empty or raise the rows."),
            ("Upwind of the stacks", "Fume and mill scale settle on glass, so the rows start where the wind comes from."),
            ("Inverter and power quality", "Furnaces create harmonics. We measure them before choosing where solar joins the supply."),
        ],
        sizes=[("A small foundry", 60000), ("A re-rolling mill", 600000), ("A large steel plant", 2000000)]),
    "cement-ceramics-glass": dict(
        at="at a cement or tile works", many="cement, tile and glass works",
        intro="The mills never stop, so a large plant can feed them without exporting. The land beside them carries it.",
        points=[
            ("Rows on spare plant land", "Buffer land and old quarry ground carry the plant. We test the soil before choosing the foundation."),
            ("Kiln and mills", "They run day and night, so the works can use the whole output itself."),
            ("Outside the long shadows", "Silos and preheater towers throw long shadows in winter. The rows stay out of them."),
            ("Main receiving station", "Solar joins the supply here. Over a long distance it needs a step-up transformer, priced at the start."),
        ],
        sizes=[("A tile or glass unit", 300000), ("A grinding unit", 1000000), ("A full cement works", 2500000)]),
    "mines-minerals": dict(
        at="at a mine", many="mines and mineral plants",
        intro="Worked-out land can earn again. The pumps below it need power all day.",
        points=[
            ("Rows on reclaimed land", "Backfill moves for years. We check its age and test it, then choose ballast or deeper piles."),
            ("Dewatering pumps", "They run round the clock, so they use solar power from the first sunny hour."),
            ("Outside the blast zone", "We fix the safe line with the mine manager before the layout starts."),
            ("Inverter behind a fence", "Remote sites lose cable. Routes are buried and the yard is fenced and lit."),
        ],
        sizes=[("A quarry with a crusher", 100000), ("A mineral plant", 400000), ("An open-cast mine", 1000000)]),
    "textile-mills": dict(
        at="at a textile mill", many="textile mills",
        intro="Few factories have as much roof or as steady a load. Lint and roof shape decide the layout.",
        points=[
            ("Saw-tooth roof", "Only the slopes that face the sun carry modules. The north glass is never shaded or walked on."),
            ("Three shifts of spinning", "The frames hardly ever stop, so the mill can use its daytime output itself."),
            ("Away from the dye house", "Smoke and caustic vapour leave a film on glass and attack steel. The rows keep their distance."),
            ("Inverter clear of lint", "It goes on a clean wall, away from the exhaust of the humidification plant."),
        ],
        sizes=[("A weaving or knitting unit", 60000), ("A processing house", 300000), ("A spinning mill", 800000)]),
    "automotive-tyre-plants": dict(
        at="at an automotive plant", many="automotive and tyre plants",
        intro="The sheds are large and the car park is larger. Both can carry modules.",
        points=[
            ("Shed roof", "Standing-seam sheets are clamped, so no hole is drilled and the roof warranty holds."),
            ("Assembly line", "Robots, presses and compressors work hardest by day, when solar gives most."),
            ("Carport over the yard", "It shades finished cars and adds space once the roof is full. Car carriers need clear height."),
            ("Inverter away from paint", "Nothing electrical of ours goes near the paint shop or the solvent store."),
        ],
        sizes=[("A small component shop", 50000), ("A component plant", 500000), ("A vehicle or tyre plant", 1500000)]),
    "engineering-electronics": dict(
        at="at an engineering factory", many="engineering and cable factories",
        intro="A day shift under a sheet roof is an easy match for solar. Sundays and power factor need some thought.",
        points=[
            ("Sheet roof", "Mesh goes under every skylight and walkways around it before other work begins."),
            ("Machines on the day shift", "CNC lines, winding and welding use the output as it is made."),
            ("Crane bay", "The crane and the modules load the same columns. We check both together."),
            ("Inverter and capacitors", "We set them together, so the power factor on your bill holds."),
        ],
        sizes=[("A fabrication shop", 10000), ("A machine shop", 50000), ("A cable or electronics factory", 300000)]),
    "plastics-rubber": dict(
        at="at a plastics factory", many="plastics and rubber units",
        intro="Heaters and chillers run all day under a wide roof. Fire safety shapes every cable route.",
        points=[
            ("Moulding-shed roof", "Brittle roof lights are replaced or guarded before anyone works above."),
            ("Moulding machines", "Barrel heaters switch in blocks. We log the load for a week before fixing the size."),
            ("Silos cast shade", "The layout starts from a shadow map of the silos and pipe bridges."),
            ("Shut-off within reach", "DC cables stay out of storage bays, and the switch sits where your fire team can get to it."),
        ],
        sizes=[("A small moulding shop", 30000), ("A moulding unit", 180000), ("A large extrusion or rubber plant", 600000)]),
    "plywood-wood-panels": dict(
        at="at a plywood factory", many="plywood and board factories",
        intro="Presses, sanders and fans need motors, and the sheds above them are large. Dust is what we design around.",
        points=[
            ("Press and storage roofs", "Wide, clear spans. We leave marked walkways for the fire crew."),
            ("Presses and sanders", "Solar runs the motors and pumps. The boiler still makes the heat."),
            ("Clear of the vents", "Smoke and resin vapour leave a sticky film that rain does not wash off."),
            ("Arc-safe inverter", "It detects a loose joint and shuts down. It stands well away from the wood dust."),
        ],
        sizes=[("A small press unit", 40000), ("A plywood factory", 120000), ("A board plant", 800000)]),
    "pharma-chemicals": dict(
        at="at a pharma plant", many="pharma and chemical plants",
        intro="The roof is flat and crowded, and a clean room sits below it. So nothing leaks and nothing is drilled.",
        points=[
            ("Flat roof, no drilling", "Ballast or clamps hold the frames. The rooms below stay dry."),
            ("Air-handling units", "They run day and night, so solar always has work to do. We leave room to service them."),
            ("Process and solvent tanks", "This area is zoned for hazard. Our cables and inverters stay outside it."),
            ("A planned connection", "A supply dip can spoil a batch. We connect in a window agreed with your engineers."),
        ],
        sizes=[("A small formulation unit", 75000), ("A formulation plant", 300000), ("A bulk-drug or chemical plant", 1000000)]),
    "paper-printing-packaging": dict(
        at="at a paper or packaging plant", many="paper and packaging plants",
        intro="Converting halls have the best roofs. If the mill makes its own steam power, the turbine comes first.",
        points=[
            ("Converting-hall roof", "Box and printing lines often sit under the best roof on the site."),
            ("Reels and converting lines", "They work on shifts, and solar carries much of the daytime part."),
            ("Boiler and turbine", "A controller holds solar back so that the turbine keeps its minimum load."),
            ("Closed cable trays", "Paper dust is light and it burns. Trays stay shut and easy to clean."),
        ],
        sizes=[("A printing press", 20000), ("A corrugated-box plant", 100000), ("A paper mill", 1500000)]),
    "msme-factories": dict(
        at="at a small factory", many="MSME factories",
        intro="One shed, one shift and one meter. A small plant is quick to build, if a few things are checked first.",
        points=[
            ("Your own shed roof", "Sheets with only a few years left are changed first. In a rented shed we need the owner's consent."),
            ("Machines on one shift", "Lathes, drills and welding sets use the units as they are made."),
            ("The shed next door", "A taller neighbour can shade you by mid-afternoon. We check the worst time of the year."),
            ("Small inverter, balanced load", "Single-phase machines are spread across the phases first."),
        ],
        sizes=[("A very small unit", 5000), ("A one-shift workshop", 12000), ("A busy MSME factory", 40000)]),
    "food-beverage-fmcg": dict(
        at="at a food factory", many="food and drinks factories",
        intro="Refrigeration works all day and the packing hall has the roof. Hygiene sets the rules for our crew.",
        points=[
            ("Packing-hall roof", "Bird mesh and a sweep for metal after each shift keep the food below safe."),
            ("Filling lines and cold rooms", "Cooling runs all day, so little of the output is wasted."),
            ("Tanks, ovens and fryers", "Oily exhaust coats the glass and water will not shift it. The rows keep away."),
            ("Clean inverter room", "Flour, sugar and spice dust stay out of the electronics."),
        ],
        sizes=[("A bakery or snacks unit", 25000), ("A food factory", 250000), ("A large drinks or FMCG plant", 800000)]),
    "rice-flour-oil-sugar-mills": dict(
        at="at a rice or flour mill", many="rice, flour, oil and sugar mills",
        intro="The season decides how much a mill saves. The layout follows the harvest months, not just the yearly average.",
        points=[
            ("Mill and godown roof", "The rows go upwind of the husk yard, because husk dust is oily and it burns."),
            ("Hullers and polishers", "Solar shares the running load. The heavy starting current still comes from the grid."),
            ("Silos and elevators", "Their shadows are long in November, when you need the output most. We model that month."),
            ("Husk boiler", "If you make power from husk, solar replaces the units you still buy."),
        ],
        sizes=[("A small rice mill", 20000), ("A roller flour mill", 60000), ("A large rice or oil mill", 250000)]),
    "cold-storage": dict(
        at="at a cold store", many="cold stores",
        intro="The load never stops, but the roof is the weak part. Here is how the panels get up there without touching it.",
        points=[
            ("A frame above the roof", "Insulated panels cannot carry an array or people. A separate steel frame stands over them."),
            ("Condensers need air", "They throw out moisture and scale, so the rows leave space downwind."),
            ("Insulated walls", "We avoid holes in them. By day the chambers can run a little colder, within the crop's safe range."),
            ("The generator stays", "Solar runs beside it in a daytime cut and saves diesel."),
        ],
        sizes=[("A small multi-chamber store", 25000), ("A potato cold store", 60000), ("A large distribution store", 200000)]),
    "dairies": dict(
        at="at a dairy", many="dairies and chilling centres",
        intro="Milk comes in the morning and the evening. The sun works in between, and ice joins the two.",
        points=[
            ("Process-hall roof", "Often the largest clear roof on the site. Heavier galvanising stands up to the steam."),
            ("Milk silos", "Water from washing the modules is drained away from them."),
            ("Chilling by day", "An ice bank frozen with solar power cools the evening milk."),
            ("Inverter for a weak feeder", "Village voltage swings through the day. We log it before choosing the settings."),
        ],
        sizes=[("A chilling centre", 10000), ("A district milk plant", 150000), ("A large dairy", 600000)]),
    "farms-agriculture": dict(
        at="on a poultry farm", many="farms",
        intro="Light sheds are not built to carry panels, but there is land beside them. The fans run hardest when it is hot and sunny.",
        points=[
            ("Rows beside the sheds", "Ground-mounted rows are usually simpler and cheaper than a stronger shed roof."),
            ("Fans that cannot stop", "Solar runs them by day. The standby generator stays ready for a power cut."),
            ("Water pump", "Pumping in the sunny hours fills the tanks for the night."),
            ("Inverter upwind", "The fans blow out ammonia and feathers, so it stands on the other side."),
        ],
        surface="ground",
        sizes=[("A small poultry farm", 3000), ("A broiler farm", 8000), ("A layer farm with a feed mill", 40000)]),
    "warehouses-logistics": dict(
        at="at a warehouse", many="warehouses",
        intro="There is more roof than the building can use. The meter, the lease and the trucks decide the size.",
        points=[
            ("A roof larger than the load", "The meter, not the roof, sets the size of most warehouse plants."),
            ("Docks keep working", "Cranes and deliveries are planned around your dispatch hours."),
            ("Truck charging", "Electric trucks give the roof something to feed. Leave room for them in the panel now."),
            ("Inverter and fire safety", "Rows stay clear of smoke vents, and your insurer sees the layout first."),
        ],
        sizes=[("A dry warehouse", 15000), ("A warehouse with truck charging", 50000), ("A logistics park", 200000)]),
    "offices-malls-retail": dict(
        at="at an office or mall", many="offices and malls",
        intro="Cooling peaks in the afternoon, and so does the sun. The roof is busy, so we draw the machines first.",
        points=[
            ("Mall and podium roof", "The frames stand on ballast wherever the slab allows, so the waterproofing stays whole."),
            ("Chillers come first", "They keep their air and access. The modules fill the space that is left."),
            ("Canopy over the parking", "Shade for cars, room for chargers and more kilowatts."),
            ("Office tower", "A small roof over a large load. An office shut at weekends needs a net meter."),
        ],
        sizes=[("A showroom", 8000), ("An office building", 100000), ("A shopping mall", 500000)]),
    "hotels-resorts": dict(
        at="at a hotel", many="hotels and resorts",
        intro="Guests should enjoy the shade and never notice the plant. That is what the layout is for.",
        points=[
            ("Main roof", "Tanks, chillers and refuge areas come first. The rows take what is left."),
            ("Pergola by the pool", "The modules give shade and still look right from the guest's side."),
            ("Pool, laundry and hot water", "Pumps and washing can run in the sunny hours. A heat pump can fill the hot tank for the evening."),
            ("Inverter out of earshot", "It hums, so it goes in a plant room or behind a service wall."),
        ],
        sizes=[("A small hotel", 15000), ("A city hotel", 90000), ("A large resort", 250000)]),
    "petrol-pumps-ev-charging": dict(
        at="at a petrol pump", many="petrol pumps",
        intro="Panels are allowed at a fuel station, in the right places. The safety rules draw most of this picture.",
        points=[
            ("Canopy", "Only the part outside the hazardous area may carry panels. Old columns are checked for wind first."),
            ("Vent pipes, 4 metres away", "That is the least distance allowed between a tank vent and a panel."),
            ("EV charger", "Cars that charge by day use the solar units and make a larger plant worthwhile."),
            ("Sales-room roof", "Usually the simplest place to start, if it lies outside the hazardous area."),
        ],
        sizes=[("A village pump", 1500), ("A highway pump", 4500), ("A pump with EV chargers", 20000)]),
    "data-centres-telecom": dict(
        at="at a data centre", many="data centres",
        intro="A data centre uses far more than its roof can make. The plant on site is the first step, not the whole answer.",
        points=[
            ("Roof between the chillers", "Chillers and cable risers come first. We take only the space that is truly spare."),
            ("Servers", "Solar joins the main supply before the UPS. It never touches the critical bus."),
            ("Generators", "When they take over, solar must step back. We test that changeover with your team."),
            ("Canopy over the car park", "Extra space, unless the next hall is planned there."),
        ],
        note="No data centre has roof enough for the last row: most of that plant would stand on other land.",
        sizes=[("A telecom hub site", 10000), ("An edge data centre", 100000), ("A mid-sized data centre", 2000000)]),
    "housing-societies": dict(
        at="at a housing society", many="housing societies",
        intro="The terrace belongs to everyone, so it has to stay useful. A raised frame does that.",
        points=[
            ("Raised frame", "At about 2.5 metres high it leaves the terrace free for drying clothes and evening walks."),
            ("Tanks and lift rooms", "They cast shadows all day. We map them before promising a size."),
            ("Lifts, pumps and lights", "The plant lowers the common-area bill, which every member pays."),
            ("Inverter and earthing", "A new array at this height may need its own lightning arrester and earth pits."),
        ],
        sizes=[("A single block", 4000), ("A society with several blocks", 15000), ("A large township", 60000)]),
    "hospitals": dict(
        at="at a hospital", many="hospitals",
        intro="A hospital never closes, so nothing we do may touch patient care. The layout begins with what has to stay clear.",
        points=[
            ("Flat roof", "Refuge areas, stair heads and the helipad approach stay open. The rows go around them."),
            ("Wards below", "Drilling dust is a risk to patients. Work is screened and timed with your infection-control team."),
            ("Oxygen tank", "No panel, cable or hot work goes near it. Your gas supplier and fire officer set the distance."),
            ("Generator changeover", "We test it several times with solar running, before handover."),
        ],
        sizes=[("A nursing home", 10000), ("A private hospital", 120000), ("A medical college", 400000)]),
    "schools-universities": dict(
        at="at a school", many="schools and colleges",
        intro="Classes run while the sun shines. The holidays are the hard part, and children come before everything else.",
        points=[
            ("Classroom roofs", "The slab and parapets are checked first. Repairs go into the estimate, not a later claim."),
            ("Classes by day", "Fans, lights and computers are on in the same hours as the sun."),
            ("The playground side", "A cricket ball can crack a module. The rows stay back from this edge."),
            ("Inverter out of reach", "It is locked away. A display in the lobby shows pupils the day's units."),
        ],
        sizes=[("A small school", 4000), ("A day school", 12000), ("A college campus with hostels", 60000)]),
    "government-psu-defence": dict(
        at="at a government office", many="government and PSU buildings",
        intro="A public building works office hours and answers to an auditor. Both shape the plant.",
        points=[
            ("Office roof", "We survey it before the tender, so the quantities match the roof."),
            ("Office hours", "Most work five days a week. A net meter saves the weekend's output."),
            ("Gate and passes", "Names and vehicle numbers go in early. Nobody takes a photograph without written permission."),
            ("Campus land", "Rows on open ground add what the roof cannot carry."),
        ],
        sizes=[("A block office", 5000), ("A government office building", 25000), ("A large campus", 150000)]),
    "airports-railways-ports": dict(
        at="at an airport, railway or port", many="airports, railways and ports",
        intro="There is plenty of buffer land and roof. Every part of it has a rule of its own.",
        points=[
            ("Terminal roof", "Large and open. Near a runway even the crane needs height clearance."),
            ("Low rows on buffer land", "Kept low, and fitted with mesh so that birds do not nest there."),
            ("No glare for pilots", "A glare study goes to the aviation regulator before the design is final."),
            ("Beside the railway", "Near 25 kV overhead lines we work under railway permits and power blocks."),
        ],
        sizes=[("A railway station", 40000), ("A railway workshop", 300000), ("A port or airport terminal", 1500000)]),
    "temples-trusts": dict(
        at="at a temple", many="temples and trusts",
        intro="Nobody comes to look at solar panels. They go where the visitor does not see them.",
        points=[
            ("Dining-hall roof", "It is flat, it has space and it lies off the visitors' path."),
            ("The shrine is left alone", "Nothing goes on it, so the skyline stays as it was."),
            ("Kitchen and dining hall", "They work long hours every day. The rows stay upwind of the smoke."),
            ("Inverter behind the hall", "It is locked, and simple enough for your own volunteers to check."),
        ],
        sizes=[("A village trust", 2000), ("A temple with a kitchen and guest house", 10000), ("A large pilgrim centre", 60000)]),
    "water-utilities": dict(
        at="at a water works", many="water and sewage works",
        intro="Pumps can follow the sun, because a full tank works all evening. Few public loads suit solar better.",
        points=[
            ("Rows on open land", "We trace the buried mains before piling. Frames stand above the highest known flood."),
            ("Pump house", "Pumps are most of the load. Soft starters ease the heavy current when they start."),
            ("Floating solar", "It saves land. Moorings allow for changing water levels."),
            ("Overhead tank", "Fill it by day with solar power, and gravity does the evening supply."),
        ],
        sizes=[("A village water scheme", 15000), ("A municipal pumping station", 200000), ("A city water or sewage works", 800000)]),
    "developers-utility-scale": dict(
        at="on a utility-scale site", many="developers",
        intro="We take the site from bare land to finished rows. This is where our crews work.",
        points=[
            ("Finished rows", "Pile tops, line and level are recorded row by row."),
            ("Piling rig", "Trial piles are tested on the real alignment before the main work begins."),
            ("Towards the substation", "Cables are laid, and every string is tested and logged on the way."),
            ("The crew", "An ex-army team with permits, toolbox talks and lifting plans, every day."),
        ]),
}
