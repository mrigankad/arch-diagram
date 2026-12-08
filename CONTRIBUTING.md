# Contributing

## Changing a check
1. Edit the check in `scripts/check_diagram.py`. Keep one status per item: OK, WARN or FAIL.
2. Update the matching rule in `SKILL.md` and the schema in `references/diagram-schema.md`.
3. Run the checker on both samples. The sample must still score 100 and the bad one must still fail.

## Adding a verb
Add the verb to the list in `references/verb-list.md` and to the `VERBS` set in `scripts/check_diagram.py`. Keep both lists the same.

## Testing
```sh
python -I scripts/check_diagram.py scripts/examples/diagram.sample.json
python -I scripts/check_diagram.py scripts/examples/diagram.bad.json
```

## Style
Plain words. No em or en dashes in labels, notes or skill text. Examples use invented systems, never a real client's architecture.
