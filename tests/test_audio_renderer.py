import json
import tempfile
import unittest
from pathlib import Path
from src.render_audio_medley import validate_manifest

class AudioManifestTests(unittest.TestCase):
    def test_requires_recorded_lead(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaisesRegex(ValueError, "recorded nylon-guitar lead"):
                validate_manifest({"songs":[{"title":"Test","stems":{}}]}, root)

    def test_accepts_existing_recorded_stems(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"lead.wav").write_bytes(b"audio")
            data = {"songs":[{"title":"Test","stems":{"lead":"lead.wav"}}]}
            songs = validate_manifest(data, root)
            self.assertEqual(songs[0]["title"], "Test")
            self.assertEqual(songs[0]["stems"]["lead"], (root/"lead.wav").resolve())

if __name__ == "__main__":
    unittest.main()
