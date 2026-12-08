import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "data/verified_seed_arrangements.json").read_text())

class VerifiedCarolDataTests(unittest.TestCase):
    def test_four_seed_arrangements_are_present(self):
        self.assertEqual(len(DATA["songs"]), 4)

    def test_each_excerpt_has_32_notes_and_positive_durations(self):
        for song in DATA["songs"]:
            with self.subTest(song=song["title"]):
                self.assertEqual(len(song["melody"]), 32)
                self.assertTrue(all(note["d"] > 0 for note in song["melody"]))

    def test_all_pitches_are_in_c_major_scale(self):
        c_major_pitch_classes = {0, 2, 4, 5, 7, 9, 11}
        for song in DATA["songs"]:
            with self.subTest(song=song["title"]):
                for note in song["melody"]:
                    self.assertIn(note["n"] % 12, c_major_pitch_classes)

    def test_all_arrangements_have_chords_and_valid_bars(self):
        for song in DATA["songs"]:
            with self.subTest(song=song["title"]):
                self.assertTrue(song["chords"])
                total_beats = sum(note["d"] for note in song["melody"])
                self.assertGreaterEqual(song["bars"] * 4, total_beats)

if __name__ == "__main__":
    unittest.main()
