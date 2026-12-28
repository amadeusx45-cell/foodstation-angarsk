import json
import os
import tempfile
import threading
import unittest
import urllib.request
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
import server

class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.environment = patch.dict(os.environ, {"SMTP_HOST": ""})
        cls.environment.start()
        cls.temp = tempfile.TemporaryDirectory()
        server.DB = Path(cls.temp.name) / "test.sqlite3"
        server.initialize()
        cls.http = ThreadingHTTPServer(("127.0.0.1", 0), partial(server.Handler, directory=str(server.ROOT)))
        cls.thread = threading.Thread(target=cls.http.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = "http://127.0.0.1:" + str(cls.http.server_port)

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.http.server_close()
        cls.temp.cleanup()
        cls.environment.stop()

    def post(self, path, data):
        req = urllib.request.Request(self.url + path, json.dumps(data).encode(), {"Content-Type":"application/json"})
        with urllib.request.urlopen(req) as response:
            return json.load(response)

    def test_assets_and_menu(self):
        with urllib.request.urlopen(self.url + "/") as response:
            self.assertEqual(response.status, 200)
        for group in server.MENU:
            for item in group["items"]:
                if item["image"]:
                    self.assertTrue((server.ROOT / "assets" / "food" / (item["image"] + ".jpg")).exists(), item["name"])

    def test_animation_scripts_are_served(self):
        for path in ("/sky.js", "/assets/food/night-sky.jpg", "/assets/food/burger-cutout.png"):
            with urllib.request.urlopen(self.url + path) as response:
                self.assertEqual(response.status, 200)
                self.assertTrue(response.read())

    def test_order(self):
        result = self.post("/api/orders", {"name":"Тест", "phone":"+79140000000", "method":"pickup",
            "items":[{"id":1,"qty":2}], "comment":"Тестовая запись"})
        with server.connect() as db:
            row = db.execute("SELECT total FROM orders WHERE id=?", (result["id"],)).fetchone()
        self.assertEqual(row["total"], 720)

    def test_variant_and_sauce(self):
        order = self.post("/api/orders", {"name":"Тест", "phone":"+79140000000", "method":"pickup",
            "items":[{"id":7,"qty":2}, {"id":40,"qty":1,"sauce":"BBQ"}]})
        with server.connect() as db:
            row = db.execute("SELECT total,items FROM orders WHERE id=?", (order["id"],)).fetchone()
        self.assertEqual(row["total"], 940)
        self.assertEqual(json.loads(row["items"])[1]["sauce"], "BBQ")

    def test_delivery(self):
        result = self.post("/api/orders", {"name":"Тест", "phone":"+79140000000", "method":"delivery",
            "address":"Тестовый адрес", "items":[{"id":2,"qty":1}]})
        self.assertGreater(result["id"], 0)

    def test_review(self):
        self.post("/api/reviews", {"name":"Тест", "rating":5, "text":"Тестовый отзыв"})
        with urllib.request.urlopen(self.url + "/api/reviews") as response:
            reviews = json.load(response)
        self.assertEqual(reviews[0]["text"], "Тестовый отзыв")

    def test_notification(self):
        order = self.post("/api/orders", {"name":"Тест", "phone":"+79140000000", "method":"pickup",
            "items":[{"id":1,"qty":1}]})
        settings = {"SMTP_HOST":"example.invalid", "SMTP_FROM":"from@example.invalid",
                    "ORDER_EMAIL":"to@example.invalid", "SMTP_USER":""}
        with patch.dict(os.environ, settings), patch("server.smtplib.SMTP_SSL") as smtp:
            self.assertTrue(server.notify_order(order["id"]))
            self.assertTrue(server.notify_order(order["id"]))
            self.assertEqual(smtp.call_count, 1)

if __name__ == "__main__":
    unittest.main()
