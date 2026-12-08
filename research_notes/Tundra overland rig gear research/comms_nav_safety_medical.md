# Communications, navigation, safety/security and medical gear — Toyota Tundra overland rig (as of December 2026)

> **Read this first (research-status note for the report writer).** The shared web-search budget for this session ran out part-way through this assignment (search tool returned "budget used up" from the 4th batch on), and several retailer/review pages refused automated fetches (HTTP 403/429/timeouts: Galaxus, Wimo, Space.com, Seeed, Vortex Radar, Force4, Notebookcheck, Lifeventure). Result: comms hardware, satellite devices, router, gas alarm, weather meter and part of fire/medical are sourced; **emergency broadcast receiver, mapping apps, GPS tracker/safe/steering lock/perimeter items, smoke alarm, wildfire masks, document/resilience items, handheld ham radio, CB/ham antennas, AED model choice and medication/kit-content lists from NOLS/WMS/Red Cross could NOT be researched**. Everything under "Cited Findings" has a source. Everything I could only supply from background knowledge is confined to "Inferences" or "Gaps" and is tagged **[UNVERIFIED]** — treat those as leads to check, not facts. Prices not found in EUR are given in the original currency and flagged.

---

## 1. Satellite internet: Starlink Mini vs. Standard/Performance dish for a vehicle

### Takeaway
Starlink Mini is the clear pick for a payload-limited truck: 1.10 kg, built-in Wi-Fi, native 12–48 V DC input and 25–40 W average draw, versus 2.9 kg / 75–100 W / AC-only for the Standard and 5.2 kg / 75–100 W for the Performance Gen 3. In Portugal the Mini kit was listed at EUR 199 with Roam at EUR 45/month (100 GB) or EUR 95/month (unlimited) in Nov–Dec 2026; a "Mini 2" was reported in November 2026 but I could not verify its specs.

### Cited Findings
- **Starlink Mini (top pick) specs:** terminal 1.10 kg; 298.5 x 259 x 38.5 mm; average draw 25–40 W (datasheet) / 20–40 W (help centre); idle 15 W; input 12–48 V DC, 60 W; built-in Wi-Fi 5 router; IP67 with cables fitted; listed as supported hardware for in-motion use — [drohnen.de Starlink hardware comparison, dated 27 Oct 2026, with later check dates up to 3 Dec 2026](https://www.drohnen.de/93001/starlink-hardware-comparison-en/)
- Published input rating 12–48 V, 60 W; the Mini "can be powered by a portable power bank or a 12–20 V vehicle socket" but that needs a different power cable sold separately — [US Mobile blog](https://www.usmobile.com/blog/starlink-mini/)
- **Conflict on real-world draw:** one 2026 review returned in search reported 40–75 W with ~50–55 W measured average, well above Starlink's 25–40 W figure (attribution of this figure to a specific page was not confirmed; candidate source: [earthsims.com review](https://earthsims.com/starlink/starlink-mini-review/)); a separate hands-on test of the Mini X kit saw 18 W in the Starlink app averaged over the first nine minutes (app reading, not an external measurement) — [drohnen.de Mini X test (PT)](https://www.drohnen.de/94995/teste-starlink-mini-x-pt/)
- **Standard (Gen 3 / "Standard 4"), runner-up:** 2.9 kg; 594 x 383 x 39.7 mm; 75–100 W average, 20 W idle; power supply is 100–240 V AC; no built-in router (separate router in kit); IP67; in-motion supported — [drohnen.de hardware comparison](https://www.drohnen.de/93001/starlink-hardware-comparison-en/)
- **Performance Gen 3:** 5.2 kg; 609 x 396 x 40 mm; 75–100 W; 100–240 V AC or 12–56 V DC; IP69K with cables; in-motion supported. **Performance Gen 2 (formerly Flat High Performance):** 5.9 kg without cable, 110–150 W average, 45 W idle — [drohnen.de hardware comparison](https://www.drohnen.de/93001/starlink-hardware-comparison-en/)
- **Mini kit contents:** terminal, power supply, 15 m cable, mount; Wi-Fi integrated (approx. 112 m2 coverage). **Mini X** = same terminal plus a separate Router Mini with its own power supply and a pipe adapter — [drohnen.de Mini X test](https://www.drohnen.de/94995/teste-starlink-mini-x-pt/)
- **Portugal hardware price:** Mini EUR 199 and Mini X EUR 199 in the Roam ordering flow (a promotion listed Mini X at EUR 167.30 instead of EUR 239 until 1 Jan 2027); prices checked 2 Nov 2026 and re-verified 1 Dec 2026. Note: this site uses Starlink invite/referral links, so treat as secondary — [drohnen.de Mini X test](https://www.drohnen.de/94995/teste-starlink-mini-x-pt/)
- **Portugal subscription (cost info only):** Roam 100 GB EUR 45/month; Roam Unlimited EUR 95/month; service can be paused to a basic "Modo de reserva" (standby) — [drohnen.de](https://www.drohnen.de/94995/teste-starlink-mini-x-pt/); the same EUR 45 / EUR 95 Roam prices are given by [ECO, 21 May 2026](https://eco.sapo.pt/2026/05/21/starlink-de-elon-musk-duplica-preco-do-plano-de-emergencia-em-portugal/)
- **Standby plan:** doubled from EUR 5 to EUR 10/month in Portugal from mid-June 2026 — [ECO](https://eco.sapo.pt/2026/05/21/starlink-de-elon-musk-duplica-preco-do-plano-de-emergencia-em-portugal/)
- Roam plans are the ones intended for in-motion / multi-location use; residential plans do not allow in-motion use — [drohnen.de Mini X test](https://www.drohnen.de/94995/teste-starlink-mini-x-pt/)
- Starlink said in January 2026 it doubled the former 50 GB Roam allowance to 100 GB in most markets; US Mini kit from USD 199, US Roam from USD 55/month — [satelliteinternet.com](https://www.satelliteinternet.com/providers/starlink/starlink-mini-review/)
- **Possible successor:** a November 2026 Notebookcheck headline reports Starlink cutting Roam fees and pricing a "Mini 2 launch bundle at $999" — [Notebookcheck](https://notebookcheck.net/Starlink-cuts-Roam-plan-fees-as-it-prices-Mini-2-launch-bundle-at-999.1447867.0.html) (page returned HTTP 403; only the headline/snippet was seen — details unverified)
- The drohnen.de table also lists a "V5" terminal: 1.1 kg, 384 x 306 x 34 mm, 35–50 W average, IP67, no built-in router (separate Mini router) — [drohnen.de](https://www.drohnen.de/93001/starlink-hardware-comparison-en/) (unclear whether this is the "Mini 2")
- EU retail availability beyond starlink.com: a Starlink Mini kit listing exists at PcComponentes Portugal — [pccomponentes.pt](https://www.pccomponentes.pt/router-starlink-mini-kit-wifi-satelite-ip67-128-dispositivos-100mbps) (price not retrieved)

### Inferences
- **Pick: Starlink Mini (original) — 1.10 kg, EUR 199 + Roam EUR 45–95/month, pausable to EUR 10/month standby.** Runner-up: Starlink Standard (2.9 kg, 3x the power, needs AC/inverter or a third-party DC conversion). Performance Gen 3 only makes sense for constant in-motion/harsh-environment use; at 5.2 kg and 75–100 W it is poor value for this payload budget.
- **12 V powering:** because the Mini accepts 12–48 V DC directly, it can run from the LiFePO4 house battery without an inverter. Because voltage drop on a long 12 V run is the usual failure mode, a 12 V→24/30 V step-up converter or a 100 W USB-C PD outlet with a PD-to-barrel cable near the dish is the robust install **[UNVERIFIED — background knowledge; no source retrieved this session]**.
- **Mounting:** best of both worlds for this truck is a fixed flat mount on the canopy roof/rack beside the rooftop tent (works while driving, always ready in an emergency) but with a quick-release so the dish can be moved on its 15 m cable when parked under trees. Third-party magnetic/flat Mini mounts exist but none was researched **[UNVERIFIED]**.
- **Energy:** at 25–40 W the Mini costs ~100–160 Wh for 4 h/day or ~600–960 Wh for 24 h/day; plan on the higher independent figure (~50–55 W → up to ~1.3 kWh/day) if left on continuously. Scheduling it off overnight is the single biggest power saving in this whole category.
- The ECO article notes a Starlink discount campaign in Portugal after the April 2025 Iberian blackout — a real-world example of the "networks down" scenario this rig is built for.

### Gaps
- Starlink "Mini 2" (reported Nov 2026): specs, EU price/availability and whether it supersedes the Mini — not verified (Notebookcheck blocked; starlink.com specification page returned no content to the fetch tool). **The report writer should flag that the Mini may be superseded.**
- Official starlink.com/pt EUR hardware and plan prices — not retrieved directly; figures above are from secondary sources.
- Specific flat/magnetic mount product, weight and price; 12 V cable/step-up product and price — not researched (search budget exhausted).
- Cable + mount weight (estimate 0.4–0.6 kg **[UNVERIFIED]**).

---

## 2. Satellite messaging/SOS independent of mobile networks — the redundant family combination

### Takeaway
A layered set gives true redundancy for under 0.5 kg: a Garmin inReach Messenger Plus in the truck (two-way text/photo/voice + SOS over Iridium), a second inReach in a handheld GPS for the party that walks away from the truck (GPSMAP 67i, now being replaced by the GPSMAP H1i Plus), and a subscription-free Ocean Signal rescueME PLB1 (406 MHz Cospas-Sarsat) as the last-ditch beacon. A satellite phone (Iridium 9575 Extreme, 247 g) is an optional voice layer; Starlink covers broadband when deployed.

### Cited Findings
- **Garmin inReach Messenger Plus (top pick, primary two-way device):** 117.2 g; 7.8 x 6.4 x 2.3 cm; IPX7; text, voice and photo messaging plus interactive SOS to the 24/7 Garmin Response centre; battery up to 600 h (25 days) at one message/location every 10 min in low-power mode, 120 h at 2-min sends, 70 h in high-power mode, up to 250 media messages per charge, up to 1 year powered off; can provide backup charge to a phone; price EUR 392.80 on sale (regular EUR 418.99); active satellite plan required (annual or flexible monthly) — [varuste.net](https://varuste.net/de/p135291/garmin-inreach-messenger-plus)
- Messenger Plus street prices in German price comparisons ranged from about EUR 299.99 (lowest listed, undated) through EUR 331.53 to around EUR 400 — [heise Preisvergleich](https://preisvergleich.heise.de/garmin-inreach-messenger-plus-010-02887-00-a3307473.html?va=b), [guenstiger.de](https://www.guenstiger.de/Produkt/Garmin/inReach_Messenger_Plus.html)
- Garmin positions Messenger/Messenger Plus for "car/truck", travel and camping; Messenger Plus adds photo/voice messaging, 1,600-character texts and phone charging over the base Messenger (up to 28 days battery) — [Garmin UK blog](https://www.garmin.com/en-GB/blog/which-inreach-device-is-right-for-you/)
- **Garmin inReach Mini 3 Plus (runner-up):** 125 g; 1.9-inch colour touchscreen; IP67; up to 350 h at 10-min tracking, up to 95 h in performance messaging mode — [Garmin UK blog](https://www.garmin.com/en-GB/blog/which-inreach-device-is-right-for-you/), [REI listing](https://www.rei.com/product/C06373/garmin-inreach-mini-3-plus); price quoted as USD/EUR 499 in a Garmin forum post and GBP 439.99 / USD 499.99 in listings — [Garmin forum](https://forums.garmin.com/outdoor-recreation/inreach/f/inreach-mini-3-plus/427662/mini-3-or-mini-3-which-one-should-i-choose-or-perhaps-a-mini-2)
- OutdoorGearLab recommends the Messenger Plus over the Mini 3 Plus, saying the Mini 3 Plus lacks the battery and antenna upgrades of other models — [OutdoorGearLab](https://www.outdoorgearlab.com/reviews/camping-and-hiking/personal-locator-beacon/garmin-inreach-mini-3-plus)
- **Garmin GPSMAP 67i (handheld GPS + inReach):** 230 g; 6.2 x 16.3 x 3.5 cm; ~180 h battery in standard mode, up to 425 h in expedition mode with inReach; launch price EUR 650; seen at EUR 589 as a clearance ("Ausverkauf") price vs EUR 649.99 — [mhzoutdoor](https://mhzoutdoor.com/de/products/garmin-gpsmap-67i-010-02812-01-0753759308643), [Digitec](https://www.digitec.ch/de/s1/product/garmin-gpsmap-67i-outdoor-navigation-25009350), [Transa](https://transa.ch/en/p/garmin-gpsmap-67i-315074-001)
- **Superseded note:** Garmin's current "which inReach" guide no longer lists the GPSMAP 67i; it lists a **GPSMAP H1i Plus** (3.5-inch hybrid touchscreen with buttons, TopoActive maps, photo/voice/text messaging, up to 145 h with all satellite systems + multi-band) and **Montana 710i/760i** (5-inch, TopoActive + City Navigator, powered mounts, aimed at "off-roading, overlanding") — [Garmin UK blog](https://www.garmin.com/en-GB/blog/which-inreach-device-is-right-for-you/)
- **Ocean Signal rescueME PLB1 (top pick PLB):** 116 g; 77 x 51 x 32.5 mm; 7-year battery storage life; EUR 379.00 incl. VAT at German chandler Toplicht — [Toplicht](https://www.toplicht.de/en/safety-vhf-radio/distress-beacons/plb/9478/ocean-signal-rescueme-plb1), [SeaHelp](https://www.sea-help.eu/technik/plb-vs-epirb-sicherheit-notfall/)
- PLB1 battery replacement at an authorised service centre costs roughly USD 100–150 including test and seal change — [HikingGuy review](https://hikingguy.com/hiking-gear/acr-ocean-signal-rescueme-plb1-review/)
- **Ocean Signal rescueME PLB3 (runner-up PLB):** 190 g; 5-year battery; adds AIS man-overboard signal and Return Link Service (confirmation that the alert was received) to 406 MHz; GBP 529.95 (RRP GBP 600.02) at Force4 — [Force4](https://www.force4.co.uk/item/Ocean-Signal/PLB3-AIS-and-EPIRB-PLB/74ZV), [Ocean Signal PLB3 spec booklet](https://oceansignal.com/wp-content/uploads/2023/11/PLB3_SpecBooklet.pdf)
- **Iridium 9575 Extreme (optional voice layer):** 247 g; 14 x 6 x 2.7 cm; ~30 h standby; typical price USD 1,200–1,500 — [ts2.tech satellite-phone guide](https://ts2.tech/de/der-ultimative-satellitentelefon-ratgeber-2025-die-besten-modelle-fur-kommunikation-auserhalb-des-netzes-im-vergleich/); Tom's Guide hands-on reported standby "up to 45 hours" (conflict) — [Tom's Guide](https://www.tomsguide.com/uk/us/iridium-9575-extreme,news-15230.html); new EU bundles with prepaid SIM seen at about EUR 1,519 to over EUR 2,000 on eBay.de (offers, not list prices) — [eBay.de listing](https://www.ebay.de/itm/116422193318)

### Inferences
- **Recommended combination (≈0.46 kg total):** (1) inReach Messenger Plus, dash/cab-mounted on USB power, paired to the nav tablet for typing — 117 g; (2) GPSMAP 67i or its successor H1i Plus as the handheld that leaves with whoever walks out — 230 g, doubles as the backup GPS in section 5 so no extra item; (3) rescueME PLB1 in the grab bag — 116 g. Rationale: two independent networks (Iridium two-way + Cospas-Sarsat one-way), three independent batteries, and the family can split into two parties each holding an SOS device. Each inReach device needs its own plan.
- The PLB3's extras are marine-oriented (AIS is only heard by nearby vessels); on land the PLB1 is lighter (116 g vs 190 g), cheaper and has longer battery storage life (7 vs 5 years). Return Link confirmation is the only PLB3 feature of real use inland.
- A sat phone is the weakest value per euro here: Starlink Mini gives voice/video via Wi-Fi calling when parked and the inReach gives two-way text anywhere. Keep it as the "runner-up layer" for users who want live voice to rescuers while on the move.
- Mount: Messenger Plus on the dash/A-pillar with clear sky view (Iridium needs sky); PLB in a marked pouch in the cab grab bag, not in the canopy.

### Gaps
- Garmin inReach subscription prices in EUR (2026 plan names/prices) — not retrieved. From memory the tiers are Enabled / Essential / Standard / Premium at roughly EUR 10 / 18 / 35 / 60 per month plus a one-off activation fee **[UNVERIFIED]**.
- GPSMAP H1i Plus weight, EUR price and EU availability — not retrieved; it appears to be the 67i's successor, so the report writer should present the 67i as "superseded / clearance".
- ZOLEO, Iridium GO! exec, Thuraya, ACR ResQLink: no data retrieved (search budget). From memory: ZOLEO ≈150 g, text-only; Iridium GO! exec ≈1.2 kg Wi-Fi hotspot with voice + slow data; Thuraya is a geostationary system needing a clear view to the south-east in Iberia; ACR ResQLink 410 RLS is the direct PLB1 competitor with Return Link **[all UNVERIFIED]**.
- Iridium airtime costs and EU list price of the 9575 — not retrieved.

---

## 3. Vehicle-to-vehicle and family radios (hardware only): PMR446, CB, amateur dual-band, mesh

### Takeaway
Four small layers cover everything: IP67 PMR446 handhelds for the family around camp (Motorola TLKR T92 H2O, ~246 g each), an ultra-compact multi-norm CB for convoy/trucker contact (President Bill II+, 320 g), a 50 W dual-band mobile for long-range voice/APRS (Yaesu FTM-510DE, ~1.4 kg, EUR 599), and 868 MHz Meshtastic nodes for text/position when everything else is down. Antenna picks, handheld ham units and rugged "professional" PMR446 alternatives could not be researched.

### Cited Findings
**PMR446**
- **Motorola TLKR T92 H2O (top pick):** IP67 (30 min at 1 m), floats per product positioning, PMR446, "up to 10 km" claimed range, 16 channels + 121 codes per Motorola's datasheet; 246 g per Motorola's current page (older sheet: 233 g with battery); up to 17 h on supplied NiMH pack, ~23 h on 3x AA; twin-pack EUR 86.99–111.12 at German/Austrian retailers — [Motorola Solutions](https://www.motorolasolutions.com/de_xc/products/consumer-two-way-radios/t92.html), [heise Preisvergleich](https://preisvergleich.heise.de/motorola-tlkr-t92-h2o-a1446165.html?va=b)
- Motorola T82 Extreme is only IPX4; Midland G10 Pro is IP54; a Dynascan rugged IP67 PMR446 unit was listed at GBP 49.99 — [Onedirect waterproof radios](https://www.onedirect.co.uk/walkie-talkies/waterproof)

**CB**
- **President Bill II+ (top pick):** ultra-compact AM/FM mobile, 102 x 25 x 100 mm, 320 g (Wimo listing for Bill II+) — [Wimo](https://www.wimo.com/de/president-bill-2-plus); the earlier Bill II VOX was EUR 119.00 at Wimo and is no longer available there (i.e. superseded by the II+) — [Wimo](https://www.wimo.com/de/president-bill-2); Bill II ASC seen at EUR 114.90 — [eBay.de](https://www.ebay.de/p/10058808416)
- Bill II family: 4 W RF output, SO-239 antenna socket, 50 ohm — [RigPix](https://rigpix.com/cbfreeband/president_billiifcc.htm)
- **President McKinley EU (runner-up, adds SSB):** AM/FM/SSB, 12/24 V, ~1.5 kg; EUR 189 (eBay offer) to EUR 348.99 (Conrad, McKinley ASC) — [eBay.de](https://www.ebay.de/itm/282638088680), [Conrad McKinley manual](https://asset.conrad.com/media10/add/160267/c1/-/gl/003124888ML00/upute-za-rukovanje-3124888-president-mc-kinley-txpr600-cb-radio-stanica.pdf)

**Amateur dual-band mobile**
- **Yaesu FTM-510DE ASP (top pick):** C4FM digital/FM 144/430 MHz dual-band mobile, 55 W VHF / 50 W UHF; EUR 599.00 incl. VAT at Wimo; ~1.40 kg; controller 156 x 64 x 59 mm; current draw ~0.5 A receive, ~11 A transmit (DX Engineering lists 12 A max for the DR variant) — [Wimo](https://www.wimo.com/es/yaesu-ftm-510de), [RigReference](https://www.rigreference.com/rigs/6639-ftm-510-asp), [DX Engineering](https://www.dxengineering.com/part/yaesu/ftm-510drasp/8509497)

**Mesh messengers**
- Europe needs 868 MHz hardware set to the EU_868 region; some listings are 915 MHz only — [SDRstore.eu setup guide](https://www.sdrstore.eu/meshtastic-setup-guide-beginners-lora-regions-channels-antennas-range-first-message/)
- **LILYGO T-Deck Plus** is named "best handheld-style Meshtastic communicator" (keyboard, colour screen, GPS on Plus variant — works without a phone); EU store T-Deck listing ~EUR 134.27 (price string on page was malformed; verify); **SenseCAP T1000-E** card tracker is IP65 with GPS; **RAK WisMesh Tag** IP66, 1,000 mAh; **LILYGO T-Beam Supreme** ~EUR 84.54; RAK WisMesh Repeater / SenseCAP Solar Node are the fixed-relay options — [SDRstore.eu 2026 guide](https://www.sdrstore.eu/best-meshtastic-devices-2026-handhelds-trackers-base-stations/)
- One 2026 guide rates the T1000-E best overall but notes sealed card devices trade range for convenience; community testers in Europe report ~100 km line-of-sight links on EU868 with an external antenna on a T-Beam Supreme (best case, not typical) — [computingforgeeks](https://computingforgeeks.com/best-meshtastic-device/), [dev.to board comparison](https://dev.to/noperai42eng/best-meshtastic-boards-2026-t-beam-vs-heltec-vs-rak-tested-4ok6)

### Inferences
- **Suggested set and where it goes:** 4x T92 H2O (one per person; chargers in the cab) ≈ 0.98 kg; Bill II+ under-dash or overhead console (it is the size of a paperback) ≈ 0.32 kg + antenna; FTM-510DE body under the rear seat with the detachable head on the dash ≈ 1.4 kg + antenna; 1x T-Deck Plus in the cab + 2–3 T1000-E cards carried by family members + optionally one node with an external 868 MHz antenna on the canopy rack as the truck "base".
- **Range expectations [UNVERIFIED — background knowledge]:** PMR446 (0.5 W, fixed antenna) realistically 0.5–2 km in forest/hills, 3–5+ km line-of-sight; CB 4 W mobile-to-mobile roughly 5–15 km depending on antenna and terrain; 50 W VHF/UHF mobile 20–50 km simplex from high ground and much further through repeaters; Meshtastic handheld-to-handheld 1–5 km in terrain, tens of km line-of-sight.
- A single SSB-capable CB (McKinley) is only worth its extra 1.2 kg if the family will actually use long-range 27 MHz SSB; for a truck that mostly travels alone the Bill II+ is the payload-rational choice.
- Antennas [UNVERIFIED]: on a Tundra with an aluminium canopy, the cleanest layout is a bonnet/fender-lip or cab-roof NMO mount for the dual-band antenna and a stainless whip on a front-of-bed/rack bracket for CB, both kept below the rooftop-tent line; the canopy roof is a usable ground plane if bonded.

### Gaps
- CB and ham antenna models, mounts, weights and prices (Sirio, President, Diamond, Comet) — not researched (search budget).
- Handheld ham (Yaesu FT5DE, Icom ID-52E Plus, Kenwood TH-D75E) — not researched; no price/weight data.
- "Best rugged" professional-grade PMR446 alternatives (Kenwood TK-3701D, Motorola XT420/XT460, Midland G18 Pro) — searched once, no usable data returned.
- goTenna: no data retrieved; consumer goTenna Mesh is, to my knowledge, discontinued and not on EU bands **[UNVERIFIED]**.
- Weights for T-Deck Plus / T1000-E / CB receive-current draw — not found.
- President Bill II+ EUR price (Wimo page blocked) — the EUR 115–119 figures above are for the Bill II / Bill II ASC.

---

## 4. Mobile data (5G/LTE router + MIMO antenna, eSIM) and emergency broadcast receiver

### Takeaway
The Teltonika RUTM50 is a strong sourced pick for the router: 519 g, 9–50 V DC direct from the house battery, and only ~3.6 W idle / 4.5 W typical / 9.1 W max at 12 V. Pair it with a Poynting MIMO-3-V2-17 7-in-1 roof antenna (4x4 cellular + 2x2 Wi-Fi + GNSS), which matches the router's port count. The emergency broadcast receiver could not be researched this session.

### Cited Findings
- **Teltonika RUTM50 (top pick):** 5G dual-SIM router; 132 x 44.2 x 95.1 mm; 519 g; 9–50 V DC input; kit PSU 18 W — [Teltonika RUTM50 flyer](https://teltonika-networks.com/cdn/products/2023/08/64dde8dc736070-20865391/flyer/rutm50-flyer-2023-v12.pdf), [Mouser](https://www.mouser.ca/teltonika-rutm50-5g-routers)
- **RUTM50 measured power at 12 V:** 3.07 W idle without SIM; 3.57 W idle with mobile data on; 4.5 W with mobile data + 1 LAN device; 9.11 W at maximum load (5G NSA max speed, 5 LAN devices, Wi-Fi transfer, GPS on, USB device) — [Teltonika wiki, RUTM50 Power Consumption](https://wiki.teltonika-networks.com/view/RUTM50_Power_Consumption)
- RUTM50 US price USD 569 (list USD 599) — [5Gstore comparison](https://5gstore.com/compare/peplink-max-br1-pro-cat-20-vs-teltonika-rutm50/11472-20570)
- eSIM appears in the datasheet of the sibling **Teltonika RUTC50**, not in the RUTM50 snippets seen; a RUTM50 datasheet v1.23 dated 15 June 2026 exists and should be checked for eSIM — [RUTC50 datasheet](https://teltonika-networks.com/cdn/products/2024/03/65e573928e5f58-11603758/datasheet-pdf/rutc50-datasheet-v13.pdf), [RUTM50 datasheet at Farnell](https://www.farnell.com/datasheets/4785166.pdf)
- **Peplink MAX BR1 Pro 5G (runner-up):** Wi-Fi 6, one embedded 5G modem (NSA & SA sub-6), ships with a 12 V 2 A supply, 4x cellular + 2x Wi-Fi + 1x GPS antennas in the box; power, weight and SIM/eSIM details are not on the product page — [Peplink](https://www.peplink.com/products/max-br1-pro-5g/)
- **Poynting MIMO-3-V2-17 (top pick antenna):** 7-in-1 transport/automotive antenna, 617–7200 MHz, 4x4 LTE/5G MIMO (~6 dBi), 2x2 Wi-Fi MIMO, GPS/GLONASS; black "-B" variant available; GBP 231.28 ex VAT / GBP 277.54 inc VAT in the UK; also listed by EU retailer Galaxus (price not retrieved) — [NetXL](https://www.netxl.com/vehicle-antennas/poynting-mimo-3-v2-17-7-in-1-transportation-and-automotive-antenna.md), [Broadbandbuyer](https://www.broadbandbuyer.com/products/46246-poynting-a-mimo-3-v2-17-b/specifications/), [Galaxus NL](https://www.galaxus.nl/en/s1/product/poynting-antennas-5glte-automotivenaval-a-mimo-0003-v2-17-b-black-sma-m-rpsma-adapter-5g-network-ant-25047307), [5Gstore](https://5gstore.com/product/21330_7-in-1_transportation_automotive_antenna_617_7200_mhz_4x4_lte5g_mimo_6dbi_2x2_wi-fi_mimo_65dbi_gpsglonass_21dbi_black_radome.html)
- One US retailer lists the 7-in-1 Poynting MIMO-3-17 at about 5.8 x 9.9 x 5 in and 3.75 lb (≈1.7 kg, presumably with cable tails; not confirmed against a Poynting datasheet) — [Wilson Amplifiers](https://wilsonamplifiers.com/poynting-mimo-3-17-7-in-1-transportation-automotive-antenna-4x4-lte-2x2-wifi)
- **Poynting MIMO-3-V2-15 (runner-up antenna):** 5-in-1 (2x cellular, 2x Wi-Fi, 1x GNSS) — [NetXL](https://www.netxl.com/vehicle-antennas/poynting-mimo-3-v2-15-transportation-and-automotive-omni-mimo-antenna.md)

### Inferences
- **Why RUTM50 over Peplink:** documented single-digit-watt draw, 9–50 V input (no converter), 519 g, and a fraction of the Peplink's price; Peplink's advantage (SpeedFusion bonding/failover with Starlink) matters more for people working full-time on the road. With "price no object", the Peplink is still a legitimate pick if automatic Starlink+5G bonding is wanted; I could not verify its weight/power.
- **Daily energy:** router left on 24 h at ~4.5 W ≈ 108 Wh/day (≈ 9 Ah at 12 V); worst case ≈ 220 Wh/day.
- **Install:** router inside the canopy electrical bay or behind the rear seat, fed from a fused 12 V house-battery circuit; antenna through-bolted on the canopy roof ahead of the rooftop tent (needs a hole, metal roof acts as ground plane), cable tails kept short. The router's WAN port can take the Starlink Mini's Ethernet for automatic failover between cellular and satellite **[UNVERIFIED configuration detail]**.
- **eSIM approach [UNVERIFIED]:** two physical SIM slots → one Portuguese home data SIM + one EU-roaming data SIM (or a physical-SIM-format eSIM adapter card if the router lacks native eSIM); keep phone-based travel eSIMs as a third path.

### Gaps
- **Emergency broadcast receiver (AM/FM/DAB+/shortwave/SSB, crank/solar) — NOT researched; search budget ran out.** Candidate models to verify: Tecsun PL-990x (SSB shortwave portable), Sangean MMR-99 DAB (crank/solar DAB+/FM), Eton Elite Executive / Eton Sidekick **[UNVERIFIED — no specs, weights or prices retrieved]**. Report writer should mark this item as "to be confirmed".
- EUR street prices for RUTM50, Peplink BR1 Pro 5G and the Poynting antenna — not found (only USD/GBP).
- Peplink BR1 Pro 5G weight, power draw, eSIM support — not on the product page fetched.
- Whether the current RUTM50 revision has eSIM — unconfirmed.
- Poynting antenna weight per manufacturer datasheet — not confirmed.

---

## 5. Navigation: in-dash/tablet, apps and offline maps, handheld backup, paper, dashcam

### Takeaway
A rugged 10-inch Android tablet (Samsung Galaxy Tab Active5 Pro, ~680 g, ~EUR 800–900) on a RAM mount is the most flexible primary navigator and doubles as the keyboard/screen for inReach, Starlink and Meshtastic; the Garmin Tread 2 Overland (8-inch, 627 g, ~EUR 1,000) is the dedicated-device runner-up. The Trans Euro Trail offers free GPX tracks through Portugal and Spain. Mapping-app comparison, paper maps and dashcam power figures could not be researched.

### Cited Findings
- **Samsung Galaxy Tab Active5 Pro (top pick):** 680–683 g, 10.2 mm thick; list price around EUR 800 (Notebookcheck) to about EUR 900 (GSMArena); reviewed as a long-lasting rugged tablet with a replaceable battery and 8 years of updates — [GSMArena](https://www.gsmarena.com/samsung_galaxy_tab_active5_pro-13790.php), [Notebookcheck review](https://www.notebookcheck.net/Samsung-Galaxy-Tab-Active5-Pro-review-Long-lasting-tablet-with-8-years-of-updates-and-a-replaceable-battery.1046345.0.html)
- **Garmin Tread 2 Overland Edition (runner-up):** 8-inch; about 627 g; 20.6 x 13.7 x 2.8 cm; US MSRP USD 999.99; turn-by-turn road navigation for Europe, Middle East and Africa; preloaded off-road topographic maps; premium layers (e.g. additional country topo maps) need an Outdoor Maps+ subscription — [Garmin newsroom](https://www.garmin.com/en-US/newsroom/?p=5663), [Scheels listing](https://www.scheels.com/p/3816-010-03021-00/)
- Tread 2 Overland EU price: EUR 819.66 excluding VAT at Italian retailer Motostorm; also stocked by Galaxus across EU countries (price not retrieved; shipping weight 1.66 kg with accessories) — [Motostorm](https://www.motostorm.it/en/accessories/navigators/garmin-tread-2-overland-edition-navigator.html), [Galaxus DE](https://www.galaxus.de/en/s4/product/garmin-tread-2-overland-edition-8-gps-navigation-59291675)
- Garmin now also lists the Montana 710i/760i (5-inch, TopoActive + City Navigator maps, powered mounts, built-in inReach) as its overlanding/off-road handheld — [Garmin UK blog](https://www.garmin.com/en-GB/blog/which-inreach-device-is-right-for-you/)
- **Handheld backup GPS:** Garmin GPSMAP 67i — 230 g, 180 h standard / 425 h expedition battery, EUR 589 clearance (see section 2) — [mhzoutdoor](https://mhzoutdoor.com/de/products/garmin-gpsmap-67i-010-02812-01-0753759308643)
- **Trans Euro Trail (TET):** ~100,000 km GPX route "from the edge of Africa to the Arctic Circle", free of charge for personal non-commercial use, GPX format only, covers Portugal and Spain among ~38 countries; created by an adventure-motorcycle community; accuracy not guaranteed, trails vary widely and can close at short notice; users are advised to download the latest country GPX shortly before travel — [transeurotrail.org](https://transeurotrail.org/)
- **Dashcam — Viofo A329S (top pick):** named best all-around dash cam for 2026 by Vortex Radar; 3-channel version USD 499.99; Tom's Guide praises video quality but calls the price a hurdle — [Vortex Radar best dash cams](https://www.vortexradar.com/best-dash-cams/), [Tom's Guide](https://www.tomsguide.com/vehicle-tech/the-viofo-a329s-is-an-outstanding-dash-cam-with-fantastic-video-quality-but-the-price-is-a-big-hurdle)
- **Dashcam runner-up — BlackVue Elite 9 2CH:** USD 499.99, regarded as the best cloud-connected option — [BlackboxMyCar](https://www.blackboxmycar.com/blogs/news/tagged/sales-and-deals)

### Inferences
- Motostorm's EUR 819.66 ex-VAT implies roughly EUR 1,000 including Italian 22% VAT for the Tread 2 Overland — consistent with the USD 999.99 MSRP.
- **Why tablet first:** one 680 g device runs several offline map apps side by side, shows TET/Wikiloc GPX, and serves as the typing/display terminal for the inReach Messenger Plus, Starlink, Meshtastic and the router — more function per kg than a single-purpose 627 g navigator. The Tread 2's advantages are sunlight-readable hardware, zero setup and built-in road + topo routing.
- **TET caveat for this truck:** it is a motorcycle route; a full-size Tundra with canopy and rooftop tent will not fit every section (width, overhanging trees, technical single-lane tracks) — use it as a source of candidate tracks, not as a through-route.
- Mount: RAM-style tablet cradle on a seat-rail or dash base, passenger-side so it does not block airbags or the factory 14-inch screen; USB-C PD feed from the house battery **[mount model UNVERIFIED]**.
- The GPSMAP 67i/H1i Plus doubles as the second inReach (section 2), so the handheld backup adds no extra weight.

### Gaps
- **Mapping apps and offline maps — NOT researched (search budget).** From background knowledge, to be verified: onX Offroad map coverage is US/Canada-focused and not useful in Europe; Gaia GPS has worldwide topo + satellite layers downloadable offline with Premium; OsmAnd (full offline OSM vector maps, contour lines, offline routing, one-off/low-cost) and Locus Map 4 (Android, strong offline raster/vector + national topo sources) are the usual European overlanding picks; Guru Maps is the simple offline-OSM option; Wikiloc is the dominant track-sharing platform in Portugal/Spain **[all UNVERIFIED]**.
- RAM Mounts part numbers, weight and price for the Tab Active5 Pro — search returned nothing.
- Paper maps/atlas and compass (e.g. Michelin Spain & Portugal atlas, Portuguese military 1:25,000 / Spanish IGN sheets, Silva/Suunto baseplate compass) — not researched **[UNVERIFIED suggestions]**.
- Dashcam weight, driving/parking power draw (W) and EUR prices — not found (Vortex Radar review page blocked). Typical 2–3 channel 4K units draw roughly 5–8 W while driving **[UNVERIFIED]**.
- Tab Active5 Pro battery life, charging draw and 5G band list — not retrieved.

---

## 6. Fire and gas safety (extinguishers, blanket, CO/LPG/smoke alarms, wildfire readiness)

### Takeaway
Carry three complementary extinguishers rather than one big one: a 1 L AVD (vermiculite) unit beside the LiFePO4/electrical bay, a 100-second aerosol stick (Fire Safety Stick FSS100 / Element E100, ~0.36 kg) within the driver's reach, and a conventional general-purpose unit for fuel/cooking fires. For gas, a hard-wired Thitronik G.A.S.-pro with LPG and CO sensors draws about 1 W continuously. Smoke alarm, fire blanket and wildfire masks/goggles were not researched.

### Cited Findings
- **AVD (Aqueous Vermiculite Dispersion) — lithium-battery agent:** applied as a mist; vermiculite platelets dry and bind into an oxygen barrier over the cells — [Ocean Safety Sea-Fire AVD sales sheet](https://www.oceansafety.com/wp-content/uploads/2023/09/SEAF002_Sales_Sheet-AVD_v12_comp.pdf)
- **Sea-Fire AVD 1 L portable (top pick for battery bay):** EUR 169.90 incl. tax at French chandler Comptoir Nautique — [Comptoir Nautique](https://en.comptoirnautique.com/fire-extinguisher/70181-sea-fire-avd-portable-fire-extinguisher-for-lithium-battery.html)
- **Lith-Ex 1 L AVD (same agent, alternative brand):** EUR 114.67 ex VAT / EUR 141.04 incl. VAT at one seller (temporarily out of stock when seen; exact seller page not confirmed) — [Simply Extinguishers listing](https://simplyextinguishers.co.uk/1-litre-lith-ex-fire-extinguisher)
- AVD unit weights: 500 ml aerosol 0.69 kg; 2 L unit 3.9 kg; a 1 L unit carries a 3A rating — [RS PRO 0.5 L](https://no.rs-online.com/web/p/fire-extinguishers/0336771), [RS PRO 2 L](https://uk.rs-online.com/web/p/fire-extinguishers/0336774), [RS PRO 1 L](https://ie.rs-online.com/web/p/fire-extinguishers/0336773)
- One AVD supplier itself notes there is no test standard for extinguishing lithium batteries — [Fire Protection Online, Lith-Ex 1 L](https://www.fireprotectiononline.co.uk/1-litre-lith-ex-fire-extinguisher)
- **Fire Safety Stick FSS100 (top pick, cab):** 330 x 40 mm, 365 g, minimum 100 s discharge; GBP 89.00 ex VAT / GBP 106.80 inc VAT — [Woodway Engineering](https://www.woodwayengineering.co.uk/product/fire-safety-stick-fss100-tts/)
- **Element E100 (runner-up, same technology):** 33 cm x 3.2 cm, 360 g, 100 s discharge; about USD 119.95; sold in Germany via eBay.de — [BimmerWorld](https://www.bimmerworld.com/About-Us/Racing-Fire-Systems/Element-E100-Fire-Extinguisher.html), [Tractor Supply](https://tractorsupply.com/tsc/product/element-fire-extinguishers-e100-light-weight-fire-extinguisher), [eBay.de](https://www.ebay.de/itm/255886919214)
- **Thitronik G.A.S.-pro (top pick gas alarm):** detects propane/butane (LPG) and narcotic gases, CO with optional sensor; 12/24 V DC; about 80 mA per sensor; 3 sensor inputs; about 140 g; 100 x 90 x 40 mm — [Thitronik](https://www.thitronik.de/en/products/product/gas-pro/)
- G.A.S.-pro with one sensor EUR 159.00 at Reimo; add-on CO sensor EUR 99.00, ~6 mA at 12 V, 80 g, 49 x 19 x 71 mm, 4 m cable — [Reimo G.A.S.-pro](https://reimo.com/en/camping-shop/caravan-security-motorhome-security-campervan-security/caravan-gas-alarm-motorhome-gas-alarm/15895/gas-alarm-device-g.a.s.-pro-k.o.-and-gas-alarm-incl.1-sensor), [Reimo CO sensor](https://reimo.com/en/camping-shop/caravan-security-motorhome-security-campervan-security/caravan-gas-alarm-motorhome-gas-alarm/15899/additional-gas-warning-sensor-co-g.a.s.-pro-and-pro-iii)
- **Runner-up gas alarm:** Thitronik G.A.S.-pro III, EUR 245 — [promobil](https://www.promobil.de/gaswarner-wohnmobil-schutz-gas/)
- **Mounting positions (manufacturer):** LPG sensor on a vertical surface about 10–30 cm above the floor, below sleeping areas, away from heater outlets and batteries; CO sensor as high as possible, ideally near the ceiling — [Thitronik](https://www.thitronik.de/en/products/product/gas-pro/)

### Inferences
- **Power:** G.A.S.-pro with one LPG sensor + one CO sensor ≈ 86 mA at 12 V ≈ 1.0 W ≈ 25 Wh/day continuous.
- **Extinguisher layout (weights partly estimated):** (a) FSS100, 0.365 kg, clipped at the driver's seat base — no pressure vessel, no residue, long discharge, good first response to an engine-bay or electrical fire; (b) AVD 1 L, est. ~1.8–2.0 kg by interpolation between the 0.69 kg (0.5 L) and 3.9 kg (2 L) units, bracketed inside the canopy door next to the house battery/inverter; (c) a general-purpose 2 kg ABC powder or 2 L foam/water-mist unit, est. ~3.5 kg, at the kitchen/tailgate side for petrol-heater, stove-fat and brush fires **[item (c) model, weight and price UNVERIFIED — not researched]**.
- LiFePO4 is the most thermally stable common lithium chemistry and the Tundra i-FORCE MAX traction pack is, to my knowledge, a small NiMH battery **[UNVERIFIED]**, so the likeliest fires on this truck are still fuel, cooking, electrical wiring and vegetation under the exhaust — AVD is the specialist backup, not the main extinguisher.
- Aerosol sticks suppress flame but give little cooling, so they do not stop a battery in thermal runaway; that is the reason to carry AVD as well **[UNVERIFIED reasoning from general principles]**.
- Rooftop tent: fabric tents make hard-wired sensors impractical; a small battery CO alarm hung in the tent whenever the petrol heater ducts into it is the practical answer **[model UNVERIFIED]**.

### Gaps
- **Not researched (search budget): fire blanket, smoke alarm suited to a canopy/tent, standalone battery CO alarm, water-mist and F-500/foam extinguishers, wildfire respirators (FFP3/P100) and sealed goggles incl. child sizes.** Leads to verify: Ei Electronics / FireAngel / Kidde 10-year sealed CO and smoke alarms; 1.2 x 1.8 m EN 1869 fire blanket (~0.6–1 kg); FFP3 valved respirators (e.g. 3M Aura 9332+) plus small-size FFP2/FFP3 for children, and indirect-vent or sealed goggles (Bolle, uvex); note particulate masks do not remove CO or other gases **[all UNVERIFIED]**.
- EUR prices for Fire Safety Stick / Element E100 at EU shops — only GBP/USD found.
- Exact weight of a 1 L AVD unit; EU (non-UK) stockists of Lith-Ex.
- Independent test evidence for aerosol sticks vs. conventional extinguishers — not retrieved.

---

## 7. Medical: first-aid/trauma kit, paediatric module, medication categories, diagnostics, AED, reference, hot/cold items

### Takeaway
Build the kit in layers from EU sources: a large general kit (Lifesystems Mountain Leader Pro, 1.13 kg, 87 items) plus a bleeding-control module (CAT Gen 7 ~EUR 58, Celox Rapid ~EUR 70, Israeli bandage — or the ready-made Reecoil Deploy kit at EUR 263). Wilderness-medicine opinion on carrying an AED is split and no lightweight EU model could be verified. Paediatric module, medication categories, dental kit, diagnostics and reference book could not be researched from NOLS/WMS/Red Cross sources this session.

### Cited Findings
- **Lifesystems Mountain Leader Pro (top pick, general kit):** 87 items; 1,130 g; 290 x 190 x 110 mm; designed for groups of 1–16 on serious expeditions, trekking or remote travel; CE-approved contents with QuickFind layout; contents include blister plasters, fabric plaster strips, wound-closure strips (6 in UK kit, 9 in EU kit), eye-pad dressing; GBP 73.94 (RRP GBP 86.99) in the UK; sold in the EU by Outnorth (EUR price not retrieved) — [NHBS](https://www.nhbs.com/lifesystems-mountain-leader-pro-outdoor-first-aid-kit), [Mountain Warehouse](https://www.mountainwarehouse.com/p/mc78b5/lifesystems/mountain-leader-pro-first-aid-kit/), [Outnorth](https://www.outnorth.com/int/brands/lifesystems/mountain-leader-pro-first-aid-12975-P103175)
- **Bleeding-control components at an EU (Finnish) retailer:** C-A-T Gen 7 tourniquet EUR 57.98 (campaign price); Celox Rapid haemostatic Z-fold gauze EUR 69.81; Celox haemostatic granules 15 g EUR 44.93; own-brand "Responder" emergency bandages EUR 9.90–12.90 — [varuste.net](https://varuste.net/en/c6089/plasters-and-hemorrhage-control)
- **Ready-made trauma module — Reecoil Deploy Trauma Kit:** C-A-T Gen 7 (orange), 4-inch emergency (Israeli) bandage, wound-packing gauze (Celox Rapid or QuikClot Combat Gauze), nitrile gloves; EUR 263.04 incl. VAT; 3 in stock at the Brno (Czech) store when checked, Dec 2026 — [Skyman.cz](https://www.skyman.cz/en/p/first-aid-kit-reecoil-deploy-trauma-kit)
- **AED — opinion is split:** a wilderness-medicine editorial says AEDs have saved lives in back- and front-country but their utility "is not universal to all situations" and warns against routine inclusion creeping into a standard — [AED in Wilderness Medical Kits (PDF)](https://www.whitewaterguidebook.com/wp-content/uploads/2023/06/AED-Wilderness-Medical-Kits.pdf); overland-travel outlets argue they are worth the cost — [Outback Travel Australia](https://outbacktravelaustralia.com.au/destinations-safety-issues/why-you-should-pack-a-portable-defibrillator/); forum advice on Expedition Portal prioritises wilderness-first-responder training — [Expedition Portal thread](https://expeditionportal.com/forum/threads/aed-for-expedition-use.136030/)
- A mainstream "portable" AED, the Philips HeartStart OnSite, weighs about 5.34 lb (≈2.4 kg) with slim case (affiliate-style review, treat with caution) — [Kayak Cambria](https://kayakcambria.com/best-portable-aed-machines-for-travel/); newer pocket-class units exist (HeartHero "Elliot" reviewed by The Great Outdoors; St John "Pocket AED") — [TGO review](https://www.thegreatoutdoorsmag.com/review/hearthero-elliot-aed-review/), [We Are Explorers](https://weareexplorers.co/st-john-pocket-aed/)

### Inferences
- **Recommended structure (weights estimated except where sourced):** (1) Mountain Leader Pro as the base, 1.13 kg; (2) two bleeding-control sets — one in the cab, one in the walking pack — each with CAT Gen 7, Israeli bandage, haemostatic gauze, gloves, shears (≈0.35–0.45 kg each, component cost ≈ EUR 140–150 each from varuste.net prices, or EUR 263 ready-made); (3) add-on module; (4) paediatric module; (5) medication pouch; (6) diagnostics. Whole medical load plausibly 4–5 kg **[estimate]**.
- **Add-on contents the brief asks about [UNVERIFIED as a sourced list — standard practice, not retrieved from NOLS/WMS/Red Cross this session]:** SAM splint (36-inch) + triangular bandages; hydrogel burn dressings and cling film; wound closure strips/skin glue and irrigation syringe; sterile saline eye-wash pods; tick remover card/tweezers and fine-point tweezers; insect-sting relief and suction-free bite care (compression bandage for snakebite immobilisation); chest seals; CPR face shield; nitrile gloves; foil blankets.
- **Paediatric module [UNVERIFIED]:** child-size versions of consumables (small plasters, child pulse-oximeter probe/finger fit, oral syringes and dosing spoons), paediatric formulations of fever/pain relief and antihistamine, oral rehydration salts, child-size CPR mask, digital thermometer; note a CAT Gen 7 may not tighten on very small limbs — carry extra pressure bandages/haemostatic gauze for small children.
- **Medication categories for 3 months (categories only) [UNVERIFIED]:** pain/fever relief; anti-inflammatories; antihistamines (oral + topical); anti-diarrhoeal and oral rehydration salts; anti-emetic/motion sickness; antacid/reflux; laxative; antiseptic and antibiotic/antifungal topicals; hydrocortisone cream; eye and ear drops; cough/cold/decongestant; burn gel; altitude and personal regular medicines with a 3-month reserve; any physician-directed emergency medicines (e.g. for severe allergy) per family needs.
- **Diagnostics [UNVERIFIED models]:** digital thermometer, fingertip pulse oximeter, automatic upper-arm BP cuff — together ≈0.4 kg. **Dental:** temporary filling/cap cement kit and dental wax ≈0.05 kg. **Hot/cold:** one breathable emergency bivvy per person (≈0.15–0.25 kg each), electrolyte sachets, chemical heat packs, instant cold packs.
- **AED verdict:** not a default item for a payload-limited family truck — a conventional unit costs ~1.1–2.4 kg, the sourced wilderness-medicine view is cautious, and a defibrillator only helps if rapid advanced care follows. It becomes reasonable if any adult has known cardiac risk; then choose a ≤1.5 kg unit with child-mode pads/key. This is a judgement call the report writer should present as optional.

### Gaps
- **Not researched (search budget): NOLS / WMS / Red Cross (Cruz Vermelha) / St John recommended contents lists; paediatric guidance; medication-category guidance; dental kit; thermometer/oximeter/BP models; wilderness first-aid reference book; emergency bivvy and electrolyte products.** Leads to verify: NOLS Wilderness Medicine handbook; "Wilderness Medicine: Beyond First Aid" (Forgey); Lifesystems/SOL bivvies; Dentanurse or Lifesystems dental kit **[all UNVERIFIED]**.
- Weight and dimensions of the Reecoil Deploy kit — not listed on the retailer page.
- EUR price of Mountain Leader Pro at an EU shop; full contents list (manufacturer page returned HTTP 429).
- Lightweight AED models, weights and EUR prices with paediatric capability (HeartSine samaritan 350P/360P, Philips HS1, CellAED, HeartHero) — not verified.
- Portuguese/Iberian medical-supply retailers — none identified; the sourced shops are Finnish, Czech, UK and Norwegian.

---

## 8. Personal and site security/safety (tracker, safe, locks, lights, signalling, headlamps, searchlight)

### Takeaway
Only headlamps could be researched: the Petzl Actik Core (~88 g, 625 lm, rechargeable, red mode) is the consistent all-round pick, with astronomy reviewers favouring lamps that offer dim, directly accessible red (Fenix HM70R: 5 lm red for up to 400 h; Nitecore NU25: 68 h on low red; Orion RedBeam: red-only, dimmable). GPS tracker, safe, steering lock, motion lights, perimeter alarm, signalling items, hi-vis and searchlight were not researched.

### Cited Findings
- **Petzl Actik Core (top pick, one per adult):** about 3.1 oz (≈88 g); 625 lm max; Petzl Core Li-ion pack or 3x AAA; IPX4; long press switches to red — headlamp round-ups returned in search (spec line seen in search summary; exact originating page not confirmed) — [GearJunkie best headlamps](https://gearjunkie.com/camping/best-headlamps), [Space.com best headlamps for astronomy 2026](https://space.com/best-headlamps)
- **Fenix HM65R V2.0:** 2,200 lm, swappable 18650 cell, IP68, bright clear red light (one review; weight not found) — [Space.com best headlamps](https://space.com/best-headlamps) (attribution from search summary; page itself blocked)
- **Fenix HM70R (runner-up for adults wanting power):** 200 g with top strap; 1,600 lm white; single 5 lm red mode running up to 400 h; USB-C rechargeable; memory function avoids accidental white; 2 m impact rating — [BBC Sky at Night Magazine](https://www.skyatnightmagazine.com/top-astronomy-kit/best-red-light-head-torches)
- **Nitecore NU25:** rechargeable; red in high and low, low red runs 68 h, high 7 h 45 min; large glove-friendly buttons — [BBC Sky at Night Magazine](https://www.skyatnightmagazine.com/top-astronomy-kit/best-red-light-head-torches)
- **Orion RedBeam motion-sensing headlamp:** red-only with four dimmable levels (100/50/10/5%), no white LED so dark adaptation cannot be ruined by accident; 3x AAA; described as "made specifically for astronomy" — [BBC Sky at Night Magazine](https://www.skyatnightmagazine.com/top-astronomy-kit/best-red-light-head-torches)
- **Petzl Tactikka RGB:** red (2 lm), green and blue plus white; one button cycles colours (red is not direct-access); 3x AAA or optional Core pack. **Ledlenser MH7:** 600 lm; red needs a 3-second hold; Li-ion or 2x AA. **Black Diamond Spot 350:** dedicated red, brightness memory lets you toggle red without white. **Klarus HC3:** 37 g clip-on with two red levels — [BBC Sky at Night Magazine](https://www.skyatnightmagazine.com/top-astronomy-kit/best-red-light-head-torches)
- An astrophotography forum user notes that for astronomy the red light mostly "needs to be as not bright as possible" — low red output matters more than lumen rating — [Fred Miranda forum](https://www.fredmiranda.com/forum/topic/1936140/)

### Inferences
- **Suggested lighting set (≈0.5 kg):** 2x Petzl Actik Core for the adults (≈0.18 kg), 1–2 light child headlamps with a red mode for the kids, plus one red-only lamp (Orion RedBeam class) dedicated to astrophotography nights so nobody can flash white at the camera. Swappable Core/AAA power on the Petzl is a resilience advantage for multi-month trips.
- For astro use, pick by three criteria the sources highlight: dim red level, red reachable without passing through white, and a memory/lock function.

### Gaps
- **Not researched (search budget): vehicle GPS tracker, lockable safe, steering lock, motion lights, perimeter alarm, whistle/signal mirror, pyrotechnic vs electronic flare, hi-vis, kids' headlamps, handheld searchlight.** Leads to verify **[all UNVERIFIED]**: hard-wired LTE-M/4G tracker with backup battery (Teltonika FMC-series, PAJ, Invoxia) — note a tracker cannot report when mobile networks are down, whereas inReach tracking still works; bolt-down cab safe (≈3–6 kg, a notable payload cost) such as a console vault or cable-tethered portable safe; full-cover steering lock (Disklok class, ≈4–5 kg — heavy) vs bar-type lock (≈1.5–2 kg); PIR solar motion lights on the canopy; battery PIR perimeter alarms; pealess whistle (Fox 40), glass signal mirror; electronic LED distress flare (Ocean Signal EDF1 / ODEO class) instead of pyrotechnics; EN ISO 20471 vests for each occupant incl. child sizes; Petzl Tikkid for children; Fenix/Ledlenser/Nitecore long-throw rechargeable searchlight.
- EUR prices and EU stockists for all headlamps — not retrieved.
- Weights for Nitecore NU25/NU33, Fenix HM65R V2.0, Petzl Tikkid — not found.

---

## 9. Weather and situational awareness

### Takeaway
A Kestrel 5500 (121 g, IP67, one AA lithium for up to ~400 h) covers wind, temperature, humidity, barometric pressure/altitude trend and heat-stress in one handheld — useful for both wildfire weather and storm tracking. Lightning detectors, apps and offline strategy were not researched.

### Cited Findings
- **Kestrel 5500 Weather Meter (top pick):** measures wind speed (0.6–40 m/s), crosswind/headwind, compass direction, temperature (-29 to 70 C), relative humidity, dew point, wet bulb, station and barometric pressure (700–1100 hPa), barometric altitude, density altitude, heat stress index and wind chill; 121 g; 12.7 x 4.5 x 2.8 cm; 295 g with LiNK and vane-mount kit; one AA lithium battery, up to 400 h (less with backlight/Bluetooth); IP67 and NEMA-6; USD 379.00, Bluetooth LiNK version +USD 70 (includes vane mount), collapsible tripod +USD 99; LiNK range up to ~30 m to iOS/Android apps — [Kestrel Instruments](https://kestrelinstruments.com/kestrel-5500-weather-meter)

### Inferences
- The Kestrel doubles as the rig's barometer (pressure trend = offline storm warning) and as a fire-weather tool: the classic wildfire red-flag combination of high wind, high temperature and very low humidity can be read directly on site when no forecast is reachable. On the vane mount + tripod it can log overnight at camp (useful for astrophotography dew-point checks too).
- **Offline strategy [UNVERIFIED]:** (1) pull forecasts over Starlink/5G whenever connected and cache them (Windy and MeteoBlue both offer multi-day views; IPMA is the Portuguese national service with fire-risk maps); (2) when fully offline, request inReach weather forecasts over Iridium (paid per request on lower plans); (3) fall back on Kestrel pressure/wind/humidity trends and broadcast radio.

### Gaps
- **Not researched (search budget): lightning detector hardware, dedicated barometer, and the apps (Windy, IPMA, MeteoBlue) incl. offline/caching features and costs.**
- Kestrel 5500 EUR street price and EU stockist — not retrieved (US list price only).
- Runner-up weather meter (e.g. Kestrel 5000/3550FW fire-weather model, or cheaper pocket meters) — not researched.

---

## 10. Documents and resilience (document pouch, encrypted backup drive, cash storage, power banks)

### Takeaway
No sourced findings — this key question could not be researched because the session's web-search budget was exhausted before reaching it.

### Cited Findings
- None. (No sources were retrieved for this question.)

### Inferences
- These are low-weight items (est. under 1.5 kg in total) and low-risk choices; they will not materially change the payload or power totals below.
- The rugged tablet (section 5) can hold encrypted scans of all documents, manuals, medical references and offline maps, reducing what must be carried on paper.

### Gaps
- **Entire question unresearched.** Leads to verify **[all UNVERIFIED]**: roll-top or zip waterproof document pouch (Ortlieb Document Bag / Sea to Summit, ≈50–100 g); hardware-encrypted rugged SSD or USB key (e.g. Samsung T7 Shield with password protection, Kingston IronKey, Apricorn Aegis) ≈50–100 g; fire-resistant document bag; hidden cash pouch / small bolt-down safe shared with section 8; two 20,000–27,000 mAh USB-C PD power banks (Anker/Nitecore class, ≈0.35–0.6 kg each) so every handheld (inReach, PLB excluded, radios, headlamps, phones) can be recharged away from the truck.
- Prices, weights, EU availability — none retrieved.

---

## 11. Category totals: weight and continuous/daily power draw

### Takeaway
Sourced items add up to about 9.4 kg; with estimated weights for everything not yet verified (antennas, mounts, extinguishers, safe/lock, medical add-ons, small items) the category is roughly 30–38 kg — about 5% of the <680 kg payload. Always-on loads (router + gas alarm) are only ~5.5 W (~135 Wh/day); Starlink Mini dominates everything else at ~100–160 Wh per 4 hours or ~0.6–1.3 kWh if left on all day.

### Cited Findings
Sourced weights used in the total (sources in the sections above):
- Starlink Mini terminal 1.10 kg — [drohnen.de](https://www.drohnen.de/93001/starlink-hardware-comparison-en/)
- Garmin inReach Messenger Plus 0.117 kg — [varuste.net](https://varuste.net/de/p135291/garmin-inreach-messenger-plus)
- Ocean Signal rescueME PLB1 0.116 kg — [SeaHelp](https://www.sea-help.eu/technik/plb-vs-epirb-sicherheit-notfall/)
- Garmin GPSMAP 67i 0.230 kg — [Digitec](https://www.digitec.ch/de/s1/product/garmin-gpsmap-67i-outdoor-navigation-25009350)
- Teltonika RUTM50 0.519 kg — [Teltonika flyer](https://teltonika-networks.com/cdn/products/2023/08/64dde8dc736070-20865391/flyer/rutm50-flyer-2023-v12.pdf)
- Poynting 7-in-1 antenna ≈1.70 kg (retailer figure, 3.75 lb) — [Wilson Amplifiers](https://wilsonamplifiers.com/poynting-mimo-3-17-7-in-1-transportation-automotive-antenna-4x4-lte-2x2-wifi)
- President Bill II+ 0.320 kg — [Wimo](https://www.wimo.com/de/president-bill-2-plus)
- Yaesu FTM-510DE ≈1.40 kg — [RigReference](https://www.rigreference.com/rigs/6639-ftm-510-asp)
- Motorola T92 H2O 0.246 kg each — [Motorola](https://www.motorolasolutions.com/de_xc/products/consumer-two-way-radios/t92.html)
- Samsung Galaxy Tab Active5 Pro 0.680 kg — [GSMArena](https://www.gsmarena.com/samsung_galaxy_tab_active5_pro-13790.php)
- Thitronik G.A.S.-pro 0.140 kg + CO sensor 0.080 kg — [Thitronik](https://www.thitronik.de/en/products/product/gas-pro/), [Reimo](https://reimo.com/en/camping-shop/caravan-security-motorhome-security-campervan-security/caravan-gas-alarm-motorhome-gas-alarm/15899/additional-gas-warning-sensor-co-g.a.s.-pro-and-pro-iii)
- Fire Safety Stick FSS100 0.365 kg — [Woodway Engineering](https://www.woodwayengineering.co.uk/product/fire-safety-stick-fss100-tts/)
- Lifesystems Mountain Leader Pro 1.130 kg — [NHBS](https://www.nhbs.com/lifesystems-mountain-leader-pro-outdoor-first-aid-kit)
- Kestrel 5500 0.121 kg — [Kestrel](https://kestrelinstruments.com/kestrel-5500-weather-meter)
- Petzl Actik Core ≈0.088 kg each — [GearJunkie](https://gearjunkie.com/camping/best-headlamps)

Sourced power figures:
- Starlink Mini 25–40 W average, 15 W idle, 12–48 V DC — [drohnen.de](https://www.drohnen.de/93001/starlink-hardware-comparison-en/)
- Teltonika RUTM50 3.57 W idle with data / 4.5 W typical / 9.11 W max at 12 V — [Teltonika wiki](https://wiki.teltonika-networks.com/view/RUTM50_Power_Consumption)
- Thitronik G.A.S.-pro ≈80 mA per sensor at 12/24 V; CO sensor ≈6 mA — [Thitronik](https://www.thitronik.de/en/products/product/gas-pro/), [Reimo](https://reimo.com/en/camping-shop/caravan-security-motorhome-security-campervan-security/caravan-gas-alarm-motorhome-gas-alarm/15899/additional-gas-warning-sensor-co-g.a.s.-pro-and-pro-iii)
- Yaesu FTM-510DE ≈0.5 A receive, ≈11 A transmit (13.8 V class) — [RigReference](https://www.rigreference.com/rigs/6639-ftm-510-asp)

### Inferences
**Weight (my arithmetic from the sourced figures above):**

| Item | Qty | kg |
|---|---|---|
| Starlink Mini terminal | 1 | 1.100 |
| inReach Messenger Plus | 1 | 0.117 |
| rescueME PLB1 | 1 | 0.116 |
| GPSMAP 67i (backup GPS + 2nd inReach) | 1 | 0.230 |
| Teltonika RUTM50 | 1 | 0.519 |
| Poynting 7-in-1 antenna | 1 | 1.700 |
| President Bill II+ | 1 | 0.320 |
| Yaesu FTM-510DE | 1 | 1.400 |
| Motorola T92 H2O | 4 | 0.984 |
| Galaxy Tab Active5 Pro | 1 | 0.680 |
| Thitronik G.A.S.-pro + CO sensor | 1 | 0.220 |
| Fire Safety Stick FSS100 | 1 | 0.365 |
| Lifesystems Mountain Leader Pro | 1 | 1.130 |
| Kestrel 5500 | 1 | 0.121 |
| Petzl Actik Core | 4 | 0.352 |
| **Sourced subtotal** | | **≈ 9.35 kg** |

**Estimated additions (all [UNVERIFIED] — my estimates, to be replaced with real figures):** Starlink cable + mount 0.6; CB antenna, mount, coax 1.0; ham antenna, mount, coax 0.8; tablet mount 0.6; 3-channel dashcam + wiring 0.4; AVD 1 L extinguisher 1.9; general 2 kg/2 L extinguisher 3.6; fire blanket 0.6; standalone CO + smoke alarms 0.4; wildfire masks + goggles x4 0.6; two bleeding-control sets 0.9; paediatric module, medicines, dental, diagnostics 2.0; bivvies x4 + electrolytes 1.5; broadcast receiver 0.6; Meshtastic nodes x4 0.3; GPS tracker 0.1; cab safe 4.0; steering lock 2.0; searchlight 0.4; hi-vis x4 0.5; paper atlas/maps + compass 1.0; power banks x2 1.0; document pouch + drive 0.3 → **≈ 25 kg**. Optional: Iridium 9575 sat phone +0.25 kg; AED +1.1 to 2.4 kg.

**Category total ≈ 34 kg (range roughly 30–38 kg)**, i.e. about 5% of a 680 kg payload. The heaviest discretionary items are the safe (~4 kg), the general extinguisher (~3.6 kg), the steering lock (~2 kg), the AVD unit (~1.9 kg) and the 7-in-1 antenna (~1.7 kg).

**Power (12 V house battery):**

| Load | Draw | Duty | Wh/day |
|---|---|---|---|
| Teltonika RUTM50 | 4.5 W typical (9.1 W max) | 24 h | ≈ 108 (max ≈ 219) |
| Thitronik G.A.S.-pro (LPG + CO) | ≈ 1.0 W | 24 h | ≈ 25 |
| **Always-on subtotal** | **≈ 5.5 W** | | **≈ 133** |
| Starlink Mini | 25–40 W (independent test ~50–55 W) | 4 h | ≈ 100–160 (up to ≈ 220) |
| Starlink Mini | same | 24 h | ≈ 600–960 (up to ≈ 1,300) |
| Yaesu FTM-510DE receive | ≈ 6–7 W (0.5 A) | 8 h monitoring | ≈ 55 |
| Yaesu transmit | ≈ 150 W peak (11 A) | minutes | negligible daily energy, but needs a 15 A fused feed |
| Tablet, dashcam, CB receive, handheld charging | est. 10–15 W tablet while navigating, 5–8 W dashcam while driving **[UNVERIFIED]** | driving hours | est. 60–120 |

- **Typical camp day** (router + gas alarm 24 h, Starlink 4 h, some radio monitoring, device charging): **≈ 350–450 Wh/day (≈ 30–37 Ah at 12 V)**.
- **Worst case** (Starlink on 24 h): **≈ 0.9–1.6 kWh/day** — Starlink scheduling is the lever that matters.
- **Emergency minimum** (gas alarm only, router and Starlink off, handhelds on their own batteries): ≈ 25 Wh/day.

### Gaps
- About 25 kg of the weight total rests on unverified estimates; the power rows for tablet, dashcam and CB are estimates.
- No verified weights for: Starlink accessories, antennas and mounts, dashcam, AVD 1 L, general extinguisher, trauma modules, broadcast receiver, Meshtastic devices, security items, power banks.
- Total category cost in EUR cannot be stated reliably: roughly a third of the items have EUR prices, a third only USD/GBP prices, and a third no price at all.
