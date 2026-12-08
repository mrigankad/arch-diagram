# Verb list for arrow labels

An arrow label is a verb phrase: the verb, then what crosses the arrow, then the target. The checker accepts a label whose first word is on the list below. Add a verb here when a real label needs one, and add it to `VERBS` in `scripts/check_diagram.py` at the same time.

## Accepted verbs

requests, sends, forwards, routes, calls, invokes, queries, reads, writes, updates, deletes, creates, fetches, pulls, pushes, posts, publishes, subscribes, consumes, emits, enqueues, dequeues, stores, caches, replicates, syncs, streams, exports, imports, loads, saves, persists, indexes, validates, checks, verifies, authenticates, authorises, authorizes, signs, encrypts, decrypts, charges, reserves, notifies, alerts, logs, records, reports, returns, responds, receives, accepts, rejects, transforms, parses, renders, serves, proxies, monitors, reconciles, schedules, triggers, assigns, sets, gets, looks, resolves

## Good and weak labels

| Weak | Why | Better |
|---|---|---|
| "data" | Not a verb phrase | "writes order to" |
| "API" | Names the thing, not the action | "calls pricing API for" |
| "uses" | Vague | "reads rates from" |
| "to" | Says nothing | "sends invoice to" |
| "connection" | Describes a state | "opens session with" |
| "stuff" | Says nothing | "returns status to" |
| "handles" | Vague | "validates payload before" |
| "Order" (noun) | Not a verb | "publishes order event to" |

## Rules for labels

- Start with the verb, in the present tense, third person or plain imperative form. "Sends", "send" and "sends order" are all accepted if the first word is on the list.
- Name the thing that crosses the arrow in two or three words.
- Name the target when it helps: "writes order to store".
- Keep the label under 40 characters so it fits the arrow at 12 px.
- A return arrow gets its own verb: "returns status to", not the same label reversed.
