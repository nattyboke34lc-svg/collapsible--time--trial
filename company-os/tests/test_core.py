import tempfile
import unittest
from pathlib import Path
from company_os.store import Store
from company_os.orchestrator import Orchestrator
from company_os.agents import load_agents

class CompanyOSTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = Store(Path(self.tmp.name) / "test.sqlite3")
        self.flow = Orchestrator(self.store)

    def tearDown(self):
        self.tmp.cleanup()

    def test_seven_roles_exist(self):
        self.assertEqual({a["id"] for a in load_agents()},
                         {"founder","ceo","cfo","coo","cmo","cto","board"})

    def test_marketing_task_routes_to_cmo(self):
        task = self.store.add_task("Plan launch", "Draft a launch outline", "marketing")
        result = self.flow.run_task(task["id"])
        self.assertEqual(result["agent"], "cmo")
        self.assertTrue(result["approval_required"])
        self.assertEqual(self.store.get_task(task["id"])["status"], "awaiting_human_review")

    def test_unknown_department_falls_back_to_ceo(self):
        task = self.store.add_task("Unsorted task", "", "unknown")
        result = self.flow.run_task(task["id"])
        self.assertEqual(result["agent"], "ceo")

    def test_finance_task_is_not_a_payment(self):
        task = self.store.add_task("Review costs", "", "finance")
        result = self.flow.run_task(task["id"])
        self.assertEqual(result["agent"], "cfo")
        self.assertIn("move money", " ".join(load_agents()[2]["cannot"]))

if __name__ == "__main__":
    unittest.main()
