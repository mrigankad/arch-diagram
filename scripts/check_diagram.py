#!/usr/bin/env python3
"""Check an architecture diagram JSON (nodes, edges, layers, flow, views).

Usage:
    python check_diagram.py diagram.json

Schema is in references/diagram-schema.md. Verbs accepted for arrow labels are
in references/verb-list.md and the VERBS set below.

Checks: unlabelled edges, labels that do not start with a verb, boxes with no
arrows, views over 12 boxes, arrows that skip a layer without a note, duplicate
node names or ids, unknown references, layer colours, numbered flow order, and
the legend flag.

Exit code is always 0. The report prints OK, WARN and FAIL lines and a score.
Score: OK counts 1, WARN counts 0.5, FAIL counts 0, divided by all checks.
"""
import argparse
import json
import re

MAX_NODES_PER_VIEW = 12
MAX_LAYERS = 6
HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")
VERBS = {
    "requests", "sends", "forwards", "routes", "calls", "invokes", "queries", "reads",
    "writes", "updates", "deletes", "creates", "fetches", "pulls", "pushes", "posts",
    "publishes", "subscribes", "consumes", "emits", "enqueues", "dequeues", "stores",
    "caches", "replicates", "syncs", "streams", "exports", "imports", "loads", "saves",
    "persists", "indexes", "validates", "checks", "verifies", "authenticates",
    "authorises", "authorizes", "signs", "encrypts", "decrypts", "charges", "reserves",
    "notifies", "alerts", "logs", "records", "reports", "returns", "responds", "receives",
    "accepts", "rejects", "transforms", "parses", "renders", "serves", "proxies",
    "monitors", "reconciles", "schedules", "triggers", "assigns", "sets", "gets", "looks",
    "resolves",
}


class Report:
    def __init__(self):
        self.rows = []

    def add(self, status, msg):
        self.rows.append((status, msg))

    def score(self):
        total = len(self.rows)
        if not total:
            return 0
        ok = sum(1 for s, _ in self.rows if s == "OK")
        warn = sum(1 for s, _ in self.rows if s == "WARN")
        return round(100 * (ok + 0.5 * warn) / total)


def check(data, r):
    if not isinstance(data, dict):
        r.add("FAIL", "diagram must be a JSON object")
        return

    # Title and direction
    if data.get("title"):
        r.add("OK", "title present")
    else:
        r.add("WARN", "no title")
    if data.get("direction") in ("lr", "tb"):
        r.add("OK", f"direction is {data['direction']}")
    else:
        r.add("WARN", "direction missing; use lr (left to right) or tb (top to bottom)")

    # Layers
    layers = data.get("layers") or []
    if not layers:
        r.add("FAIL", "no layers defined")
    layer_ids = []
    colours = {}
    for layer in layers:
        lid = str(layer.get("id", ""))
        layer_ids.append(lid)
        colour = str(layer.get("colour", ""))
        if not HEX.match(colour):
            r.add("FAIL", f"layer '{lid}' has no valid six-digit hex colour")
        elif colour.upper() in colours:
            r.add("WARN", f"layers '{colours[colour.upper()]}' and '{lid}' share colour {colour}")
        else:
            colours[colour.upper()] = lid
    if layers:
        if len(layers) > MAX_LAYERS:
            r.add("WARN", f"{len(layers)} layers; merge to six or fewer")
        else:
            r.add("OK", f"{len(layers)} layers, one colour each")
    if len(set(layer_ids)) != len(layer_ids):
        r.add("FAIL", "duplicate layer ids")
    layer_index = {lid: i for i, lid in enumerate(layer_ids)}

    # Nodes
    nodes = data.get("nodes") or []
    node_by_id = {}
    names = {}
    dup_ids, dup_names, bad_layer, no_name = [], [], [], []
    for node in nodes:
        nid = str(node.get("id", ""))
        name = str(node.get("name", "")).strip()
        if not name:
            no_name.append(nid or "?")
        if nid in node_by_id:
            dup_ids.append(nid)
        node_by_id[nid] = node
        key = name.lower()
        if key in names:
            dup_names.append(name)
        names[key] = nid
        if node.get("layer") not in layer_index:
            bad_layer.append(nid)
    if dup_ids:
        r.add("FAIL", f"duplicate node ids: {', '.join(sorted(set(dup_ids)))}")
    if dup_names:
        r.add("FAIL", f"duplicate node names: {', '.join(sorted(set(dup_names)))}")
    else:
        r.add("OK", f"{len(nodes)} nodes, names unique")
    if no_name:
        r.add("FAIL", f"nodes with no name: {', '.join(no_name)}")
    if bad_layer:
        r.add("FAIL", f"nodes whose layer is not in layers: {', '.join(bad_layer)}")

    # Views
    view_counts = {}
    for node in nodes:
        view = str(node.get("view", "main"))
        view_counts[view] = view_counts.get(view, 0) + 1
    for view, count in sorted(view_counts.items()):
        if count > MAX_NODES_PER_VIEW:
            r.add("FAIL", f"view '{view}' has {count} boxes; the limit is {MAX_NODES_PER_VIEW}. Split it.")
        else:
            r.add("OK", f"view '{view}' has {count} boxes")

    # Edges
    edges = data.get("edges") or []
    connected = set()
    for edge in edges:
        eid = str(edge.get("id", "?"))
        src, dst = str(edge.get("from", "")), str(edge.get("to", ""))
        if src not in node_by_id or dst not in node_by_id:
            r.add("FAIL", f"edge {eid} points at an unknown node ({src} to {dst})")
            continue
        connected.add(src)
        connected.add(dst)
        label = str(edge.get("label", "")).strip()
        if not label:
            r.add("FAIL", f"edge {eid} ({src} to {dst}) has no label; write a verb phrase")
        else:
            first = re.split(r"\s+", label.lower())[0]
            if first not in VERBS:
                r.add("WARN", f"edge {eid} label '{label}' does not start with a verb from the list")
        s_layer = layer_index.get(node_by_id[src].get("layer"), 0)
        d_layer = layer_index.get(node_by_id[dst].get("layer"), 0)
        if abs(d_layer - s_layer) > 1 and not str(edge.get("note", "")).strip():
            r.add("WARN", f"edge {eid} ({src} to {dst}) skips a layer; add a note saying why")
        sv = node_by_id[src].get("view", "main")
        dv = node_by_id[dst].get("view", "main")
        ev = edge.get("view", sv)
        if sv != dv:
            r.add("WARN", f"edge {eid} joins boxes in different views ({sv} and {dv})")
        if ev not in (sv, dv):
            r.add("WARN", f"edge {eid} is in view '{ev}' but neither end is in it")
    if edges and not any(str(e.get("label", "")).strip() for e in edges):
        r.add("FAIL", "no edge has a label")

    orphans = [
        nid for nid, node in node_by_id.items()
        if nid not in connected and not node.get("standalone")
    ]
    if orphans:
        r.add("FAIL", f"boxes with no arrows: {', '.join(orphans)}; connect them or mark standalone with a reason")
    elif node_by_id:
        r.add("OK", "every box has at least one arrow")

    # Flow
    flow = data.get("flow") or []
    edge_ids = {str(e.get("id")) for e in edges}
    if not flow:
        r.add("WARN", "no numbered request flow")
    else:
        steps = [s.get("step") for s in flow]
        if steps != list(range(1, len(flow) + 1)):
            r.add("FAIL", f"flow steps are {steps}; they must run 1, 2, 3 with no gaps")
        else:
            r.add("OK", f"flow has {len(flow)} numbered steps")
        missing = [str(s.get("edge")) for s in flow if str(s.get("edge")) not in edge_ids]
        if missing:
            r.add("FAIL", f"flow refers to unknown edges: {', '.join(missing)}")

    # Legend
    if data.get("legend") is True:
        r.add("OK", "legend flagged on")
    else:
        r.add("WARN", "no legend flag; the artboard needs a legend of layer colours")


def main():
    parser = argparse.ArgumentParser(description="Check an architecture diagram JSON.")
    parser.add_argument("path", help="diagram.json")
    args = parser.parse_args()
    r = Report()
    try:
        with open(args.path, encoding="utf-8") as fh:
            data = json.load(fh)
        check(data, r)
    except (OSError, ValueError, AttributeError, TypeError) as exc:
        r.add("FAIL", f"could not read diagram: {exc}")
    for status, msg in r.rows:
        print(f"{status:<5} {msg}")
    ok = sum(1 for s, _ in r.rows if s == "OK")
    warn = sum(1 for s, _ in r.rows if s == "WARN")
    fail = sum(1 for s, _ in r.rows if s == "FAIL")
    print(f"\nScore: {r.score()}/100  (OK {ok}, WARN {warn}, FAIL {fail})")


if __name__ == "__main__":
    main()
