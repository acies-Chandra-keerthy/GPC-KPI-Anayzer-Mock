"""Run a SQL file (or an inline query) against Neon.

    python scripts/run_sql.py sql/00_roles_schemas.sql          # as owner
    python scripts/run_sql.py -q "SELECT count(*) FROM kpi.v_prolink_orders" --role ro
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.db import connect  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?", help="path to a .sql file")
    ap.add_argument("-q", "--query", help="inline SQL instead of a file")
    ap.add_argument("--role", default="owner", choices=["owner", "app", "ro", "rw"])
    a = ap.parse_args()
    if not (a.file or a.query):
        ap.error("give a file or --query")

    sql = a.query or Path(a.file).read_text(encoding="utf-8")
    label = a.file or "query"
    # No parameters -> psycopg sends the whole script in one round trip, so DO $$ blocks and
    # multiple statements work. autocommit=False makes the file all-or-nothing.
    with connect(a.role, autocommit=False) as c:
        cur = c.execute(sql)
        rows = cur.fetchall() if cur.description else None
    print(f"OK  {label}  (role={a.role})")
    for r in (rows or [])[:50]:
        print(dict(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
