---
name: arch-diagram
description: |
  Turns a system description into a clear architecture diagram drawn in Paper: layers left to right or top to bottom, at most 12 boxes per view, labelled arrows that use verbs, one colour per layer, a legend, and a numbered request flow.
  Runs a checker on a diagram JSON that reports unlabelled arrows, boxes with no arrows, views over 12 boxes, arrows that skip layers without a note, and duplicate names.
  Use when someone says "architecture diagram", "draw the system", "system diagram", "request flow", "layers of the stack", or describes a system and asks for a picture of it.
metadata:
  version: "1.0.0"
---

# Architecture diagram

## Why it exists
Most architecture diagrams fail in one of three ways: too many boxes on one board, arrows with no words on them, or a picture that shows components but never shows what a request does. A reader has to guess which arrow matters and in what order. A diagram that limits itself to twelve boxes per view, labels every arrow with a verb, colours each layer once, and numbers the request path can be read in a minute and checked for gaps.

Two things separate a useful diagram from a box-and-arrow sketch:
- **Every arrow says what crosses it.** "Sends order to" tells a reader more than an unlabelled line.
- **A numbered path.** The request flow is the story. The boxes are the cast.

## Working rules
- One diagram can show many views. A view is one picture a reader can take in at a glance, with twelve boxes or fewer.
- Layers run left to right, or top to bottom. Pick one and keep it for the whole set.
- Plain words. No em or en dashes in labels, notes or legend text.
- Name boxes by the job they do, not by the product that happens to do it, unless the product is the point.
- Do not invent components. If the description leaves a gap, draw a box labelled "unknown" with a note, and list the gap as a question.
- Name each view after the question it answers, such as "order path" or "nightly reconciliation". A view with no question is usually two views.
- A layer is a responsibility, not a team or a code repository. Two teams that own services in the same layer share its colour.
- Keep one diagram per decision. If a reader needs a diagram to choose between two designs, draw the two designs as two diagrams, not one with both.
- Use the same names in the JSON, the Paper boards and the written summary, so a reader can match a box in the picture to a line in the flow.

## How to work
1. **Extract the parts.** List the components named in the description, the layer each one belongs to (client, edge, service, data, external), and the requests or data moves between them. Write the list as plain text first.
2. **Pick the views.** One view for the happy path. A second view for failures or async work if they matter. A view that holds more than twelve boxes is split by audience or by flow, not shrunk.
3. **Write the JSON.** Use the schema in `references/diagram-schema.md`: layers in order, nodes with their layer and view, edges with a verb label, and a numbered flow. Save as `diagram.json`.
4. **Check and fix.** Run `python -I scripts/check_diagram.py diagram.json`. Fix every FAIL. Decide each WARN and write down why it stays. Run again until there are no FAILs and the score is at least 90.
5. **Draw in Paper.** Call `mcp__paper__get_guide` with topic `paper-mcp-instructions` first. Create one artboard per view. Draw the layers as columns (or rows) with a header and a colour from `references/layout-and-colour.md`. Place boxes, then the arrows, then the labels. Draw arrows with SVG inside `write_html` if the output supports it. If it does not, draw each arrow as a thin line node with an end mark, and check the result. Add the legend and the numbered flow panel on the same artboard.
6. **Screenshot-review every board.** Take `get_screenshot` of each artboard. Look for overlapping labels, arrows that cross boxes, unreadable type under 14 px, and any box with no arrow. Fix them, then call `export` and `finish_working_on_nodes`.

## Output spec
- `diagram.json` with `title`, `direction`, `layers`, `nodes`, `edges`, `flow`, `legend`.
- One Paper artboard per view, named by view. Each artboard has: the view title, layers as columns or rows in their colour, boxes with their names, labelled arrows, a legend listing each layer and its colour in order, and the numbered request flow as a side panel.
- Checker output with score and any WARN kept.
- A short list of the views, each with one line on the question it answers.
- The count of boxes per view, so the twelve-box limit is visible without opening the JSON.
- Each edge that skips a layer, with its note text, so the exception is reviewed on purpose.
- Paper artboards sized to their content. Use `fit-content` height if text would clip.
- The legend lives on each artboard, not in a separate file.

## Worked example
Input: an order platform with a web app and a mobile app, an API gateway, an auth service, an order service, an inventory service, an order store, an event queue, a payment provider, and a nightly reconciliation job that pulls a bank settlement file.

Views. The main view holds nine boxes on the order path. The nightly view holds the reconciliation job, its reporting store and the bank feed, three boxes in total. The two views never share a box, so each one reads on its own.

Layers, left to right: client, edge, services, data, external. Five colours, one per layer. The legend lists them in that order.

Labelled arrows, a sample of them: "sends order request to", "checks session with", "forwards order to", "reserves stock with", "writes order to", "charges card through", "publishes order event to". The arrow from the gateway straight to the order store skips the services layer, so it carries a note: status reads are cached for 30 seconds at the gateway.

Numbered flow for the main view, steps 1 to 7, each naming an edge: client sends the request, gateway checks the session, gateway forwards to the order service, stock is reserved, order is written, card is charged, event is published.

The sample in `scripts/examples/diagram.sample.json` scores 100. The bad sample in the same folder scores in the 30s: a 14-box view, an unlabelled arrow, two boxes with the same name, nine boxes with no arrows, and a flow with a gap in its numbering.

## 1. Twelve boxes per view, at most
Before: one board with 19 services, 4 databases and 3 external systems.
After: a main view with the 11 boxes on the request path, and a second view for the batch jobs and the reporting stores.
The checker fails any view with more than 12 nodes.

## 2. Split by audience or flow
Splitting is a design choice. Give each view a question it answers: "what happens when a customer places an order" or "what runs overnight".
Before: "View 1: everything."
After: "View 1: order path. View 2: nightly reconciliation."

## 3. Layers run one way
Put the client on the left (or top) and the data stores on the right (or bottom). Requests go the same way. An arrow pointing back against the flow needs its label to say why.
Before: client in the middle, data stores on the far left.
After: client, edge, services, data, in that order from left to right.

## 4. One colour per layer
Every box in a layer takes the layer colour. Two layers never share a colour, so the legend can name each one by colour.
Before: services in three shades of blue because they "look nicer".
After: services in one colour, data stores in a second colour, external systems in a third.

## 5. Every arrow carries a verb
An arrow with no label leaves the reader to guess the meaning.
Before: an arrow from "Web app" to "Order service", unlabelled.
After: an arrow labelled "sends order request to".
The checker fails any edge with an empty label and warns when the label does not start with a verb.

## 6. Say what crosses the arrow
A good label names the verb and the thing: "publishes assignment to", "reads customer by id from", "writes audit event to".
Before: "data".
After: "writes audit event to".

## 7. Number the request flow
The numbered list is the story. Each step names the edge it follows and what happens there. Steps run in order, from 1 with no gaps.
Before: a paragraph describing the flow.
After: "1. Client sends order request to the gateway. 2. Gateway checks the session with auth. 3. Order service writes the order to the store."

## 8. Every box has an arrow
A box with no arrow is either missing a relationship or does not belong in the view. The checker fails orphan boxes unless they are marked standalone with a reason.

## 9. A skipped layer needs a note
An arrow that jumps from the client straight to the data store skips the service layer. That can be deliberate (a read-only report), but it should say so.
Before: client to database arrow, no note.
After: client to database arrow with the note "reporting reads a replica directly; no write path".

## 10. Names are unique
Two boxes with the same name confuse every arrow that points at them. Give each box a unique id and a unique name.

## 11. The legend lists layers in order
The legend is the key for the colours. List the layers in their diagram order, each with its colour and a one-line description.

## 12. Name the component by its job
Before: "Kafka cluster".
After: "Assignment queue". Keep the product name in the description, not the box, unless the product choice is the point of the diagram.

## 13. Happy path first, failures second
Draw the path where everything works. Put failures, retries and fallback paths in a second view, so the first one stays readable.

## 14. Keep deployment out of the logical view
Regions, availability zones, instance counts and cluster sizes belong in a deployment view. A logical view that mixes them is hard to read and goes out of date fast.

## 15. Text stays legible
Box labels at 14 px or larger, arrow labels at 12 px or larger. If a label does not fit, shorten it or widen the box. Do not shrink the type below these sizes.

## 16. No decoration
No icons that add nothing, no background textures, no gradient bands. The layer colours and the arrows carry the meaning.

## 17. Draw from the JSON, then review the picture
The JSON is the source. If the picture and the JSON disagree, fix the JSON first and redraw. The screenshot review checks layout, not content.

## When not to act
- The system is a single service with no external calls. A diagram adds little; a short text description is enough.
- The user wants a deployment diagram with regions, nodes and networking. This skill draws the logical view. Ask for the deployment inputs or use their infrastructure tool.
- The description is too thin to name boxes (one sentence, no components). Ask for the components and the main request before drawing.
- The user asks for a diagram of a system they do not describe and will not share. Do not guess the internals of a system.

## What to return
- The views and their names, with the Paper artboard names.
- The checker score, for example "Score: 94/100", and each WARN kept with one sentence on why.
- The numbered request flow for the main view, copied from the JSON.
- The layer colour table, with each layer name in diagram order.
- Any node marked standalone, with its reason.
- Any unknown box or open question from the description.

## References
- `references/diagram-schema.md`: the JSON schema the checker reads, with a worked example.
- `references/layout-and-colour.md`: layout rules, arrow rules, colour roles per layer, and the Paper drawing steps.
- `references/verb-list.md`: verbs accepted as arrow labels, with examples of good and weak labels.
- `scripts/check_diagram.py`: dependency-free checker. Run `python -I scripts/check_diagram.py diagram.json`. Samples are in `scripts/examples/`.
