"""Unit tests for the Rock-Paper-Scissors Tournament Manager.
Author Dima K."""

from pathlib import Path
import tempfile
import unittest

from rps_tournament import Tournament, round_winner, merge_sort, score_key


class TestTournament(unittest.TestCase):
    def setUp(self):
        self.t = Tournament()
        for name in ("Zoe", "Ann", "Ben", "Cara", "Dan"):
            self.t.add_player(name)

    def test_all_nine_move_combinations(self):
        cases = [
            ("R", "R", 0), ("R", "P", 2), ("R", "S", 1),
            ("P", "R", 1), ("P", "P", 0), ("P", "S", 2),
            ("S", "R", 2), ("S", "P", 1), ("S", "S", 0)
        ]
        for a, b, expected in cases:
            self.assertEqual(round_winner(a, b), expected)
        with self.assertRaises(ValueError):
            round_winner("X", "R")

    def test_winner_retention(self):
        self.assertEqual(self.t.start_game(), ("Zoe", "Ann"))
        for _ in range(10):
            self.t.play_round("R", "S")
        self.assertEqual(self.t.player1, "Zoe")
        self.assertEqual(list(self.t.queue), ["Ben", "Cara", "Dan", "Ann"])
        self.assertEqual(self.t.leaderboard["Zoe"].score, 10)
        self.assertEqual(self.t.leaderboard["Zoe"].games_won, 1)
        self.assertEqual(self.t.leaderboard["Ann"].games_played, 1)
        self.assertFalse(self.t.active)

        self.assertEqual(self.t.start_game(), ("Zoe", "Ben"))
        for _ in range(10):
            self.t.play_round("R", "P")
        self.assertEqual(self.t.player1, "Ben")
        self.assertEqual(list(self.t.queue), ["Cara", "Dan", "Ann", "Zoe"])
        self.assertEqual(self.t.leaderboard["Ben"].games_won, 1)

    def test_tied_game(self):
        self.t.start_game()
        for _ in range(5):
            self.t.play_round("R", "S")
            self.t.play_round("R", "P")
        self.assertEqual(self.t.player1, "Zoe")
        self.assertEqual(list(self.t.queue), ["Ben", "Cara", "Dan", "Ann"])
        for name in ("Zoe", "Ann"):
            p = self.t.leaderboard[name]
            self.assertEqual((p.score, p.games_won, p.games_played), (5, 0, 1))

    def test_undo(self):
        self.t.start_game()
        with self.assertRaises(ValueError):
            self.t.undo_last_round()
        self.t.play_round("R", "S")
        self.t.play_round("R", "R")
        self.assertIsNone(self.t.undo_last_round())
        self.assertEqual(self.t.points1, 1)
        self.assertEqual(self.t.undo_last_round(), "Zoe")
        self.assertEqual(self.t.points1, 0)
        self.assertEqual(self.t.leaderboard["Zoe"].score, 0)
        self.assertEqual(len(self.t.round_stack), 0)
        with self.assertRaises(ValueError):
            self.t.undo_last_round()

    def set_scores(self):
        for name, score in (("Zoe", 3), ("Ann", 8), ("Ben", 8),
                            ("Cara", 0), ("Dan", 2)):
            self.t.leaderboard[name].score = score

    def test_leaderboards_and_mergesort(self):
        self.set_scores()
        self.assertEqual([p.name for p in self.t.by_name()],
                         ["Ann", "Ben", "Cara", "Dan", "Zoe"])
        self.assertEqual([p.name for p in self.t.by_score()],
                         ["Ann", "Ben", "Zoe", "Dan", "Cara"])
        players = list(self.t.leaderboard.values())
        self.assertEqual(merge_sort(players, score_key),
                         sorted(players, key=score_key))

    def test_top_k(self):
        self.set_scores()
        self.assertEqual([p.name for p in self.t.top_k(3)],
                         ["Ann", "Ben", "Zoe"])
        self.assertEqual(self.t.top_k(100), self.t.by_score())
        with self.assertRaises(ValueError):
            self.t.top_k(0)

    def test_binary_search(self):
        self.assertEqual(self.t.find_player(" aNN "),
                         self.t.leaderboard["Ann"])
        self.assertIsNone(self.t.find_player("Nobody"))

    def test_save_and_load(self):
        self.t.start_game()
        for _ in range(10):
            self.t.play_round("R", "P")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tournament.json"
            self.t.save(path)
            loaded = Tournament()
            loaded.load(path)
            self.assertEqual(list(loaded.queue), list(self.t.queue))
            self.assertEqual(loaded.player1, self.t.player1)
            self.assertEqual([vars(p) for p in loaded.by_name()],
                             [vars(p) for p in self.t.by_name()])
            self.assertEqual(loaded.start_game(), ("Ann", "Ben"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
