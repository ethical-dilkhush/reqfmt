# reqfmt documentation

See [README.md](../README.md) for usage and installation.

## Design Notes

- `reqfmt` is a flat single-module Python CLI.
- It uses `dataclasses` to represent parsed requirement lines.
- Sorting is done by lowercase package name.
- Extras are normalized to compact `pkg[a,b]` form.
- Comments and non-requirement lines are preserved in their original order.
