# Contributing

One folder per platform. Each folder needs:

1. A README with a quickstart under two minutes.
2. Copy-paste config in the platform's real current format, with the source doc linked.
3. A working example. Test it: config parses, example runs against a mocked transport or the live health endpoint.
4. API key only as the `AXEBG_API_KEY` placeholder. Never commit a real key.
5. No pricing figures anywhere. No em dashes or en dashes in copy.

Run the checks before opening a pull request:

```bash
python3 scripts/check.py
```

CI runs the same checks on every push.
