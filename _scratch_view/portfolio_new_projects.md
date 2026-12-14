# New Coursework projects added to the Engineering Portfolio (Dec 2026)
Subscripts are written plainly here (Voc, Vmpp, Impp, Si3N4); in the deck they are real subscripts.

## Photovoltaic Cell Characterization (slides 4-6; source: ENGN_1931A_Lab_Presentation.pdf)

### Slide 4: Project: Photovoltaic Cell Characterization (description)

For the final laboratory project in my Photovoltaics Engineering course (ENGN 1931A), my two lab partners and I ran three experiments to characterize photovoltaic cells and presented our results to the class.

We first measured a cell’s external quantum efficiency (EQE) from 280 to 1100 nm to see which photons contribute to current. We then recorded dark and illuminated I-V curves with a Keithley measurement setup for a single cell and for series, parallel, and series-parallel arrays, comparing open-circuit voltage, short-circuit current, maximum power point, fill factor, and efficiency.

Finally, we measured cell output at incidence angles from 0° to 80° and compared it to a model combining the cosine projection of the cell area with angle-dependent reflectance of s- and p-polarized light, including the effect of a Si3N4 coating. We used the results to estimate how much energy a sun-tracking panel gains over a fixed one, connecting cell-level physics to system-level design choices.

### Slide 5: EQE & Cell Arrays

- EQE peaked at 28.8% at 600 nm, roughly aligning with the peak incident power of the solar spectrum, with losses below 450 nm and above 900 nm
- Adding cells in parallel increased current without reducing efficiency
- In series, VOC and VMPP scaled with the number of cells, but IMPP and efficiency dropped slightly because the worst-performing cell limits the string current
- A bypass diode in parallel with each cell would protect a series string from a shaded cell

Figures: External Quantum Efficiency (pv_eqe.png); Array I-V and Power Curves (pv_power.png)

### Slide 6: Angle of Incidence

- Model: P = J·A·cos(θ)·(1 − R(θ)), with reflectance expected to rise at steep angles
- Measured efficiency followed the cosine of the cell’s angle to the ground almost exactly; VOC (~2.4 V), VMPP (2 V), and fill factor (~0.75) stayed nearly constant
- The reflectance effect at steep angles was small compared to the area effect
- In a simplified model, a sun-tracking panel collected 14% more energy than a fixed panel, about 58 kWh more per year

Figures: Efficiency vs. Angle to Ground (pv_eff_angle.png); Fixed Panel: Incident Power (pv_incident_day.png)

## Silicon Diode Fabrication (slides 7-9; source: ENGN_1590_Lab_Report.pdf)

### Slide 7: Project: Silicon Diode Fabrication (description)

For ENGN 1590: Semiconductor Devices, my team of four designed, fabricated, and electrically characterized junction-isolated p-n diodes on a 2-inch p-type silicon wafer. Our targets were a current rectification ratio of at least 10³ at ±1.2 V and a forward-bias current of at least 0.75 mA at 1.2 V.

We drew the mask layout in KLayout with four square diode sizes (100 to 500 µm) and an ohmic-contact test structure, then fabricated the wafer in Brown’s Engineering Research Center cleanroom using maskless photolithography (MLA-150), HF oxide etch, n-type spin-on doping with a furnace drive-in, a second aligned lithography step, and aluminum evaporation.

We verified the oxide etch with a Dektak profilometer, inspected the devices under a microscope, and measured I-V characteristics with an HP 4145B parameter analyzer. Beyond the specifications, we analyzed current-area scaling, reverse breakdown, failed ohmic contacts, an unintended Schottky junction, and fabrication cost. This project showed me how non-ideal electrical results trace back to specific process steps.

### Slide 8: Design & Fabrication

- Three-layer KLayout mask (substrate, diffusion, contact) arrayed across the wafer with a 3 mm edge exclusion and global alignment crosses for layer-to-layer registration
- Rounded the square corners to limit electric-field effects at sharp corners
- Dektak profilometry confirmed the oxide etch, and microscope inspection verified well-defined contact pads before probing
- One wafer held 12,810 diodes and took about 10 hours to process

Figures: KLayout Wafer Design (diode_wafer.png); Diodes Under Microscope (diode_microscope.jpg)

### Slide 9: Electrical Testing

- 95.2% yield: 40 of 42 diodes tested across all four wafer quadrants met both specifications; the two failures had visible physical defects
- Forward current scaled linearly with area for the larger diodes, but the 100 µm diodes had the highest average current (~2.7 mA), likely from edge leakage and current crowding at their high perimeter-to-area ratio
- Cost: $365 per wafer, or $0.0299 per working diode

Figures: 500 × 500 µm Diode I-V (diode_iv500.png); Forward Current vs. Area (diode_fwd_area.png)

## Reinforcement Learning Sail Routing (slides 10-12; source: ENGN_2520_Final_Project_Writeup.pdf)

### Slide 10: Project: Reinforcement Learning Sail Routing (description)

For my ENGN 2520 machine learning final project, my team of four built “Sail Mary,” a deep reinforcement learning agent that routes a sailboat along the Route du Rhum, a transatlantic race from Saint-Malo, France to Guadeloupe, minimizing passage time through spatially varying wind.

Every 3-hour step, the agent picks one of 24 headings spaced 15° apart. Our custom sailing environment samples real Copernicus Marine wind fields and converts true wind speed and angle into boat speed using an IMOCA 60 polar. The reward is based on progress in great-circle distance to Guadeloupe, with a constant time penalty and a bonus for finishing.

The policy is a Deep Q-Network with two 256-neuron hidden layers, trained with experience replay, a target network, and epsilon-greedy exploration on November wind data from five different years, with 2022 held out for testing. This project taught me how reward design and varied training data shape the strategy an agent learns.

### Slide 11: Environment & Agent

- 30-dimensional state: distance and bearing to the destination, a radar-style domain-boundary vector, and a local 3 × 3 wind patch
- Each episode randomizes the training year and start date, so the agent cannot memorize one wind map
- Key challenge: the Azores High, a region of weak winds where the geometrically shorter route is slower

Figures: North Atlantic Wind Systems (ml_winds.jpg)

### Slide 12: Learned Route

- In November 2022 wind conditions, the agent sailed 4,723 nm in 13 days 15 hours, versus 24 days for the 3,475 nm direct route
- 43% less transit time despite a 35% longer distance
- It learned VMG optimization, tack minimization, and Azores High avoidance without hand-coded routing rules

Figures: Sail Mary Route vs. Shortest Distance (ml_route.png)
