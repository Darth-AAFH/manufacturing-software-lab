import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from examples import operations
from portfolio import NAMES,run

class PortfolioTests(unittest.TestCase):
    def test_each_example(self):
        with TemporaryDirectory() as tmp:
            d=Path(tmp)
            r={name:run(name,d/name,question="reiniciar equipo" if name=="juno" else "tickets asignados") for name in NAMES}
            self.assertEqual(r["programs"]["missing"],["D2"])
            self.assertEqual(r["transfer"]["delivery"],["stored","duplicate"])
            self.assertEqual(r["ict"],{"boards":2,"readings":3,"out_of_range":["R7"]})
            self.assertEqual(len(r["visorone"]),3)
            self.assertNotEqual((d/"visorone/sample-a.png").read_bytes(),(d/"visorone/sample-b.png").read_bytes())
            self.assertEqual(r["cad"]["side"],"TOP")
            self.assertTrue((d/"cad/map.svg").is_file())
            self.assertEqual(r["finding"]["evidence"],"sample-b")
            self.assertFalse(run("finding",d/"negative",side="BOTTOM")["found"])
            self.assertEqual(r["depth"]["peak_above_edge_um"],10)
            self.assertTrue(r["capture"]["confirmed"])
            self.assertEqual(r["capture"]["pending_after_ack"],0)
            self.assertTrue(r["mosaic"]["matches_reference"])
            self.assertEqual(r["metrics"]["false_calls"],1)
            self.assertEqual(r["chip"]["tickets"],[1001])
            self.assertTrue((d/"chip"/r["chip"]["source"]).is_file())
            self.assertEqual(r["gate"],{"DEMO-A":"hold","DEMO-B":"release"})
            self.assertEqual(r["tickets"]["timeline"][-1]["status"],"closed")
            self.assertEqual(r["attendance"]["hours"],8.0)
            self.assertEqual(r["attendance"]["duplicate_punches"],1)
            self.assertEqual(r["xray"]["bounds_px"],(16,38,69,79))
            self.assertEqual(r["report"]["observations"],3)
            self.assertEqual((d/"report/report.html").read_text().count("<figure>"),3)
            self.assertEqual([m[2] for m in r["solder"]["measurements"]],[4.25,2.7])
            self.assertEqual(r["matrix"]["decoded"],"DEMO-BOARD-01")
            self.assertEqual(r["wip"],{"2026-01-01":1,"2026-01-02":2})
            self.assertEqual(r["juno"]["route_to"],"test engineering")
            self.assertEqual(len(r["panel"]["b"]),2)
            self.assertGreater(r["segment"]["iou"],0)
            self.assertLess(r["segment"]["iou"],1)

    def test_unknown_inputs(self):
        with TemporaryDirectory() as tmp:
            d=Path(tmp)
            self.assertFalse(run("chip",d,question="other")["match"])
            self.assertFalse(run("xray",d,component="missing")["found"])
            self.assertEqual(run("report",d,serial="missing")["observations"],0)
            self.assertEqual(operations.juno("other")["route_to"],"triage")
