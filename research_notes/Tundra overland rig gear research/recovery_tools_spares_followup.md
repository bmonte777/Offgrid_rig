# Recovery, tools and spares - follow-up pass (gap closing) - Toyota Tundra (2022+) i-FORCE MAX overland rig

Researcher notes, compiled 8 December 2026. Follow-up to `recovery_tools_spares.md` (not modified). Vehicle: 3rd-gen Tundra TRD Pro hybrid, CrewMax 5.5 ft bed, ~3.4-3.7 t loaded, payload < 680 kg, based in Portugal.

**Read this first (research limits).** 15 web searches ran (limit 22); three more were refused because the shared session allowance ran out, and page fetching stopped at the same moment. The work went down the priority list, so questions 1-4 and 7 are well covered, 5 and 6 partly, and 8 (shovel and bush tools) is the weakest. Still blocked on every attempt: warn.com, sdhqoffroad.com, tuningsupply.com (second visit), horntools.com, gluetread.com, dmoscollective.com, knipex.com, conrad.at, geizhals, Toyota's online owner's manual (assets.sia.toyota.com). Items marked **[unverified]** are background knowledge, not sourced this session. "Search snippet" means the fact came from a search-result summary of the linked page and the page itself was not opened. All EUR conversions and cable/weight arithmetic are the researcher's own and are labelled.

---

## 1. Winch on the hybrid: mounts confirmed for the i-FORCE MAX, winch power wiring, official Warn weight

### Takeaway
The proven way to power a 12,000 lb winch on the hybrid is a fused 1/0 AWG (53 mm2) cable pair from the 12 V battery under the rear seat to the engine bay; SDHQ sells this as a complete kit (SDHQ-53-3041-XK70, about USD 1,000, 500 A fuse, roughly 3.2 m per leg) and owners report it trouble-free, while tapping the under-bonnet fuse box or jump post is rejected by owners as under-rated. Warn's own 2025 catalogue gives the ZEON XD 12-S as 70 lb (32 kg), not the 84 lb (38 kg) retailer figure used in the first pass, which is most likely a boxed shipping weight.

### Cited Findings

**Official Warn weight and data**
- Warn Full Line Catalog 2025 lists the ZEON XD 12-S (110012) as "Weight: 70 lbs. (32 kg)", rope 3/8" x 80' (9.52 mm x 24.38 m) Spydura Pro synthetic, gear ratio 176:1, Albright contactor, corded remote with 12 ft (3.7 m) lead plus HUB wireless receiver; the ZEON XD 10-S (110010) is also listed at 70 lb (32 kg) with 3/8" x 100' rope and 141:1 gearing — [Warn Full Line Catalog 2025, p.16-17](https://literature.warn.com/view/234082662/16-17/)
- Mounting bolt pattern for the ZEON XD family is 10.0" x 4.5" (254.0 x 114.3 mm), the standard pattern — [Warn Full Line Catalog 2025, p.16-17](https://literature.warn.com/view/234082662/16-17/)
- Retailers list 84 lb (Overtons, Tractor Supply) and 85 lb "including the box" (KT Performance, OK4WD) for the same part (search snippet) — [Overtons](https://www.overtons.com/warn-110012-zeon-xd-12-s-winch-158563.html); [KT Performance](https://ktperformance.net/i-23937481-warn-zeon-xd-12-s-110012.html); [OK4WD](https://ok4wd.com/warn-zeon-xd-12-s-with-80-of-3-8-spydura-pro-synthetic-rope-110012/)
- Warn's brochure recommends a battery of 650 CCA minimum; drum 3.15" diameter x 9.0" long (search snippet) — [Warn ZEON XD brochure](https://literature.warn.com/view/933728205/9)
- The German Warn importer Taubenreuther lists the related ZEON XC 12 (1-110312, sold without rope) at EUR 2,332.85 incl. VAT, in stock (1-3 days), weight 29.48 kg in the spec table (32.9 kg in the page header), 558.8 x 170.1 x 198.1 mm, hole pattern 254 x 114.3 mm, supplied battery cable 1.83 m, minimum battery 650 CCA; ZEON XC 10 is EUR 2,196.49 and ZEON XC 14 (6,350 kg) EUR 2,514.61 — [Taubenreuther ZEON XC 12](https://www.taubenreuther.de/en/winch-warn-zeon-xc-12-12v-5.443kg-no-rope/1-110312); [Taubenreuther listing](https://www.taubenreuther.de/en/search?sSearch=110012)

**Maker's hybrid power kit (primary source: SDHQ packing list and install instructions, revision 26 Feb 2024)**
- Product: SDHQ-53-3041-XK70, "2022+ Tundra Hybrid Complete Under-Hood Power Solution Kit"; contents include an under-hood power mount, billet battery terminals, a 500 A Z-case fuse kit, copper battery posts and a 1/0 cable kit — [SDHQ install instructions PDF](https://cdn.shopify.com/s/files/1/2493/2184/files/53-3041-XK70_-_INSTALL_INSTRUCTIONS_1.pdf)
- Cable kit: one 126" (3.20 m) red 1/0 cable, one 124" (3.15 m) black 1/0 cable, one 23" (0.58 m) red 1/0 and one 26.5" (0.67 m) black 1/0, all with 5/16" lugs — [SDHQ install instructions PDF](https://cdn.shopify.com/s/files/1/2493/2184/files/53-3041-XK70_-_INSTALL_INSTRUCTIONS_1.pdf)
- The instructions confirm the battery location: "Remove the plastic panel under the rear seats to reveal the vehicle's battery"; the cables run along the driver-side cab edge over the factory harness — [SDHQ install instructions PDF](https://cdn.shopify.com/s/files/1/2493/2184/files/53-3041-XK70_-_INSTALL_INSTRUCTIONS_1.pdf)
- Route: a 1-1/4" hole is cut in the floor pan and a 1-1/8" hole in the core support; sealed copper-core bulkhead bushings and PG21 cable glands carry positive and negative through; the power mount bolts to three studs at the ABS module on the driver side of the engine bay; the 500 A fuse sits on the positive terminal at the battery — [SDHQ install instructions PDF](https://cdn.shopify.com/s/files/1/2493/2184/files/53-3041-XK70_-_INSTALL_INSTRUCTIONS_1.pdf)
- Stated install time 2-3 hours plus additional wiring; front-left fender liner and flare, sill plates, kick panel and lower B-pillar trim come off; the power mount has positions for Switch-Pros RCR-12 / 9100 and Garmin PowerSwitch units — [SDHQ install instructions PDF](https://cdn.shopify.com/s/files/1/2493/2184/files/53-3041-XK70_-_INSTALL_INSTRUCTIONS_1.pdf)
- SDHQ's hidden winch mount page tells hybrid owners either to run their own power wires to the rear battery or to buy the power solution kit with 8.5 ft extended winch wires; SDHQ's ordinary billet battery terminal kit is not suited to hybrids (search snippets) — [SDHQ hidden winch mount](https://sdhqoffroad.com/products/22-current-toyota-tundra-sdhq-built-hidden-winch-mount); [SDHQ hybrid power kit](https://sdhqoffroad.com/products/2022-2023-tundra-hybrid-sdhq-built-under-hood-power-solution-kit); [SDHQ billet terminal kit](https://sdhqoffroad.com/products/22-current-toyota-tundra-sdhq-built-billet-battery-terminal-kit)

**What hybrid owners actually did (tundras.com and sister-platform forums)**
- DexterL, who says he was "the first person to put a winch on a hybrid", ran 1/0 wire from the winch to the battery with "zero issues"; his winch is a Smittybilt Gen2 X2O 12k synthetic; he called the job "a major pain" that "requires very long cables to reach the back battery bay" — [tundras.com hybrid mod reference p.4](https://www.tundras.com/threads/2022-hybrid-mod-install-reference.114721/page-4); [p.2](https://www.tundras.com/threads/2022-hybrid-mod-install-reference.114721/page-2); [p.1](https://www.tundras.com/threads/2022-hybrid-mod-install-reference.114721/)
- Asked about using the under-bonnet jump post for a winch, DexterL replied "Personally I wouldn't risk it"; he wired everything "directly to the battery in the back or fused in" — [tundras.com hybrid mod reference p.2](https://www.tundras.com/threads/2022-hybrid-mod-install-reference.114721/page-2)
- pnw.tundra lists the three options (fuse-box terminal, heavy cable to the cab battery, SDHQ kit) and warns the fuse-box tap is "only rated at 150 amps" (centre terminal 350 A) while a Warn can pull about 420 A; he reports Warn support does not recommend a power run longer than 78" nor 1 or 0 gauge wire (second-hand report, not a Warn document) — [tundras.com hybrid mod reference p.4](https://www.tundras.com/threads/2022-hybrid-mod-install-reference.114721/page-4)
- One owner's battery cables to the rear battery were "about 17 feet" (5.2 m) (search snippet from the same thread family) — [tundras.com hybrid mod reference p.2](https://www.tundras.com/threads/2022-hybrid-mod-install-reference.114721/page-2)
- Bumper fitment from owners: "the c4 bumper works with the hybrid no problems, as does the CBI" (DexterL); another hybrid-thread member runs a Warn 12K winch in a CBI Covert bumper; a 2025 hybrid 1794 owner runs an RCI bumper with a 12k winch — [tundras.com hybrid mod reference p.4](https://www.tundras.com/threads/2022-hybrid-mod-install-reference.114721/page-4); [tundras.com winch wiring 25 hybrid](https://www.tundras.com/threads/winch-wiring-25-hybrid.159817/)
- In that 2025 thread the owner concludes running wires to the battery under the driver-side rear seat "is the correct way to do it" and that the fuse-box lug option "is not safe apparently" — [tundras.com winch wiring 25 hybrid](https://www.tundras.com/threads/winch-wiring-25-hybrid.159817/)
- SDHQ kit in service: EugeneTRD (Sep 2025) "I haven't had any problems with it what so ever", including the wheel-well pass-throughs in a wet climate; ReCKzX "no issues" after about 15,000 miles; AF555 found the install hard (fender-liner clips broke) and the terminal boots would not stay on; price described as "hefty $1k" — [tundras.com SDHQ hybrid power kit thread](https://www.tundras.com/threads/sdhq-hybrid-under-hood-power-solutions-kit.136995/)
- Cable entry points used by owners: a blank grommet on the driver-side firewall behind the brake pedal; one owner drilled the floor near the rear-seat battery and fitted waterproof glands. The same owner had a copper-clad-aluminium ground cable go brittle and open, and rebuilt with oxygen-free copper — [tundras.com firewall breach thread](https://www.tundras.com/threads/firewall-breach-hybrid-and-12v-points.156607/)
- Same i-FORCE MAX hybrid layout on the 2024+ Tacoma: one owner wired a 12k winch straight to the rear battery with "20' of 2 awg cable with a solenoid interrupt"; another used the SDHQ relocation kit with a 10k winch and reported it "worked flawlessly!" pulling a work truck, with no ill effect on the 12 V battery — [tacoma4g.com hybrid and a winch](https://www.tacoma4g.com/forum/threads/hybrid-and-a-winch.19233/latest)
- On the same platform, owners judge the under-bonnet jump-start terminal wiring too light for winch current, and note "2 gauge wires are typically used for winching" — [TacomaWorld](https://www.tacomaworld.com/posts/30221056)

**Hidden mounts**
- Rough Country hidden mount 72003: "Due to the relocation of the battery on hybrid models, power cable extension kit will be necessary"; designed for Rough Country's own 12,000 lb / 9,500 lb winch and "Not guaranteed to work with other winch manufacturers"; weight 92 lb (41.7 kg); USD 599.95 — [Krietz Customs listing](https://krietzcustoms.com/shop/product/hidden-winch-mount-all-models-toyota-tundra-2wd-4wd-2022-2025/)
- Rough Country's PRO12000S plate version is listed as fitting 2022-2024 Tundra "Excluding Hybrid models" (search snippet) — [Extreme Terrain](https://extremeterrain.com/rough-country-tundra-hidden-winch-mounting-plate-pro12000s-winch-72004.html)
- Superwinch hidden mount is listed "Fits Hybrid & Non-Hybrid Tundra's", winch not included (search snippet) — [Extreme Terrain](https://www.extremeterrain.com/superwinch-tundra-hidden-winch-mount-black-2404095.html)

**12 V system care on the hybrid (Toyota bulletin)**
- Toyota T-SB-0033-22 Rev1 (applies to the 2023 Tundra HV): auxiliary battery should be at 12.6 V or more; for storage of 30 days or more disconnect the auxiliary battery negative terminal; otherwise every 2 months keep the hybrid system ON for 30 minutes in "P" to charge both the HV and the auxiliary battery; the shift lever cannot leave "P" with the auxiliary battery disconnected — [NHTSA copy of T-SB-0033-22](https://static.nhtsa.gov/odi/tsbs/2022/MC-10220238-9999.pdf)

### Inferences
- **Mount/bumper pick for a ZEON XD 12-S on the hybrid:** the only hidden mount with an explicit maker statement for hybrid + Warn ZEON 10/12-S remains SDHQ (first-pass finding); owner evidence adds C4 Fabrication, CBI (Covert) and RCI full/hybrid bumpers as proven on hybrids with 12k winches. Rough Country's mount is ruled out (own-brand winch only, 41.7 kg, hybrid exclusions). None of these has an EU dealer - plan on a US import.
- **ZEON XD versus older ZEON on the mount:** the XD keeps the standard 254 x 114.3 mm foot pattern, so the bolt-up is the same; what still needs checking with the mount maker is the XD's control-pack position.
- **Wiring recommendation:** SDHQ hybrid power kit (or a copy of it: two ~3.2 m runs of 1/0 AWG oxygen-free copper, 500 A fuse at the battery, sealed bulkhead pass-throughs at floor and core support), then the winch's own short leads onto the under-bonnet posts. This also gives the engine-bay 12 V take-off point the hybrid otherwise lacks. Do not feed the winch from the fuse-box lug or the jump post.
- **Voltage drop (researcher arithmetic, copper at 20 C):** 1/0 AWG is about 0.32 milliohm per metre. The SDHQ cable set totals about 7.6 m of conductor (both polarities), i.e. about 2.4 milliohm, which drops about 1.1 V at the winch's 466 A rated-load current; the winch's own leads add to that. A 20 ft 2 AWG run (about 0.51 milliohm per metre) drops about 1.5 V at the same current. 1/0 is therefore the right gauge for this length, and the reported Warn advice against long runs is about exactly this loss. In practice keep the truck in READY and avoid long stall-load pulls; double-line with a ring for hard recoveries.
- **Added weight (estimate):** 7.6 m of 1/0 cable is about 4 kg of copper plus insulation; with mount plate, terminals and fuse allow about 5.5-6.5 kg, in line with the 6 kg used in the first pass.
- **Front auxiliary battery:** no hybrid owner was found running a dedicated front winch battery; the one owner who asked got no answer. It would add 15-25 kg ahead of the front axle and still need a charge feed from the rear, so the cable solution is preferable **[judgement, no source]**.
- **Winch weight for the tally:** use 32 kg (Warn catalogue) for the winch with rope, not 38.1 kg; the essential-tier total in the first pass drops by about 6 kg. Cross-check: the importer lists the rope-less ZEON XC 12 at 29.5 kg.
- Taubenreuther stocking the ZEON XC 10/12/14 (the model the first pass saw named for Warn's hidden kits) gives an in-stock EU alternative at EUR 2,333 plus a synthetic rope kit, should the XD 12-S (EUR 2,717 at GPC, first pass) be unavailable.

### Gaps
- warn.com and sdhqoffroad.com product pages could not be opened (HTTP 429), so the SDHQ mount's winch list, price and the "8.5 ft extended winch wires" detail rest on search snippets and the first pass.
- No EUR price or EU stockist for the SDHQ power kit or any Tundra hidden mount; forum price about USD 1,000 for the kit.
- The "Warn does not recommend runs over 78 in or 1/0 wire" statement is second-hand; no Warn document on cable extension was retrieved.
- No owner report was found of a ZEON XD specifically (as opposed to "Warn 12K") inside an SDHQ hidden mount on a hybrid TRD Pro; intercooler/radar clearance remains unconfirmed by owners.
- Weight of the SDHQ kit not published in the instructions.

---

## 2. EU-priced recovery kit

### Takeaway
The whole soft-recovery kit can be bought in the EU: the MAXTRAX rope/shackle/ring/hitch system is stocked by 4x4 Sint Annaland (Netherlands) and ARB straps, damper and bags by the same shop, with a much cheaper German alternative for the kinetic rope (Bear Rope KINTO 24 mm x 8 m, 13 t, 3.5 kg, EUR 90, rated for vehicles up to 4 t). A complete premium kit weighs about 10-11 kg and costs roughly EUR 1,200-1,350.

### Cited Findings

**Kinetic ropes**
- MAXTRAX Kinetic Rope: 24 mm, MBS 12,000 kg (26,455 lb) for every length, nylon 66/polyester; weights 2 m 1.4 kg, 3 m 1.8 kg, 5 m 2.5 kg, 10 m 4.3 kg; price range EUR 100.00-208.00 across the lengths (per-length price not shown in the fetched text) — [4x4 Sint Annaland](https://www.4x4sintannaland.nl/shop/maxtrax-kinetic-rope/)
- BEAR ROPE KINTO kinetic rope 24 mm x 8 m: breaking strength 13 t, stretch 30-35%, 100% double-weave nylon (polyamide 6.6), -70 to +99 C, recommended for vehicles up to 4 t; EUR 90.00 incl. VAT (olive or coyote), 3.5 kg, in stock 1-3 working days; a 19 mm version (8.6 t, vehicles up to 2.5 t) is from EUR 69 — [Nakatanenga KINTO](https://www.nakatanenga.de/en/bear-rope-kinetic-recovery-rope-kerr-19mm-24mm-thick-8m-long-orange/KINTO-248M); [Nakatanenga recovery material](https://www.nakatanenga.de/en/accessories/recovery-gear/recovery-material/)
- Nakatanenga Black Mamba: about 10 m x 26 mm, breaking load about 12,500 kg, 25-30% stretch, about 5.1 kg, EUR 185.00, in stock; note it is braided polyester, not nylon — [Nakatanenga Black Mamba](https://www.nakatanenga.de/en/black-mamba-dynamic-kerr-recovery-rope-12.5t/BlackMamba-1026)
- Euro4x4parts (France, delivers to Portugal) unbranded kinetic ropes, "up to 30% stretch": 8 m 12 T EUR 87.55; 9 m 15 T EUR 101.95; 9 m 8 T EUR 70.49; 15 m 21 T EUR 226.59 — [Euro4x4parts straps and kinetic](https://www.euro4x4parts.com/en/parts/general-catalog/4x4-accessories-off-road/winches-recovery-gear-compressor/recovery-gear-strap-kinetic)
- ARB snatch straps (flat webbing, not rope) 9 m: 60 mm EUR 127.22, 83 mm EUR 165.88, 110 mm EUR 224.90 — [4x4 Sint Annaland ARB recovery](https://www.4x4sintannaland.nl/product-categorie/arb/arb-recovery/)

**Soft shackles**
- MAXTRAX Core Shackle: EUR 47.00, MBS 14,000 kg (30,864 lb), 550 mm long, 180 g per the description (0.5 kg in the shop's attribute table), in stock — [4x4 Sint Annaland](https://www.4x4sintannaland.nl/shop/maxtrax-core-shackle/)
- MAXTRAX Fuse Shackle: EUR 39.00, MBS 7,000 kg (15,432 lb), 550 mm, 120 g, in stock; "designed to be the weakest link, and the expected point of failure" of the system — [4x4 Sint Annaland](https://www.4x4sintannaland.nl/shop/maxtrax-fuse-shackle/)
- ARB Soft Connect Shackle 14.5 T: EUR 87.28 (NL); EUR 111.84 at an import marketplace — [4x4 Sint Annaland ARB recovery](https://www.4x4sintannaland.nl/product-categorie/arb/arb-recovery/); [TuningSupply](https://tuningsupply.com/products/arb-soft-connect-shackle-14-5t-soft-shackle-orange-14-5t)
- Nakatanenga soft shackle 10 mm: breaking strength 12,000 kg, 0.2 kg, EUR 19.00, in stock — [Nakatanenga](https://www.nakatanenga.de/en/nakatanenga-soft-shackle-10mm-breaking-strength-12.000kg/SHHMPE10MM-ORGM)
- Euro4x4parts UHMWPE soft shackles with sleeve: 9.5 T EUR 20.64; 16.5 T EUR 30.96; 26.5 T EUR 41.17 — [Euro4x4parts shackles](https://www.euro4x4parts.com/en/parts/general-catalog/4x4-accessories-off-road/winches-recovery-gear-compressor/recovery-gear-shackles)

**Bow shackles**
- Nakatanenga stainless shackle 22 mm: load 4,750 kg, breaking strength 28,500 kg, EUR 55.00; "HD shackle Orange Pin" omega, 18 mm bolt, rated 3.25 t, minimum break 16 t, EUR 9.99 — [Nakatanenga recovery material](https://www.nakatanenga.de/en/accessories/recovery-gear/recovery-material/)
- ARB Bow Shackle 19 mm 4.75 T rated, Type S: EUR 51.49 (import marketplace) — [TuningSupply](https://tuningsupply.com/products/arb-bow-shackle-19mm-4-75t-rated-type-s)
- Euro4x4parts shackle, 22 mm pin, 4.7 t: EUR 12.36 — [Euro4x4parts shackles](https://www.euro4x4parts.com/en/parts/general-catalog/4x4-accessories-off-road/winches-recovery-gear-compressor/recovery-gear-shackles)

**Tree trunk protector**
- ARB Tree Trunk Protector, 75 mm wide, 12,000 kg, in 3 m and 5 m: EUR 82.11-103.06 (weight not published) — [4x4 Sint Annaland](https://www.4x4sintannaland.nl/shop/arb-tree-trunk-protector-75mm-12-000-kg/)
- Euro4x4parts double-ply strap 3 m 12 T (loop/loop) EUR 29.83; Nakatanenga recovery strap 77 mm, 9 t, 2/8/15 m from EUR 22 — [Euro4x4parts](https://www.euro4x4parts.com/en/parts/general-catalog/4x4-accessories-off-road/winches-recovery-gear-compressor/recovery-gear-strap-kinetic); [Nakatanenga](https://www.nakatanenga.de/en/accessories/recovery-gear/recovery-material/)

**Snatch ring / pulley**
- MAXTRAX Winch Ring 120: EUR 200.00, WLL 12,500 kg, destructive break load 62,508 kg, 620 g, 120 mm, 6061 billet aluminium, for soft shackles and synthetic winch rope — [4x4 Sint Annaland](https://www.4x4sintannaland.nl/shop/maxtrax-winch-ring-120/)
- Nakatanenga NMP pulley for synthetic ropes: breaking load 18 t, 1.65 kg (2 kg in the product data), for 8-14 mm rope, hard-anodised aluminium, EUR 79.00, optionally with a 10 mm / 12 t soft shackle; not for steel cable — [Nakatanenga](https://www.nakatanenga.de/en/nakatanenga-pulley-for-plastic-ropes-with-and-without-soft-shackles/URKSM)
- ARB Ultra Light Snatch Block 9 T: EUR 178.80 — [4x4 Sint Annaland ARB recovery](https://www.4x4sintannaland.nl/product-categorie/arb/arb-recovery/)

**Winch extension, damper, bag, hitch point**
- MAXTRAX Static Rope: MBS 28,900 kg; 3 m 1.34 kg, 5 m 1.80 kg; EUR 130.00-200.00; MAXTRAX Static Rope Extension 10 m EUR 135.00 — [4x4 Sint Annaland static rope](https://www.4x4sintannaland.nl/shop/maxtrax-static-rope-3m/); [4x4 Sint Annaland MAXTRAX range](https://www.4x4sintannaland.nl/product-categorie/maxtrax-brand/)
- ARB Winch Extension Strap 20 m: EUR 152.52-241.38 — [4x4 Sint Annaland ARB recovery](https://www.4x4sintannaland.nl/product-categorie/arb/arb-recovery/)
- Dampers: ARB Recovery Damper EUR 71.05; MAXTRAX Rope Dampener EUR 72.60 — [4x4 Sint Annaland ARB recovery](https://www.4x4sintannaland.nl/product-categorie/arb/arb-recovery/); [4x4 Sint Annaland MAXTRAX range](https://www.4x4sintannaland.nl/product-categorie/maxtrax-brand/)
- Bags: ARB Recovery Bag Large EUR 91.08, Small EUR 74.56, Compact EUR 58.50; Nakatanenga mesh bag for the 24 mm KINTO rope (60 x 35 cm) EUR 42.00 — [4x4 Sint Annaland ARB recovery](https://www.4x4sintannaland.nl/product-categorie/arb/arb-recovery/); [Nakatanenga](https://www.nakatanenga.de/en/accessories/recovery-gear/recovery-material/)
- MAXTRAX Hitch 50: EUR 260.00, WLL 8,800 kg (19,400 lb), destructive break load 44,000 kg, 1.45 kg, fits 50 mm / 2" receivers, CNC 6061 billet aluminium, in stock — [4x4 Sint Annaland](https://www.4x4sintannaland.nl/shop/maxtrax-hitch-50/)
- Ready-made ARB kits for comparison: Weekender EUR 258.56, Essentials EUR 565.52, Premium EUR 725.73 — [4x4 Sint Annaland ARB recovery](https://www.4x4sintannaland.nl/product-categorie/arb/arb-recovery/)
- ARB Jack Base (closes a first-pass gap): EUR 92.59, 1.45 kg, 35 x 31 x 6 cm, high-density polyethylene, in stock; the ARB Jack itself is EUR 1,379.06 at the same shop (EUR 1,222.89 at an import marketplace) — [4x4 Sint Annaland jack base](https://www.4x4sintannaland.nl/shop/arb-jack-base/); [4x4 Sint Annaland ARB recovery](https://www.4x4sintannaland.nl/product-categorie/arb/arb-recovery/); [TuningSupply](https://tuningsupply.com/search?q=ARB+recovery)

### Inferences
- **Picks (one top, one runner-up each):**

| Item | Top pick | kg | EUR | Runner-up |
|---|---|---|---|---|
| Kinetic rope | MAXTRAX Kinetic Rope 24 mm, 12 t, 5 m | 2.5 | within 100-208 range | Bear Rope KINTO 24 mm x 8 m, 13 t, 3.5 kg, EUR 90 |
| Soft shackles | 2 x MAXTRAX Core (14 t) + 1 x MAXTRAX Fuse (7 t) | 0.48 | 133 | Nakatanenga 10 mm 12 t, 0.2 kg, EUR 19 each |
| Bow shackle | 1 x Nakatanenga stainless 22 mm, WLL 4.75 t | ~1.0 (est.) | 55 | ARB 19 mm 4.75 t Type S, EUR 51.49 |
| Tree trunk protector | ARB 75 mm x 3 m, 12 t | ~1.2 (est.) | 82.11 | Euro4x4parts 3 m 12 T strap, EUR 29.83 |
| Snatch ring | MAXTRAX Winch Ring 120, WLL 12.5 t | 0.62 | 200 | Nakatanenga NMP pulley, 18 t, 1.65 kg, EUR 79 |
| Winch extension | MAXTRAX Static Rope 5 m, 28.9 t | 1.8 | within 130-200 range | MAXTRAX Static Rope Extension 10 m, EUR 135 |
| Damper | ARB Recovery Damper | ~0.5 (est.) | 71.05 | MAXTRAX Rope Dampener, EUR 72.60 |
| Rear hitch point | MAXTRAX Hitch 50, WLL 8.8 t | 1.45 | 260 | Factor 55 HitchLink 2.0, 0.86 kg (first pass; import only) |
| Kit bag | ARB Recovery Bag Large | ~1.0 (est.) | 91.08 | Nakatanenga mesh rope bag, EUR 42 |

- **Kit total (researcher sum):** about 10.5 kg, of which 6.85 kg is from published weights; about EUR 1,200-1,350 depending on the two MAXTRAX rope prices that are only known as ranges.
- **Why the Bear Rope is a serious runner-up:** it is the only rope found with an explicit vehicle-weight rating that covers this truck (up to 4 t), it is 8 m in one piece (a 5 m rope is short for a kinetic pull), and it costs under half of the MAXTRAX. The MAXTRAX wins on system design (the 7 t Fuse Shackle is a deliberate weak link, about 1.9 x the truck's loaded weight) and on weight per metre.
- **Avoid** the Black Mamba for this job: 5.1 kg and polyester (less elastic than nylon) for the same 12.5 t rating.
- **Hitch 50 replaces the HitchLink as the EU-buyable pick** (in stock in the Netherlands; the HitchLink was only found on import marketplaces). It is 0.6 kg heavier. Confirm the truck has a 2" receiver before ordering **[unverified]**.
- Storage as in the first pass: everything in the one bag, behind the rear seat or just inside the canopy door.

### Gaps
- Per-length prices of the MAXTRAX kinetic and static ropes (shop shows only ranges in the fetched text); weights of the ARB tree protector, damper and bag, and of steel bow shackles.
- horntools.com (HTTP 429/404), Taubenreuther recovery lines (site search unusable), Bubba Rope and Yankum were not retrieved; no ARB-branded kinetic rope was found at the EU shops checked.
- No Portuguese stockist was checked for these items; all prices are Dutch, German or French shops that ship within the EU (shipping extra).

---

## 3. Tyre repair and air accessories; EUR price of the ARB CKMTA12

### Takeaway
The hard-mount ARB CKMTA12 twin compressor costs EUR 705 at Euro4x4parts and EUR 752 (in stock, 8.8 kg) at 4x4 Sint Annaland. A MAXTRAX Indeflate 4 Hose (EUR 363, about 2.8 kg) is the EU-stocked four-tyre inflation/deflation hose, and the ARB Speedy Seal II plug kit is about EUR 113; no EU source was found for GlueTread, Staun, Apex RPV, MORRflate or Tyrepliers.

### Cited Findings

**Compressor (EUR price gap from the first pass)**
- ARB twin compressor 12 V "Equivalent to CKMTA12", 174 l/min: EUR 705.01, in stock, with a delivery estimate of 10-11 December 2026 shown for a Portuguese address (VAT basis not stated on the page) — [Euro4x4parts ref 6GO1027](https://www.euro4x4parts.com/en/parts/ref=6GO1027/arb-twin-compressor-12v/oe=ckmta12)
- ARB Maximum Performance On-Board Twin Air Compressor 12 V (ARB-CKMTA12): EUR 751.69 incl. VAT, in stock; 8.8 kg and 102 x 190 x 275 mm in the spec list (9.6 kg and 50 x 26 x 12 cm in the shop's shipping attributes); 174 l/min at 0 bar — [4x4 Sint Annaland](https://www.4x4sintannaland.nl/shop/arb-maximum-performance-on-board-twin-air-compressor-12v/)
- Related ARB prices at the same Dutch shop: portable twin EUR 1,260.63; brushless on-board twin EUR 1,217.19; brushless on-board single EUR 682.15; High Output on-board single 12 V EUR 410.37; 4 L aluminium air tank EUR 346.97; pump-up kit ARB171302V2 EUR 184.95; digital tyre inflator with braided hose EUR 83.80; analogue inflator EUR 62.80; remote hose coupling mount kit EUR 63.11 — [4x4 Sint Annaland compressors](https://www.4x4sintannaland.nl/product-categorie/compressors/)
- Euro4x4parts also lists the portable ARB twin at EUR 1,159.63 and the ARB inflation kit at EUR 159.68 — [Euro4x4parts inflating-deflating](https://www.euro4x4parts.com/en/parts/general-catalog/4x4-accessories-off-road/winches-recovery-gear-compressor/inflating-deflating)

**Plug kit**
- ARB Speedy Seal Series II (10000011) contents: spring-steel insertion needle with cast handle, hardened reamer, 40 vulcanising repair cords, lubricant, pliers, blade, spare valve cores and caps, Allen key, dual-chuck pencil gauge, in a compact high-visibility case; AUD 62.00 in Australia — [ARB Australia](https://www.arb.com.au/product/10000011-speedy-seal-series-ii-repair-kit)
- EU price EUR 112.99 incl. taxes and duties, tracked delivery across Europe (search snippet); US price about USD 54.95 — [TuningSupply](https://tuningsupply.com/sv/products/arb-speedy-seal-sii-repair-kit-series-2); [ARB USA](https://store.arbusa.com/speedy-seal-tire-repair-kit-10000011/)
- Weight: listings disagree - 2.3 lb / 1.04 kg item weight versus 4 lb (1.8 kg, probably shipping) (search snippets) — [Desertcart listing](https://www.desertcart.co.za/products/255701471-arb-10000011-speedy-seal-tire-repair-kit-universal); [JEGS](https://www.jegs.com/i/arb-4x4-378-10000011-10000011-speedy-seal-tire-repair-kit)
- ARB Speedy Seal spare cords: EUR 47.32 (import marketplace) — [TuningSupply](https://tuningsupply.com/search?q=ARB+recovery)
- Alternatives stocked in the EU: Front Runner tyre repair kit EUR 57.95; Equip'addict tubeless tyre repair kit EUR 20.43 — [4x4 Sint Annaland compressors](https://www.4x4sintannaland.nl/product-categorie/compressors/); [Euro4x4parts](https://www.euro4x4parts.com/en/parts/general-catalog/4x4-accessories-off-road/winches-recovery-gear-compressor/inflating-deflating)

**Multi-tyre inflation hoses**
- MAXTRAX Indeflate 2 Hose: EUR 230.50, in stock; inflates or deflates two tyres at once and equalises them via a dump valve; two 3.0 m hoses; gauge to 700 kPa (100 psi); shipping weight 1.6 kg — [4x4 Sint Annaland](https://www.4x4sintannaland.nl/shop/maxtrax-indeflate/)
- MAXTRAX Indeflate 4 Hose: EUR 363.00, in stock; four 3.0 m hoses, same gauge; shipping weight 2.8 kg — [4x4 Sint Annaland](https://www.4x4sintannaland.nl/shop/maxtrax-indeflate-4-hose/)
- Clearview Tyre Spider (CV-TSP-01): EUR 340.82; all four tyres at once with staggered front/rear pressures; two 5 m and two 8 m hoses; 5 kg — [4x4 Sint Annaland](https://www.4x4sintannaland.nl/shop/clearview-tyre-spider/)

**Deflators and gauges**
- ARB E-Z Deflator: EUR 105.13 at Euro4x4parts; EUR 105.69 (analogue) and EUR 123.46 (digital) at 4x4 Sint Annaland — [Euro4x4parts](https://www.euro4x4parts.com/en/parts/general-catalog/4x4-accessories-off-road/winches-recovery-gear-compressor/inflating-deflating); [4x4 Sint Annaland ARB recovery](https://www.4x4sintannaland.nl/product-categorie/arb/arb-recovery/)
- Automatic screw-on deflators: unbranded set of 4, adjustable 0.4-2.05 bar (6-30 psi), "1 full turn of lock ring = 0.4 bar / 6 psi", EUR 30.96, in stock; All 4 Adventure CampBoss 4x4 tyre deflators EUR 80.00 (was EUR 99.95) — [Euro4x4parts ref 6SV1000](https://www.euro4x4parts.com/en/parts/ref=6SV1000/tyre-deflators-set-of-4-0-4-2-05-bar-6-30psi/oe=arb510_arb600_arb605a); [4x4 Sint Annaland compressors](https://www.4x4sintannaland.nl/product-categorie/compressors/)
- ARB tyre air gauge 60 psi / 4 bar: EUR 56.70 — [Euro4x4parts](https://www.euro4x4parts.com/en/parts/general-catalog/4x4-accessories-off-road/winches-recovery-gear-compressor/inflating-deflating)

**Bead breaker**
- Tyrepliers BB100 Manual Bead Breaker: AUD 185.90, for 13-19 inch alloy and steel rims, supplied with the BB101 canvas bag; BB110 "Trukplyers" for 16-24 inch truck rims AUD 302.50; the page lists no weights and no European distributor — [Tyrepliers](https://www.tyrepliers.com.au/)

### Inferences
- **Compressor:** buy the CKMTA12 from Euro4x4parts (EUR 705) or 4x4 Sint Annaland (EUR 752); add the ARB pump-up/inflation kit (EUR 160-185) only if the Indeflate is not bought, since the Indeflate has its own gauge and hoses.
- **Four-tyre hose:** top pick MAXTRAX Indeflate 4 Hose (2.8 kg, EUR 363). With 3 m hoses on a 3.7 m wheelbase CrewMax the unit has to sit at mid-wheelbase with hoses passing under the truck; this should reach all four valves but is tight - check before a trip **[researcher geometry estimate]**. Runner-up Clearview Tyre Spider: longer hoses (5 m / 8 m) and front/rear stagger, but 5 kg. The lighter compromise is the Indeflate 2 Hose (1.6 kg, EUR 230.50), doing one axle at a time.
- **Deflator:** keep the ARB E-Z Deflator (first pass) as the precise tool and gauge; the EUR 31 set of four adjustable screw-on deflators is the Staun-type hands-off runner-up actually stocked in the EU. With an Indeflate 4 on board, neither is strictly needed.
- **Plug kit:** ARB Speedy Seal II, about 1 kg, about EUR 113 through an importer; the Front Runner kit (EUR 57.95, EU stock) is the practical runner-up.
- **Sidewall and bead:** GlueTread and Tyrepliers both look like direct imports (US and Australia). For the bead, the ARB Jack or the bottle jack under a chassis rail does the job without a 4-5 kg tool **[weight unverified]**; a Tyrepliers BB100 fits 18 inch rims if a dedicated tool is wanted.

### Gaps
- GlueTread (site returned 429), MORRflate, Apex RPV and branded Staun deflators: no price, weight or EU source retrieved.
- Tyrepliers weight and any EU distributor; tyre lever picks.
- Whether the Euro4x4parts EUR 705.01 price includes VAT; unit weight of the Speedy Seal II from ARB itself.
- No quality stand-alone gauge beyond ARB's was researched; no TPMS product.

---

## 4. Snow traction for LT285/65R18 and LT285/70R18

### Takeaway
König's XG-12 Pro in size group 274 explicitly lists 285/65-18 (the TRD Pro's factory size) at about EUR 287-297 per pair; for 285/70 R18 neither König's XG-12 Pro table nor AutoSock's size guide lists a fit. AutoSock's guide assigns model AS870 to 285/65-18, so a textile backup exists for the stock size only.

### Cited Findings
- König XG-12 Pro size group 274 covers 275/65-18 and 285/65-18 (plus 275/60-19, 285/60-19, 265/60-20, 275/55-20, 285/55-20 and larger-rim sizes) — [König](https://www.konigchain.com/chains/konig-xg-12-pro/)
- König XG-12 Pro group 279 covers 285/75-16, 285/70-17, 285/75-17, 275/70-18, 275/65-19, 275/60-20 and 275/50-22; 285/70-18, 295/70-18 and 35x12.5R18 are not listed in any group — [König](https://www.konigchain.com/chains/konig-xg-12-pro/)
- XG-12 Pro construction: 12 mm maximum link thickness, cable ("ground-up") fitting with automatic self-tensioning and centring, micro-adjust, nylon rim bumpers, certified to Ö-Norm V5117 and EN 16662-1, 5-year warranty; weight not published — [König](https://www.konigchain.com/chains/konig-xg-12-pro/)
- Price for the XG-12 Pro 274: EUR 296.61 (single listed seller, Amazon); another retailer "from 287 Euro" (search snippet) — [Bigshopper](https://bigshopper.ie/product/koenig-xg-12-pro-274-approved-snow-chains-3060747698.htm)
- AutoSock size guide: 285/65-18 = AS870; 275/70-18 = AS870; 285/70-17 = AS870; 285/70-18 = "NO FIT" — [Roofbox AutoSock size guide](https://www.roofbox.co.uk/car-snow-socks/ASsize.php)
- AutoSock general claims from the same retailer: sets "weigh less than 1kg" and prices "start at only £49.95" (not model-specific) — [Roofbox AutoSock](https://www.roofbox.co.uk/car-snow-socks/)
- The 2022-2023 Tundra HV TRD Pro factory tyre is the Falken WildPeak A/T 285/65R18 (Toyota campaign document) — [Toyota LSC 24TD01 technical instructions, NHTSA copy](https://static.nhtsa.gov/odi/tsbs/2024/MC-10253222-9999.pdf)

### Inferences
- **Top pick (stock 285/65 R18):** König XG-12 Pro 274, one pair, about EUR 290-300. Weight is not published; the first pass's only reference was about 10 kg per pair for a 4x4 chain of similar width - keep 10 kg as a planning figure **[estimate]**.
- **Runner-up (stock size):** AutoSock AS870, under 1 kg per pair by the retailer's general claim, as an emergency-only item that costs almost no payload; short life on bare tarmac **[unverified]**.
- **If the tyre choice moves to 285/70 R18:** no listed König XG-12 Pro group and no AutoSock. The nearest listed sizes (275/70-18 and 285/75-17 in group 279) suggest a group 279 chain may physically fit, but that is not a maker-approved fitment and must be confirmed with König or tried on the tyre before relying on it. This is a real argument for staying at 285/65 R18 or choosing 275/70 R18 if winter mountain travel matters.
- Carry chains only on winter trips (seasonal packing, as in the first pass).

### Gaps
- Chain weight for the XG-12 Pro 274; AutoSock AS870 exact weight and EUR price (autosock.com returned 429).
- pewag and RUD fitment tables were not checked (search allowance ran out); pewag's heavier 4x4 lines may list 285/70 R18.
- Wheel-arch/suspension clearance for 12 mm chains on the TRD Pro front axle was not confirmed from any Toyota or owner source.

---

## 5. Diagnostics: scan tool for the hybrid

### Takeaway
No source confirms any aftermarket scan tool as fully reading the 2022+ Tundra hybrid's HV battery, inverter and transmission modules. The only owner evidence found is a Carista adapter reporting an "EV battery pack" value on a 2023 hybrid and an XTool unit reading and clearing i-FORCE MAX fault codes on the sister Tacoma; Toyota Techstream remains the only certain full-coverage route.

### Cited Findings
- A 2023 Tundra hybrid owner: "My Carista shows my ev battery pack has 62% battery life" at about 16,000 miles; other members concluded the figure was most likely state of charge, not state of health, and nobody validated it — [tundras.com](https://www.tundras.com/threads/23-hybrid-62-battery-life-left.155370/)
- A 2025 Tacoma Trailhunter (same i-FORCE MAX hybrid family) owner, after a 12 V battery disconnect threw fault codes: "I used my XTool to look at codes, erase, run a diagnostic, and whew! No more codes"; the dealer cleared the original poster's codes after fitting a new 12 V battery — [tacoma4g.com](https://www.tacoma4g.com/forum/threads/disconnecting-12v-battery-on-iforcemax-fault-codes.20826/latest)
- Banks Power told 3rd-gen owners it had no PID list for the hybrid, and Toyota does not broadcast some data (for example commanded gear) over generic OBD; OBD Fusion was the app used for PID hunting (search snippet) — [tundras.com Banks thread](https://www.tundras.com/threads/official-banks-power-3rd-gen-tundra-discussion.130804/)
- Owner recommendations that exist are for 2014-2021 trucks, not the 3rd generation: Carista "works good if you get the Toyota subscription" (bi-directional settings); Launch CRP129X at about USD 225 plus about USD 50 per year for full Toyota functions; OBDLink LX with phone apps; Autel ("Worth it", no model given); a 2013 Techstream build "likely won't work" on a 2021 truck — [tundras.com scan tool thread](https://www.tundras.com/threads/best-brand-of-scan-tool-for-our-tundras.123748/)
- OBDLink MX+: USD 139.95, 85 g, 50 x 45 x 23 mm, advertises free OEM-specific data add-ons and works with third-party apps, but its page does not name Toyota or any hybrid module — [OBDLink](https://www.obdlink.com/products/obdlink-mxp/)
- Carista: Toyota is a listed supported brand (diagnose, customise, service resets, live data); the EVO adapter with 12 months of PRO is GBP 99.99; no model/year detail on the page — [Carista](https://carista.com/en/supported-cars)
- Autel's online coverage checker was "under maintenance" and returned no vehicle data — [Autel coverage](https://www.autel.com/vehicle-coverage/coverage2)
- Toyota dealers use Techstream and, for the 12 V/HV battery check, the DCA-8000 battery diagnostic tool — [Toyota T-SB-0033-22, NHTSA copy](https://static.nhtsa.gov/odi/tsbs/2022/MC-10220238-9999.pdf)

### Inferences
- **Top pick (trail tool): Carista EVO + Toyota subscription** - the only pocket tool with a 3rd-gen hybrid owner report of talking to the hybrid battery ECU, about 0.05-0.1 kg, about GBP 100 (roughly EUR 115-120, researcher conversion) plus subscription. **Runner-up: OBDLink MX+** (85 g, USD 140) with OBD Fusion and its paid Toyota enhanced pack **[enhanced-pack coverage of this truck unverified]**.
- **Full coverage:** a Windows tablet with current Techstream and a J2534 interface, as in the first pass; the forum note that an old Techstream build fails on newer trucks means the software version must be current.
- A mid-range tablet scanner (Autel MK808-class, XTool, Launch CRP) will probably read all modules, and the XTool report on the Tacoma hybrid supports that, but none is confirmed on the Tundra hybrid. Whatever is bought, test it at home against the hybrid control, battery, ABS/VSC and transmission ECUs before the trip.
- After any 12 V disconnect expect stored fault codes on this platform (Tacoma report); they may self-clear, and a tool that can erase codes avoids a dealer visit.

### Gaps
- No confirmation for Autel, Launch or OBDLink on the 2022+ Tundra hybrid; no EUR street prices; Carista's vehicle-specific checker was not queried.
- Whether newer Toyotas restrict bi-directional functions to authorised tools was not established from any source.

---

## 6. Hand-tool kit

### Takeaway
Only part of the kit could be sourced before the session allowance ran out: the Wera 8100 SB 6 3/8" set in a textile box (1.68 kg) is the weight-efficient core but lacks a 14 mm socket, the full Wera 8100 SB 2 weighs 3.51 kg (EUR 225-317), a five-piece Knipex Cobra roll is 1.57 kg (about EUR 263), the Wera Click-Torque C 3 covers 40-200 Nm, and a Fluke 117 is 550 g. A realistic target for the whole hand-tool kit is about 14 kg.

### Cited Findings
- Wera 8100 SB 2 Zyklop Speed ratchet set, 3/8", metric, 43 pieces (05003594001): 3,510 g, 295 x 245 x 60 mm metal case; sockets 6-22 mm and 24 mm (18 sockets), 199 mm ratchet, 76 mm wobble, 125 mm and 200 mm extensions, universal joint, sliding T-bar, bits — [Wera datasheet via Hoffmann](https://cdn.hoffmann-group.com/derivatives/3480557/originalpdf/05003594001_de.pdf); [Wera](https://www.wera.de/en/tools/8100-sb-2-zyklop-speed-ratchet-set-3-8-drive-metric)
- Price for the 8100 SB 2: EUR 225.09-317.40 across 17 offers; EUR 238.03 at Kaufland; EUR 260.00 at Alternate; Conrad's data sheet gives a different weight, 2,802 g (search snippets) — [Guenstiger](https://www.guenstiger.de/Produkt/Wera/8100_SB_2_Zyklop_Knarrensatz.html); [Alternate](https://www.alternate.de/Wera/Zyklop-Speed-Knarrensatz-8100-SB-2-3-8-Zoll-43-teilig-Werkzeug-Set/html/product/1438470); [Conrad](https://www.conrad.at/de/p/wera-8100-sb-2-zyklop-steckschluesselsatz-metrisch-3-8-10-mm-43teilig-05003594001-817028.html)
- Wera 8100 SB 6 Zyklop Speed, 3/8", 29 pieces, in a textile box: 1,677 g and 265 x 135 x 65 mm including the box; metric sockets 8, 10, 12, 13, 15, 16, 17, 18 and 19 mm (no 14 mm), plus PH/PZ bits — [toom](https://toom.de/p/zyklop-speed-knarrensatz-8100-sb-6-metrisch-38-antrieb-29-teilig/1900245)
- Wera Tool-Check PLUS, 39 pieces (05049055001): 1/4" bit ratchet (87 mm), bit-holding screwdriver, Rapidaptor holder, 28 bits (PH, PZ, TX10-40, security TX, hex) and seven 1/4" sockets 5.5-13 mm; weight not published on the page — [Wera](https://www.wera.de/en/tools/tool-check-plus-1)
- Wera Click-Torque C 3 (05075622001): 1/2" drive, 40-200 Nm, 510 mm long, accuracy +/-3% to DIN EN ISO 6789-1:2017; weight not published on the page — [Wera](https://www.wera.de/en/tools/click-torque-c-3-torque-wrench-with-reversible-ratchet-40-200-nm)
- Knipex Cobra 87 01 250 (250 mm water-pump pliers): 335 g on one listing, 357 g on another; EUR 21.49-38.09 (search snippets) — [heise price comparison](https://preisvergleich.heise.de/knipex-87-01-250-cobra-wasserpumpenzange-a836750.html); [Bürklin](https://www.buerklin.com/en/wasserpumpenzange/p/05l9474)
- Knipex Cobra set 00 19 55 S5 (five Cobras, 125/150/180/250/300 mm, in a polyester tool roll): net weight 1,567-1,575 g; EUR 262.85 incl. VAT at RS; the empty five-pocket roll 00 19 55 S5 LE is 430 mm long, 265 g, about EUR 21 (search snippets) — [Farnell datasheet](https://www.farnell.com/datasheets/2653023.pdf); [RS Components](https://de.rs-online.com/web/p/zangensatze/1764175); [Bürklin roll](https://buerklin.com/en/p/knipex/trolleys-bags-cases-and-holders/00-19-55-s5-le/22L1812)
- Fluke 117 multimeter: 550 g, 167 x 84 x 46 mm, DC current to 10 A (20 A for 30 s), true RMS, low-impedance mode, non-contact voltage detection, CAT III 600 V, 3-year warranty; price not shown — [Fluke](https://www.fluke.com/en-gb/product/electrical-testing/digital-multimeters/fluke-117)
- Evidence for which sockets matter on this truck: SDHQ's Tundra hybrid install lists 10 mm, 12 mm and 14 mm sockets for the factory fasteners it touches (seat-belt anchor 14 mm, ABS-module nuts and battery terminals 12 mm, fender liner 10 mm) — [SDHQ install instructions PDF](https://cdn.shopify.com/s/files/1/2493/2184/files/53-3041-XK70_-_INSTALL_INSTRUCTIONS_1.pdf)
- Torque-wrench range needed: wheel nuts are 131 N·m on aluminium wheels and 209 N·m on steel wheels (see section 7) — [Toyota LSC 24TD01 technical instructions, NHTSA copy](https://static.nhtsa.gov/odi/tsbs/2024/MC-10253222-9999.pdf)

### Inferences
- **Core socket set:** Wera 8100 SB 6 (1.68 kg, textile box) is the top pick for weight, but it must be supplemented with a 14 mm socket (and a deep 10/12/14 set) because Toyota uses 10/12/14/17/19 mm throughout. Runner-up: Wera 8100 SB 2 (complete 6-24 mm, 3.51 kg, EUR 225-317) with the metal case left at home and the contents moved into a roll.
- **Torque wrench:** the Click-Torque C 3 (40-200 Nm) covers the 131 N·m alloy-wheel figure with margin but is at 96% of its range if the 209 N·m steel-wheel figure ever applies (for example a steel spare). If the spare is steel, the Click-Torque C 4 (60-300 Nm) is the better single wrench.
- **Proposed kit and target weight (S = sourced weight, E = estimate/unverified):**

| Group | Content | kg | Basis |
|---|---|---|---|
| 3/8" sockets | Wera 8100 SB 6 + 14 mm and deep 10/12/14 sockets | 1.9 | S 1.68 + E |
| 1/4" bits | Wera Tool-Check PLUS | 0.7 | E |
| Wheel/torque | Wera Click-Torque C 3, 1/2" 600 mm breaker bar, 21/22 mm impact sockets, extension | 3.6 | E |
| Pliers | Knipex Cobra 250 (0.335) + Pliers Wrench 250, combination, long-nose, side cutters, locking pliers | 1.9 | S 0.34 + E |
| Spanners | Combination spanners 8-19 mm (Wera Joker or Stahlwille) | 1.5 | E |
| Drivers/keys | Screwdrivers, hex and Torx keys, picks | 0.8 | E |
| Striking/cutting | 500 g hammer, punch, chisel, file, hacksaw, knife, tape, magnet, headlamp | 2.0 | E |
| Electrical | Fluke 117 (0.55), ratchet crimper, stripper, terminals, test light, wire, fuses | 1.5 | S 0.55 + E |
| Storage | Two textile rolls (Knipex-type roll 0.265 kg each) | 0.5 | S |
| **Total** | | **~14.4** | ~2.8 kg sourced |

- That is about 1.5 kg under the first pass's 16 kg estimate, mainly from choosing the textile-box set; the essential-tier tally can use 14.5 kg.
- The five-Cobra Knipex roll (1.57 kg) is not recommended as-is: three of its five sizes duplicate each other for vehicle work; one Cobra 250 plus one Pliers Wrench 250 does more for about 0.85 kg **[Pliers Wrench weight unverified - the Knipex datasheet could not be read]**.
- Multimeter: Fluke 117 as top pick (10 A DC, low-impedance mode useful on a vehicle); a pocket Fluke 101-class meter would save about 0.4 kg **[unverified]**.

### Gaps
- No sourced weights or EUR prices for: Tool-Check PLUS, Click-Torque C 3 (price and weight), breaker bar, spanner set, Knipex Pliers Wrench and other pliers, crimper/electrical kit, Fluke 117 price, and any Stahlwille, Hazet, Gedore or Wiha alternative.
- EU tool-roll options were not researched beyond the Knipex roll.
- The 8100 SB 6 socket list comes from a retailer FAQ; confirm against Wera's own contents list (especially the missing 14 mm).

---

## 7. Toyota data for spares and consumables

### Takeaway
Hybrid-specific fluid data is now sourced: 7.3 L (7.7 US qt) of 0W-20 ILSAC GF-6A with filter; three coolant circuits totalling 18.9 L (engine 12.4, intercooler 4.4, inverter 2.1); Toyota ATF WS in both the 10-speed (11.7-12.1 L) and the transfer case (2.05 L); 75W-85 GL-5 in the differentials (front 1.29 L, rear 5.51 L with locker). Toyota's own campaign document for the 2022-2023 Tundra HV TRD Pro gives wheel-nut torque as 131 N·m (97 ft·lbf) for aluminium wheels and 209 N·m (154 ft·lbf) for steel wheels. OEM jack details were not found.

### Cited Findings

**Fluids and capacities (hybrid, model code VXKH7#, US market)**
- Engine oil: ILSAC GF-6A, 7.3 L with filter (same as the petrol-only truck) — [Toyota-Club.net fluids table, Tundra 2021-](https://toyota-club.net/files/techdata/ttx/tundra_70.htm)
- Owners quoting the owner's manual: "7.7 quarts with filter"; grade 0W-20, ILSAC GF-6A — [tundras.com oil capacity](https://www.tundras.com/threads/oil-capacity.142677/); [tundras.com maintenance list](https://www.tundras.com/threads/list-of-maintenance-items-and-intervals.165920/)
- Coolant capacity: 12.4 L engine + 4.4 L intercooler + 2.1 L inverter on the hybrid (petrol-only: 12.4 + 4.4 L) — [Toyota-Club.net](https://toyota-club.net/files/techdata/ttx/tundra_70.htm)
- Automatic transmission: Toyota ATF WS, 11.7-12.1 L on the hybrid (11.1 L petrol-only) — [Toyota-Club.net](https://toyota-club.net/files/techdata/ttx/tundra_70.htm)
- Transfer case: Toyota ATF WS, 2.05 L (owners: 2.17 US qt) — [Toyota-Club.net](https://toyota-club.net/files/techdata/ttx/tundra_70.htm); [tundras.com diff/transfer reference](https://www.tundras.com/threads/differential-and-tcase-service-info-reference.166025/)
- Front differential: Toyota Differential Gear Oil LT GL-5 75W-85, 1.29 L (owners: 1.4 US qt) — [Toyota-Club.net](https://toyota-club.net/files/techdata/ttx/tundra_70.htm); [tundras.com diff/transfer reference](https://www.tundras.com/threads/differential-and-tcase-service-info-reference.166025/)
- Rear differential, hybrid: same oil, 5.73 L without locker, 5.51 L with differential lock (petrol-only 5.42 / 5.34 L) — [Toyota-Club.net](https://toyota-club.net/files/techdata/ttx/tundra_70.htm)
- Fuel: 122 L tank on the hybrid, RON 91 minimum; the table notes the oil-viscosity prescription "is for the US market only; a wider range of viscosities is allowed for other markets" — [Toyota-Club.net](https://toyota-club.net/files/techdata/ttx/tundra_70.htm)

**Wheel nuts**
- Toyota technical instructions for Limited Service Campaign 24TD01 (certain 2022-2023 Tundra HV TRD Pro): "for Steel Wheel : 209 N·m {2131 kgf·cm, 154 ft·lbf}; for Aluminum Wheel : 131 N·m {1336 kgf·cm, 97 ft·lbf}" — [NHTSA copy of Toyota 24TD01 instructions](https://static.nhtsa.gov/odi/tsbs/2024/MC-10253222-9999.pdf)
- Toyota's online owner's manual pages list the same aluminium-wheel value, 97 ft·lbf (131 N·m, 13.4 kgf·m) (search snippet; the pages returned 403 and the model could not be confirmed) — [Toyota owner's manual OM04011U](https://assets.sia.toyota.com/publications/en/om-x/OM04011U/topics/chapter7/ch07se020406.html)

**Service intervals and part numbers (owner-compiled from the warranty and maintenance guide of a 2023 petrol SR5; hybrid numbers not confirmed)**
- Toyota intervals: engine oil and filter 10,000 miles / 12 months (5,000 miles / 6 months on dirt or dusty roads); engine air filter 30,000 miles; spark plugs 40,000 miles / 48 months; engine and intercooler coolant 100,000 miles / 120 months; cabin filter 15,000 miles; under towing or heavy loading: ATF 60,000 miles, front differential 15,000 miles, rear differential and transfer case 30,000 miles — [tundras.com maintenance list](https://www.tundras.com/threads/list-of-maintenance-items-and-intervals.165920/)
- Part numbers: oil filter 90915-10010; oil drain plug gasket 90430-12031; drain plug 90341-A0007 (30 ft-lb per a member); engine air filter 17801-F4010; cabin air filter 87139-0C010; wiper insert 85213-0C010 — [tundras.com maintenance list](https://www.tundras.com/threads/list-of-maintenance-items-and-intervals.165920/)
- Differential and transfer hardware (member-compiled, some values flagged as unconfirmed by other members): front diff plugs 29 ft-lb (39 N·m), crush washers 90430-24017 (drain) and 12157-10010 (fill); rear diff plugs 36 ft-lb (49 N·m), washers 2 x 12157-10010; transfer case plugs 36136-0C020, 10 mm square drive, 18 ft-lb (24 N·m), pre-coated with sealant; transmission drain plug 90341-12034 (6 mm internal hex that rounds off), washer 90430-12008, 30 ft-lb (41 N·m) — [tundras.com diff/transfer reference](https://www.tundras.com/threads/differential-and-tcase-service-info-reference.166025/)
- Members could not find a Toyota part number for the 75W-85 gear oil; one states any GL-5 hypoid gear oil of that grade meets the spec — [tundras.com diff/transfer reference](https://www.tundras.com/threads/differential-and-tcase-service-info-reference.166025/)

**Related**
- A 2023 recall covers the spare-tyre carrier chain on certain 2023 Tundra, Tundra HV and Sequoia HV vehicles (search snippet; relevant to the under-bed spare) — [NHTSA recall 23V468](https://static.nhtsa.gov/odi/rcl/2023/RCRIT-23V468-6942.pdf)

### Inferences
- **Correction to the first-pass spares list:** the transfer case takes ATF WS, not gear oil. One fluid (ATF WS) therefore covers transmission and transfer case; 75W-85 GL-5 is for the two differentials only.
- **Oil filter part number conflict:** the first pass found Toyota's spin-on filter 90915-YZZN3; owners of the 2023 truck quote 90915-10010. Order by VIN.
- **Dusty-road interval matters for this build:** at 5,000 miles (8,000 km) per oil change on dirt, a 3-month trip can include one service, so carry a filter and plan to buy 8 L of 0W-20 locally or carry it.
- **Sourced spares/consumables list (fluid weights are researcher arithmetic from the capacities above at about 0.85 kg/L for oils and 1.07 kg/L for coolant, plus container):**

| Item | Quantity | kg | Why |
|---|---|---|---|
| Engine oil 0W-20 ILSAC GF-6A | 2 L top-up (full change 7.3 L: carry 8 L) | 1.8 (7.2) | 7.3 L fill |
| Oil filter + drain gasket 90430-12031 | 1 + 2 | 0.5 | one dusty-interval service |
| Coolant, Toyota-approved long-life premix | 2 L | 2.3 | three circuits, 18.9 L total |
| ATF WS | 2 L | 1.9 | covers a transfer-case refill (2.05 L) or transmission top-up |
| Gear oil 75W-85 GL-5 | 1.5 L | 1.5 | one front-diff refill (1.29 L) after water ingress; rear needs 5.5 L - not carried |
| Crush washers 12157-10010 x4, 90430-24017 x1, 90430-12008 x1; transfer plug 36136-0C020 x1 | set | 0.1 | allow diff/transfer drain after deep water |
| Engine air filter 17801-F4010, cabin filter 87139-0C010 | 1 each | 0.6 | dust |
| Wheel nuts (correct seat) x5, studs x3 | | 0.8 | M14 x 1.5 (first pass) |
| Brake fluid, sealed 0.5 L | | 0.6 | spec not sourced - see Gaps |

- Fluids for this list total about 7.5 kg (top-up oil) and the parts about 2 kg; the remaining first-pass items (hose repair, fuses, adhesives, fasteners, tape, wire) are unchanged, so the ~20 kg spares estimate stands, with about 9.5 kg of it now resting on sourced capacities.
- **Wheel-nut practice:** torque alloy road wheels to 131 N·m; if the spare is a steel wheel it takes 209 N·m, which resolves the three conflicting figures in the first pass (the 113 N·m figure has no Toyota backing).
- The hybrid's 122 L tank and RON 91 minimum mean ordinary EU 95 petrol is suitable **[RON 95 availability is general knowledge]**.

### Gaps
- OEM jack type, capacity, storage location and jacking points: Toyota's online manual pages returned 403; not found elsewhere.
- Coolant type (Toyota Super Long Life Coolant assumed), brake-fluid grade, spark-plug part number, belt part number(s) for the hybrid, and hybrid-specific air/oil filter numbers were not sourced.
- The fluids table is a third-party compilation of Toyota data for the US market; EU-market viscosity allowances were not retrieved.
- No Toyota Portugal / EU parts prices.

---

## 8. Shovel and bush tools

### Takeaway
This question was reached just as the session's search and fetch allowance ran out, so it is only partly closed: the Gränsfors Small Forest Axe is confirmed at 1.0 kg / 50 cm with sheath, Milwaukee's EU 40 cm chainsaw is sold as the M18 FCHS-122 kit with two 12 Ah batteries, and no EU stockist or EUR price was found for the DMOS shovel (EU-stocked alternatives: Bushranger Diggar EUR 146, REVEX aluminium spade EUR 61).

### Cited Findings
- Gränsfors Bruk Small Forest Axe: 1 kg total, 50 cm long, delivered with a vegetable-tanned leather sheath; no price on the maker's page — [Gränsfors Bruk](https://www.gransforsbruk.com/en/product/gransfors-small-forest-axe/)
- Milwaukee M18 FUEL chainsaw with 40 cm bar: EU kit M18 FCHS-122 (article 4933499217) includes two M18 FORGE 12.0 Ah batteries (M18 FB12) and an M12-M18 fast charger; the bare tool is M18 FCHS-0; "works with all MILWAUKEE M18 batteries"; the page's specification block (weight, chain speed) was empty when fetched — [Milwaukee EU](https://www.milwaukeetool.eu/en-eu/m18-fuel-chainsaw-with-40-cm-bar/m18-fchs/)
- Shovels stocked by EU 4x4 shops: Bushranger Diggar three-piece shovel EUR 146.01 (Netherlands); REVEX aluminium spade 104 x 24 x 11 cm, 37 mm shaft, EUR 60.79; Equip'addict compact steel spade 74 x 21 cm EUR 18.79 (France); none lists a weight — [4x4 Sint Annaland ARB recovery](https://www.4x4sintannaland.nl/product-categorie/arb/arb-recovery/); [Euro4x4parts spades](https://www.euro4x4parts.com/en/parts/general-catalog/4x4-accessories-off-road/winches-recovery-gear-compressor/sand-recovery-spade)
- Silky Europe's own webshop was "closed due to extraordinary demand" and refers buyers to local dealers via its dealer locator — [Silky Europe](https://silky-europe.com/products/bigboy-2000-360-6-5)

### Inferences
- **Shovel:** keep the DMOS Delta Pro (1.6-1.8 kg, first pass) as top pick only if a direct US order is acceptable; the EU-buyable runner-up is the REVEX aluminium spade (EUR 60.79, fixed 104 cm length) or the take-down Bushranger Diggar (EUR 146) **[weights not sourced]**.
- **Axe:** Gränsfors Small Forest Axe (1.0 kg) as the premium pick; Fiskars X-series as runner-up **[Fiskars data unverified]**.
- **Saw:** Silky Bigboy 2000 remains the pick from the first pass **[unverified]**; buy through a Silky dealer since the EU webshop is closed.
- **Battery chainsaw - worthwhile or not:** only for trips where windfall on forest tracks is expected. The 40 cm M18 FCHS is sold in the EU around 12 Ah batteries, which are far heavier than the 5 Ah packs carried for the impact wrench, so the saw does not simply "share" the existing batteries; the first pass's figure of about 6.4 kg with a 12 Ah pack is plausible but still unsourced. For occasional limbs the Silky saw (about 0.45 kg, unverified) does the job at a fraction of the weight; the M18 Hatchet 20 cm pruning saw is the sensible middle step if a powered saw is wanted **[weight unverified]**. Recommendation: nice-to-have, load per trip.

### Gaps
- DMOS Delta EU price/stockist (maker site returned 429); weights of the EU-stocked shovels.
- Milwaukee M18 FCHS and M18 FHS20 Hatchet weights and EUR prices; EU recall status of the top-handle saw.
- Silky Bigboy and Fiskars X-series weights and EUR prices; Gränsfors EUR price.
- Three planned searches for this section were refused when the shared allowance ran out; nothing here was verified beyond the four sources cited.
