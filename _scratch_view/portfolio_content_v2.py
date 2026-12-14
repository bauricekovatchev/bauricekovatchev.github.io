# -*- coding: utf-8 -*-
F = "/sessions/" # placeholder, replaced in build
PROJECTS = [
 dict(
  name="Photovoltaic Cell Characterization",
  intro=[
   "For the final laboratory project in my Photovoltaics Engineering course (ENGN 1931A), my two lab partners and I ran three experiments to characterize photovoltaic cells and presented our results to the class. ",
   "We first measured a cell’s external quantum efficiency (EQE) from 280 to 1100 nm to see which photons contribute to current. We then recorded dark and illuminated I-V curves with a Keithley measurement setup for a single cell and for series, parallel, and series-parallel arrays, comparing open-circuit voltage, short-circuit current, maximum power point, fill factor, and efficiency. ",
   "Finally, we measured cell output at incidence angles from 0° to 80° and compared it to a model combining the cosine projection of the cell area with angle-dependent reflectance of s- and p-polarized light, including the effect of a Si_{3}N_{4} coating. We used the results to estimate how much energy a sun-tracking panel gains over a fixed one, connecting cell-level physics to system-level design choices. ",
  ],
  slides=[
   dict(title="EQE & Cell Arrays",
    bullets=[
     "EQE peaked at 28.8% at 600 nm, roughly aligning with the peak incident power of the solar spectrum, with losses below 450 nm and above 900 nm",
     "Adding cells in parallel increased current without reducing efficiency",
     "In series, V_{OC} and V_{MPP} scaled with the number of cells, but I_{MPP} and efficiency dropped slightly because the worst-performing cell limits the string current",
     "A bypass diode in parallel with each cell would protect a series string from a shaded cell",
    ],
    figs=[("pv_eqe.png","External Quantum Efficiency"),("pv_power.png","Array I-V and Power Curves")],
    colw=5300000),
   dict(title="Angle of Incidence",
    bullets=[
     "Model: P = J·A·cos(θ)·(1 − R(θ)), with reflectance expected to rise at steep angles",
     "Measured efficiency followed the cosine of the cell’s angle to the ground almost exactly; V_{OC} (~2.4 V), V_{MPP} (2 V), and fill factor (~0.75) stayed nearly constant",
     "The reflectance effect at steep angles was small compared to the area effect",
     "In a simplified model, a sun-tracking panel collected 14% more energy than a fixed panel, about 58 kWh more per year",
    ],
    figs=[("pv_eff_angle.png","Efficiency vs. Angle to Ground"),("pv_incident_day.png","Fixed Panel: Incident Power")],
    colw=4300000),
  ]),
 dict(
  name="Silicon Diode Fabrication",
  intro=[
   "For ENGN 1590: Semiconductor Devices, my team of four designed, fabricated, and electrically characterized junction-isolated p-n diodes on a 2-inch p-type silicon wafer. Our targets were a current rectification ratio of at least 10³ at ±1.2 V and a forward-bias current of at least 0.75 mA at 1.2 V. ",
   "We drew the mask layout in KLayout with four square diode sizes (100 to 500 µm) and an ohmic-contact test structure, then fabricated the wafer in Brown’s Engineering Research Center cleanroom using maskless photolithography (MLA-150), HF oxide etch, n-type spin-on doping with a furnace drive-in, a second aligned lithography step, and aluminum evaporation. ",
   "We verified the oxide etch with a Dektak profilometer, inspected the devices under a microscope, and measured I-V characteristics with an HP 4145B parameter analyzer. Beyond the specifications, we analyzed current-area scaling, reverse breakdown, failed ohmic contacts, an unintended Schottky junction, and fabrication cost. This project showed me how non-ideal electrical results trace back to specific process steps. ",
  ],
  slides=[
   dict(title="Design & Fabrication",
    bullets=[
     "Three-layer KLayout mask (substrate, diffusion, contact) arrayed across the wafer with a 3 mm edge exclusion and global alignment crosses for layer-to-layer registration",
     "Rounded the square corners to limit electric-field effects at sharp corners",
     "Dektak profilometry confirmed the oxide etch, and microscope inspection verified well-defined contact pads before probing",
     "One wafer held 12,810 diodes and took about 10 hours to process",
    ],
    figs=[("diode_wafer.png","KLayout Wafer Design"),("diode_microscope.jpg","Diodes Under Microscope")],
    colw=3700000),
   dict(title="Electrical Testing",
    bullets=[
     "95.2% yield: 40 of 42 diodes tested across all four wafer quadrants met both specifications; the two failures had visible physical defects",
     "Forward current scaled linearly with area for the larger diodes, but the 100 µm diodes had the highest average current (~2.7 mA), likely from edge leakage and current crowding at their high perimeter-to-area ratio",
     "Cost: $365 per wafer, or $0.0299 per working diode",
    ],
    figs=[("diode_iv500.png","500 × 500 µm Diode I-V"),("diode_fwd_area.png","Forward Current vs. Area")],
    colw=4200000),
  ]),
 dict(
  name="Reinforcement Learning Sail Routing",
  intro=[
   "For my ENGN 2520 machine learning final project, my team of four built “Sail Mary,” a deep reinforcement learning agent that routes a sailboat along the Route du Rhum, a transatlantic race from Saint-Malo, France to Guadeloupe, minimizing passage time through spatially varying wind. ",
   "Every 3-hour step, the agent picks one of 24 headings spaced 15° apart. Our custom sailing environment samples real Copernicus Marine wind fields and converts true wind speed and angle into boat speed using an IMOCA 60 polar. The reward is based on progress in great-circle distance to Guadeloupe, with a constant time penalty and a bonus for finishing. ",
   "The policy is a Deep Q-Network with two 256-neuron hidden layers, trained with experience replay, a target network, and epsilon-greedy exploration on November wind data from five different years, with 2022 held out for testing. This project taught me how reward design and varied training data shape the strategy an agent learns. ",
  ],
  slides=[
   dict(title="Environment & Agent",
    bullets=[
     "30-dimensional state: distance and bearing to the destination, a radar-style domain-boundary vector, and a local 3 × 3 wind patch",
     "Each episode randomizes the training year and start date, so the agent cannot memorize one wind map",
     "Key challenge: the Azores High, a region of weak winds where the geometrically shorter route is slower",
    ],
    figs=[("ml_winds.jpg","North Atlantic Wind Systems")],
    colw=5600000),
   dict(title="Learned Route",
    bullets=[
     "In November 2022 wind conditions, the agent sailed 4,723 nm in 13 days 15 hours, versus 24 days for the 3,475 nm direct route",
     "43% less transit time despite a 35% longer distance",
     "It learned VMG optimization, tack minimization, and Azores High avoidance without hand-coded routing rules",
    ],
    figs=[("ml_route.png","Sail Mary Route vs. Shortest Distance")],
    colw=6200000),
  ]),
]
