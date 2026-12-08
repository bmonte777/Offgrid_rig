# Brief: convert one category's research notes into item files

This brief is for a single Sonnet subagent that handles one category. The task is extraction only:

- **Do no web searches or fetches.**
- **Do not invent figures.**

The project is a 2022+ Toyota Tundra TRD Pro i-FORCE MAX hybrid, built as an overland rig in Portugal for a family of 3-4. The door-sticker payload is under 680 kg. The full brief is in `BRIEF.md`, but you do not need to read it.

## Read only these files
1. `K:\Claude Projects\Offgrid Rig\data\SCHEMA.md`: the exact file format, field rules and location zones. Follow it precisely.
2. `K:\Claude Projects\Offgrid Rig\research_notes\Tundra overland rig gear research\<notes>.md`: the first-pass notes.
3. `K:\Claude Projects\Offgrid Rig\research_notes\Tundra overland rig gear research\<notes>_followup.md`: the follow-up notes. Where they correct or update the first pass, the follow-up wins. The follow-up may be partial; use whatever it contains.

Do not read other notes or other categories' item files. The only exception: `data/items/power/dc-dc-charger.json` is a format example you may open.

## Write
- **Item files:** one JSON file per catalogue item at `K:\Claude Projects\Offgrid Rig\data\items\<category>\<item-id>.json`, with kebab-case ids.
  - An item is one thing a buyer orders and installs or packs.
  - Small accessories that belong to a main item go in its `install_notes`, not in a file of their own.
  - Consumables (food stock, spares, medicines, toilet liners and so on) become items whose quantity covers a 30-day baseline. Put the 60- and 90-day figures in `_category.json` budgets.
  - Aim for roughly 12-30 items, following the real list in the notes.
- **Category file:** `K:\Claude Projects\Offgrid Rig\data\items\<category>\_category.json`, containing:
  - the summary;
  - the category's budgets, as named in the task;
  - the key findings that shape the build;
  - open questions for the owner;
  - rejected options in `excluded`.

## Rules
- **Picks:** give one top pick per item plus a runner-up, exactly as the notes recommend. If the notes give a lighter alternative, mention it in the runner-up's `why`. If the notes name no runner-up, use `null` values and say so in `gaps`.
- **Numbers:** copy them exactly from the notes. Use `null` where the notes have nothing, and mark estimates through `confidence` and `gaps` as SCHEMA.md describes.
- **Unverified items:** an item the notes leave unsourced or mark [UNVERIFIED] may still be included if the notes propose it. Set `confidence: "estimate"` and list what is unverified in `gaps`.
- **Sources:** keep source names and URLs short.
- **Catalogue text:** write `purpose` and `why_this_one` for the printed catalogue, in plain English and metric units, 1-3 sentences each.
- **Scope:** leave out any legal or regulatory content.

## Finish
Run `python "K:\Claude Projects\Offgrid Rig\tools\check_items.py" <category>`. Fix every ERROR line and run it again until there are none.

Then reply briefly, with no more than about 25 lines in total:
1. The checker's last 4 lines.
2. At most 10 bullets on conflicts you resolved, or notes content you could not fit into the format.
