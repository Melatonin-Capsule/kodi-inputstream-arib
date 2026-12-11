import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'resources'))
from recording_subtitles import bitmap_subtitle


class RecordingTests(unittest.TestCase):
    subtitles = [
        {'index': 0, 'name': 'arib (External)', 'isdefault': True},
        {'index': 2, 'name': 'Japanese ARIB captions (bitmap)'},
    ]

    def test_prefers_bitmap_to_default_sidecar_on_file_sources(self):
        for path in ['nfs://nas.local/recordings/movie.m2ts',
                     'smb://nas.local/recordings/movie.TS', '/recordings/movie.mts']:
            self.assertEqual(bitmap_subtitle(path, self.subtitles), 2)

    def test_keeps_existing_selection_without_arib(self):
        self.assertIsNone(bitmap_subtitle('/recordings/movie.m2ts', self.subtitles[:1]))

    def test_does_not_override_live_or_other_containers(self):
        for path in ['http://mirakurun.local/cnnj.ts', 'pvr://channels/tv/1',
                     'nfs://nas.local/movie.mkv', '/recordings/movie.mp4']:
            self.assertIsNone(bitmap_subtitle(path, self.subtitles))


if __name__ == '__main__':
    unittest.main()
