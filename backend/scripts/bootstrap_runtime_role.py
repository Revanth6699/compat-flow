"""Provision a non-owner, non-bypass PostgreSQL login for application traffic.

Run only with MIGRATION_DATABASE_URL pointing at the database owner connection.
The runtime password is supplied through RUNTIME_DATABASE_PASSWORD.
"""
from __future__ import annotations

import hashlib
import os
import re

import psycopg
from psycopg import sql
from sqlalchemy.engine import make_url


def main() -> None:
    raw_url = os.environ.get("MIGRATION_DATABASE_URL", "").strip()
    requested_role = os.environ.get("RUNTIME_DATABASE_ROLE", "compatflow_runtime").strip()
    password = os.environ.get("RUNTIME_DATABASE_PASSWORD", "")
    if not raw_url or not password:
        raise SystemExit("MIGRATION_DATABASE_URL and RUNTIME_DATABASE_PASSWORD are required.")
    if not re.fullmatch(r"[a-z_][a-z0-9_]{0,62}", requested_role):
        raise SystemExit("RUNTIME_DATABASE_ROLE must be a simple PostgreSQL identifier.")
    conninfo = make_url(raw_url).set(drivername="postgresql").render_as_string(hide_password=False)

    with psycopg.connect(conninfo) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT current_user, current_database()")
            owner, database = cur.fetchone()
            if requested_role == owner:
                raise SystemExit("Runtime role must not be the migration/database owner.")

            # Derive a stable, password-versioned login name. Never ALTER an
            # existing role: managed Postgres protects provider roles, and a
            # role may be visible in pg_roles without being alterable here.
            # A password rotation naturally selects a new role name.
            suffix = "_r" + hashlib.sha256(password.encode("utf-8")).hexdigest()[:10]
            role = requested_role[: 63 - len(suffix)] + suffix
            counter = 1
            while True:
                cur.execute(
                    "SELECT rolcanlogin, rolsuper, rolcreatedb, rolcreaterole, "
                    "rolreplication, rolbypassrls FROM pg_roles WHERE rolname = %s",
                    (role,),
                )
                flags = cur.fetchone()
                if flags is None:
                    cur.execute(
                        sql.SQL(
                            "CREATE ROLE {} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE "
                            "NOREPLICATION NOBYPASSRLS PASSWORD {}"
                        ).format(sql.Identifier(role), sql.Literal(password))
                    )
                    break

                cur.execute(
                    "SELECT count(*) FROM pg_auth_members m "
                    "JOIN pg_roles u ON u.oid = m.member WHERE u.rolname = %s",
                    (role,),
                )
                memberships = cur.fetchone()[0]
                if flags == (True, False, False, False, False, False) and memberships == 0:
                    break

                extra = f"_r{hashlib.sha256(password.encode('utf-8')).hexdigest()[:8]}_{counter}"
                role = requested_role[: 63 - len(extra)] + extra
                counter += 1

            cur.execute(
                sql.SQL("GRANT CONNECT ON DATABASE {} TO {}").format(
                    sql.Identifier(database), sql.Identifier(role)
                )
            )
            cur.execute(sql.SQL("GRANT USAGE ON SCHEMA public TO {}").format(sql.Identifier(role)))
            cur.execute(
                sql.SQL("GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO {}").format(
                    sql.Identifier(role)
                )
            )
            cur.execute(
                sql.SQL("REVOKE TRUNCATE, REFERENCES, TRIGGER ON ALL TABLES IN SCHEMA public FROM {}").format(
                    sql.Identifier(role)
                )
            )
            cur.execute(
                sql.SQL("GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO {}").format(
                    sql.Identifier(role)
                )
            )
            cur.execute(
                sql.SQL(
                    "ALTER DEFAULT PRIVILEGES FOR ROLE {} IN SCHEMA public "
                    "GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO {}"
                ).format(sql.Identifier(owner), sql.Identifier(role))
            )
            cur.execute(
                sql.SQL(
                    "ALTER DEFAULT PRIVILEGES FOR ROLE {} IN SCHEMA public "
                    "GRANT USAGE, SELECT ON SEQUENCES TO {}"
                ).format(sql.Identifier(owner), sql.Identifier(role))
            )
            cur.execute(
                "SELECT rolcanlogin, rolsuper, rolcreatedb, rolcreaterole, rolreplication, rolbypassrls "
                "FROM pg_roles WHERE rolname = %s",
                (role,),
            )
            flags = cur.fetchone()
            if flags != (True, False, False, False, False, False):
                raise RuntimeError(f"Runtime role retains elevated or invalid attributes: {flags!r}")
            cur.execute(
                "SELECT count(*) FROM pg_auth_members m "
                "JOIN pg_roles u ON u.oid = m.member WHERE u.rolname = %s",
                (role,),
            )
            if cur.fetchone()[0]:
                raise RuntimeError("Runtime role has inherited role memberships; review before use.")
        conn.commit()
    print(role)


if __name__ == "__main__":
    main()
