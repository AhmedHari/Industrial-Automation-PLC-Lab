import unittest
from controller import *

class Tests(unittest.TestCase):
    def setUp(self):self.c=Controller(3)
    def start(self):return self.c.scan(Inputs(start=True))
    def test_idle(self):self.assertFalse(self.c.outputs()["conveyor_enable"])
    def test_start(self):self.assertEqual(self.start()["state"],"RUNNING")
    def test_start_blocked_by_part(self):
        self.assertEqual(self.c.scan(Inputs(start=True,part_present=True))["state"],"IDLE")
    def test_accepted(self):
        self.start();self.c.scan(Inputs(part_present=True))
        self.assertEqual(self.c.scan(Inputs(part_exited=True))["accepted"],1)
        self.assertEqual(self.c.scan(Inputs(part_exited=True))["accepted"],1)
    def test_reject_latched(self):
        self.start()
        self.assertTrue(self.c.scan(Inputs(part_present=True,reject=True))["reject_gate"])
        self.assertTrue(self.c.scan(Inputs())["reject_gate"])
        self.assertEqual(self.c.scan(Inputs(part_exited=True))["rejected"],1)
    def test_jam(self):
        self.start();self.c.scan(Inputs(part_present=True))
        for _ in range(3):o=self.c.scan(Inputs())
        self.assertEqual(o["alarm"],"PART_TIMEOUT")
        self.assertFalse(o["conveyor_enable"])
    def test_guard_priority(self):
        self.start();o=self.c.scan(Inputs(start=True,guard_closed=False))
        self.assertEqual(o["alarm"],"GUARD_OPEN");self.assertFalse(o["conveyor_enable"])
    def test_reset_not_restart(self):
        self.start();self.c.scan(Inputs(guard_closed=False))
        self.assertEqual(self.c.scan(Inputs(start=True,reset=True))["state"],"FAULT")
        self.assertEqual(self.c.scan(Inputs(reset=True))["state"],"IDLE")
        self.assertEqual(self.c.scan(Inputs())["state"],"IDLE")
        self.assertEqual(self.start()["state"],"RUNNING")
    def test_stop_priority_and_edge(self):
        self.start();self.assertEqual(self.c.scan(Inputs(start=True,stop=True))["state"],"IDLE")
        self.assertEqual(self.c.scan(Inputs(start=True))["state"],"IDLE")
    def test_demo(self):
        d=run_demo();self.assertEqual(d[-1]["alarm"],"GUARD_OPEN")
        self.assertEqual((d[-1]["accepted"],d[-1]["rejected"]),(1,1))

if __name__=="__main__":unittest.main()
