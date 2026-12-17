"""CLI for db-seed-loader."""

from __future__ import annotations

import argparse
import json
import sqlite3

from . import __version__
from .core import SeedLoader


def build_parser():
    p = argparse.ArgumentParser(prog="db-seed-loader", description="Seed a SQLite DB from JSON.")
    p.add_argument("--db", required=True)
    p.add_argument("seed", nargs="?", default=None)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


DEMO_SCHEMA = [
    "CREATE TABLE IF NOT EXISTS authors (id INTEGER PRIMARY KEY, name TEXT)",
    "CREATE TABLE IF NOT EXISTS books (id INTEGER PRIMARY KEY, "
    "author_id INTEGER REFERENCES authors(id), title TEXT)",
]
DEMO_DATA = {
    "tables": {
        "books": [{"id": 1, "author_id": 1, "title": "Seeded Book"}],
        "authors": [{"id": 1, "name": "Ada"}],
    },
    "dependencies": {"books": ["authors"]},
}


def main(argv=None):
    args = build_parser().parse_args(argv)
    conn = sqlite3.connect(args.db)
    for stmt in DEMO_SCHEMA:
        conn.execute(stmt)
    conn.commit()
    loader = SeedLoader(conn)
    if args.seed:
        result = loader.load_file(args.seed)
    else:
        result = loader.load(DEMO_DATA["tables"], dependencies=DEMO_DATA["dependencies"])
    conn.close()
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
