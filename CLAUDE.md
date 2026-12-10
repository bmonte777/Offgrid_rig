# Offgrid Rig: instructions for every session

The project goal and scope are in `BRIEF.md`. Read it before any task.

## Usage rules (mandatory)

The user's plan limits are the main constraint on how work is done here. On 2026-12-08 a research fan-out of 16 parallel agents on Fable used 18% of the 5-hour limit in minutes. Never repeat that pattern.

### Models
| Who | Model | Effort |
|---|---|---|
| Main session (all tasks) | Opus 5.5 (`claude-opus-5-5`, set in `.claude/settings.json`) | `medium` by default; `high` only for the pilot page, design system and hard Blender modelling or lookdev |
| Subagents | Sonnet 5.5 (default via `CLAUDE_CODE_SUBAGENT_MODEL`) | default |
| File sweeps | Explore agent with `model: haiku` | default |

- Never use Fable or Mythos models unless the user asks for them by name in that session.

### Agents
- **At most one subagent at a time.** No parallel fan-outs.
- **Do not use the `deep-research` skill.** Its gear research is done; the notes are in `research_notes/`.
- **Never use `fork` agents:** they copy the whole conversation.
- **Never resume a large finished agent:** a resume reloads its whole transcript. Start a small fresh one with a tight brief instead.
- **Keep briefs narrow.** Give each subagent only the files it needs, for example one category's notes, never all of `research_notes/`.
- **For one web page, use the `web-fetch` agent or a single WebSearch,** not a research agent.
- **Gap-filling covers locked items only:** look up a missing price or weight for an item the user has locked, one item at a time.

### Sessions and context
- **Use one fresh session per task** in the `BRIEF.md` task plan. Do not continue a long session into the next task.
- **Do not read whole research notes into the main session.** Each `research_notes` file is 40–75 KB. Work from `data/items/` instead, and use a script (Python, standard library only) for sums and checks.
- **Keep Blender screenshots and renders small** (thumbnails) while iterating. Do full-size renders only for finals.
- **Ask before any step that would run more than one subagent or more than about 20 web searches.**

## Project layout
- `BRIEF.md`: goal, vehicle, mission, catalogue format, task plan.
- `research_notes/Tundra overland rig gear research/`: raw sourced notes. Each category has a first pass and a `_followup.md` file; where they conflict, the follow-up wins. The food, sleep, vehicle-mods and recovery follow-ups are partial.
- `data/items/<category>/<item-id>.json`: one file per gear item, the source of truth for the catalogue. Format: `data/SCHEMA.md`.
- `line-drawings/` and `tools/`: traced Tundra drawings and the scripts that build them.
- `reports/`: written reports (none yet).
- `catalogue/`: page design system (`DESIGN.md`, CSS, truck locator zones). `tools/build_pages.py` builds gear pages and `tools/build_front.py` the rig overview and budget pages, `tools/build_matter.py` the contents, how-to-read, section dividers, packing checklist and maintenance schedule, and `tools/build_book.py` the combined PDF, all into `build/` (untracked).
- `tools/blender/`: shared studio (`studio.py`) and one model script per item; `.blend` files in `blender/`, final hero renders in `renders/<item-id>.jpg`.
- `data/render_plan.json`: Task 12 render batches, shared renders and not-pictured items; `tools/render_status.py` shows progress. Do one batch per session. When a batch is committed, stop and leave a start card (button) for the next batch: the user starts it by hand by clicking the card. Never start another session yourself, render batch or otherwise, unless the user asks for it in that session.

## Scope rule (from the user)
Leave out road laws, inspections, homologation, registration and every other legal or regulatory topic.
