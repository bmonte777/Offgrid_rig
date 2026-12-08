# Astrophotography field-support gear for the Tundra overland rig (gear selection, as of December 2026)

> Researcher's note on method and limits (read first). The shared web-search budget for this research run was exhausted part-way through (after ~25 searches), and Astroshop.eu / Omegon.eu / Stargazers Lounge / IceInSpace / Space.com blocked page fetches (HTTP 403). EUR prices therefore come mainly from Teleskop-Express (DE), Astronome.fr (FR), Skypoint (IT), Pierro-Astro (FR), Telescopiomania (ES) and PrimaLuceLab (IT); First Light Optics (UK) prices are in GBP and are flagged as such (UK shop: EU buyers pay import VAT/duty on delivery). Anything I could not source is listed under "Gaps", and product names given there are leads to verify, not sourced recommendations. No Portuguese dealer prices were retrieved. All prices were read 8 December 2026.

---

## 1. Power at the telescope: house-battery feed vs. portable pack, distribution box, cables, fusing

### Takeaway
The lightest and best solution is to run the deep-sky rig from the truck's 12 V LiFePO4 house battery through one fused low-loss lead into a Pegasus Astro Ultimate Powerbox v3 (UPBv3) at the mount, optionally via a Victron Orion-Tr isolated DC-DC converter for a tightly regulated, electrically quiet 12-13.8 V; a small LiFePO4 power station (EcoFlow River 3) is the right secondary source for the star-tracker rig or for set-ups far from the truck.

### Cited Findings

**Power/USB distribution box at the scope**
- Pegasus Astro Ultimate Powerbox v3: input 12-14 V DC (reverse-polarity protected) on an XT60 connector; up to 20 A / 240 W total; 6 switchable 12 V outputs (up to 6 A each, per-port current metering); 2 always-on 12 V outputs (up to 8 A); one adjustable 3-12 V/3 A and one 12-24 V/4 A output; 3 PWM dew-heater channels at 3 A each (RCA); 8 USB ports (6x USB 3.1 + 2x USB 2); built-in stepper focuser controller; 2.4 GHz Wi-Fi or USB control; industrial USB hub rated -40 to +80 °C; weight 400 g; 127.3 x 116 x 30 mm; box includes 4 DC leads (2x 1 m, 2x 0.5 m) and a 1.8 m USB 3 type-B cable — [Pegasus Astro](https://pegasusastro.com/products/ultimate-powerbox-v3/)
- UPBv3 EU street price: EUR 672.00, "available in 1 to 2 weeks" — [Astronome.fr](https://www.astronome.fr/accessoires/3251-ultimate-powerbox-v3-pegasus-astro.html); EUR 683.00, in stock — [Skypoint](https://www.skypoint.it/en/pegasus-astro-ultimate-powerbox-3-power-and-data-distribution.html). (A search snippet for the same Skypoint page showed EUR 689, so the price moved or varies by listing.)
- UPBv3 also has a built-in ambient temperature/humidity sensor and automatic dew control ("AutoDew"), input-voltage, total-current and per-port current readings, and a VESA-compatible case — [Astronome.fr](https://www.astronome.fr/accessoires/3251-ultimate-powerbox-v3-pegasus-astro.html)
- Pegasus Astro Pocket Powerbox Advance Gen2 (PPBADV): input 12-13.8 V DC on a 2.1 mm centre-positive jack; 12 A total (4x 12 V outputs sharing 10 A, switched together); one adjustable output selectable 3/5/7/8/9/12 V at up to 3 A "for DSLR/mirrorless cameras"; 2 PWM dew channels (RCA, up to 5 A each); powered hub with 2x USB 3 + 2x USB 2; external temperature/humidity sensor; 250 g; 100 x 71 x 24 mm — [Pegasus Astro](https://pegasusastro.com/products/pocket-powerbox-advance-gen2/)
- PPBADV Gen2 EU price: EUR 319.00 at Teleskop-Express — [Teleskop-Express](https://www.test.teleskop-express.de/en/mounts-tripods-rings-rails-power-supply-14/power-supply-81/pegasusastro-pocket-powerbox-advance-ppbadv-gen2-universal-power-supply-12413); EUR 329.00 in stock — [Skypoint](https://www.skypoint.it/en/pegasus-astro-pocket-powerbox-advance-gen2.html); EUR 324.00 — [Astronome.fr](https://www.astronome.fr/accessoires/2860-4391-pocket-powerbox-advance-pegasus-astro-.html); EUR 299.81 on offer but out of stock in Spain — [Telescopiomania](https://www.telescopiomania.com/adaptadores-wifi-control-remoto/11081-pocket-powerbox-pegasus-astro-advance-gen2.html)
- One French retailer lists the Pocket Powerbox Advance at EUR 348.00 with "Gen3" in the title, so a successor generation may be arriving; verify the generation before ordering — [Telescopes-et-accessoires.fr](https://www.telescopes-et-accessoires.fr/boitiers-de-commande/10117-pocket-powerbox-advanced-pegasus-astro.html)
- Wanderer Astro alternatives (UK prices, specs not shown on the listing): WandererBox Lite V3 GBP 85, Plus V3 GBP 289, Pro V3 GBP 439 — [First Light Optics](https://www.firstlightoptics.com/wanderer-astro-accessories.html)
- PrimaLuceLab EAGLE6 (all-in-one computer + power hub): EUR 1,143.44; 12 V input rated up to 16 A; 4 switchable 12 V outputs; 3 variable 0-12 V (3-12 V adjustable) dew-heater ports; 10 USB ports; 1.1 kg — [PrimaLuceLab](https://www.primalucelab.com/eagle/eagle6-computer-for-telescopes-and-astrophotography.html)

**Regulated 12 V from the truck battery**
- Victron Orion-Tr isolated DC-DC converters: 12/12-9 (110 W) and 12/12-18 (220 W) accept 8-17 V input, give a nominal 12.2 V output adjustable 10-15 V, output tolerance +/-0.2 V, output noise 2 mV rms, efficiency 87 %, operating range -20 to +55 °C, galvanic isolation 200 V DC between input, output and case, screw terminals, IP43 (terminals down). 12/12-9: 9 A continuous, no-load draw < 50 mA, 0.42 kg, 100 x 113 x 47 mm. 12/12-18: 18 A continuous at 40 °C (25 A for 10 s), no-load draw < 80 mA, 1.3 kg, 130 x 186 x 70 mm. The datasheet states the output "will remain stable within the specified input voltage range (buck-boost function)" — [Victron Energy datasheet](https://www.victronenergy.com/upload/documents/Datasheet-Orion-Tr-DC-DC-converters-isolated-100-250-400W-EN.pdf)
- Victron says the plain Orion-Tr has an adjustable output and is "not intended for battery charging"; it has a remote on/off terminal and can be paralleled — [Victron Energy](https://www.victronenergy.com/dc-dc-converters/orion-tr-dc-dc-converters-isolated)

**Portable packs at the mount**
- EcoFlow River 3: 245 Wh LiFePO4, about 3,000 cycles to 80 %; car (DC) outlet 12.6 V / 10 A / 126 W max; USB-C PD up to 100 W; 300 W AC; discharge temperature 14 °F to 113 °F (-10 to 45 °C), charge temperature 32 °F to 113 °F (0 to 45 °C); under 30 dB; 7.8 lb (about 3.5 kg); 10 x 8.3 x 4.4 in (about 254 x 211 x 112 mm) — [StorageReview](https://storagereview.com/review/ecoflow-river-3-review)
- EcoFlow sells the River 3 through its EU store — [EcoFlow EU](https://eu.ecoflow.com/products/river-3-portable-power-station)
- EcoFlow's manual warns that devices on the DC port must meet the port's starting-current requirements to avoid start-up issues — [EcoFlow manual via manuals.plus](https://manuals.plus/m/a3a2d4b33d9ba9d943f537076ff35e79f37d7b2e347bd9d534d0d9dd9dd977dc)
- Celestron PowerTank Lithium Pro: 158.74 Wh LiFePO4, 12 V telescope port at 5 A plus a 10 A car-socket port, 2 USB ports (5 V, 1 A and 2.1 A), IP65, up to 2,000 cycles, 2 kg, charged from 16 V/2 A; EUR 339.00, in stock — [Teleskop-Express](https://www.teleskop-express.de/en/mounts-tripods-rings-rails-power-supply-14/power-supply-81/celestron-powertank-lithium-pro-lifepo4-12-v-10-a-only-2-kg-10877). (A search snippet of the same page showed EUR 369; treat EUR 339-369 as the range.)
- Smaller Celestron packs: PowerTank Lithium (84.4 Wh, 12 V/3 A, about 1 kg) about EUR 229 — [Baader Planetarium](https://www.baader-planetarium.com/en/celestron-power-tank-lifepo4-12v-dc-usb-5v-844wh.html); PowerTank Lithium LT about EUR 139 — [Teleskop-Express](https://www.teleskop-express.de/en/mounts-tripods-rings-rails-power-supply-14/power-supply-81/celestron-powertank-lithium-lt-12-v-dc-and-usb-5-v-12361)
- Omegon PowerTank 96k LiFePO4 v2: 307 Wh, 3 kg, 208 x 157 x 72 mm, EUR 229.00 (out of stock, restock date unknown). Its cigarette socket is unregulated (about 10-13.8 V depending on charge, 10 A); the 5.5/2.1 mm DC output is switchable 12/24 V; 2x USB-C PD; built-in MPPT solar input — [Pierro-Astro](https://www.pierro-astro.com/materiel-astronomique/accessoires/accessoires-non-optiques/alimentations-piles/batterie-powertank-96k-lifepo4-307wh-12v-omegon_detail)
- Omegon PowerTank 48k (154 Wh) EUR 179 and 240k (768 Wh, 60 Ah) EUR 399 — [Pierro-Astro 48k](https://www.pierro-astro.com/materiel-astronomique/accessoires/accessoires-non-optiques/alimentations-piles/batterie-powertank-48k-lifepo4-154wh-12v-omegon_detail), [Pierro-Astro 240k](https://www.pierro-astro.com/materiel-astronomique/accessoires/accessoires-non-optiques/alimentations-piles/batterie-12v-60ah-powertank-240k-lifepo4-omegon_detail)
- Artesky Lithium Battery Pack PRO (12 V, 60 Ah LiFePO4, several 12 V outputs): EUR 875, 5.6 kg — [Teleskop-Express](https://www.teleskop-express.de/en/mounts-tripods-rings-rails-power-supply-14/power-supply-81/artesky-lithium-battery-pack-pro-12-v-60-ah-lifepo4-technology-12509) (figures from the search listing; the page returned 404 when fetched, so availability is uncertain)
- Cold-weather capacity: EcoFlow's blog claims LiFePO4 keeps 95-98 % of capacity just below 0 °C; this is vendor marketing and the same post is internally inconsistent — [EcoFlow blog](https://www.ecoflow.com/us/blog/best-batteries-for-cold-weather)

**Cables and connectors (EU-stocked)**
- TS-Optics 12 V lead for Sky-Watcher EQ6-R / AZ-EQ6 (cigarette plug): EUR 37.00; TS 12 V lead for EQ6-R, 3 m, banana plugs to GX12: EUR 44.90; Baader 12 V cigarette-lighter cable, 5 m, cold-resistant: EUR 45.00; TS 12 V 5.5/2.1 mm lead, 3 m: EUR 46.90; TS 12 V 3-way cigarette distributor + USB: EUR 19.98 — [Teleskop-Express power category](https://www.teleskop-express.de/en/mounts-tripods-rings-rails-power-supply-14/power-supply-81)
- Pegasus adapter 2.5 x 5.5 mm female to XT60 female (for UPBv2/v3) GBP 17; Pegasus cigarette-lighter to GX12 lead GBP 15; Pegasus GX12-2 to XT60 GBP 18 — [First Light Optics](https://www.firstlightoptics.com/pegasus-astro.html)
- Lynx Astro silicone (cold-flexible) leads: GX12 power cable for AZ-EQ5/EQ6-R/EQ8-R GBP 22; female cigarette socket to M8 ring terminals GBP 13; 2.1 mm DC jack to female cigarette socket GBP 17-20 — [First Light Optics](https://www.firstlightoptics.com/power-accessories.html)

### Inferences

**Picks**
- TOP PICK, distribution box: Pegasus Astro Ultimate Powerbox v3. One XT60 feed in, everything else (mount, cooled camera, 3 dew channels, focuser, USB hub for cameras) switched and metered from NINA/Unity; 20 A headroom; 400 g. Mount it on the telescope/dovetail so only two cables (12 V and, if a laptop is used, one USB 3) leave the moving scope. EUR 672-683. Runner-up: Pegasus Pocket Powerbox Advance Gen2 (EUR 319-329, 250 g, 12 A, 2 dew channels, 8 V adjustable port that suits a Sony dummy battery; note its 2.1 mm input jack limits it versus the UPBv3's XT60).
- TOP PICK, regulated supply from the truck: Victron Orion-Tr 12/12-18 isolated (220 W, 1.3 kg, 130 x 186 x 70 mm), output set to about 13.0 V. Reasons: both Pegasus boxes specify a narrow input window (UPBv3 12-14 V; PPBADV 12-13.8 V), while a LiFePO4 house bank sits above 14 V whenever solar/alternator charging is active; the Orion-Tr holds +/-0.2 V with 2 mV rms noise, isolates the astro gear from DC-DC charger/fridge/inverter noise and ground loops, and works to -20 °C. Fit it inside the canopy next to the astro outlet. Runner-up: no converter, a direct fused lead from the house battery (zero conversion loss, fine at night when nothing is charging; LiFePO4 rests at about 13.2-12.8 V, inside the UPBv3 window). The 13 % conversion loss of the Orion-Tr (87 % efficiency) must be added to the energy budget.
- TOP PICK, portable pack (star-tracker rig, or deep-sky rig set up away from the truck): EcoFlow River 3 (245 Wh, about 3.5 kg, regulated 12.6 V/10 A socket, 100 W USB-C PD that can also run the laptop or a mini-PC, LiFePO4, discharges to -10 °C). Runner-up: Celestron PowerTank Lithium Pro (158.7 Wh, 2 kg, IP65, EUR 339-369 at Teleskop-Express) which is lighter and better sealed against dew but has no USB-C PD and only a 5 A telescope port.
- House battery vs. portable pack, verdict: for the full GoTo rig the house battery wins on every count that matters here (capacity already on board, zero extra kilograms beyond a cable and a 1.3 kg converter, battery kept inside the canopy and therefore warmer than a pack sitting on frosty ground, no fan or inverter idle losses). The 245 Wh River 3 cannot carry a full winter deep-sky night on its own (see section 11: 450-1,000 Wh), and its 126 W DC limit and start-current caveat are tight when a camera cooler, slewing mount and heaters start together. For "noise-free regulated 12 V" the Orion-Tr figure (2 mV rms) is the only quantified ripple spec found; no ripple spec was found for any power station.
- Voltage drop (physics, copper 0.0175 ohm mm2/m, round-trip): a 5 m lead carrying 10 A drops about 0.70 V in 2.5 mm2, 0.29 V in 6 mm2 and 0.18 V in 10 mm2. Recommendation: 6 mm2 twin-core flexible (silicone or rubber-sheathed, which stays supple when frozen) of 5-6 m, which is also the maximum the Orion-Tr 12/12-9's terminals accept (the 12/12-18 takes 16 mm2).
- Connector scheme: one high-current genderless or polarised connector for the truck outlet and lead (Anderson SB50/Powerpole or XT60/XT90 class) ending in XT60 at the UPBv3; GX12 to the Sky-Watcher/iOptron mount; 5.5 x 2.1 mm centre-positive for cameras/focusers; RCA for dew straps. Avoid cigarette-lighter plugs for the main feed (they loosen and are typically limited to about 10 A, as on the River 3 and Omegon sockets).
- Fusing: fuse at the battery end sized to protect the cable (25-30 A for 6 mm2), which also sits just above the UPBv3's 20 A maximum; the UPBv3 then provides per-port electronic protection and metering.
- What the astro set-up needs from the truck's electrical system: a dedicated, permanently live 12 V DC astro outlet at the rear of the canopy (tailgate side or rear corner nearest the set-up spot), fed in 6-10 mm2 from the house battery, fused 25-30 A; nominal 12-13.8 V; average 4-8 A all night, peaks about 12-15 A; 450-1,000 Wh per winter night (35-80 Ah at 12.8 V) for the deep-sky rig; plus one USB-C PD outlet of 100 W or more in the cab/canopy if a laptop is charged from DC. Charging sources (solar is irrelevant at night; DC-DC from the alternator should be off) should not be active during imaging unless the Orion-Tr is fitted.

### Gaps
- EUR street prices not retrieved: Victron Orion-Tr 12/12-18 and 12/12-9 (widely stocked by EU Victron dealers), EcoFlow River 3 on the EU store (page content did not load), Anderson/XT60 leads, inline fuse holders, 6 mm2 cable.
- No published ripple/noise or regulation data found for the 12 V outputs of EcoFlow, Bluetti or Jackery stations; no Bluetti or Jackery model was researched before the search budget ran out. EcoFlow Delta-class units were not researched.
- River 3 IP rating and low-load auto-shut-off behaviour of the DC port (important: a small tracker load can trip "eco" shut-off on some stations) were not confirmed.
- WandererBox specs, ZWO power boxes and Kendrick products were not researched; Astroshop.eu stock/prices could not be read (403).
- Whether the Celestron PowerTank Lithium Pro's 12 V output is actively regulated is not stated on the retailer page; Celestron's own page returned HTTP 429 three times.

---

## 2. Laptop power overnight, mini-PC at the mount and remote control

### Takeaway
A fanless N100 mini-PC at the mount (Mele Quieter 4C, about 6-11 W) remote-controlled from the laptop inside the cab or tent cuts the computing load from the 30-60 W typical of a laptop to roughly a fifth, removes the long USB run, and lets the operator sit in the warm; the laptop then runs mostly on its own battery.

### Cited Findings
- N.I.N.A. minimum requirements: dual-core x64 CPU, 3 GB RAM, Windows 10 64-bit or later, 500 MB disk (3 GB with sky-atlas/framing cache); the docs say more RAM matters more than CPU and that users have run it on small low-power systems such as the Intel Compute Stick "with varying results"; ASCOM Platform recommended; ASCOM Alpaca lets NINA connect to network devices — [N.I.N.A. documentation](https://nighttime-imaging.eu/docs/master/site/requirements/)
- Mele Quieter 4C: Intel N100 (6 W TDP), 8 or 16 GB RAM, eMMC plus M.2 2280 NVMe slot, fanless, 131 x 81 x 18.3 mm, 203 g, power input 12 V/2 A over USB-C (USB PD 3.0 compliant), Wi-Fi 5, Gigabit Ethernet, auto-power-on and Wake-on-LAN in BIOS; about USD 182-252 on AliExpress at launch — [CNX Software](https://www.cnx-software.com/2023/12/05/mele-quieter4c-ultrathin-fanless-intel-n100-mini-pc-supports-up-to-three-displays/)
- Measured Quieter 4C (N100) draw: about 6.1 W Windows idle, 11.2 W 1080p video, 18.0 W stress test, 1.1 W sleep — [FaceOfIT review](https://www.faceofit.com/mele-quieter-4c-vs-3q-3c-review/); another review measured 4.2 W idle and 18.7 W maximum — [Tweak Reviews](https://tweakreviews.com/computer/mele-quieter-4)
- The Mele Quieter 4C is sold by astronomy dealers specifically for this use — [Astroworld Telescopes](https://astroworldtelescopes.com/products/mele-quieter-4cchoose-model)
- PrimaLuceLab EAGLE6: Intel Celeron J6412 quad-core (10 W TDP), 8 GB DDR4, 128 GB industrial NVMe, Wi-Fi 6E + Gigabit Ethernet, integrated GPS, two "EYE" sky-brightness sensors (mag/arcsec2, 5 degree field), 4x 12 V outputs, 3 dew ports, 10 USB, 1.1 kg, EUR 1,143.44 — [PrimaLuceLab](https://www.primalucelab.com/eagle/eagle6-computer-for-telescopes-and-astrophotography.html)
- Generic laptop draw: about 30-60 W for light work, 100 W+ under heavy load; charger rating is a ceiling, not actual draw — [Bluetti](https://www.bluettipower.com/blogs/knowledge/how-many-watts-does-a-laptop-use)
- An AstroBin forum calculation: a 268 Wh power bank gives roughly 44 W for 6 hours; in the same thread a user notes that camera cooling is the main drain — [AstroBin forum](https://astrobin.com/forum/c/astrophotography/equipment/portable-power-station)
- A mini-PC user running NINA and PHD2 in the field tracked real draw from the power bank's display — [Silvana Della Camera](https://silvanadellacamera.com/alpaca-benro-polaris-v2-0-installation-2/)
- EcoFlow River 3 has USB-C PD output up to 100 W — [StorageReview](https://storagereview.com/review/ecoflow-river-3-review)
- UPBv3 can itself be reached over 2.4 GHz Wi-Fi with an external antenna — [Pegasus Astro](https://pegasusastro.com/products/ultimate-powerbox-v3/)
- First Light Optics lists only one mini-PC (Beelink GKMini, GBP 219, unavailable) — [First Light Optics](https://www.firstlightoptics.com/computers.html)

### Inferences

**Picks**
- TOP PICK, imaging computer at the mount: Mele Quieter 4C (N100, 16 GB + NVMe SSD), 203 g, velcroed/bolted beside the UPBv3 on the scope. Power: its 12 V/2 A USB-C input is fed from a UPBv3 12 V port through a 12 V to USB-C lead (Pegasus sells a "2.1 mm male to USB-C" cable, GBP 11 at [First Light Optics](https://www.firstlightoptics.com/pegasus-astro.html); confirm compatibility with the 4C's PD negotiation before relying on it). About 6-11 W means 60-110 Wh over a 10 h night versus 300-600 Wh for a laptop at 30-60 W. Runner-up: PrimaLuceLab EAGLE6 (EUR 1,143, 1.1 kg), which merges computer, power hub, dew control, GPS and sky-quality sensor into one box and would replace both the Mele and the UPBv3; it is heavier (1.1 kg vs. about 0.6 kg for UPBv3 + Mele), limited to 16 A input and 8 GB RAM, but is the tidiest single-cable solution and is an EU (Italian) product.
- Whether the mini-PC is "worth it": yes for this build. Power saving is roughly 250-450 Wh per winter night; comfort gain is that the laptop (or a tablet) becomes a thin remote-desktop client usable from the cab, rooftop tent or under the awning; USB cables to cameras become 0.5 m instead of 5 m (fewer disconnects, no active USB extensions). The laptop remains a full spare controller.
- Network: NINA/PHD2 run locally on the mini-PC, so a dropped Wi-Fi link does not interrupt the sequence. A small travel router powered from USB makes a private field network that reaches the cab and tent.
- If the laptop stays the primary computer: charge it from DC, not through the truck's inverter (avoids double conversion and inverter idle loss); a 100 W USB-C PD source is enough for the dimmed-screen loads involved.

### Gaps
- No measured figure was found for a laptop's draw specifically while running NINA + PHD2 with the screen dimmed (Cloudy Nights/Stargazers Lounge threads could not be opened). My working assumption of 20-35 W for a modern ultrabook-class laptop with dimmed screen is unverified; the sourced generic range is 30-60 W.
- No EU price or EU dealer for the Mele Quieter 4C was confirmed (sold on Amazon EU/AliExpress; not verified). Newer N150/N95 Mele or Beelink models may have superseded it; not checked.
- Specific USB-C PD car chargers (100-140 W), 12 V laptop adapters and a travel router (GL.iNet-class) were not researched: no sourced model, price or weight.
- Windows Remote Desktop host needs a Pro edition of Windows (my background knowledge, not sourced); alternatives such as RustDesk/AnyDesk/Chrome Remote Desktop not researched. PHD2 documentation was not consulted.
- EAGLE6 total power consumption in watts is not published on the product page.

---

## 3. Realistic power-draw figures

### Takeaway
Sourced figures support roughly 11 W tracking / 22 W slewing for an EQ6-class mount, up to about 36 W peak (typically far less in winter) for a cooled camera, 2-14 W per dew strap depending on aperture, 6-11 W for an N100 mini-PC and 30-60 W for a laptop; typical whole-rig averages reported by users are about 40-60 W.

### Cited Findings
- Older Sky-Watcher EQ6 Pro, measured by a user with a balanced 13 kg payload: about 11 W at sidereal tracking, about 22 W at maximum slew — [IceInSpace forum](https://www.iceinspace.com.au/forum/showthread.php?p=1028874) (from the search summary; the page itself blocked fetching)
- A forum user's worst-case allowance for EQ6-R + SynScan is 12 V x 4 A = 48 W (unmeasured); vendors sell 12 V/5 A (60 W) supplies as suitable for the EQ6-R Pro — [IceInSpace forum](https://www.iceinspace.com.au/forum/archive/index.php/t-185874.html), [Astroshop/Artesky listing](https://www.astroshop.eu/power-supplies/artesky-power-pack-skywatcher-eq6-r-azeq6-eq8-r-azeq5/p,88169)
- ZWO ASI2600: camera electronics max 4.7 W over USB 3.0; recommended supply for the cooler is 12 V at 3 A (36 W ceiling) — [ZWO ASI2600 manual](https://manualshive.com/en/manual/zwo/asi2600/942950?page=9)
- Dew-heater straps (12 V, RCA): TS-Optics DH20 (20 cm, about 64 mm tube) 2 W; DH30 (about 95 mm) 6 W; DH40 (about 127 mm) 8 W / 0.67 A; DH60 (about 191 mm) 12 W; DH70 (about 222 mm) 14 W; DH120 (about 382 mm) 24 W — [Teleskop-Express DH20](https://www.teleskop-express.de/en/telescope-accessories-5/dewcaps-and-heater-90/dh20-flexible-heater-against-dew-l-20-cm-d-64-mm-15-7897), [DH30](https://www.teleskop-express.de/en/telescope-accessories-5/dewcaps-and-heater-90/dh30-flexible-heater-against-dew-l-30-cm-d-95-mm-15-7898), [DH40](https://www.teleskop-express.de/en/telescope-accessories-5/dewcaps-and-heater-90/dh40-flexible-heater-against-dew-l-40-cm-d-127-mm-15-7899), [DH60](https://www.teleskop-express.de/en/telescope-accessories-5/dewcaps-and-heater-90/dh60-flexible-heater-against-dew-l-60-cm-d-191-mm-15-7901), [DH70](https://www.teleskop-express.de/de/teleskop-zubehoer-5/tauschutzkappen-heizung-luefter-90/dh70-flexibles-heizband-gegen-taubeschlag-l-70-cm-d-222-mm-15-7902), [DH120](https://www.teleskop-express.de/de/teleskop-zubehoer-5/tauschutzkappen-heizung-luefter-90/dh120-flexibles-heizband-gegen-taubeschlag-l-120-cm-d-382-mm-15-7905)
- Astrozap heater band for 7-8 inch tubes: about 11.8 W (980 mA at 12 V); band for 370-384 mm tubes: about 23 W — [Teleskop-Express AZ-707](https://www.teleskop-express.de/en/telescope-accessories-5/dewcaps-and-heater-90/astrozap-dew-heater-band-suitable-for-7-und-8-telescopes-14684), [AZ-714](https://www.teleskop-express.de/en/telescope-accessories-5/dewcaps-and-heater-90/astrozap-dew-heater-band-suitable-for-tubes-with-d-370-384mm-6205)
- A battery vendor's guide puts a typical heater load at about 16 W (about 160 Wh over 10 h) and warns that heaters left at full power can exceed 30 W continuous; average draw is much lower with a controller and dew shields (illustrative, not measured) — [VIPBoss Power](https://vipbosspower.com/blogs/lithium-battery-guides/powering-dew-heaters-astrophotography)
- Mini-PC (Mele Quieter 4C N100): 6.1 W idle, 11.2 W video, 18 W stress — [FaceOfIT](https://www.faceofit.com/mele-quieter-4c-vs-3q-3c-review/)
- Laptop: 30-60 W light work (generic) — [Bluetti](https://www.bluettipower.com/blogs/knowledge/how-many-watts-does-a-laptop-use)
- Whole-rig cross-check: about 44 W average over 6 h from a 268 Wh pack — [AstroBin forum](https://astrobin.com/forum/c/astrophotography/equipment/portable-power-station)
- Sony NP-FZ100 USB-C dummy batteries: ZILR takes USB-C PD 18 W in and gives a regulated 8-8.4 V, 3.5 A max out; Tilta's cable is regulated; the LanParte FZ100 dummy "does not regulate the power"; SmallRig (model 6539) and Neewer (TC-FZ100, 8.2 V) make equivalents; Sony's own DC coupler is the DC-C1 — [Adorama (ZILR)](https://www.adorama.com/zilr-usb-c-sony-np-fz100-dummy-battery-coupler/p/zirucdb01), [Adorama (Tilta)](https://www.adorama.com/iadbsyfzusbc.html), [B&H (LanParte)](https://www.bhphotovideo.com/c/product/1448832-REG/lanparte_fz100_p_fz100_dummy_battery_for.html), [JB Hi-Fi (SmallRig 6539)](https://www.jbhifi.com.au/products/smallrig-dummy-battery-power-cable-for-usb-c-for-sony-np-fz100-6539), [Neewer](https://neewer.com/collections/control-modify/products/neewer-tc-fz100-usb-c-to-np-fz100-dummy-battery-8-2v-output-for-portable-charger-66606573), [B&H (Sony DC-C1)](https://www.bhphotovideo.com/c/product/1858314-REG/sony_dc_c1_dc_coupler.html/overview)
- The Pegasus DewMaster 2 and both Powerboxes display real-time current, so actual consumption can be logged in the field — [Pegasus DewMaster2 manual](https://pegasusastro.com/wp-content/uploads/2024/12/DewMaster2_Manual.pdf)

### Inferences
- Cooled-camera duty: on a 0 to 5 °C winter night a sensor set to -10 °C needs only a 10-15 °C delta, so the cooler runs at a fraction of its 36 W ceiling; I assume 8-15 W average plus 4.7 W electronics. In a hot Alentejo summer night (25 °C ambient, 35 °C delta) assume 20-30 W.
- Because the UPBv3 logs amps and volts, the owner should record two real nights and replace the estimates in section 11 with measurements.
- TOP PICK, Sony camera power: a regulated USB-C PD to NP-FZ100 dummy battery (ZILR or SmallRig 6539 class) fed from the power pack's USB-C port; runner-up: Sony DC-C1 coupler. With the deep-sky rig, the PPBADV's 8 V adjustable port or the UPBv3's 3-12 V adjustable port can feed a plain (unregulated) coupler directly; check the coupler's rated input voltage first.

### Gaps
- No sourced consumption figure was found for: Sony a7-series bodies during long exposures; any star tracker (Star Adventurer, iOptron SkyGuider, MSM); strain-wave mounts (ZWO AM5, etc.); guide cameras; electronic focusers; the UPBv3's own idle draw. Section 11 uses labelled assumptions for these.
- Manufacturer power specs for Sky-Watcher/Celestron/iOptron mounts were not retrieved (Sky-Watcher's product page 404'd); the EQ6-R figures above are forum-sourced and partly for the older EQ6 Pro.
- EU prices for Sony dummy batteries not retrieved (US/AU listings only).
- AstroBackyard, Cuiv the Lazy Geek and Nico Carver measured-consumption content could not be searched.

---

## 4. Dew and frost control

### Takeaway
Use passive protection first (dew shields, lens hoods, covers) and drive RCA heater straps from the UPBv3's three sensor-controlled PWM channels, which keeps average heater power to a fraction of the straps' 2-14 W ratings; use self-contained USB straps for camera lenses on the tracker rig.

### Cited Findings
- UPBv3: 3 PWM dew channels (3 A each) with automatic control from the built-in temperature/humidity sensor — [Pegasus Astro](https://pegasusastro.com/products/ultimate-powerbox-v3/), [Astronome.fr](https://www.astronome.fr/accessoires/3251-ultimate-powerbox-v3-pegasus-astro.html)
- Stand-alone controllers: Pegasus DewMaster 2 (5 channels, 11.0-14.5 V input, real-time current display; supersedes the original DewMaster) — [Pegasus manual](https://pegasusastro.com/wp-content/uploads/2024/12/DewMaster2_Manual.pdf); TS720 4-channel controller EUR 99 (RRP 129) and Hitecastro Mini 2-channel EUR 110 — [Teleskop-Express](https://www.teleskop-express.de/en/telescope-accessories-5/dewcaps-and-heater-90/dh40-flexible-heater-against-dew-l-40-cm-d-127-mm-15-7899); Astro Essentials 2-port GBP 59 / 4-port GBP 89 — [First Light Optics](https://www.firstlightoptics.com/dew-prevention.html); Celestron Smart DewHeater Controller 2x EUR 349, 4x EUR 579 — [Teleskop-Express](https://www.teleskop-express.de/en/telescope-accessories-5/dewcaps-and-heater-90)
- Heater straps, EU: TS-Optics DH40 (8 W, 40 cm, RCA, 1 m lead, Velcro) EUR 69.00 but pre-order only, "expected from 01.03.2027"; Astrozap AZ-704 band (115-121 mm) EUR 89; TS straps use RCA plugs compatible with Astrozap/Kendrick/Rigel-type controllers — [Teleskop-Express](https://www.teleskop-express.de/en/telescope-accessories-5/dewcaps-and-heater-90/dh40-flexible-heater-against-dew-l-40-cm-d-127-mm-15-7899)
- Self-contained straps with built-in controller: TS-Optics 12 V heater with control, 70-90 mm EUR 43.90, 85-105 mm EUR 45.90, 110-145 mm EUR 47.90; TS-Optics USB dew heater with control, 70-90 mm EUR 49.90, 90-110 mm EUR 49.90, 110-145 mm EUR 54.90 (all in stock) — [Teleskop-Express](https://www.teleskop-express.de/en/telescope-accessories-5/dewcaps-and-heater-90)
- Lynx Astro straps (UK): 20 cm GBP 24, 30 cm (3 inch scopes) GBP 25, 40 cm (4 inch) GBP 26, 50 cm (5 inch) GBP 27, 60 cm (6 inch) GBP 29, 80 cm (8 inch) GBP 33, 100 cm (9-10 inch) GBP 37; USB versions 20 cm GBP 26 and 30 cm GBP 27; SVBony SV172 USB strip GBP 19; ZWO anti-dew strip for cooled ASI cameras GBP 18 — [First Light Optics](https://www.firstlightoptics.com/dew-prevention.html)
- Dew shields: Celestron flexible dew shield for 6/8 inch SCT EUR 39.00, for 9.25/11 inch EUR 55.90; Celestron aluminium dew shield with cover cap 8 inch EUR 239; Celestron Dew Heater Ring 8 inch EUR 69 — [Teleskop-Express](https://www.teleskop-express.de/en/telescope-accessories-5/dewcaps-and-heater-90); Astro Essentials flexible dew shield 6 inch GBP 25, 8 inch GBP 27 — [First Light Optics](https://www.firstlightoptics.com/dew-prevention.html)
- Desiccant: pack of 10 sachets GBP 4.50 — [First Light Optics](https://www.firstlightoptics.com/dew-prevention.html)
- Adapter lead 5.5 mm coax to RCA (to run straps from a power bank) EUR 21.90 — [Teleskop-Express](https://www.teleskop-express.de/en/telescope-accessories-5/dewcaps-and-heater-90)

### Inferences

**Picks**
- TOP PICK, controller: the UPBv3's built-in 3-channel AutoDew (no extra box, 0 kg added). Runner-up for a rig without the UPBv3: Pegasus DewMaster 2.
- TOP PICK, telescope straps: RCA straps matched to tube diameter (TS-Optics DH series or Lynx Astro, 2-14 W), one on the objective/dew-shield, one on the guide scope. Runner-up: Astrozap bands. Roughly 0.1 kg each (weights not published).
- TOP PICK, camera-lens strap for the tracker rig: TS-Optics USB dew heater with control (EUR 49.90, sized 70-90 or 90-110 mm) run from the power pack's USB port; runner-up: Lynx Astro USB 30 cm (GBP 27) or SVBony SV172 (GBP 19).
- TOP PICK, dew shield: a flexible roll-up shield (Celestron/Astro Essentials, EUR 39-56) for SCT/Mak/Newtonian tubes; refractors use their own sliding shield; camera lenses always wear their hood. Shields store flat against the canopy wall.
- Frost and heavy coastal dew: everything not heated gets wet. Keep the UPBv3/mini-PC under the tube (they self-warm), put cable connectors on the underside, and cover the mount head's electronics with a small cloth. The laptop should not sit in the open: it lives in the cab/tent as a remote client (section 2), or under the awning inside a hood/box (section 9).
- After a wet night, do not seal damp gear in cases: leave case lids open inside the canopy during the day, then close with fresh desiccant.

### Gaps
- Pegasus Astro's own dew-heater strap range (sizes, watts, EUR prices) could not be read (product URL 404, retailer pagination not fetchable).
- Kendrick, Astrozap controllers, desiccant "dry caps" for focusers/cameras and anti-dew lens-hood products were not researched; no sourced weights for straps or shields.
- No source consulted on laptop-specific dew management.

---

## 5. Red-only lighting and light discipline

### Takeaway
Choose lights where white cannot come on by accident: a dedicated red astronomy headlamp/torch is the safe choice, and among mainstream brands only models with a separate red control or mode memory qualify; no sourced guidance was found for suppressing the Tundra's own lights, so that part remains a gap to be solved on the vehicle.

### Cited Findings
- BBC Sky at Night Magazine's red head-torch round-up: Orion RedBeam motion-sensing headlamp is red-only with four levels (100/50/10/5 %), "made specifically for astronomy", 3x AAA; Black Diamond Spot 350 has "Brightness Memory" that lets you switch to red without turning on white; Fenix HM70R (200 g, USB-C, 5-lumen red, mode memory); Petzl Tactikka RGB (2-lumen red, single button cycles through colours, AAA or optional Core pack); Ledlenser MH7 (red by holding the button 3 s); Klarus HC3 clip-on (37 g, two red levels); Nitecore NU25 (high and low red) — [Sky at Night Magazine](https://www.skyatnightmagazine.com/top-astronomy-kit/best-red-light-head-torches)
- Nitecore NU25: 2 red brightness levels, built-in 700 mAh Li-ion, USB-C charging, IP66, lockout by holding both buttons, 50 g with headband (two-button design: separate Mode and Power buttons) — [Nitecore](https://www.nitecore.com/product/nu25)
- A photography-forum user recommends the Fenix HM60R V2 because its red light is on a separate side button — [Fred Miranda forum](https://www.fredmiranda.com/forum/topic/1936140/)
- Celestron's Night Vision headlamp is described in buying guides as red-only LED output — [Sentinel Mission guide](https://sentinelmission.org/buying-guides/best-red-headlamps-for-deep-sky-observing/)
- Astronomy-dealer red lights (UK prices): Celestron Night Vision Red Headlamp GBP 19; Celestron Night Vision Red LED Torch GBP 25; Astro Essentials Red Light Torch GBP 16; Move Shoot Move Red Light Head Torch GBP 15; Sky-Watcher Dual LED Torch GBP 20; David Chandler Night Reader Pro GBP 12 — [First Light Optics](https://www.firstlightoptics.com/red-light-astronomy-torches.html)
- Petzl Core rechargeable battery is stocked by an astro dealer at EUR 30 — [Teleskop-Express](https://www.teleskop-express.de/en/mounts-tripods-rings-rails-power-supply-14/power-supply-81)
- Toyota DRL behaviour (other models, anecdotal): Tacoma owners report that with the engine running and lights off the DRLs stay off until the parking brake is first released; a 4Runner owner reports a "Daytime running lights" toggle in the vehicle Lights menu that may revert after restart — [TacomaWorld](https://www.tacomaworld.com/threads/toyota-is-weird-af.730619/page-4), [4Runner6G forum](https://www.4runner6g.com/forum/goto/post?id=92509)
- Toyota owner's manuals describe a door-linked interior-light switch position that can be turned off, and an automatic battery-saver light shut-off — [Toyota owner's manual excerpt](https://assets.sia.toyota.com/publications/en/om-x/OM04051U/topics/chapter5/ch05se020401.html) (not confirmed to be the 2022+ Tundra manual)

### Inferences

**Picks**
- TOP PICK, headlamp: Celestron Night Vision Red Headlamp (described as red-only by a buying guide, which would make accidental white light impossible; confirm on the product page; astro-dealer stocked, about GBP 19). Runner-up: Nitecore NU25 (50 g, USB-C, separate mode button for red, lockout) for anyone who also wants white for camp chores; keep it locked on red at the scope. The Orion RedBeam named by Sky at Night should be treated as unavailable/legacy (Orion Telescopes ceased trading in 2024, my background knowledge, not sourced).
- TOP PICK, handheld: Celestron Night Vision Red LED Torch or Astro Essentials Red Light Torch (GBP 16-25; dimming range not confirmed from the listing). One per adult, plus a dim red light clipped inside the canopy.
- Truck lights, practical approach (unsourced reasoning): before dark, set the dome-lamp switch to OFF rather than DOOR; open the canopy/tailgate you need and leave it open or use the mechanical key; never unlock with the fob during a session (triggers welcome/puddle/DRL lights); do not start the engine; set the multimedia screen to "screen off" and the instrument cluster to minimum; cover remaining indicator LEDs (fridge, inverter, USB sockets, solar controller display) with red or black tape. Canopy, awning and tailgate area lights should be specified by the electrical designer as red-capable, dimmable, and on their own switch.
- Other people's light and wind: a free-standing fabric windbreak on the upwind/light side of the mount doubles as a light shield; the truck itself parked upwind does most of the job.

### Gaps
- No Tundra-specific (2022+) source was found for: disabling DRLs/welcome lights on unlock, courtesy-lamp customisation, or a "screen off" procedure. The Toyota manual PDF was too large to fetch. The Toyota behaviours cited are from Tacoma/4Runner owners and may not transfer. A dealer "customisable settings" (Techstream) change for illuminated entry is a lead to verify.
- Not researched (search budget exhausted): Rubylith/red acrylic film for laptop, tablet, phone and dash screens (no source, price or EU dealer); dimmable red LED strips/area lights for canopy and awning; Rigel Systems Skylite/Starlite EU availability; Petzl/Black Diamond/Coast current models and their start-up behaviour (Black Diamond and Petzl pages returned 429/404); EUR prices for any headlamp.
- NINA's and Windows' own dark/red UI options were not sourced.

---

## 6. A level, stable set-up spot next to the truck

### Takeaway
Set the mount on its own tripod on the ground a few metres from the truck, on vibration-suppression pads (Celestron VSP), never on the vehicle; pads are the one item in this group with an EU price and stock confirmed.

### Cited Findings
- Celestron Vibration Suppression Pads (set of 3, placed under the tripod feet): EUR 99.00, 1 set in stock — [Teleskop-Express](https://www.teleskop-express.de/shop/product_info.php/language/en/info/p4833_Celestron-VSP-anti-vibration-pads-for-mounts--Set-of-three-.html); GBP 85.00, awaiting stock 2-4 days — [First Light Optics](https://www.firstlightoptics.com/misc/celestron-vibration-suppression-pads.html)
- Claimed effect: the pads damp vibration from wind, an unsteady mount or accidental bumps on grass, dirt, concrete, asphalt and wood; the maker says they "reduce vibration time by approx 50 %" — [First Light Optics](https://www.firstlightoptics.com/misc/celestron-vibration-suppression-pads.html); Teleskop-Express' text for the same product says "almost 100 %" — [Teleskop-Express](https://www.teleskop-express.de/shop/product_info.php/language/en/info/p4833_Celestron-VSP-anti-vibration-pads-for-mounts--Set-of-three-.html). The two retailer claims conflict; neither gives test data.
- Cheaper alternatives: Omegon vibration suppression pads EUR 39.90 (2 in stock) — [Teleskop-Express](https://www.teleskop-express.de/en/telescope-accessories-5/other-telescope-accessories-63/omegon-vibration-suppression-pads-for-tripods-16109); TS-Optics pads (visco-elastic) about EUR 66 — [Teleskop-Express](https://www.teleskop-express.de/shop/product_info.php/language/en/info/p6372_TS-Optics-vibration-suppression-pads-for-tripods.html); Astro Essentials VSP GBP 29 — [First Light Optics](https://www.firstlightoptics.com/misc.html)
- Heavy-duty tripod upgrades exist in the EU (e.g., Berlebach wooden astro tripods up to the Graviton, 220 kg load) — [Teleskop-Express](https://www.teleskop-express.de/en/mounts-tripods-rings-rails-power-supply-14/tripods-piers-polar-wedges-80/berlebach-astro-tripod-graviton-loadable-up-to-220kg-mount-adaptor-included-10402)

### Inferences

**Picks**
- TOP PICK, tripod footing: Celestron VSP pads (EUR 99). Runner-up: Omegon pads (EUR 39.90). The pads also spread load on soft ground and stop spiked feet sinking.
- Why not mount on the vehicle (reasoning, unsourced): a truck on springs and tyres moves by arc-minutes whenever someone shifts in the rooftop tent or cab, a door closes, the wind rocks the tent/awning, or the fridge compressor starts; imaging at 1-2 arcsec/pixel tolerates essentially none of that, and polar alignment would be lost each time. The same reasoning says: put the tripod 3-5 m from the truck (clear of the awning's sky obstruction and of footfall), and keep children's traffic routes away from it.
- Soft sand/soil/gravel: put a rigid plate (about 20 x 20 cm of 6-10 mm aluminium or plywood, or a paving slab found on site) under each pad; on rock or concrete the pads alone suffice; on sloping ground level the tripod with its legs, not with stacked blocks. Hang weight (the counterweight bag or power pack) low between the legs to lower the centre of gravity in wind; keep it from swinging.
- A light-coloured ground tarp (about 2 x 2 m) under the tripod catches dropped screws and adapters and keeps cases off wet grass/dust.
- Level: the mount's own bubble is enough for NINA Three-Point Polar Alignment (levelling only affects how the altitude/azimuth corrections interact, not final accuracy); a small torpedo or digital level speeds up set-up.

### Gaps
- Not researched (budget exhausted): weight and dimensions of the VSP pads; specific EU products for ground plates, tripod spreaders/stone bags, portable piers, digital levels/inclinometers, windbreak screens and ground tarps (no sourced models, prices or weights).
- No measured data found on VSP effectiveness for imaging (the claims are for visual damping time).

---

## 7. Alignment and site tools

### Takeaway
The existing NINA workflow already covers polar alignment for free (Three Point Polar Alignment plugin, no Polaris needed), so a PoleMaster is optional; the worthwhile additions are a Unihedron SQM-L for site logging and offline-capable planning data.

### Cited Findings
- N.I.N.A. Three Point Polar Alignment plugin: "perform Three Point Polar Alignment almost anywhere in the sky" (open source, MPL-2.0) — [GitHub, isbeorn/nina.plugin.polaralignment](https://github.com/isbeorn/nina.plugin.polaralignment)
- QHY PoleMaster: 11 x 8 degree field, about 30 arcsec resolution, USB-powered, fixed with three M3 screws; EUR 319.00 — [Teleskop-Express](https://www.teleskop-express.de/en/mounts-tripods-rings-rails-power-supply-14/mount-accessories-other-83/alccd-qhy-polemaster-elektronic-polar-finder-8679); EUR 310.00 — [Skypoint](https://www.skypoint.it/en/qhyccd-polemaster-polar-alignement-camera.html); EUR 326.00, adapter not included — [Pierro-Astro](https://www.pierro-astro.com/materiel-astronomique/montures/accessoires-montures/polemaster-sans-adaptateur_detail). Mount-specific adapters cost about EUR 39-60 (versions exist for EQ6/CGEM/EQ5, Star Adventurer, AZ-GTi, ZWO AM5) — [Teleskop-Express adapter](https://www.teleskop-express.de/en/mounts-tripods-rings-rails-power-supply-14/mount-accessories-other-83/alccd-polemaster-adapter-for-cgem-eq-5-8756)
- iOptron iPolar electronic polar finder (SkyGuider Pro version, with USB cable): EUR 339.00, 2 in stock — [Teleskop-Express](https://www.teleskop-express.de/en/mounts-tripods-rings-rails-power-supply-14/mount-accessories-other-83)
- Unihedron SQM-L (with lens, about 20 degree FWHM cone, hand-held, own display, no USB): EUR 199.00 (RRP 249), in stock; 105 g; 95 x 60 x 40 mm; one 9 V battery; reading within 8 s in mag/arcsec2 — [Teleskop-Express](https://www.teleskop-express.de/en/telescope-accessories-5/other-telescope-accessories-63/sky-quality-meter-measuring-the-brightness-of-the-night-sky-973); EUR 197.00 in stock — [Astronome.fr](https://www.astronome.fr/accessoires/806-sky-quality-meter-unihedron-l.html); EUR 185.00 — [Skypoint](https://www.skypoint.it/it/unihedron-sqm-l-sky-quality-meter-l.html); about EUR 190-200 in Spain — [Telescopiomania](https://www.telescopiomania.com/medidores-calidad-cielo/3799-medidor-de-calidad-de-cielo-unihedron-sqm-l.html). Astroshop lists the weight as 0.14 kg and size 9.2 x 6.7 x 2.8 cm (conflicts slightly with Teleskop-Express) — [Astroshop.eu](https://www.astroshop.eu/photometer/unihedron-photometer-sky-quality-meter-with-lens-version-l-/p,20964)
- SQM variants: SQM-LU adds USB; SQM-LE adds Ethernet but has no display — [Teleskop-Express](https://www.teleskop-express.de/en/telescope-accessories-5/other-telescope-accessories-63/sky-quality-meter-with-lens-and-ethernet-connection-3792)
- EAGLE6 integrates GPS (position/time to software) and two sky-brightness sensors — [PrimaLuceLab](https://www.primalucelab.com/eagle/eagle6-computer-for-telescopes-and-astrophotography.html)
- Clear Outside is First Light Optics' "International Weather Forecasts For Astronomers", searchable by town or latitude/longitude, with iOS/Android apps — [Clear Outside](https://clearoutside.com/page/about/)
- Astrospheric's forecast stack is built on RDPS, GDPS, GFS, ICON and NBM models with an "available at location" flag per model; the site does not state European coverage, and all products appear to depend on live server data — [Astrospheric](https://www.astrospheric.com/)

### Inferences

**Picks**
- TOP PICK, polar alignment: NINA Three Point Polar Alignment plugin with the main imaging camera (EUR 0, 0 kg, works when Polaris is hidden by the truck, awning or a ridge). Runner-up: QHY PoleMaster (EUR 310-326 plus adapter), mainly useful on the star tracker when imaging with the Sony and no computer; with a tracker used stand-alone, its optical polar scope remains the zero-power fallback.
- TOP PICK, sky-quality meter: Unihedron SQM-L (EUR 185-199, 105-140 g), kept in the cab door pocket. Runner-up: SQM-LU (USB, loggable from the mini-PC).
- GPS: NINA needs latitude/longitude/time; a USB GPS receiver on the mini-PC or simply syncing from the phone before leaving coverage both work. Low priority.
- Planning apps: Astrospheric's model list (RDPS, NBM) is North-America-centred, so for Iberia rely on Clear Outside and Meteoblue's astronomy-seeing product plus a light-pollution map; since dark sites often lack mobile data, take screenshots/PDFs of the forecast and download offline maps before leaving coverage.

### Gaps
- Meteoblue Seeing, light-pollution-map apps, offline capability of each app, and Astrospheric's exact geographic limits were not verified from their own documentation (search budget exhausted). The statement that Astrospheric does not cover Europe is my inference from its model list.
- TPPA's detailed requirements (GoTo mount able to slew in RA, plate solver installed, focal-length limits, accuracy) were not sourced beyond the one-line description.
- USB GPS dongles and digital inclinometers: no sourced models or prices. PoleMaster weight and iPolar versions for other mounts not retrieved.

---

## 8. Transport and storage in a truck on rough tracks

### Takeaway
Dust- and water-tight hard cases (IP67, pressure-relief valve) with cut foam are the right answer for Alentejo dust and corrugated tracks, but they are the heaviest part of this category (about 8 kg per large case), so use one large lightweight case for mount head + electronics and padded bags inside the sealed canopy/drawers for the rest.

### Cited Findings
- Peli 1615 Air (wheeled): interior 75.2 x 39.4 x 23.8 cm; exterior 82.8 x 46.7 x 28 cm; 6.38 kg empty, 7.98 kg with foam; IP67 (watertight, dustproof, crushproof); rated -18 to 60 °C; 2 wheels — [Peli](http://www.peli.com/eu/en/product/cases/air/1615/)
- Padded soft bags (UK prices): Oklop bag for Star Adventurer Pro/GTi (uses the original polystyrene) GBP 39; Oklop bags for iOptron CEM40/GEM45 and Celestron AVX/CGX GBP 45; Oklop 40 l padded backpack GBP 89; Oklop padded bag for 125/975 refractors GBP 59; Oklop bag for 150/750 Newtonians GBP 82 — [First Light Optics](https://www.firstlightoptics.com/telescope-bags-cases-storage.html)
- Desiccant sachets, 10 for GBP 4.50 — [First Light Optics](https://www.firstlightoptics.com/dew-prevention.html)
- Geoptik (Italy) makes dedicated astro transport gear and is stocked by Teleskop-Express (e.g., the Nadira chair) — [Teleskop-Express](https://www.teleskop-express.de/shop/product_info.php/info/p8439_Geoptik-Nadira-Astrostuhl---nur-4-9kg-leicht---hoehenverstellbar.html)

### Inferences

**Picks**
- TOP PICK, hard case: Peli Air series (1615 Air for an EQ6-class mount head plus hand controller, powerbox, cables; about 8 kg with foam). The Air line is the weight-conscious choice within IP67 cases. Runner-up: Nanuk / HPRC / B&W equivalents (not researched; no sourced specs).
- TOP PICK, soft bags: Oklop padded bags (mount, refractor, tracker), carried inside the dust-sealed canopy drawers. They weigh a fraction of a hard case and are adequate when the canopy itself is sealed.
- Loading (reasoning, unsourced): counterweights (typically 5 kg each) and the mount head are dense; carry them low, on the bed floor, hard against the cab bulkhead (ahead of the rear axle on a 5.5 ft bed), strapped or in a drawer so they cannot become projectiles; never in the rooftop tent or high in the canopy. Optics and cameras ride in foam, oriented so the heaviest end is down, ideally on the rear seat or in a drawer on a closed-cell foam layer, away from the tailgate where vertical accelerations on corrugations are highest.
- Dust: pack at the site with lids closed between items; Alentejo dust is abrasive on focuser racks and worm gears, so fit covers/caps before the truck moves and brush cases off before opening.
- Humidity: rechargeable silica-gel canisters (dry them on the dash in the sun or by the diesel/electric heater) in every optics case; open cases after dewy nights (section 4).
- Quick deploy: order in the truck = order of assembly (tarp and pads, tripod, mount, counterweights, scope, electronics), with the tripod and tarp reachable first from the tailgate.

### Gaps
- EUR prices for Peli Air cases, and all specs/prices for Nanuk, HPRC, B&W, Zarges and Geoptik bags, were not retrieved. Case sizes must be matched to the owner's actual mount and telescope, which are not specified.
- No sourced data on vibration isolation in drawers, on rechargeable desiccant products, or on counterweight bags.

---

## 9. Operator comfort and field furniture

### Takeaway
The single astro-specific comfort item worth its weight is a light adjustable wooden observing chair (Geoptik Nadira, 4.9 kg); the remote-desktop workflow from section 2 does more for comfort than any furniture because the operator can sit in the cab or tent.

### Cited Findings
- Geoptik Nadira observing chair: all wood, 4.9 kg, seat height adjustable 23-78 cm, carries up to 130 kg, EUR 179 incl. VAT — [Teleskop-Express](https://www.teleskop-express.de/shop/product_info.php/info/p8439_Geoptik-Nadira-Astrostuhl---nur-4-9kg-leicht---hoehenverstellbar.html)
- Berlebach Charon observing chair: weatherproof varnished wood, 5.8 kg, seat height 10-93 cm in 12 steps, load 120 kg, transport size 101 x 35 cm, EUR 259.00 (1 in stock) — [Teleskop-Express](https://www.teleskop-express.de/en/telescope-accessories-5/other-telescope-accessories-63/berlebach-astro-chair-charon-light-and-transportable-2930); Berlebach's own site shows EUR 221 (German page) and EUR 239 (English page) for the Charon II — [Berlebach](https://www.berlebach.de/?bereich=details&id=344&sprache=english). Prices conflict between the maker and the retailer.
- Berlebach also makes the Nix II astro chair — [Teleskop-Express](https://www.teleskop-express.de/en/berlebach-stative-6/other-telescope-accessories-63/berlebach-astro-chair-charon-light-and-transportable-18150)
- R-Sky Observing Hood GBP 42 (a head hood for shielding stray light at the eyepiece/screen) — [First Light Optics](https://www.firstlightoptics.com/misc.html)

### Inferences

**Picks**
- TOP PICK, observing chair: Geoptik Nadira (4.9 kg, EUR 179, EU-made, 130 kg rating). Runner-up: Berlebach Charon (5.8 kg, wider 10-93 cm height range, EUR 221-259). If the rig is used only for imaging (no visual observing), the camp chairs already on the truck suffice and this item can be dropped to save about 5 kg.
- Field table and laptop shelter: use the camp table already carried for the kitchen; if the laptop must be outside, a dark fabric hood or a rigid box on its side keeps dew off the keyboard and hides screen glow (a plastic storage crate that otherwise carries the cables does both jobs at zero added weight).
- Warmth: USB-heated vest/insoles run from a small power bank, rechargeable hand warmers and an insulated flask are general outdoor items; none need astro-specific sourcing.

### Gaps
- Not researched (budget exhausted): purpose-made laptop tents/hoods (no EU product or price found; none in First Light Optics' accessory listing), lightweight field tables, heated clothing, hand warmers, flasks. No sourced models, prices or weights.
- Folded dimensions of the Nadira not retrieved.

---

## 10. Equipment protection during multi-night stays

### Takeaway
A TeleGizmos 365 Series cover lets the polar-aligned rig stay assembled through the day (waterproof, reflective, about 1.4 kg, EUR 310-430), which saves an hour of set-up and alignment per night on multi-night stays.

### Cited Findings
- TeleGizmos 365 Series construction: multi-layer, with an inner radiant-barrier layer (same material as the maker's Solar Cover), a second liner for water protection, and an outer acrylic-coated woven polyester; described as waterproof, highly reflective and preventing heat build-up in sunlight; outer fabric passed a 40 PSI concentrated spray test; under 1 % shrink/stretch; tested for a year outdoors — [Teleskop-Express](https://www.teleskop-express.de/en/telegizmo-91/dust-protection-for-telescopes-accessories-249/telegizmos-365-series-protective-cover-for-102-mm-127-mm-refractors-on-mount-19070)
- EU prices: 365 cover for 102-127 mm refractors on mount (T3R5) EUR 310.00, not in stock (pre-order) — [Teleskop-Express](https://www.teleskop-express.de/en/telegizmo-91/dust-protection-for-telescopes-accessories-249/telegizmos-365-series-protective-cover-for-102-mm-127-mm-refractors-on-mount-19070); 365 cover for 8 inch Newtonian on equatorial mount (T3N8) EUR 337.00, about 1.4 kg — [Teleskop-Express](https://teleskop-express.de/shop/product_info.php/language/en/info/p9712_Telegizmos-365-Cover-for-8--Newtonians-on-equatorial-mount.html); 10 inch Newtonian on EQ mount EUR 362 — [Teleskop-Express](https://www.teleskop-express.de/en/telescope-accessories-5/dust-protection-for-telescopes-accessories-249/telegizmos-365-cover-for-10-newtonians-on-equatorial-mount-15349); 12-14 inch SCT on equatorial mount EUR 429 — [Teleskop-Express](https://www.teleskop-express.de/shop/product_info.php/info/p15350_Telegizmos-365-series-protective-cover-for-12----14--SCTs-on-equatorial-mount.html); 365 tripod cover EUR 349 — [Teleskop-Express](https://www.teleskop-express.de/en/telegizmo-91/dust-protection-for-telescopes-accessories-249/telegizmos-series-365-tripod-cover-18877); 127-152 mm refractor version also listed — [Teleskop-Express](https://www.teleskop-express.de/en/telegizmo-91/dust-protection-for-telescopes-accessories-249/telegizmos-365-series-protective-cover-for-5-6-refractors-7307)
- UK: 365 covers for fork-mounted SCTs GBP 98-129; standard (non-365) TeleGizmos covers for refractors and SCTs on EQ mounts GBP 59-86 — [First Light Optics](https://www.firstlightoptics.com/telegizmos-telescope-covers.html)
- Astroshop.eu lists 365 covers for GEM-mounted refractors and SCTs, some with lead times of 3-5 weeks to 3-6 months — [Astroshop.eu](https://www.astroshop.eu/telescope-accessories/15/m,Telegizmos/a,Zubehoer.Allgemein.Serie=365)

### Inferences

**Picks**
- TOP PICK, multi-night cover: TeleGizmos 365 Series sized for the owner's telescope on its equatorial mount (EUR 310-430, about 1.4 kg). Order early: stock is thin in the EU. Runner-up: standard TeleGizmos (non-365) cover (GBP 59-86) for overnight dew/dust only, or a Geoptik cover (not researched).
- Daytime heat in Alentejo: the reflective cover limits heating, but remove cameras with cooled sensors and the mini-PC/batteries to the shade of the canopy if the forecast exceeds the high 30s; park the scope horizontal, objective capped.
- Rain contingency: the cover is the first line; a contractor-grade bin bag and a bungee in the tarp kit are the 60-second fallback; cables to the truck should have a drip loop and connectors off the ground.
- Security (reasoning): the portable items of value (cameras, lenses, mini-PC) go back in the locked canopy when the camp is unattended; a cable lock through the tripod and mount to the truck's recovery point deters casual theft only.

### Gaps
- Exact 365 model depends on the owner's telescope, which is not specified. Weight is only published for the T3N8 (about 1.4 kg).
- Geoptik covers, security hardware and trackers were not researched.

---

## 11. Overnight energy budget (two set-ups, 8-10 h winter night) and total category weight

### Takeaway
Budget about 80-160 Wh per night for the star-tracker + Sony rig (comfortably inside a 245 Wh River 3) and about 450-650 Wh for the full GoTo deep-sky rig run from a mini-PC, rising to about 800-1,000 Wh if a laptop is powered all night instead; the category adds roughly 37-40 kg to the truck, of which hard cases and the chair are the bulk.

### Cited Findings
- Inputs with sources: EQ6-class mount about 11 W tracking / 22 W slewing — [IceInSpace](https://www.iceinspace.com.au/forum/showthread.php?p=1028874); cooled camera 4.7 W electronics + cooler supply sized at 12 V/3 A — [ZWO manual](https://manualshive.com/en/manual/zwo/asi2600/942950?page=9); dew straps 2 W (64 mm), 6 W (95 mm), 8 W (127 mm), 12 W (191 mm) — [Teleskop-Express DH40](https://www.teleskop-express.de/en/telescope-accessories-5/dewcaps-and-heater-90/dh40-flexible-heater-against-dew-l-40-cm-d-127-mm-15-7899) and DH20/DH30/DH60 pages cited in section 3; mini-PC 6-11 W — [FaceOfIT](https://www.faceofit.com/mele-quieter-4c-vs-3q-3c-review/); laptop 30-60 W — [Bluetti](https://www.bluettipower.com/blogs/knowledge/how-many-watts-does-a-laptop-use); Orion-Tr efficiency 87 % — [Victron datasheet](https://www.victronenergy.com/upload/documents/Datasheet-Orion-Tr-DC-DC-converters-isolated-100-250-400W-EN.pdf); user cross-check about 44 W whole-rig average — [AstroBin forum](https://astrobin.com/forum/c/astrophotography/equipment/portable-power-station)
- Battery capacities for comparison: River 3 245 Wh — [StorageReview](https://storagereview.com/review/ecoflow-river-3-review); PowerTank Lithium Pro 158.74 Wh — [Teleskop-Express](https://www.teleskop-express.de/en/mounts-tripods-rings-rails-power-supply-14/power-supply-81/celestron-powertank-lithium-pro-lifepo4-12-v-10-a-only-2-kg-10877)
- Weights with sources: UPBv3 0.40 kg — [Pegasus Astro](https://pegasusastro.com/products/ultimate-powerbox-v3/); Orion-Tr 12/12-18 1.3 kg — [Victron datasheet](https://www.victronenergy.com/upload/documents/Datasheet-Orion-Tr-DC-DC-converters-isolated-100-250-400W-EN.pdf); River 3 7.8 lb (3.54 kg) — [StorageReview](https://storagereview.com/review/ecoflow-river-3-review); Mele Quieter 4C 0.203 kg — [CNX Software](https://www.cnx-software.com/2023/12/05/mele-quieter4c-ultrathin-fanless-intel-n100-mini-pc-supports-up-to-three-displays/); Nitecore NU25 0.05 kg — [Nitecore](https://www.nitecore.com/product/nu25); SQM-L 0.105 kg — [Teleskop-Express](https://www.teleskop-express.de/en/telescope-accessories-5/other-telescope-accessories-63/sky-quality-meter-measuring-the-brightness-of-the-night-sky-973); Peli 1615 Air 7.98 kg with foam — [Peli](http://www.peli.com/eu/en/product/cases/air/1615/); Geoptik Nadira 4.9 kg — [Teleskop-Express](https://www.teleskop-express.de/shop/product_info.php/info/p8439_Geoptik-Nadira-Astrostuhl---nur-4-9kg-leicht---hoehenverstellbar.html); TeleGizmos 365 about 1.4 kg — [Teleskop-Express](https://teleskop-express.de/shop/product_info.php/language/en/info/p9712_Telegizmos-365-Cover-for-8--Newtonians-on-equatorial-mount.html)

### Inferences

**Energy budget A: star tracker + Sony mirrorless (no computer), 10 h**

| Load | Average W | Basis | Wh in 10 h |
|---|---|---|---|
| Sony body via USB-C dummy battery, continuous long exposures | 3-4 | ASSUMPTION (no sourced figure) | 30-40 |
| Star tracker | 1-2.5 | ASSUMPTION (no sourced figure) | 10-25 |
| Lens dew strap (USB or 12 V, 2-6 W strap, 50-100 % duty) | 3-6 | TS DH20/DH30 ratings | 30-60 |
| Phone/intervalometer top-up | 0.5-1 | ASSUMPTION | 5-10 |
| Subtotal at the loads | 7.5-13.5 | | 75-135 |
| With about 85 % conversion efficiency in the pack (assumption) | | | about 90-160 |

- 8 h night: about 70-130 Wh. A River 3 (245 Wh) covers one night with margin and nearly two mild nights; a PowerTank Lithium Pro (158.7 Wh) covers one night only if the heater is on a controller. From the house battery this is about 7-13 Ah at 12.8 V, i.e., negligible.

**Energy budget B: GoTo equatorial mount + telescope + cooled camera + guiding, 10 h winter night**

| Load | Average W | Basis | Wh in 10 h |
|---|---|---|---|
| Mount (tracking, occasional slews/dithers/meridian flip) | 11-13 | measured EQ6 Pro 11 W track / 22 W slew | 110-130 |
| Cooled camera electronics | 4.7 | ZWO spec (max) | 47 |
| Camera cooler, winter (small delta-T) | 8-15 | ASSUMPTION within the 36 W supply ceiling | 80-150 |
| Guide camera + focuser + USB hub/powerbox overhead | 3-5 | ASSUMPTION | 30-50 |
| Dew: main scope strap (8-12 W) + guide-scope strap (2-6 W), 60-100 % duty on a humid/frosty night | 8-16 | TS strap ratings | 80-160 |
| Computer option 1: N100 mini-PC at the mount | 6-11 | measured (reviews) | 60-110 |
| Subtotal with mini-PC | 41-65 | | 410-650 |
| Computer option 2: laptop powered all night instead of mini-PC | 30-45 | lower half of sourced 30-60 W range (dimmed screen, ASSUMPTION) | 300-450 |
| Subtotal with laptop | 65-99 | | 650-990 |

- Add 13 % if fed through the Orion-Tr (87 % efficient): mini-PC case about 470-750 Wh; laptop case about 750-1,140 Wh drawn from the house battery.
- 8 h night: multiply by 0.8 (mini-PC case about 330-520 Wh at the loads).
- In amp-hours at 12.8 V: mini-PC case about 32-51 Ah (37-59 Ah via Orion-Tr); laptop case about 51-77 Ah (59-89 Ah via Orion-Tr).
- Cross-check: the sourced user figure of about 44 W average for a typical rig sits at the bottom of the mini-PC range, which is consistent (that rig likely had lighter dew heating).
- Peak current for sizing: slew 22 W + cooler pull-down 36 W + heaters at 100 % about 20 W + camera/aux 10 W + mini-PC boot 18 W is about 105 W (about 8.5 A); with a laptop charging at 65 W on top, about 170 W (about 14 A). A 20 A-capable feed with a 25-30 A fuse covers it.
- Summer note: cooler load rises to 20-30 W on hot nights but nights are only 6-7 h and dew heating is minimal inland, so summer totals are lower than winter.
- These budgets mix sourced ratings with labelled assumptions; the UPBv3's logging should be used to replace them with measured Wh after the first two nights.

**Total weight of this category (top picks)**

| Item | kg | Status |
|---|---|---|
| Pegasus UPBv3 | 0.40 | sourced |
| Victron Orion-Tr 12/12-18 isolated | 1.30 | sourced |
| 6 m of 2 x 6 mm2 lead with connectors, fuse holder, short DC/GX12/RCA leads | about 1.7 | ESTIMATE |
| EcoFlow River 3 (tracker rig / remote spot) | 3.54 | sourced |
| Mele Quieter 4C mini-PC + PD lead | 0.25 | sourced (0.203) + estimate |
| Travel router, USB cables | about 0.3 | ESTIMATE |
| Sony dummy battery, USB lens heater, 3 RCA dew straps, flexible dew shield | about 0.8 | ESTIMATE |
| Red headlamps x2, red torch, red tape/film | about 0.3 | partly sourced (NU25 0.05) |
| Celestron VSP pads + 3 ground plates + level | about 2.0 | ESTIMATE |
| Ground tarp + windbreak | about 2.5 | ESTIMATE |
| Unihedron SQM-L | 0.11 | sourced |
| Peli 1615 Air with foam (mount head + electronics) | 7.98 | sourced |
| Second hard case or padded bags for telescope, counterweights, tripod | about 6-8 | ESTIMATE |
| Desiccant canisters | about 0.5 | ESTIMATE |
| Geoptik Nadira observing chair | 4.9 | sourced |
| Laptop hood/crate, small table share | about 2-3 | ESTIMATE |
| TeleGizmos 365 cover | about 1.4 | sourced (T3N8) |
| TOTAL | about 37-40 kg | 19.9 kg sourced + about 17-20 kg estimated |

- Weight-saving options if payload is tight: drop the observing chair (-4.9 kg) for imaging-only trips; replace the second hard case with Oklop padded bags (-4 to -5 kg); omit the River 3 when only the deep-sky rig is carried and the truck is always beside the mount (-3.5 kg); choose the Orion-Tr 12/12-9 (0.42 kg, 9 A) if measured peak draw stays under about 8 A, or omit the converter and feed direct (-1.3 kg). A minimum kit is therefore about 22-25 kg.
- The already-owned imaging equipment (mount, counterweights, tripod, telescope, cameras, laptop) is not included in this total and is likely to weigh more than the support gear; the payload planner must add it separately.

### Gaps
- No measured overnight Wh log for a comparable rig (EQ6-R + cooled camera + heaters) was found; Cloudy Nights, Stargazers Lounge and IceInSpace threads were blocked or unsearchable.
- Star-tracker and Sony-body consumption are assumptions (see section 3 gaps); the owner's exact mount, camera and telescope aperture are unknown, and the budget should be re-run once they are specified.
- Roughly half of the category weight is estimated, not sourced (cables, plates, tarp, second case, table/hood, desiccant, VSP pads).
- No total cost was compiled because several top picks lack verified EUR prices (Orion-Tr, River 3, Peli Air, Mele, headlamps, dummy battery).
