# Layout, colour and drawing in Paper

## Layout

- **Direction.** Pick left to right (`lr`) or top to bottom (`tb`) for the whole set. Left to right suits wide screens and request paths. Top to bottom suits long stacks.
- **Layer order.** Client first, then edge (gateway, CDN, queue), then services, then data, then external. Put external systems at the far end, away from the client.
- **Columns or rows.** Each layer is one column (lr) or one row (tb). The layer header sits at the top (or left) in the layer colour, with its name in 14 px bold.
- **Box grid.** Inside a layer, space boxes on a fixed grid. Align the centre of each box to the same line across the layer. Keep the gap between boxes at 24 to 32 px so arrow labels fit.
- **Arrows.** Run arrows in the flow direction. A return arrow (a response) is drawn as its own edge with its own verb ("returns order status to"). Do not draw a single two-way arrow.
- **Labels.** Put each arrow label on the arrow's midpoint with a background the same colour as the artboard, so the line does not run through the text.
- **Flow panel.** The numbered flow sits to the right (lr) or below (tb) the diagram, in a column of its own. Each step is one line with its number.
- **Legend.** A row at the bottom: a colour swatch, the layer name, and one line of description per layer, in layer order.

## Colour roles

Each layer has one colour. Use the same colour for the layer header, the box border, and the swatch in the legend. Fill the boxes with a tint of the layer colour only if the tint passes contrast with the label text.

| Role | Hex | Use |
|---|---|---|
| Client | `#3B6E8F` | Browsers, mobile apps, desktop tools |
| Edge | `#7A5C2E` | Gateways, CDNs, queues at the boundary |
| Services | `#2E5E8C` | Application services and workers |
| Data | `#4A6B3A` | Databases, stores, caches, files |
| External | `#7A3E5C` | Third-party APIs, partner feeds, regulators |
| Spare | `#5A5A5A` | Only if a sixth layer is unavoidable |

These values are placeholders with a neutral family. Replace them with the team's palette and keep one colour per layer. Check that the label text on each fill reaches 4.5:1 contrast.

Do not use two layers in the same hue family (for example, two blues). Readers stop distinguishing them.

## Type

- Box labels: 14 px or larger, one line where possible, two lines at most.
- Arrow labels: 12 px or larger.
- Layer headers: 14 px bold.
- Legend and flow text: 14 px.
- Use a proportional face for all text. Do not use a monospace face for labels.

## Paper drawing steps

1. Call `mcp__paper__get_guide` with topic `paper-mcp-instructions` before the first write in the session.
2. Call `mcp__paper__get_font_family_info` before the first typographic styling.
3. `create_artboard` per view, sized to fit the layers and the flow panel. Use height `fit-content` if content clips.
4. `write_html` for the layer columns and headers. One write per layer.
5. `write_html` for boxes, one write per layer, using the grid above.
6. Arrows: SVG paths inside `write_html` if it renders them. Otherwise line nodes with an end mark. Draw arrows after boxes so they sit on top.
7. Arrow labels: small text nodes on the midpoint with the background colour.
8. Legend and flow panel: one write each.
9. `get_screenshot` each artboard. Fix overlapping labels, arrows through boxes, and clipped text.
10. `export` each board, then `finish_working_on_nodes`.

## Screenshot checklist

- Every box has at least one arrow.
- Every arrow has a label that reads as a verb phrase.
- No label overlaps another label or a box.
- Step numbers in the flow match the numbers on the arrows, if the arrows are numbered.
- The legend lists each layer colour used on the board, and no colour is missing.
- No box is smaller than its label.
- Nothing is cut off at the edge of the artboard.
