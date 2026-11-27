"""Run with: python -m unittest -v"""
import importlib.util
from pathlib import Path
import sys
import unittest

from app import app as stack_app

QUEUE_DIR = Path(__file__).parent / "queue-simulator"
sys.path.insert(0, str(QUEUE_DIR))
spec = importlib.util.spec_from_file_location("queue_application", QUEUE_DIR / "app.py")
queue_module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = queue_module
spec.loader.exec_module(queue_module)


class SimulatorTests(unittest.TestCase):
    def setUp(self):
        stack_app.config.update(TESTING=True)
        queue_module.app.config.update(TESTING=True)
        self.stack = stack_app.test_client()
        self.queue = queue_module.app.test_client()

    def operate(self, client, action, value=""):
        response = client.post("/operate", data={"action": action, "value": value}, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        return response.get_data(as_text=True)

    def state(self, client):
        with client.session_transaction() as session:
            return session.get("items", []), session.get("removed", [])

    def test_required_queue_sequence(self):
        for value in ("100", "200", "300"):
            self.operate(self.queue, "enqueue", value)
        self.assertEqual(self.state(self.queue), (["100", "200", "300"], []))
        page = self.operate(self.queue, "peek")
        self.assertEqual(page.count('class="item stack-item peek"'), 1)
        self.assertIn('<span>100</span>', page)
        self.assertIn('<small>Front</small>', page)
        self.assertIn('<small>Rear</small>', page)
        self.assertEqual(self.state(self.queue)[0], ["100", "200", "300"])
        self.operate(self.queue, "dequeue")
        self.assertEqual(self.state(self.queue), (["200", "300"], ["100"]))
        self.operate(self.queue, "enqueue", "400")
        self.assertEqual(self.state(self.queue)[0], ["200", "300", "400"])
        self.operate(self.queue, "dequeue")
        self.assertEqual(self.state(self.queue), (["300", "400"], ["100", "200"]))
        self.operate(self.queue, "clear")
        self.assertEqual(self.state(self.queue), ([], []))

    def test_duplicates_remove_only_one_front_item(self):
        for value in ("100", "100", "200"):
            self.operate(self.queue, "enqueue", value)
        page = self.operate(self.queue, "peek")
        self.assertEqual(page.count('class="item stack-item peek"'), 1)
        self.operate(self.queue, "dequeue")
        self.assertEqual(self.state(self.queue), (["100", "200"], ["100"]))
        self.operate(self.queue, "dequeue")
        self.assertEqual(self.state(self.queue), (["200"], ["100", "100"]))

    def test_stack_lifo_and_clear(self):
        for value in ("100", "200", "300"):
            self.operate(self.stack, "push", value)
        page = self.operate(self.stack, "peek")
        self.assertIn("Top is 300", page)
        self.assertEqual(page.count('class="item stack-item peek"'), 1)
        self.assertEqual(self.state(self.stack)[0], ["100", "200", "300"])
        self.operate(self.stack, "pop")
        self.assertEqual(self.state(self.stack), (["100", "200"], ["300"]))
        self.operate(self.stack, "clear")
        self.assertEqual(self.state(self.stack), ([], []))

    def test_empty_operations_and_blank_inputs(self):
        for client, add, remove, name in (
            (self.stack, "push", "pop", "Stack"),
            (self.queue, "enqueue", "dequeue", "Queue"),
        ):
            self.assertIn("Enter a value", self.operate(client, add, "   "))
            self.assertIn(f"{name} is empty", self.operate(client, remove))
            self.assertIn(f"{name} is empty", self.operate(client, "peek"))
            self.assertEqual(self.state(client), ([], []))

    def test_starter_routes_and_input_limits(self):
        for client, add, route in ((self.stack, "push", "/stack"), (self.queue, "enqueue", "/queue")):
            self.assertEqual(client.get("/contact").status_code, 200)
            response = client.post(route, data={"action": add, "value": "100"}, follow_redirects=True)
            self.assertEqual(response.status_code, 200)
            self.assertIn("24 characters", self.operate(client, add, "x" * 25))
            self.assertEqual(self.state(client)[0], ["100"])
            for value in range(19):
                self.operate(client, add, str(value))
            self.assertIn("full", self.operate(client, add, "overflow"))
            self.assertEqual(len(self.state(client)[0]), 20)

    def test_sessions_are_independent_and_html_is_escaped(self):
        self.operate(self.queue, "enqueue", "<script>alert(1)</script>")
        page = self.queue.get("/").get_data(as_text=True)
        self.assertNotIn("<script>alert(1)</script>", page)
        other = queue_module.app.test_client()
        self.assertIn("Queue is empty", other.get("/").get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
