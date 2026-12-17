"""Deterministic JSON database seeder with FK topological ordering."""

from __future__ import annotations

import json
from pathlib import Path


def topo_sort_tables(tables, dependencies):
    """dependencies: {table: [tables it references]} -> insert order."""
    order = []
    visited = set()
    temp = set()

    def visit(table):
        if table in temp:
            raise ValueError(f"circular foreign-key dependency involving {table}")
        if table in visited:
            return
        temp.add(table)
        for dep in dependencies.get(table, []) or []:
            if dep in tables:
                visit(dep)
        temp.discard(table)
        visited.add(table)
        order.append(table)

    for table in tables or []:
        visit(str(table))
    return order


class SeedLoader:
    def __init__(self, conn):
        self.conn = conn
        self.conn.execute("PRAGMA foreign_keys = ON")

    def _quote(self, name):
        return '"' + str(name).replace('"', '""') + '"'

    def load(self, data, dependencies=None, idempotent=True):
        """data: {table: [row-dicts]}; dependencies: {table: [referenced tables]}"""
        dependencies = dependencies or {}
        tables = list(data)
        order = topo_sort_tables(tables, dependencies)
        inserted = {}
        skipped = {}
        cursor = self.conn.cursor()
        for table in order:
            rows = data.get(table, []) or []
            count_in = 0
            count_skip = 0
            for row in rows:
                row = dict(row)
                cols = list(row.keys())
                if not cols:
                    continue
                col_sql = ", ".join(self._quote(c) for c in cols)
                marks = ", ".join("?" for _ in cols)
                verb = "INSERT OR IGNORE" if idempotent else "INSERT"
                cursor.execute(
                    f"{verb} INTO {self._quote(table)} ({col_sql}) VALUES ({marks})",
                    [row[c] for c in cols],
                )
                if cursor.rowcount and cursor.rowcount > 0:
                    count_in += 1
                else:
                    count_skip += 1
            inserted[table] = count_in
            skipped[table] = count_skip
        self.conn.commit()
        return {"order": order, "inserted": inserted, "skipped": skipped}

    def load_file(self, path, dependencies=None):
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if isinstance(data, dict) and "tables" in data:
            dependencies = data.get("dependencies", dependencies)
            data = data["tables"]
        return self.load(data, dependencies=dependencies)


def seed_database(conn, data, dependencies=None):
    return SeedLoader(conn).load(data, dependencies=dependencies)
