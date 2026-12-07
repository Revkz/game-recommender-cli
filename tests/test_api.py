import unittest
from fastapi.testclient import TestClient
from src.api import app

class TestGameAPI(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_root(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_stats(self):
        response = self.client.get("/stats")
        self.assertEqual(response.status_code, 200)
        self.assertIn("average_rating", response.json())

    def test_create_game_validation_error(self):
        response = self.client.post("/games", json={"title": "Bad", "tags": ["RPG"], "rating": 15.0})
        self.assertEqual(response.status_code, 422)

    def test_delete_missing_game(self):
        response = self.client.delete("/games/NoneExistentGame12345")
        self.assertEqual(response.status_code, 404)

if __name__ == "__main__":
    unittest.main()