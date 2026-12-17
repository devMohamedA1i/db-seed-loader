import json
import sqlite3

from db_seed_loader import SeedLoader, topo_sort_tables
from db_seed_loader.cli import main


def make_conn():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE authors (id INTEGER PRIMARY KEY, name TEXT)")
    conn.execute(
        "CREATE TABLE books (id INTEGER PRIMARY KEY, "
        "author_id INTEGER REFERENCES authors(id), title TEXT)"
    )
    conn.commit()
    return conn


def test_fk_order_and_idempotency():
    conn = make_conn()
    loader = SeedLoader(conn)
    data = {
        "books": [{"id": 1, "author_id": 1, "title": "T"}],
        "authors": [{"id": 1, "name": "Ada"}],
    }
    result = loader.load(data, dependencies={"books": ["authors"]})
    assert result["order"] == ["authors", "books"]
    assert conn.execute("SELECT COUNT(*) FROM books").fetchone()[0] == 1
    again = loader.load(data, dependencies={"books": ["authors"]})
    assert again["inserted"] == {"authors": 0, "books": 0}
    assert conn.execute("SELECT COUNT(*) FROM authors").fetchone()[0] == 1


def test_cycle_detection():
    import pytest

    with pytest.raises(ValueError):
        topo_sort_tables(["a", "b"], {"a": ["b"], "b": ["a"]})


def test_cli(tmp_path, capsys):
    db = str(tmp_path / "seed.db")
    assert main(["--db", db, "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["order"] == ["authors", "books"]
