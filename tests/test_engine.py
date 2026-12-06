import unittest
from src.engine import calculate_similarity, find_recommendations

class TestEngine(unittest.TestCase):
    def setUp(self):
        self.sample_db =[
            {"title":"Game A","tags":["Action","RPG"],"rating":9.0},
            {"title":"Game B","tags":["Puzzle","Sci-Fi"],"rating":8.5},
        
        ]
    def test_exact_match(self):
        score = calculate_similarity(["Action","RPG"], {"action","rpg"})
        self.assertEqual(score,100.0)

    def test_no_match(self):
        score = calculate_similarity(["Puzzle"], {"action"})
        self.assertEqual(score, 0.0)

    def test_exclude_dislikes(self):
        results = find_recommendations(self.sample_db, {"action"}, {"rpg"},0.0)
        self.assertEqual(len(results), 0)

if __name__ == "__main__":
    unittest.main()