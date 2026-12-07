"""One connection pool per database role.

    owner -> neondb_owner  : DDL and scripts only
    app   -> app_rw        : API, result writer
    ro    -> agent_ro      : tools and run_sql (read-only)
    rw    -> agent_rw      : harness memory

Usage:
    with conn("app") as c:
        row = c.execute("SELECT 1 AS x").fetchone()   # -> {"x": 1}
The block commits on success and rolls back on error.
"""
import threading
from contextlib import contextmanager
from typing import Iterator

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from common.config import settings

ROLE_SETTING = {"owner": "neon_owner_url", "app": "app_rw_url", "ro": "agent_ro_url", "rw": "agent_rw_url"}

_pools: dict[str, ConnectionPool] = {}
_lock = threading.Lock()


def url_for(role: str) -> str:
    if role not in ROLE_SETTING:
        raise ValueError(f"unknown db role {role!r}; expected one of {sorted(ROLE_SETTING)}")
    url = getattr(settings(), ROLE_SETTING[role])
    if not url:
        raise RuntimeError(f"{ROLE_SETTING[role].upper()} is not set (see .env.example)")
    return url


def pool(role: str) -> ConnectionPool:
    with _lock:
        p = _pools.get(role)
        if p is None:
            p = ConnectionPool(
                url_for(role),
                min_size=1,
                max_size=10,
                open=True,
                check=ConnectionPool.check_connection,  # Neon closes idle connections
                # prepare_threshold=None: Neon's pooler (PgBouncer, transaction mode) breaks server-side prepared statements
                kwargs={"row_factory": dict_row, "prepare_threshold": None},
            )
            _pools[role] = p
        return p


@contextmanager
def conn(role: str = "app") -> Iterator[psycopg.Connection]:
    with pool(role).connection() as c:
        yield c


def connect(role: str, autocommit: bool = True) -> psycopg.Connection:
    """Unpooled connection (scripts, DDL, tests that check role permissions)."""
    return psycopg.connect(url_for(role), autocommit=autocommit, row_factory=dict_row, prepare_threshold=None)


def close_all() -> None:
    with _lock:
        for p in _pools.values():
            p.close()
        _pools.clear()
