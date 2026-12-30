import tempfile
import unittest
from pathlib import Path
from app import create_app

class TrackerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = str(Path(self.temp.name) / "test.sqlite")
        self.app = create_app({"TESTING": True, "DATABASE": self.path, "DATABASE_URL": None, "SECRET_KEY": "test"})
        self.client = self.app.test_client()
        self.headers = {}
    def tearDown(self):
        self.temp.cleanup()
    def register(self, client, name):
        csrf = client.get("/api/session").json["csrf"]
        response = client.post("/api/register", json={"username":name,"password":"password123"}, headers={"X-CSRF-Token":csrf})
        self.assertEqual(response.status_code, 200)
        return {"X-CSRF-Token":response.json["csrf"]}
    def test_workflow(self):
        self.assertEqual(self.client.get("/api/transactions").status_code,401)
        self.assertEqual(self.client.post("/api/register",json={}).status_code,403)
        self.headers = self.register(self.client,"alice")
        row = {"title":"Lunch","kind":"expense","category":"Food","amount":"120.50","date":"2026-12-01"}
        self.assertEqual(self.client.post("/api/transactions",json=row,headers=self.headers).status_code,201)
        self.assertEqual(self.client.post("/api/transactions",json={**row,"amount":"-2"},headers=self.headers).status_code,400)
        result = self.client.get("/api/transactions?month=2026-12").json
        self.assertEqual(result["summary"]["expense"],12050)
        item = result["items"][0]["id"]
        self.assertEqual(self.client.get("/api/transactions?q=missing").json["items"],[])
        self.assertEqual(self.client.put(f"/api/transactions/{item}",json={**row,"amount":"99"},headers=self.headers).status_code,200)
        self.assertEqual(self.client.post("/api/budget",json={"month":"2026-12","amount":"1000"},headers=self.headers).status_code,200)
        self.assertEqual(self.client.get("/api/transactions?month=2026-12").json["budget"],100000)
        self.assertIn(b"Lunch", self.client.get("/api/export").data)
        other = self.app.test_client()
        headers = self.register(other,"bob")
        self.assertEqual(other.get("/api/transactions").json["items"],[])
        self.assertEqual(other.delete(f"/api/transactions/{item}",headers=headers).status_code,404)
        self.assertEqual(self.client.delete(f"/api/transactions/{item}",headers=self.headers).status_code,200)
        self.assertEqual(self.client.get("/api/transactions").json["items"],[])
    def test_health_and_persistence(self):
        self.assertEqual(self.client.get("/").status_code,200)
        self.assertEqual(self.client.get("/api/health").json["status"],"ok")
        self.register(self.client,"alice")
        app = create_app({"TESTING":True,"DATABASE":self.path,"DATABASE_URL":None,"SECRET_KEY":"test"})
        client = app.test_client()
        csrf = client.get("/api/session").json["csrf"]
        self.assertEqual(client.post("/api/login",json={"username":"alice","password":"password123"},headers={"X-CSRF-Token":csrf}).status_code,200)

if __name__ == "__main__":
    unittest.main()
