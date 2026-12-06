"""Explore four manufacturing software examples with a local, in-memory database."""
import argparse
import json
import sqlite3
from pathlib import Path


def database():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(Path(__file__).with_name("fixture.sql").read_text(encoding="utf-8"))
    return conn


def fleet(conn):
    rows = conn.execute("SELECT name, recipe, backup_ok FROM stations ORDER BY name")
    return [dict(name=r["name"], recipe=r["recipe"], backup="ok" if r["backup_ok"] else "attention") for r in rows]


def evidence(conn, serial, attempt, side, component):
    row = conn.execute(
        """SELECT p.serial, p.attempt, p.side, f.component, f.verdict, f.evidence
           FROM passes p JOIN findings f ON f.pass_id = p.id
           WHERE p.serial = ? AND p.attempt = ? AND p.side = ? AND f.component = ?""",
        (serial, attempt, side, component),
    ).fetchone()
    return dict(row) if row else None


def quality(conn):
    row = conn.execute(
        """SELECT (SELECT COUNT(DISTINCT serial) FROM passes) AS unique_boards,
                  (SELECT COUNT(*) FROM passes) AS inspection_passes,
                  COUNT(*) AS component_observations,
                  COUNT(CASE WHEN verdict = 'false_call' THEN 1 END) AS false_calls,
                  COUNT(CASE WHEN verdict = 'defect' THEN 1 END) AS confirmed_defects
           FROM findings"""
    ).fetchone()
    return dict(row)


def tickets(conn, status=None):
    rows = conn.execute(
        """SELECT e.ticket, e.status, e.message
           FROM ticket_events e
           JOIN (SELECT ticket, MAX(step) AS step FROM ticket_events GROUP BY ticket) latest
             ON e.ticket = latest.ticket AND e.step = latest.step
           WHERE (? IS NULL OR e.status = ?) ORDER BY e.ticket""", (status, status)
    )
    return [dict(r) for r in rows]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest="command", required=True)
    cmds.add_parser("fleet", help="Show the latest station status")
    find = cmds.add_parser("evidence", help="Look up an exact component observation")
    find.add_argument("serial")
    find.add_argument("attempt", type=int)
    find.add_argument("side", choices=("TOP", "BOTTOM"))
    find.add_argument("component")
    cmds.add_parser("quality", help="Count boards, passes and component observations")
    ticket = cmds.add_parser("tickets", help="Show each ticket's latest state")
    ticket.add_argument("--status", choices=("open", "assigned", "closed"))
    args = parser.parse_args()
    conn = database()
    try:
        if args.command == "evidence":
            result = evidence(conn, args.serial, args.attempt, args.side, args.component)
            if result is None:
                parser.exit(1, "No observation matches this serial, pass, side and component.\n")
        elif args.command == "tickets":
            result = tickets(conn, args.status)
        elif args.command == "fleet":
            result = fleet(conn)
        else:
            result = quality(conn)
        print(json.dumps(result, indent=2))
    finally:
        conn.close()


if __name__ == "__main__":
    main()
