<p align="center"><img src="assets/logo.png" width="88" alt="arch-diagram logo"></p>
<h1 align="center">arch-diagram</h1>
<p align="center">Turns a system description into a layered architecture diagram with labelled arrows and a numbered request flow.</p>
<p align="center"><a href="https://github.com/mrigankad/arch-diagram/releases"><img src="https://img.shields.io/github/v/release/mrigankad/arch-diagram?color=111111&label=release" alt="release"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111111" alt="MIT"></a> <img src="https://img.shields.io/badge/python-3.8%2B-111111?logo=python&logoColor=white" alt="python"> <img src="https://img.shields.io/badge/Claude%20Code-skill-111111?logo=anthropic&logoColor=white" alt="Claude Code skill"></p>
<p align="center"><img src="assets/hero.png" alt="arch-diagram"></p>
## What it does
Turns a system description into a clear architecture diagram drawn in Paper: layers left to right or top to bottom, at most 12 boxes per view, labelled arrows that use verbs, one colour per layer, a legend, and a numbered request flow. Runs a checker on a diagram JSON that reports unlabelled arrows, boxes with no arrows, views over 12 boxes, arrows that skip layers without a note, and duplicate names. Use when someone says "architecture diagram", "draw the system", "system diagram", "request flow", "layers of the stack", or describes a system and asks for a picture of it.

## How it works
1. **Extract the parts.** List the components named in the description, the layer each one belongs to (client, edge, service, data, external), and the requests or data moves between them. Write the list as plain text first.
2. **Pick the views.** One view for the happy path. A second view for failures or async work if they matter. A view that holds more than twelve boxes is split by audience or by flow, not shrunk.
3. **Write the JSON.** Use the schema in `references/diagram-schema.md`: layers in order, nodes with their layer and view, edges with a verb label, and a numbered flow. Save as `diagram.json`.
4. **Check and fix.** Run `python -I scripts/check_diagram.py diagram.json`. Fix every FAIL. Decide each WARN and write down why it stays. Run again until there are no FAILs and the score is at least 90.
5. **Draw in Paper.** Call `mcp__paper__get_guide` with topic `paper-mcp-instructions` first. Create one artboard per view. Draw the layers as columns (or rows) with a header and a colour from `references/layout-and-colour.md`. Place boxes, then the arrows, then the labels. Draw arrows with SVG inside `write_html` if the output supports it. If it does not, draw each arrow as a thin line node with an end mark, and check the result. Add the legend and the numbered flow panel on the same artboard.
6. **Screenshot-review every board.** Take `get_screenshot` of each artboard. Look for overlapping labels, arrows that cross boxes, unreadable type under 14 px, and any box with no arrow. Fix them, then call `export` and `finish_working_on_nodes`.

## Install
```sh
git clone https://github.com/mrigankad/arch-diagram ~/.claude/skills/arch-diagram
```
Restart Claude Code, then ask for it by name or run `/arch-diagram`.

## Check the output
Every run ends with a checker pass. You can also run it yourself, no dependencies:
```sh
python scripts/check_diagram.py scripts/examples/diagram.bad.json
```

## The rules (17)
| # | Rule |
|---|---|
| 1 | Twelve boxes per view, at most |
| 2 | Split by audience or flow |
| 3 | Layers run one way |
| 4 | One colour per layer |
| 5 | Every arrow carries a verb |
| 6 | Say what crosses the arrow |
| 7 | Number the request flow |
| 8 | Every box has an arrow |
| 9 | A skipped layer needs a note |
| 10 | Names are unique |
| 11 | The legend lists layers in order |
| 12 | Name the component by its job |
| 13 | Happy path first, failures second |
| 14 | Keep deployment out of the logical view |
| 15 | Text stays legible |
| 16 | No decoration |
| 17 | Draw from the JSON, then review the picture |

Full rules with examples are in [SKILL.md](SKILL.md).

## Repo layout
| Path | What |
|---|---|
| `SKILL.md` | the skill Claude loads |
| `references/diagram-schema.md` | diagram schema |
| `references/layout-and-colour.md` | layout and colour |
| `references/verb-list.md` | verb list |
| `scripts/check_diagram.py` | output checker |

## Part of a set
One of a family of Claude Code skills that ship with a checker and a designed README. See also [humanize](https://github.com/mrigankad/humanize).

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md).

## License
[MIT](LICENSE)
