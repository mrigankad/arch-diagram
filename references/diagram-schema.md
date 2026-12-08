# Diagram schema

The diagram is one JSON file. The checker reads it and the Paper drawing follows it. Keep the JSON as the source of truth.

## Top-level keys

| Key | Type | Required | Notes |
|---|---|---|---|
| `title` | string | yes | Short, plain words |
| `direction` | `"lr"` or `"tb"` | yes | `lr` puts layers left to right; `tb` puts them top to bottom |
| `layers` | list | yes | Ordered from the first layer (client) to the last (external or data) |
| `nodes` | list | yes | Boxes |
| `edges` | list | yes | Arrows |
| `flow` | list | yes for the main view | Numbered request steps |
| `views` | list | no | `{"id", "title"}` per view. Views not listed are created from the nodes |
| `legend` | boolean | yes | `true` when the Paper artboard carries a legend |

## Layer

```json
{"id": "services", "name": "Services", "colour": "#2E5E8C", "order": 3}
```

- `id`: unique, lowercase, used by nodes.
- `name`: shown in the legend.
- `colour`: six-digit hex, uppercase preferred. One colour per layer, no two layers the same.
- `order`: position in the flow, starting at 1. The checker uses list order if `order` is missing.

Keep layers between 3 and 6. Seven or more usually means two layers should merge.

## Node

```json
{"id": "orders", "name": "Order service", "layer": "services", "view": "main"}
```

- `id`: unique.
- `name`: unique, case-insensitive. Name the job, not the product, unless the product is the point.
- `layer`: must match a layer id.
- `view`: which view the box appears in. Default `"main"`.
- `standalone`: optional boolean. Set `true` only for a box that is intentionally unconnected, such as a legend key, and add `"reason"`.

## Edge

```json
{"id": "e3", "from": "gateway", "to": "orders", "label": "forwards order to", "view": "main", "note": ""}
```

- `id`: unique.
- `from`, `to`: node ids.
- `label`: a verb phrase that starts with a verb from `references/verb-list.md`. Empty labels fail.
- `view`: the view the arrow appears in. Both ends should be in that view.
- `note`: required when the arrow skips a layer (for example, client straight to data). Say why.

## Flow

```json
[
  {"step": 1, "edge": "e1", "text": "Client sends order request to the gateway."},
  {"step": 2, "edge": "e3", "text": "Gateway checks the session with auth."}
]
```

- `step`: 1, 2, 3 with no gaps.
- `edge`: an existing edge id.
- `text`: one sentence, plain words.

## Worked example

Two views. The main view is the order path with nine boxes. The nightly view is a batch job with two arrows.

```json
{
  "title": "Order platform",
  "direction": "lr",
  "layers": [
    {"id": "client", "name": "Client", "colour": "#3B6E8F", "order": 1},
    {"id": "edge", "name": "Edge", "colour": "#7A5C2E", "order": 2},
    {"id": "services", "name": "Services", "colour": "#2E5E8C", "order": 3},
    {"id": "data", "name": "Data", "colour": "#4A6B3A", "order": 4},
    {"id": "external", "name": "External", "colour": "#7A3E5C", "order": 5}
  ],
  "nodes": [
    {"id": "web", "name": "Web app", "layer": "client", "view": "main"},
    {"id": "mobile", "name": "Mobile app", "layer": "client", "view": "main"},
    {"id": "gateway", "name": "API gateway", "layer": "edge", "view": "main"},
    {"id": "auth", "name": "Auth service", "layer": "services", "view": "main"},
    {"id": "orders", "name": "Order service", "layer": "services", "view": "main"},
    {"id": "inventory", "name": "Inventory service", "layer": "services", "view": "main"},
    {"id": "queue", "name": "Event queue", "layer": "edge", "view": "main"},
    {"id": "orders_db", "name": "Order store", "layer": "data", "view": "main"},
    {"id": "payments", "name": "Payment provider", "layer": "external", "view": "main"},
    {"id": "job", "name": "Reconciliation job", "layer": "services", "view": "nightly"},
    {"id": "report_db", "name": "Reporting store", "layer": "data", "view": "nightly"},
    {"id": "bank", "name": "Bank settlement feed", "layer": "external", "view": "nightly"}
  ],
  "edges": [
    {"id": "e1", "from": "web", "to": "gateway", "label": "sends order request to", "view": "main"},
    {"id": "e2", "from": "mobile", "to": "gateway", "label": "sends order request to", "view": "main"},
    {"id": "e3", "from": "gateway", "to": "auth", "label": "checks session with", "view": "main"},
    {"id": "e4", "from": "gateway", "to": "orders", "label": "forwards order to", "view": "main"},
    {"id": "e5", "from": "orders", "to": "inventory", "label": "reserves stock with", "view": "main"},
    {"id": "e6", "from": "orders", "to": "orders_db", "label": "writes order to", "view": "main"},
    {"id": "e7", "from": "orders", "to": "payments", "label": "charges card through", "view": "main",
     "note": "Synchronous card charge, the only external call on the main path."},
    {"id": "e8", "from": "orders", "to": "queue", "label": "publishes order event to", "view": "main"},
    {"id": "e9", "from": "gateway", "to": "orders_db", "label": "reads order status from", "view": "main",
     "note": "Status reads go straight to the store, cached for 30 seconds at the gateway."},
    {"id": "e10", "from": "job", "to": "bank", "label": "pulls settlement file from", "view": "nightly",
     "note": "File is pulled over SFTP, no API."},
    {"id": "e11", "from": "job", "to": "report_db", "label": "writes daily summary to", "view": "nightly"}
  ],
  "flow": [
    {"step": 1, "edge": "e1", "text": "Client sends order request to the gateway."},
    {"step": 2, "edge": "e3", "text": "Gateway checks the session with auth."},
    {"step": 3, "edge": "e4", "text": "Gateway forwards the order to the order service."},
    {"step": 4, "edge": "e5", "text": "Order service reserves stock with inventory."},
    {"step": 5, "edge": "e6", "text": "Order service writes the order to the store."},
    {"step": 6, "edge": "e7", "text": "Order service charges the card through the payment provider."},
    {"step": 7, "edge": "e8", "text": "Order service publishes the order event to the queue."}
  ],
  "legend": true
}
```
