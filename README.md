# db-seed-loader

Deterministic YAML/JSON database seeder with foreign-key topological ordering and idempotent inserts. Built with Python for storage engines, SQLite internals, and caching, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Seeds fail when child rows precede parents or reruns duplicate data. This loader topo-sorts tables by declared FK dependencies and inserts idempotently.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Seed the demo schema:

```bash
db-seed-loader --db app.db --json
```

3. Custom seed file:

```bash
db-seed-loader seed.json --db app.db --json
```

## Architecture

Seed JSON may be `{tables: {...}, dependencies: {...}}` or a bare table map. Ordering DFS-visits referenced tables first (cycles raise); inserts use `INSERT OR IGNORE` by default with per-table counts.

## Usage

```python
from db_seed_loader import seed_database

result = seed_database(conn, data, dependencies={"books": ["authors"]})
print(result["order"])
```

CLI flags: required `--db PATH`, optional positional `seed`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
