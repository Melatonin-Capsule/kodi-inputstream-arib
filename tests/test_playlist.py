import unittest
from unittest.mock import patch

import playlist_server as playlist


class PlaylistTests(unittest.TestCase):
    def setUp(self):
        self.old = dict(playlist.CACHE)
        playlist.CACHE.update(body=b'', channels=0, updated=0)

    def tearDown(self):
        playlist.CACHE.update(self.old)

    def example(self):
        return ('#EXTM3U x-tvg-url="http://mirakurun.local:40772/api/iptv/xmltv"\n'
                '#EXTINF:-1 tvg-id="400101" tvg-logo="logo.png",NHK BS\n'
                'http://mirakurun.local:40772/api/services/400101/stream\n')

    def test_preserves_metadata_urls_and_sets_broadcast_sid(self):
        body, count = playlist.transform_playlist(self.example())
        lines = body.decode().splitlines()
        self.assertEqual(count, 1)
        for original in self.example().splitlines():
            self.assertIn(original, lines)
        self.assertIn('#KODIPROP:inputstream.arib.program_number=101', lines)
        self.assertIn('#KODIPROP:inputstream=inputstream.arib', lines)

    def test_rejects_unexpected_media_and_inconsistent_channels(self):
        for value in [self.example().replace('services/400101', 'unexpected/400101'),
                      self.example().replace('http://mirakurun.local', 'http://other.invalid'),
                      '#EXTM3U\n', self.example() + '#EXTINF:-1,missing URL\n',
                      self.example().replace('400101/stream', '400000/stream')]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                playlist.transform_playlist(value)

    def test_returns_last_good_playlist_after_upstream_failure(self):
        playlist.CACHE.update(body=b'cached', channels=1, updated=0)
        with patch.object(playlist.urllib.request, 'urlopen', side_effect=OSError):
            self.assertEqual(playlist.get_playlist(), (b'cached', 1, True))

    def test_fails_without_cached_playlist(self):
        with patch.object(playlist.urllib.request, 'urlopen', side_effect=OSError):
            with self.assertRaises(OSError):
                playlist.get_playlist()


if __name__ == '__main__':
    unittest.main()
