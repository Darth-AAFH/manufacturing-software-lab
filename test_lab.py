import unittest
from lab import database, evidence, fleet, quality, tickets


class ManufacturingExamples(unittest.TestCase):
    def setUp(self):
        self.conn = database()
        self.addCleanup(self.conn.close)

    def test_station_with_failed_backup_is_flagged(self):
        self.assertEqual([(s["name"], s["backup"]) for s in fleet(self.conn)],
                         [("BENCH-A", "ok"), ("BENCH-B", "attention")])

    def test_reinspection_has_its_own_evidence(self):
        self.assertEqual(evidence(self.conn, "DEMO-BOARD-01", 1, "TOP", "R7")["evidence"], "sample-a")
        self.assertEqual(evidence(self.conn, "DEMO-BOARD-01", 2, "TOP", "R7")["evidence"], "sample-b")

    def test_opposite_side_is_independent(self):
        self.assertEqual(evidence(self.conn, "DEMO-BOARD-01", 1, "BOTTOM", "R7")["evidence"], "sample-c")

    def test_missing_pass_cannot_fall_back(self):
        self.assertIsNone(evidence(self.conn, "DEMO-BOARD-01", 2, "BOTTOM", "R7"))

    def test_boards_passes_and_findings_have_different_counts(self):
        self.assertEqual(quality(self.conn), dict(unique_boards=2, inspection_passes=4,
                         component_observations=5, false_calls=1, confirmed_defects=1))

    def test_ticket_status_uses_latest_event(self):
        self.assertEqual([t["ticket"] for t in tickets(self.conn, "assigned")], [1001])
        self.assertEqual(tickets(self.conn, "open"), [])
        self.assertEqual([t["ticket"] for t in tickets(self.conn, "closed")], [1002])


if __name__ == "__main__":
    unittest.main()
