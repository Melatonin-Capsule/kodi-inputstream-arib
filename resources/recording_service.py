"""Prefer broadcast ARIB over text sidecars once, when a TS file starts.

Does not reopen playback, alter files or override subsequent manual choices.
"""
import json
import sys
import time
from pathlib import Path

import xbmc

sys.path.insert(0, str(Path(__file__).parent))
from recording_subtitles import bitmap_subtitle


def rpc(method, params):
    return json.loads(xbmc.executeJSONRPC(json.dumps(
        {'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params}))).get('result')


class CaptionPlayer(xbmc.Player):
    deadline = 0

    def onAVStarted(self):
        self.deadline = time.monotonic() + 15

    def onPlayBackStopped(self):
        self.deadline = 0

    def onPlayBackEnded(self):
        self.deadline = 0


def main():
    player = CaptionPlayer()
    monitor = xbmc.Monitor()
    xbmc.log('ARIB recording subtitle preference service started', xbmc.LOGINFO)
    while not monitor.waitForAbort(0.25):
        if not player.deadline:
            continue
        if time.monotonic() > player.deadline:
            player.deadline = 0
            continue
        try:
            if not player.isPlayingVideo():
                continue
            path = player.getPlayingFile()
            properties = rpc('Player.GetProperties', {'playerid': 1, 'properties': ['subtitles']})
            if not properties:
                continue
            index = bitmap_subtitle(path, properties['subtitles'])
            if index is not None:
                result = rpc('Player.SetSubtitle', {'playerid': 1, 'subtitle': index, 'enable': True})
                if result == 'OK':
                    player.deadline = 0
                    xbmc.log('ARIB recording: selected broadcast bitmap subtitles', xbmc.LOGINFO)
        except Exception as error:
            player.deadline = 0
            xbmc.log('ARIB recording subtitle selection failed: '+type(error).__name__, xbmc.LOGWARNING)


if __name__ == '__main__':
    main()
