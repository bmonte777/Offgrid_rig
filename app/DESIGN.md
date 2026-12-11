# Android app: approved UI design

Approved by the user on 2026-12-10 from the clickable mockup (phone and tablet):
https://claude.ai/artifact/2YC5LPTkavsM1xChqkkEoM (private to the user).
Every build step works from this file and the mockup. The catalogue's look is in `catalogue/DESIGN.md`; the app follows it.

## What the app is
The PDF catalogue as an offline Android app. It reads the item data (`data/items/`), not the PDF, so it stays in step with the catalogue. Nothing goes over the network: data, renders and drawings are bundled. Two uses: planning at home (browse, compare, build a load-out) and in the field (packing, maintenance, install notes, astro nights).

## Technical approach
- Native Kotlin, Jetpack Compose, Material 3, one activity, in this `app/` folder. Material dynamic colour off.
- `tools/build_app_data.py` (Python, standard library only, reusing `tools/build_pages.py`, `build_front.py`, `budget.py`, `energy_budget.py`, `build_matter.py`) exports items, zones, budgets, packing groups and the maintenance schedule to one `catalogue.json`, and the renders to WebP (about 1600 px full, 400 px thumbnails) and the rig drawings to app assets. Target app size about 25-35 MB.
- Ticks (packing), stars (load-out), the Day/Night setting and recent searches are stored on the device with DataStore Preferences (`data/Prefs.kt`, file `rig`); the rest of `AppState` lives in memory. No account, no backend.
- Builds run on GitHub (user's choice, 2026-12-11; this PC has only Java 8): `.github/workflows/android-app.yml` exports the assets, compiles with Gradle 8.11.1 / AGP 8.7.3 / Kotlin 2.1.0 and keeps the debug APK as the private workflow artifact `OffgridRig-debug` (the repo is public, so no releases). The user saves the artifact zip into `build/`; emulators `rig_phone` and `rig_tablet` (1280 × 854 dp) are in `~/.android/avd`. Each CI debug build has its own key: uninstall before installing a newer one.
- Local builds (since 2026-12-11, preferred for testing): Android Studio is in `K:\Android Studio` but its Java 25 is too new for Gradle 8.11.1, so builds use Temurin JDK 21 in `C:\Users\bmont\.jdks\temurin-21`. From `app/`: set `JAVA_HOME` to that JDK and `ANDROID_HOME` to `C:\Users\bmont\AppData\Local\Android\Sdk`, run `python tools/build_app_data.py` (from the repo root) after data changes, then `./gradlew assembleDebug` (wrapper pinned to 8.11.1, like CI). The APK is `app/build/outputs/apk/debug/OffgridRig-debug.apk`; install with `adb install -r` (SDK tools are not on PATH: `Sdk\platform-tools\adb.exe`, `Sdk\emulator\emulator.exe`). Local builds keep the same debug key, so no uninstall between them.
- Signed release (step 4): `app/build.gradle.kts` signs `assembleRelease` with a fixed key kept outside the repo, read from `~/.android/offgridrig-signing.properties` (`storeFile`, `storePassword`, `keyAlias`, `keyPassword`) or from the file named by the `RIG_SIGNING` environment variable. Without that file a release build falls back to the debug key. On GitHub, when the secrets `RIG_KEYSTORE_B64` (the PKCS12 keystore, base64) and `RIG_KEYSTORE_PASSWORD` exist, the workflow also builds `OffgridRig-release.apk` (alias `offgridrig`) and keeps it as the private artifact `OffgridRig-release`. Release builds with the same key update each other in place; a release cannot update a debug install (different key): uninstall once. `versionCode` is the CI run number (1 for local builds), so a local build cannot replace a newer CI build.
- Android Studio: open `app/` (the Gradle root), set the Gradle JDK to Temurin 21; `.idea/` and `*.iml` are git-ignored. Don't build from Studio while another build runs from the command line.

## Look: "Technical datasheet" on a phone
| Token | Day | Night (astro, red on black) | Use |
|---|---|---|---|
| bg | `#ffffff` | `#000000` | 60 % base |
| ink | `#16181a` | `#ff4a3d` | headings, text, active chips |
| ink2 | `#26292c` | `#e8392e` | body copy |
| mute | `#5d6166` | `#c2342a` | labels, captions |
| rule | `#c9ccd0` | `#3d0f0c` | hairlines, optional-tier outline |
| tint | `#f1f2f3` | `#170605` | panels, tiles, image backgrounds |
| acc | `#e8590c` | `#ff4a3d` | large figures, markers, charts, essential tier, active tab pill (12 % alpha) |
| acct | `#b4470b` | `#ff4a3d` | small orange text (codes, prices), Essential tag fill, primary button: `#e8590c` on white is 3.6:1, too faint for small text |
| chart greys | `#8a8f95`, tiers `#f3a77d` | darker reds | non-tier chart series |

- Night mode: a Day/Night switch (sun/moon pill) on every screen; one app-wide setting. Renders get `grayscale + sepia + hue-rotate` to red and dimmed; the line drawings are inverted to red. No shadows at night.
- Fonts (bundled, OFL): Barlow Condensed Bold (titles, prices, key figures, uppercase), Barlow Regular/Bold (body, labels), JetBrains Mono (codes, spec values, table figures). Bahnschrift and Consolas cannot be bundled.
- Type scale: 32 / 20 / 16 / 12 only; weights 400 and 700 only.
- 8-point grid: 16 dp screen margins on phone, 32 on tablet; 16-24 dp card padding; radii 8 (thumbs), 16 (tiles, cards), 24 (sheets, big cards, pills). Touch targets at least 48 dp (44 minimum).
- Tier marks as in the PDF: essential filled square, recommended orange outline, optional grey outline.

## Navigation
- Phone: bottom bar with 4 tabs: **Rig**, **Gear**, **Budgets**, **Lists**. Item pages open over the tabs with their own bottom action bar.
- Tablet (Xiaomi Pad 7, landscape, drawn at 1280 × 854 dp): navigation rail with the same 4 destinations and the Day/Night switch at the bottom; list-detail panes.

## Screens (phone; tablet in brackets)
1. **Rig (home):** traced side view with the camper, tray and boxes; numbered zone markers 1-14 (filled near side, hollow far side; zones 15-18 on the camper close-up). Tap a zone: bottom sheet with its items (tier, code, short name) and "See all N items". Then four key-figure tiles (loaded rig 4,650 kg in orange, 7.68 kWh, 4.7 days water, all-items cost) and the 8 section cards with a render each. [Tablet: big drawing, fixed zone panel on the right, tiles in one row, 8 section cards in one row.]
2. **Gear list:** search bar (never blank: recent searches, quick filters, sections), section chips, tier filter chips; rows grouped by subcategory with thumbnail, tier square, code, make, model, weight and price. Items without a render show a tinted "not pictured" placeholder with a line icon and the reason.
3. **Item page:** full-width render (pinch zoom) with dimensions and weight caption; code, section, subcategory, tier tag; make, model (h1), subtitle; price with per-unit and line total, basis and month. 2 × 2 spec tiles (value large in mono, label small), "See all specs"; What it's for, Why this one, Install & mounting (open, not collapsed); "Where it goes" locator (drawing with the zone dashed in orange, opens Rig); runner-up card; data notes. Bottom bar: previous / next in the section and **Add to load-out** (star). Adding shows a toast with the new load-out totals: the peak moment. [Tablet: list and item side by side; item uses hero + title block in a row, 4 spec tiles in a row, text column + side column.]
4. **Budgets:** Weight / Power / Water & food tabs, each with two key figures and charts built from the data: the loaded rig as a stacked bar against the GVWR reference line and weight by section; monthly derated solar bars against base-day and astro-day lines and the biggest daily loads; days of autonomy as careful-to-easy spans. [Tablet: all three as columns on one screen.]
5. **Lists:** Load-out / Packing / Service tabs. Load-out: dark summary card (count, weight, cost, truck + load-out bar against GVWR as reference) and starred items with un-star. Packing: progress bar, items grouped by where they ride; ticking the last item shows the **Rig packed** summary card (items, weight, days of water, power and food): the ending moment. Service: the maintenance schedule from `data/maintenance.json` by interval with item codes. [Tablet: the three side by side.]

Payload is not a limit (BRIEF.md): the GVWR line is labelled "reference", never shown as an error.

## Build steps (one fresh session each, CLAUDE.md usage rules apply)
1. `tools/build_app_data.py`: data export and image conversion into `app/src/main/assets/` (output untracked like `build/`). Run `python tools/build_app_data.py` from the repo root after any change to `data/items/`, the renders or the catalogue builders (`--force` re-encodes every image); it prints a summary and exits 1 if a check fails. Assets come to about 8 MB (WebP q88).
2. App skeleton: Gradle project, theme (both palettes, fonts), navigation (bottom bar / rail), Gear list and Item page.
3. Rig screen with tappable zones and sheets, camper close-up, Budgets charts.
4. Lists (load-out, packing, service), Day/Night setting, search, polish, a signed APK to install on the phone and the Pad 7.
